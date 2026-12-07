"""Step shuffle for the planted-signal test only. Standard library only.

Not a label source: Don ruled out corruption labels (2026-12-05).
"""

import copy


def shuffle_steps(project, rng):
    """Deep copy of `project` with its steps in a random order other than the original.

    rng is a numpy Generator (anything with .permutation(n)). Raises ValueError when there are
    fewer than 2 steps, since no non-identity order exists then. Only the steps move; intro,
    secretMission, missionAccomplished and beforeYouGo stay where they are.
    """
    steps = project.get("steps") or []
    n = len(steps)
    if n < 2:
        raise ValueError(f"need at least 2 steps to shuffle, got {n}")
    perm = list(range(n))
    while perm == list(range(n)):
        perm = [int(i) for i in rng.permutation(n)]
    out = copy.deepcopy(project)
    out["steps"] = [out["steps"][i] for i in perm]
    return out
