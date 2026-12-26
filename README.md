# Movie Recommendation System

**Live page:** https://mrbkiran.github.io/movie-recommendation-system/

## What it does

This project suggests ten films you have not seen. You pick films you liked, optionally filter by genre, and each suggestion says why it is there: people with similar ratings liked it, it shares a genre with your picks, or it is simply popular.

With no picks yet, it starts from popular films across different genres.

## Architecture

```mermaid
flowchart TD
    zip[("MovieLens ratings and genres")] --> catalog["catalog.py<br/>load, genres, popularity"]
    catalog --> neighbors["neighbors.py<br/>similar films"]
    neighbors --> hybrid["hybrid.py<br/>blend viewers and genres"]
    catalog --> hybrid
    hybrid --> serve["serve.py<br/>ten picks with reasons"]
    serve --> app["Streamlit app"]
    serve --> evaluate["evaluate.py<br/>time-ordered test"]
    hybrid --> export["export.py"]
    export --> json[("docs/data.json")]
    json --> page["Web page<br/>model.js ranks in the browser"]
```

| File | What it does |
|---|---|
| `src/rec/catalog.py` | Loads MovieLens, builds the genre table and a popularity score |
| `src/rec/neighbors.py` | Film-to-film similarity from ratings, keeping each film's 30 closest |
| `src/rec/hybrid.py` | Scores films by similar viewers and by genre |
| `src/rec/serve.py` | Picks ten unseen films, fills gaps with popular ones and writes the reason |
| `src/rec/evaluate.py` | Measures the blend against plain popularity on later ratings |
| `src/rec/export.py` | Writes film neighbours and genres for the web page |
| `app/streamlit_app.py` | Pick films and genres, read the list |
| `docs/` | The web page: the same ranking in JavaScript |

The viewer part of the blend grows with the number of films you like, up to 0.7 at 20 films. The app and the web page use 0.7, while the latest evaluation picked 1.0 on its validation period.

## Setup (Windows PowerShell, Python 3.11)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m rec.evaluate
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Tests run offline on generated examples and need no account.

## Data

Download [ml-latest-small.zip](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) to `data/raw/`. MovieLens is provided by [GroupLens](https://grouplens.org/datasets/movielens/) under its [usage terms](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html): research use, no commercial use without permission, and redistribution (including derived data) only under those same conditions. Without it, the app and `--fictional` run on a generated catalogue.

Archive used: SHA-256 `696d65a3dfceac7c45750ad32df2c259311949efec81f0f144fdfb91ebc9e436`.

## Results

Global time split: 70,585 train, 15,125 validation, 15,126 test ratings.
95 test users had eligible positives (66 of them new).

| method | recall@10 | nDCG@10 | nDCG@10 warm users | catalogue coverage | p95 latency |
|---|---|---|---|---|---|
| popularity baseline | 0.042 | 0.209 | 0.128 | 0.5% | 1 ms |
| hybrid | 0.036 | 0.191 | 0.067 | 1.6% | 26 ms |

**The popularity baseline wins on the test period.** Validation chose collaborative weight 1.0, but that
did not carry over to the later data. The gap is all in warm users, where item neighbours built from mean-centred
ratings favour narrow films. The hybrid is kept because it covers more of the catalogue and explains its picks; it is
not more accurate here. 963 liked films in the test period did not exist in the history at all.
Next experiment: implicit-feedback matrix factorisation, selected on several validation windows.

Full run record: `reports/metrics.json`.

## Limitations

Unrated films are unknown, not disliked. No posters. The app keeps selections only for the session, and there is no SQLite store.

## Web page

`docs/` is a static page. It runs the same scoring as the Python code, for films with at least five ratings.

`docs/data.json` is derived from MovieLens and is shared under the dataset's conditions, stated in `docs/DATA-LICENSE.txt`.

```
python -m http.server -d docs
```

Then open http://localhost:8000. To refresh the page's data, install `requirements-dev.txt` and run `python -m rec.export` with `PYTHONPATH=src`. `tests/test_site.py` checks the page against the Python code and needs Node.
