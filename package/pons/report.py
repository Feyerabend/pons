"""The report: a register beside an audit of one word in it.

For each disagreement, agreement and give-up in the register that uses the word: which entries must read the word
alike for it to stay one, and which reading each of them goes by, says who, on what grounds. Two answers that are neither a
reading nor silence are shown as such: that the source itself says that the use is unsettled, and that a reading does not settle
the object. Both are a person's judgement, taken from the audit and never worked out here. After them, apart and marked,
the disagreements that the register does not show, because a side has only undertaken its claim; the entries that spell the word
after a reading; and the quotations that do not fit the register. It draws no conclusion from the two records, says of
nothing that it is only about the word, and names no act to take (PLAN.md, section 6)."""
import re

from . import registers as reg
from .audits import spelling

WHAT = {"disagreement": "a disagreement", "agreement": "an agreement", "settled": "settled"}


def stays(acts, word, item):
    say = lambda s: " and ".join(f"[{i}]" for i in s)
    try:
        met = reg.conditions(acts, word, item)
    except reg.TooMany as x:
        return f"Whether it stays so if the entries read \"{word}\" differently has not been tried: {x}."
    except ValueError:
        return f"Whether it stays so depends on how the entries read \"{word}\", in a way that has no short statement."
    if any(len(s) == 1 and not t for s, t in met):  # one entry always reads the word as it does itself
        return f"It stays so however the entries read \"{word}\"."
    sets = [say(s) + (f" (with {say(t)} reading it otherwise)" if t else "") for s, t in met]
    return f"It stays so if {', or if '.join(sets)} read \"{word}\" alike, and only then."


def spelt(acts, audit, word):
    """The entries that spell the word after a reading in the audit: {entry: [(spelling, reading)]}."""
    known = {spelling(word, e): e for e in audit.rec.entries() if e.act == "precize"}
    out = {i: [(s, known[s]) for s in dict.fromkeys(re.findall(r"[a-z]\w*", a.get("content", ""))) if s in known] for i, a in enumerate(acts)}
    return {i: found for i, found in out.items() if found}


def text(acts, audit, word, source="register.txt"):
    entry, astray = audit.quoted(reg.lines(acts), source)
    says, asked = audit.named(entry)
    settled, after = audit.settling(), spelt(acts, audit, word)
    yield f'The word "{word}". Readings named in the audit:'
    yield from (f"  {e.id}: {e.body}" for e in audit.readings.values())
    order = lambda item: (min(reg.concern(acts, *item[1:])), item)
    only = reg.undertaken(acts)
    for item in sorted(reg.shows(acts), key=order) + [None] + sorted(only, key=order):
        if item is None:
            if only:
                yield ""
                yield "NOT IN THE REGISTER. It shows no disagreement in what follows, since a claim that is only undertaken is not put in it."
                yield "These are not to be counted with those above."
            continue
        kind, x, c = item
        yield ""
        entries, used = reg.concern(acts, x, c), reg.uses(acts, word, x)
        if used:
            yield f"{x}⟨{c}⟩  {WHAT[kind]} as written. {stays(acts, word, item)}"
        elif any(i in after for i in entries):
            yield f"{x}⟨{c}⟩  {WHAT[kind]}. Its entries spell the word after a reading (see the end)."
        else:
            yield f"{x}⟨{c}⟩  {WHAT[kind]}. Its entries do not use the word."
        for claim, who in sorted(only.get(item, {}).items(), key=lambda t: min(t[1])):
            yield f"  ONLY UNDERTAKEN: {x}⟨{claim}⟩, by " + ", ".join(f"{acts[i]['author']} [{i}]" for i in sorted(who)) + "."
        for i in entries:
            if not used:
                yield f"  {reg.says(i, acts[i])}"
                continue
            for what, reading, who, why in says.get(i, []):
                yield f"  {reg.says(i, acts[i])}: {what}, says {who}. {why}"
                if settled and reading:  # an audit that never takes the question up is not told that it is open
                    yield from (f"      {line}" for line in settled.get((reading.ref, x), [f"Not said whether {reading.id} settles {x}."]))
            if i not in says:
                yield f"  {reg.says(i, acts[i])}: no reading named. " + (f"Asked, not answered: {asked[i]}" if i in asked else "Not asked.")
    if after:
        yield ""
        yield f'SPELT AFTER A READING. These entries use "{word}" too. The register takes each spelling for a content of its own, so it'
        yield "shows nothing between them, or between them and the entries that use the word alone. Whether they meet is not said here."
        for i, found in sorted(after.items(), key=lambda t: (acts[t[0]].get("object", ""), t[0])):
            yield f"  {reg.says(i, acts[i])}: " + "; ".join(
                f"{s} is {e.id}" + ("" if e.ref in audit.readings else ", which is no longer in force") for s, e in found) + "."
    if astray:
        yield ""
        yield f"QUOTATIONS THAT DO NOT FIT. They cite {source}, but not this register. What the audit says of them is left out."
        yield from (f"  {ref}: {why}." for ref, why in astray.items())
