"""Global time split at the 70th and 85th percentiles; weight tuned on validation only."""
import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np

from .catalog import POSITIVE, fictional, load
from .hybrid import Model
from .serve import recommend


def ndcg(found, relevant, k=10):
    dcg = sum(1 / np.log2(r + 2) for r, m in enumerate(found[:k]) if m in relevant)
    return dcg / sum(1 / np.log2(r + 2) for r in range(min(len(relevant), k)))


def evaluate(model, history, future, popular_only=False):
    catalogue = set(model.items)
    by_user = dict(tuple(history.groupby("userId")))
    rows, shown, pops, no_positive, unseen_items, times = [], set(), [], 0, 0, []
    pop = dict(zip(model.items, model.pop))
    for user, later in future.groupby("userId"):
        h = by_user.get(user)
        seen = set() if h is None else set(h["movieId"])
        positives = set(later.loc[later["rating"] >= POSITIVE, "movieId"])
        unseen_items += len(positives - catalogue)
        relevant = (positives & catalogue) - seen
        if not relevant:
            no_positive += 1
            continue
        liked = [] if h is None or popular_only else model.liked(h)
        t = time.perf_counter()
        ids = [r["movieId"] for r in recommend(model, seen, liked)]
        times.append((time.perf_counter() - t) * 1000)
        shown |= set(ids)
        pops += [pop[m] for m in ids]
        n_pos = 0 if h is None else len(model.liked(h))
        group = "new" if h is None else "one_positive" if n_pos == 1 else "warm" if n_pos > 1 else "no_positive"
        rows.append((group, len(relevant & set(ids)) / len(relevant), ndcg(ids, relevant)))
    agg = lambda sel: {"users": len(sel), "recall_at_10": float(np.mean([r[1] for r in sel])),
                       "ndcg_at_10": float(np.mean([r[2] for r in sel]))} if sel else {"users": 0}
    return {"overall": agg(rows),
            "by_group": {g: agg([r for r in rows if r[0] == g]) for g in ("warm", "one_positive", "new", "no_positive")},
            "catalogue_coverage": len(shown) / len(catalogue), "mean_popularity": float(np.mean(pops)),
            "users_without_eligible_positives": no_positive, "positives_on_unseen_films": unseen_items,
            "latency_ms_p95": float(np.percentile(times, 95))}


def run(ratings, movies):
    t1, t2 = ratings["timestamp"].quantile([0.70, 0.85])
    train = ratings[ratings["timestamp"] < t1]
    val = ratings[(ratings["timestamp"] >= t1) & (ratings["timestamp"] < t2)]
    before_test = ratings[ratings["timestamp"] < t2]
    test = ratings[ratings["timestamp"] >= t2]
    base = Model(train, movies)
    tried = {}
    for w in (0.0, 0.3, 0.5, 0.7, 0.9, 1.0):
        base.weight = w
        tried[w] = evaluate(base, train, val)["overall"]["ndcg_at_10"]
    weight = max(tried, key=tried.get)
    final = Model(before_test, movies, weight)
    return {
        "rows": {"train": len(train), "validation": len(val), "test": len(test)},
        "validation_ndcg_by_weight": tried, "chosen_weight": weight,
        "test_popularity_baseline": evaluate(final, before_test, test, popular_only=True),
        "test_hybrid": evaluate(final, before_test, test),
        "device": f"CPU, Python {platform.python_version()}",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/raw/ml-latest-small.zip")
    ap.add_argument("--fictional", action="store_true")
    a = ap.parse_args()
    if not a.fictional and not Path(a.data).exists():
        raise SystemExit(f"{a.data} not found. Download it (see README) or pass --fictional.")
    result = run(*(fictional() if a.fictional else load(a.data)))
    if not a.fictional:
        Path("reports").mkdir(exist_ok=True)
        Path("reports/metrics.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
