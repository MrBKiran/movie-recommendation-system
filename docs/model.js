// Port of src/rec/hybrid.py and serve.py. tests/test_site.py checks both give the same list.
const Rec = (() => {
  const round9 = (v) => Math.round(v * 1e9) / 1e9;
  function rank01(x) {
    const order = x.map((_, i) => i).sort((a, b) => x[a] - x[b] || a - b);
    const out = new Array(x.length).fill(0);
    order.forEach((i, r) => { if (x[i] > 0) out[i] = r / Math.max(x.length - 1, 1); });
    return out;
  }
  function recommend(d, seen, liked, genres = [], n = 10) {
    const size = d.titles.length;
    const gn = d.flags.map((f) => { const norm = Math.max(Math.sqrt(f.reduce((s, v) => s + v, 0)), 1e-9); return f.map((v) => v / norm); });
    const wanted = genres.map((g) => d.genres.indexOf(g)).filter((i) => i >= 0);
    const eligible = d.titles.map((_, i) => !seen.has(i) && (!genres.length || wanted.some((g) => d.flags[i][g])));
    const picks = [];
    if (liked.length) {
      const collab = new Array(size).fill(0);
      for (const l of liked) for (const [j, s] of d.near[l]) collab[j] += s;
      const profile = d.genres.map((_, g) => liked.reduce((s, l) => s + gn[l][g], 0) / liked.length);
      const norm = Math.max(Math.sqrt(profile.reduce((s, v) => s + v * v, 0)), 1e-9);
      const unit = profile.map((v) => v / norm);
      const content = gn.map((row) => round9(row.reduce((s, v, g) => s + v * unit[g], 0)));
      const w = d.weight * Math.min(liked.length / 20, 1);
      const collabR = collab.map(round9);
      const cr = rank01(collabR).map((v) => w * v), gr = rank01(content).map((v) => (1 - w) * v), pr = rank01(d.pop);
      const total = cr.map((v, i) => v + gr[i] + 1e-6 * pr[i]);
      const order = total.map((_, i) => i).sort((a, b) => total[b] - total[a] || a - b);
      const mean = d.genres.map((_, g) => liked.reduce((s, l) => s + d.flags[l][g], 0) / liked.length);
      for (const i of order) {
        if (picks.length === n) break;
        if (!eligible[i] || total[i] <= 1e-5) continue;
        let why;
        if (cr[i] >= gr[i] && collabR[i] > 0) {
          const sims = liked.map((l) => (d.near[l].find(([j]) => j === i) || [0, 0])[1]);
          why = "Similar viewers: you liked " + d.titles[liked[sims.indexOf(Math.max(...sims))]];
        } else {
          const mine = mean.map((v, g) => v * d.flags[i][g]);
          const top = Math.max(...mine);
          why = top > 0 ? "Genre match: " + d.genres[mine.indexOf(top)] : "Popular title";
        }
        picks.push({ i, why });
      }
    }
    const chosen = new Set(picks.map((p) => p.i));
    const perGenre = new Map(), spare = [];
    for (const i of d.pop.map((_, k) => k).sort((a, b) => d.pop[b] - d.pop[a] || a - b)) {
      if (picks.length === n) break;
      if (!eligible[i] || chosen.has(i)) continue;
      const lead = Math.max(d.flags[i].indexOf(1), 0);
      if (!liked.length && !genres.length && (perGenre.get(lead) || 0) >= 2) { spare.push(i); continue; }
      perGenre.set(lead, (perGenre.get(lead) || 0) + 1);
      picks.push({ i, why: "Popular title" });
      chosen.add(i);
    }
    for (const i of spare.slice(0, n - picks.length)) picks.push({ i, why: "Popular title" });
    return picks;
  }
  return { recommend };
})();
if (typeof module !== "undefined") module.exports = Rec;
