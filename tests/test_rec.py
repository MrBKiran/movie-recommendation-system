import pandas as pd

from rec.catalog import fictional
from rec.hybrid import Model
from rec.serve import recommend

ratings, movies = fictional()


def test_new_viewer_and_everything_watched():
    m = Model(ratings, movies)
    first = recommend(m, set(), [])
    assert len(first) == 10 and {r["why"] for r in first} == {"Popular title"}
    assert recommend(m, set(m.items), list(m.items[:3])) == []


def test_seen_excluded_no_duplicates_and_genre_filter():
    m = Model(ratings, movies)
    liked = [1, 5, 9]
    picks = recommend(m, set(liked) | {13}, liked, genres=["Comedy"])
    ids = [r["movieId"] for r in picks]
    assert len(ids) == len(set(ids)) and not set(ids) & {1, 5, 9, 13}
    assert set(movies.set_index("movieId").loc[ids, "genres"]) == {"Comedy"}


def test_unrated_and_same_title_films():
    extra = pd.DataFrame({"movieId": [500, 501], "title": ["Twin", "Twin"], "genres": ["Comedy"] * 2})
    m = Model(ratings, pd.concat([movies, extra]))
    assert 500 not in m.items and len(recommend(m, set(), [1])) == 10


def test_future_rating_cannot_change_earlier_list():
    cut = 1_500_000
    later = pd.DataFrame([(1, 2, 5.0, cut + 1)], columns=ratings.columns)
    lists = [recommend(Model(r[r.timestamp < cut], movies), set(), [1, 5])
             for r in (ratings, pd.concat([ratings, later]))]
    assert lists[0] == lists[1]
