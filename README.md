# Movie Recommendation System

**Live page:** https://mrbkiran.github.io/movie-recommendation-system/

Recommend ten unseen films and say whether each came from similar viewers, genres or popularity.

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

## How it works

`CSV or table -> src/rec/ (validate, features, model, evaluate) -> app/streamlit_app.py`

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
