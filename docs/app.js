loadData().then((d) => {
  const liked = [], seen = new Set(), genres = new Set();
  const byTitle = new Map(d.titles.map((t, i) => [t.toLowerCase(), i]));
  const search = el("input", { type: "search", list: "films", placeholder: "Type a film title", autocomplete: "off" });
  const list = el("datalist", { id: "films" }, d.titles.slice().sort().map((t) => el("option", { value: t })));
  const note = el("p", { class: "small muted", role: "status" });

  const like = (i) => {
    if (!liked.includes(i)) liked.push(i);
    seen.delete(i);
    search.value = "";
    note.textContent = "";
    render();
  };
  const addTyped = () => {
    const q = search.value.trim().toLowerCase();
    if (!q) return;
    const i = byTitle.get(q) ?? d.titles.findIndex((t) => t.toLowerCase().startsWith(q));
    if (i >= 0) like(i);
    else note.textContent = "No film starts with that. Try part of the title as it appears in the list.";
  };
  search.addEventListener("change", () => { if (byTitle.has(search.value.trim().toLowerCase())) addTyped(); });
  search.addEventListener("keydown", (e) => { if (e.key === "Enter") addTyped(); });

  $(".controls").append(el("label", {}, "A film you liked", search), list, note, el("div", { id: "liked", class: "row" }),
    el("h3", {}, "Only these genres"),
    el("div", { class: "row" }, d.genres.map((g) => el("button", { type: "button", class: "small", "aria-pressed": "false",
      onclick: (e) => {
        genres.has(g) ? genres.delete(g) : genres.add(g);
        e.target.setAttribute("aria-pressed", String(genres.has(g)));
        render();
      } }, g))),
    el("p", { style: "margin-top:20px" }, el("button", { type: "button", onclick: () => {
      liked.length = 0; seen.clear(); genres.clear();
      document.querySelectorAll("[aria-pressed]").forEach((b) => b.setAttribute("aria-pressed", "false"));
      render();
    } }, "Start over")));

  function render() {
    $("#liked").replaceChildren(...liked.map((i) => el("button", { type: "button", "aria-label": "Remove " + d.titles[i],
      onclick: () => { liked.splice(liked.indexOf(i), 1); render(); } }, d.titles[i] + "  ✕")));
    const picks = Rec.recommend(d, new Set([...liked, ...seen]), liked, [...genres]);
    $("#result").replaceChildren(
      el("h2", {}, liked.length ? "Ten to watch next" : "Popular places to start"),
      el("p", { class: "muted" }, liked.length ? "The more films you add, the more weight similar viewers get." : "Add a film you liked and this list becomes yours."),
      picks.length ? el("ol", { class: "films" }, picks.map((p) => el("li", {},
        el("div", {}, el("strong", {}, d.titles[p.i]), el("div", { class: "small muted" }, p.why)),
        el("div", { class: "row" },
          el("button", { type: "button", "aria-label": "I liked " + d.titles[p.i], onclick: () => like(p.i) }, "Liked it"),
          el("button", { type: "button", "aria-label": "Hide " + d.titles[p.i], onclick: () => { seen.add(p.i); render(); } }, "Seen it")))))
        : el("p", {}, "Nothing left for this choice of genres. Switch one off."));
  }

  $("#evidence").append(el("h2", {}, "How well it works"),
    el("p", {}, "Tested on ratings made after everything the model learned from, a plain list of popular films did better than a blend like this one: nDCG@10 of 0.209 against 0.191. What the blend adds is variety and a reason for each pick."),
    el("p", {}, "Films with fewer than five ratings are left out of this page."));
  render();
});
