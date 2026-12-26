"""Top-N with an explanation that matches the scorer."""
import numpy as np

from .hybrid import rank01


def recommend(model, seen, liked, n=10, genres=None):
    """seen: all rated ids (never recommended). liked: positives. genres: optional filter."""
    eligible = ~np.isin(model.items, list(seen))
    if genres:
        cols = [g for g in genres if g in model.G.columns]
        eligible &= model.G[cols].to_numpy().any(axis=1)
    liked = [m for m in liked if m in model.pos]
    picks = []
    if liked:
        collab, content = model.scores(liked)
        w = model.weight * min(len(liked) / 20, 1.0)  # little history: lean on genres
        cr, gr = w * rank01(collab), (1 - w) * rank01(content)
        total = cr + gr + 1e-6 * rank01(model.pop)
        for i in np.argsort(-total, kind="stable"):
            if len(picks) == n:
                break
            if not eligible[i] or total[i] <= 1e-5:
                continue
            if cr[i] >= gr[i] and collab[i] > 0:
                best = liked[int(np.argmax([model.S[i, model.pos[m]] for m in liked]))]
                why = f"Similar viewers: you liked {model.titles[best]}"
            else:
                mine = model.G.loc[liked].mean() * model.G.iloc[i]
                why = f"Genre match: {mine.idxmax()}" if mine.max() > 0 else "Popular title"
            picks.append((model.items[i], why))
    chosen = {m for m, _ in picks}
    per_genre = {}
    spare = []  # over the genre cap: used only if the list would otherwise be short
    for i in np.argsort(-model.pop, kind="stable"):  # backfill, at most 2 per lead genre
        if len(picks) == n:
            break
        m = model.items[i]
        if not eligible[i] or m in chosen:
            continue
        lead = model.G.iloc[i].idxmax()
        if not liked and not genres and per_genre.get(lead, 0) >= 2:
            spare.append(m)
            continue
        per_genre[lead] = per_genre.get(lead, 0) + 1
        picks.append((m, "Popular title"))
        chosen.add(m)
    picks += [(m, "Popular title") for m in spare[: n - len(picks)]]
    return [{"movieId": int(m), "title": model.titles[m], "why": why} for m, why in picks]
