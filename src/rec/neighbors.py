"""Item-item cosine similarity on user-centred ratings."""
import numpy as np
from scipy import sparse


def item_neighbors(history, min_overlap=5, keep=30):
    """Return (items, similarity matrix) with only each film's `keep` nearest neighbours."""
    users = history["userId"].astype("category")
    items = history["movieId"].astype("category")
    centred = history["rating"] - history.groupby("userId")["rating"].transform("mean")
    shape = (len(users.cat.categories), len(items.cat.categories))
    idx = (users.cat.codes, items.cat.codes)
    R = sparse.csr_matrix((centred.to_numpy(float), idx), shape=shape)
    seen = sparse.csr_matrix((np.ones(len(history)), idx), shape=shape)
    norms = np.sqrt(np.asarray(R.multiply(R).sum(axis=0)).ravel())
    norms[norms == 0] = 1
    S = (R.T @ R).toarray() / np.outer(norms, norms)
    S[(seen.T @ seen).toarray() < min_overlap] = 0
    np.fill_diagonal(S, 0)
    S[S < 0] = 0
    if S.shape[0] > keep:
        cut = np.partition(S, -keep, axis=0)[-keep]
        S[S < cut] = 0
    return items.cat.categories.to_numpy(), S
