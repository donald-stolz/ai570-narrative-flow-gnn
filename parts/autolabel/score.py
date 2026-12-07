"""Score agent graders against the held-out human grades and apply the pilot gate.

  python score.py pilot
Gate (fixed before the pilot): exact >= 61%, QWK >= 0.40, and no human C/D graded A.
Consensus: same grade -> that grade; one apart on the same side of the B/C line -> the lower
grade (low-confidence); otherwise no label.
"""
import glob, json, os, sys
import numpy as np

G = "ABCD"


def qwk(a, b):
    a, b = np.array([G.index(x) for x in a]), np.array([G.index(x) for x in b])
    O = np.zeros((4, 4)); np.add.at(O, (a, b), 1)
    W = (np.arange(4)[:, None] - np.arange(4)[None]) ** 2 / 9
    E = np.outer(O.sum(1), O.sum(0)) / O.sum()
    return 1 - (W * O).sum() / (W * E).sum() if (W * E).sum() else float("nan")


def consensus(x, y):
    if x == y:
        return x
    i, j = sorted((G.index(x), G.index(y)))
    return G[j] if j - i == 1 and (i >= 2) == (j >= 2) else None


def report(name, truth, pred):
    ids = [i for i in truth if pred.get(i)]
    t, p = [truth[i]["grade"] for i in ids], [pred[i] for i in ids]
    exact = sum(x == y for x, y in zip(t, p))
    within = sum(abs(G.index(x) - G.index(y)) <= 1 for x, y in zip(t, p))
    cd_as_a = sum(x in "CD" and y == "A" for x, y in zip(t, p))
    k = qwk(t, p) if ids else float("nan")
    ok = bool(ids) and exact / len(ids) >= 0.61 and k >= 0.40 and cd_as_a == 0
    print(f"{name}: n={len(ids)}/{len(truth)} exact={exact}/{len(ids)} within1={within}/{len(ids)} "
          f"QWK={k:.2f} humanCD->A={cd_as_a} gate={'PASS' if ok else 'FAIL'}")
    print("   human->grader:", " ".join(f"{x}{y}" for x, y in sorted(zip(t, p))))
    return ok


def main(d):
    truth = json.load(open(os.path.join(d, "truth.json")))
    fam = {}
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        g = fam.setdefault(os.path.basename(f).split("-")[0], {})
        for line in open(f):
            if line.strip():
                r = json.loads(line); g[r["id"]] = r["grade"]
    for name, pred in fam.items():
        report(name, truth, pred)
    if len(fam) == 2:
        a, b = fam.values()
        both = [i for i in truth if i in a and i in b]
        cons = {i: consensus(a[i], b[i]) for i in both}
        print(f"graders agree exactly on {sum(a[i] == b[i] for i in both)}/{len(both)}; "
              f"consensus labels {sum(v is not None for v in cons.values())}/{len(both)}")
        report("consensus (labelled only)", truth, cons)


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1]))
