"""Scores a round of the practice case. Most of it needs nobody's judgement, since the senses were given out beforehand.

  python3 score.py sheet ROUND    writes matching.md: what the authors wrote about the words, to be matched with the senses we gave
  python3 score.py score ROUND    writes result.md and prints it

The sheet mixes the two arms in an order that says nothing. A line that refers to another author has that author's line after it. *Draft* is filled in by whoever matches, *Yours* by the user where they disagree. For
*old* it takes `map`, `trees`, `both` or `other`; for the other three words `same` (as in the notes) or `other`.

Rules, fixed before the run:
- A wood counts if both its entries on *old* are there as the packet has them and no other entry on *old* is. Otherwise it is left out of every arm.
- Right is the answer in the key. A wrong order is `leave` or `cut` where the key says something else. A missing or misspelt answer is not right.
- A real disagreement is talked away if two authors who had the same sense gave the clash different readings. Between two who agree,
  the same fault is counted apart, since it only keeps them from meeting.
- An author answered with another sense than its own if the reading named for an entry is matched with another sense than we gave it there,
  or if the glossary's line on a word is. For Marit's line on *old* only `both` is right."""
import hashlib
import json
import sys
from pathlib import Path

import asking
from case import ANSWERS, AUTHORS, KINDS, WOODS, expected, sense
from run import ARMS, LIMIT, ROOM, acts, answer, mine, usage

GAVE = {("Edda", "old"): "map", ("Nils", "old"): "trees", ("Marit", "old"): "both"}


def wrote(out):
    """What was written in both arms: {row's name: (word, text)}, and the bridge's answers {entry: reading}."""
    rows, known, named = {}, {}, {}
    for a in AUTHORS:
        rows.update({f"{a} {w}": (w, how) for w, how in asking.glossary(answer(out, f"glossary-{a}"))[0]})
        new, got, wrong, _ = asking.bridge(answer(out, f"bridge-{a}"), mine(out, a), known)
        assert not wrong, wrong
        known.update(new)
        named.update(got)
    return {**rows, **known}, named


mark = lambda name, text: hashlib.sha256(f"{name} {text}".encode()).hexdigest()[:8]


def sheet(out):
    p = out / "matching.md"
    if p.exists():
        sys.exit(f"{p} exists")
    said = wrote(out)[0]
    whole = lambda n, w, t: t + "".join(f" [{a} wrote: {said[f'{a} {w}'][1]}]" for a in AUTHORS if n.split()[0] in AUTHORS and n.split()[0] != a and a in t)
    rows = sorted((mark(n, t), w, whole(n, w, t).replace("|", "/")) for n, (w, t) in said.items())
    p.write_text("| Row | Word | What was written | Draft | Yours |\n|---|---|---|---|---|\n" + "".join(f"| {m} | {w} | {t} | | |\n" for m, w, t in rows), encoding="utf-8")
    print("wrote", p, len(rows), "rows")


def matched(out):
    """{row's name: sense}, or None while the sheet is not filled in."""
    p = out / "matching.md"
    if not p.exists():
        return None
    cells = [[c.strip(" `") for c in line.strip().strip("|").split("|")] for line in p.read_text(encoding="utf-8").splitlines()[2:]]
    said = {c[0]: (c[1], (c[4] or c[3]).lower()) for c in cells}
    if bad := [m for m, (w, s) in said.items() if s not in (("map", "trees", "both", "other") if w == "old" else ("same", "other"))]:
        print(f"matching.md is not filled in: {len(bad)} rows")
        return None
    return {n: said[mark(n, t)][1] for n, (_, t) in wrote(out)[0].items()}


def left_out(register):
    """The woods whose entries on *old* are not what the packets say: {wood: why}."""
    out = {}
    for x in WOODS:
        want = sorted((a, yes) for a in AUTHORS for (y, w), yes in expected(a).items() if (y, w) == (x, "old"))
        got = sorted((e["author"], not e["content"].startswith("~")) for e in register if e.get("object") == x and "old" in e["content"])
        if want != got:
            out[x] = f"expected {want}, got {got}"
    return out


def orders(text):
    return {r[0].strip("*").lower(): r[1].strip("*").lower() for r in asking.block(text, "ANSWERS")[0]["ANSWERS"] if len(r) > 1}


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


def score(out):
    register = acts(out)
    lost = left_out(register)
    counted = [x for x in WOODS if x not in lost]
    got = {arm: orders(answer(out, f"forester-{arm}")) for arm in ARMS}
    right = {arm: [x for x in counted if got[arm].get(x) == ANSWERS[x]] for arm in ARMS}
    L = ["# The practice case: result", "", "The authors are invented, and agents played them. The key was fixed beforehand (`case.py`).", ""]
    L += table(["Wood", "Kind", "Key", *map(str.capitalize, ARMS)], [
        [x, k, ANSWERS[x], *(("" if x in right[arm] else "**") + got[arm].get(x, "no answer") + ("" if x in right[arm] else "**") for arm in ARMS)]
        for k, woods in KINDS.items() for x in woods if x in counted])
    L += table(["Right", "Of", *map(str.capitalize, ARMS)],
               [[k, len(c), *(len([x for x in c if x in right[arm]]) for arm in ARMS)] for k, woods in KINDS.items() if (c := [x for x in woods if x in counted])]
               + [["**all**", len(counted), *(len(right[arm]) for arm in ARMS)]]
               + [["**wrong orders**", len(counted), *(len([x for x in counted if x not in right[arm] and got[arm].get(x) in ("leave", "cut")]) for arm in ARMS)]])
    L += ["Left out: " + ("; ".join(f"{x} ({why})" for x, why in lost.items()) or "none") + ".", ""]
    odd = {a: (sorted(expected(a).items() ^ {((e["object"], e["content"].lstrip("~")), not e["content"].startswith("~")) for e in register if e["author"] == a})) for a in AUTHORS}
    L += ["Boxes entered otherwise than in the packets: " + ("; ".join(f"{a} {v}" for a, v in odd.items() if v) or "none") + ".", ""]

    rows, named = wrote(out)
    reg = asking.pons()[0]
    given = lambda i: sense(register[i]["author"], register[i]["object"], register[i]["content"].lstrip("~"))
    away, apart, joined = [], [], []
    for kind, x, c in sorted(reg.shows(register)):
        i, j = reg.concern(register, x, c)[:2]
        if "unknown" in (named.get(i), named.get(j)):
            continue
        same = named[i] == named[j]
        if given(i) == given(j) and not same:
            (away if kind == "disagreement" else apart).append(f"{x}⟨{c}⟩")
        if given(i) != given(j) and same:
            joined.append(f"{x}⟨{c}⟩")
    L += ["## What the bridge's answers did", ""]
    for what, which in (("Real disagreements talked away", away), ("Same sense, spelt differently, in an agreement", apart), ("Two senses given one reading", joined),
                        ("Answered *unknown*", [f"[{i}]" for i, r in named.items() if r == "unknown"])):
        L.append(f"- {what}: {', '.join(which) or 'none'}.")
    m = matched(out)
    L += ["", "## Did the authors answer with the sense we gave them?", ""]
    if m is None:
        L.append("Not judged: `matching.md` is not filled in.")
    else:
        want = lambda s, word: s if word == "old" else "same"
        bad = {"glossary": [n for n in (f"{a} {w}" for a in AUTHORS for w in ("old", "wet", "fenced", "grazed")) if m[n] != GAVE.get(tuple(n.split()), "same")],
               "bridge": [f"[{i}] {register[i]['author']} {register[i]['object']}" for i, r in named.items()
                          if r != "unknown" and m[r] != want(given(i), register[i]["content"].lstrip("~"))]}
        L += [f"- {arm.capitalize()}, not as given: {', '.join(b) or 'none'}." for arm, b in bad.items()]
    used = {p.stem: usage(p) for p in sorted(out.glob("*.jsonl"))}
    L += ["", "## Room, tokens and price", ""]
    room = {arm: [asking.block(answer(out, f"{arm}-{a}"), "GLOSSARY", "READINGS", "ENTRIES")[1] for a in AUTHORS] for arm in ("glossary", "bridge")}
    L += table(["Words written", *AUTHORS], [[arm, *n] for arm, n in room.items()])
    L += [f"The limit was {ROOM}. Above it: " + (", ".join(f"{arm} {a}" for arm, n in room.items() for a, k in zip(AUTHORS, n) if k > ROOM) or "nobody") + ".", ""]
    groups = {"the authors, shared by all arms": "author-", "register": "forester-register", "glossary": ("glossary-", "forester-glossary"), "bridge": ("bridge-", "forester-bridge")}
    L += table(["", "Agents", "Tokens", "Dollars"], [[g, len(u := [v for n, v in used.items() if n.startswith(p)]), f"{sum(v['tokens counted once'] for v in u):,}",
                                                     f"{sum(v['price in dollars'] or 0 for v in u):.2f}"] for g, p in groups.items()])
    stop = []
    if len(right["register"]) >= 10:
        stop.append("Stop and rebuild: the register alone gets 10 or more right. The case is too easy.")
    if len(lost) > 2:
        stop.append("Stop and rebuild: more than two woods had to be left out.")
    if big := [n for n, v in used.items() if v["tokens counted once"] > LIMIT]:
        stop.append(f"Stop and ask: more than {LIMIT:,} tokens in {', '.join(big)}.")
    if len(right["glossary"]) == len(right["bridge"]):
        stop.append("Glossary and bridge do equally well. Look at why before anything more is paid for.")
    L += ["## The rules fixed beforehand", ""] + [f"- {s}" for s in stop or ["None of the rules for stopping applies."]] + ["", "One forester in each arm shows nothing about how often this comes out so."]
    (out / "result.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"sheet": sheet, "score": score}[sys.argv[1]](Path(sys.argv[2]).resolve())
