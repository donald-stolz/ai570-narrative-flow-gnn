"""Score Jev's answers (jev/answers.jsonl) against the human grades in data/.

  python parts/autolabel/jev/score_jev.py        (run from the Final Project folder)
Raw: Jev's own score/choice. Fitted: cut points on Jev's score, and a logistic model on all of
Jev's answers, both leave-one-out so each project is graded by a mapping that never saw its label.
"""
import glob, json, os, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from score import G, qwk

HUMAN = ("don-review", "human-blind-grade")
rec = {}
for f in glob.glob("data/batch-*/projects.jsonl"):
    for l in open(f):
        r = json.loads(l)
        if (r["label"] or {}).get("source") in HUMAN:
            rec[r["id"]] = r
ans = {r["id"]: r["answers"] for r in map(json.loads, open(os.path.join(os.path.dirname(__file__), "answers.jsonl")))}
ids = sorted(i for i in rec if i in ans)
y = np.array([3 - G.index(rec[i]["label"]["grade"]) for i in ids])  # D0 C1 B2 A3
L = "DCBA"
nouls = sorted(k for k, v in ans[ids[0]].items() if v["type"] == "noul")
s = np.array([ans[i]["grade"]["score"] for i in ids])
X = np.array([[ans[i]["grade"]["score"]] + [ans[i]["letter"]["probabilities"][g] for g in "ABC"]
              + [ans[i][k]["probability"] for k in nouls] for i in ids])
src = np.array([rec[i]["author_type"] == "community" for i in ids])


def show(name, p, m=slice(None)):
    t, p = y[m], np.asarray(p)[m]
    print(f"{name}: n={len(t)} exact={np.sum(t == p)} ({np.mean(t == p):.0%}) within1={np.sum(abs(t - p) <= 1)} "
          f"QWK={qwk([L[i] for i in t], [L[i] for i in p]):.2f} AB-vs-CD={np.sum((t >= 2) == (p >= 2))} "
          f"humanCD->A={np.sum((t <= 1) & (p == 3))} exactD={np.sum((t == 0) & (p == 0))}/{np.sum(t == 0)}")


def cuts(sv, yv):  # three cut points on the score that maximise exact agreement
    c = np.unique(sv); c = np.r_[c[0] - 1, (c[:-1] + c[1:]) / 2]
    best = (-1, None)
    for a in range(len(c)):
        for b in range(a, len(c)):
            for d in range(b, len(c)):
                k = np.sum(np.digitize(sv, [c[a], c[b], c[d]]) == yv)
                if k > best[0]: best = (k, [c[a], c[b], c[d]])
    return best[1]


n = len(ids); loo_cut = np.zeros(n, int); loo_lr = np.zeros(n, int); loo_src = np.zeros(n, int)
for i in range(n):
    tr = np.arange(n) != i
    loo_cut[i] = np.digitize(s[i], cuts(s[tr], y[tr]))
    loo_lr[i] = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000)).fit(X[tr], y[tr]).predict(X[i:i + 1])[0]
    loo_src[i] = np.bincount(y[tr & (src == src[i])]).argmax()
print("human grades:", " ".join(f"{g}={np.sum(y == 3 - G.index(g))}" for g in G), "| community", src.sum(), "nextwork", (~src).sum())
show("Jev score, rounded", np.clip(np.rint(s), 0, 3).astype(int))
show("Jev choice", [3 - G.index(ans[i]["letter"]["choice"]) for i in ids])
show("Jev score + fitted cuts (LOO)", loo_cut)
show("Jev all answers + logistic (LOO)", loo_lr)
show("source only, no text (LOO)", loo_src)
for nm, m in (("community", src), ("nextwork", ~src)):
    show(f"  {nm}: fitted cuts", loo_cut, m); show(f"  {nm}: logistic", loo_lr, m)
print("mean Jev score by human grade:", " ".join(f"{g}={s[y == 3 - G.index(g)].mean():.2f}" for g in G),
      "| by source: community", f"{s[src].mean():.2f}", "nextwork", f"{s[~src].mean():.2f}")
print("fitted cuts on all:", [round(float(c), 2) for c in cuts(s, y)])
