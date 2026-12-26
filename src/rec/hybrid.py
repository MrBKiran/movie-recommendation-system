"""Blend collaborative and content ranks; popularity fills the gaps."""
import numpy as np

from .catalog import POSITIVE, genre_matrix, popularity
from .neighbors import item_neighbors


class Model:
    """Everything is built from `history` only, so later ratings cannot change it."""

    def __init__(self, history, movies, weight=0.7):
        self.items, self.S = item_neighbors(history)
        self.pos = {m: i for i, m in enumerate(self.items)}
        self.weight = weight
        self.G = genre_matrix(movies).reindex(self.items).fillna(0)
        self.genres = list(self.G.columns)
        g = self.G.to_numpy()
        self.Gn = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
        self.pop = popularity(history).reindex(self.items).to_numpy()
        self.titles = movies.set_index("movieId")["title"].to_dict()

    def liked(self, user_history):
        return [m for m, r in zip(user_history["movieId"], user_history["rating"])
                if r >= POSITIVE and m in self.pos]

    def scores(self, liked):
        idx = [self.pos[m] for m in liked]
        collab = self.S[:, idx].sum(axis=1)
        profile = self.Gn[idx].mean(axis=0)
        content = self.Gn @ (profile / max(np.linalg.norm(profile), 1e-9))
        return np.round(collab, 9), np.round(content, 9)  # ties break the same way everywhere


def rank01(x):
    """Rank-normalise to 0..1; zeros stay zero."""
    order = np.argsort(np.argsort(x, kind="stable"), kind="stable") / max(len(x) - 1, 1)
    return np.where(x > 0, order, 0.0)
