import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from rec.catalog import fictional, load  # noqa: E402
from rec.hybrid import Model  # noqa: E402
from rec.serve import recommend  # noqa: E402

st.set_page_config(page_title="Film recommendations")
st.title("Ten films you have not seen")
data = ROOT / "data" / "raw" / "ml-latest-small.zip"


@st.cache_resource
def build():
    ratings, movies = load(data) if data.exists() else fictional()
    return Model(ratings, movies)


model = build()
if data.exists():
    st.caption("Built on MovieLens latest-small from GroupLens (research use).")
else:
    st.warning("MovieLens not downloaded: using a fictional catalogue.")
if st.button("Reset"):
    st.session_state.clear()
    st.rerun()
genres = st.multiselect("Genres", model.genres, key="genres")
ids = sorted(model.items, key=lambda m: model.titles[m])
liked = st.multiselect("Films you liked", ids, format_func=model.titles.get, key="liked")
seen = st.multiselect("Films you have seen but did not like", [i for i in ids if i not in liked],
                      format_func=model.titles.get, key="seen")
picks = recommend(model, set(liked) | set(seen), liked, genres=genres)
if not picks:
    st.info("Nothing left to recommend for this selection.")
for n, r in enumerate(picks, 1):
    st.write(f"**{n}. {r['title']}**  \n{r['why']}")
