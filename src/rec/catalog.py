"""Ratings and genre catalogue."""
import zipfile

import numpy as np
import pandas as pd

POSITIVE = 4.0


def load(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        with z.open("ml-latest-small/ratings.csv") as f:
            ratings = pd.read_csv(f)
        with z.open("ml-latest-small/movies.csv") as f:
            movies = pd.read_csv(f)
    return ratings, movies


def genre_matrix(movies):
    """movieId x genre multi-hot."""
    g = movies.set_index("movieId")["genres"].str.get_dummies("|")
    return g.drop(columns="(no genres listed)", errors="ignore").astype(float)


def popularity(history, m=10):
    """Count-shrunk mean rating, so a single five-star vote cannot win."""
    s = history.groupby("movieId")["rating"].agg(["count", "mean"])
    prior = history["rating"].mean()
    return (s["count"] * s["mean"] + m * prior) / (s["count"] + m)


def fictional(seed=0, users=80, films=60):
    """Generated catalogue for tests and hosting without MovieLens."""
    rng = np.random.default_rng(seed)
    genres = ["Comedy", "Drama", "Action", "Horror"]
    movies = pd.DataFrame({"movieId": range(1, films + 1),
                           "title": [f"Fictional Film {i}" for i in range(1, films + 1)],
                           "genres": [genres[i % 4] for i in range(films)]})
    rows = []
    for u in range(1, users + 1):
        liked = u % 4
        for m in rng.choice(films, 25, replace=False):
            rating = 4.5 if m % 4 == liked else 2.5
            rows.append((u, int(m) + 1, rating, int(rng.integers(1_000_000, 2_000_000))))
    return pd.DataFrame(rows, columns=["userId", "movieId", "rating", "timestamp"]), movies
