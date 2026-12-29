// Draws a question and its possible answers as a tree. Used by index.html and play.html.
// TREE(question, [{ label, leaf, small, on, tags }]): `on` marks the path one is on; `tags` are [text, "now" or "was"]; `leaf` is a list of texts or elements.
"use strict";
document.head.append(Object.assign(document.createElement("style"), { textContent: `
.tree { isolation:isolate; margin:1rem 0; font-size:.95rem; line-height:1.4; }
.tree > b { display:inline-block; padding:.45rem .8rem; border:2px solid var(--accent); border-radius:8px; background:var(--panel); }
.tree ul { list-style:none; margin:0; padding:0 0 0 1.1rem; }
.tree li { position:relative; padding:.35rem 0 .35rem 1.6rem; display:grid; grid-template-columns:minmax(0,2fr) 1.5rem minmax(0,3fr); align-items:center; }
.tree li::before { content:""; position:absolute; left:0; top:0; width:1.6rem; height:50%; border:solid var(--line); border-width:0 0 2px 2px; border-bottom-left-radius:8px; }
.tree li:not(:last-child)::after { content:""; position:absolute; left:0; top:0; height:100%; border-left:2px solid var(--line); }
.tree li.pass::after { border-color:var(--accent); z-index:1; } .tree li.on::before { border-color:var(--accent); z-index:1; }
.tree li > span { padding:.45rem .7rem; border:2px solid var(--line); border-radius:8px; background:var(--panel); min-width:0; overflow-wrap:break-word; }
.tree li > i { height:2px; background:var(--line); }
.tree li.on > span { border-color:var(--accent); } .tree li.on > span:first-of-type { font-weight:600; } .tree li.on > i { background:var(--accent); }
.tree li.was > span { border-style:dashed; border-color:var(--muted); }
.tree small { display:block; color:var(--muted); font-size:.88rem; }
.tree em { display:inline-block; font-style:normal; font-size:.8rem; font-weight:600; padding:.05rem .5rem; margin:.25rem .3rem 0 0; border-radius:1rem; border:1px solid var(--accent); background:var(--accent); color:var(--on); }
.tree em.was { background:none; border:1px dashed var(--muted); color:var(--muted); }
` }));
function TREE(question, branches) {
  const make = (tag, cls, ...kids) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids); return e; };
  const last = branches.map(b => !!b.on).lastIndexOf(true);
  return make("div", "tree", make("b", "", question), make("ul", "", ...branches.map((b, i) => {
    const tags = (b.tags || []).map(([t, kind]) => make("em", kind, t)), was = !b.on && (b.tags || []).some(([, k]) => k === "was");
    const li = make("li", [b.on && "on", i < last && "pass", was && "was"].filter(Boolean).join(" "), make("span", "", b.label), make("i", ""),
      make("span", "", ...[].concat(b.leaf), ...(b.small ? [make("small", "", b.small)] : []), ...(tags.length ? [make("div", "", ...tags)] : [])));
    if (b.on) li.setAttribute("aria-current", "true");
    return li;
  })));
}
