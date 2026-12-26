"""Export item neighbours and genres for the web page in docs/."""
import json
from pathlib import Path

import numpy as np

from .catalog import load
from .hybrid import Model

MIN_RATINGS = 5  # films with fewer have no neighbours anyway


def site_model(ratings, movies):
    """The app's model, cut to films worth listing and rounded so the browser gets identical numbers."""
    model = Model(ratings, movies)
    counts = ratings["movieId"].value_counts()
    keep = np.array([counts[m] >= MIN_RATINGS for m in model.items])
    model.items, model.S = model.items[keep], np.round(model.S[np.ix_(keep, keep)], 4)
    model.pos = {m: i for i, m in enumerate(model.items)}
    model.G, model.Gn = model.G[keep], model.Gn[keep]
    model.pop = np.round(model.pop[keep], 6)
    return model


def site_data(model):
    near = []
    for i in range(len(model.items)):
        rows = np.flatnonzero(model.S[:, i])
        near.append([[int(j), float(model.S[j, i])] for j in rows])
    return {"weight": model.weight, "genres": model.genres, "titles": [model.titles[m] for m in model.items],
            "flags": model.G.to_numpy().astype(int).tolist(), "pop": model.pop.tolist(), "near": near}


if __name__ == "__main__":
    data = site_data(site_model(*load("data/raw/ml-latest-small.zip")))
    Path("docs/data.json").write_text(json.dumps(data, separators=(",", ":")))
    print("wrote docs/data.json", len(data["titles"]), "films", Path("docs/data.json").stat().st_size // 1024, "KB")
