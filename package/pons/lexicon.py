"""The lexicon of a case, written from an audit: each word that the audit has marked, with its readings as spellings to
choose from. The same for every author. (Readings by date would mean a list for each author: `write` would then be
called with the readings that author could know of.)"""
import re

from registrum import case
from registrum.content import content

from .audits import spelling, squeeze

ENDS = "Contents may be"  # registrum reads the contents up to here
NONE = "(no reading named)"


def as_content(phrase):
    return re.sub(r"\W+", "_", phrase.strip().lower()).strip("_")


def words(audit, by_hand):
    """The marks behind each content: {content: [mark, ...]}. `by_hand` says for some marks what content they are of."""
    unknown = set(by_hand) - set(audit.marked())
    if unknown:
        raise ValueError(f"no such mark in force in the audit: {', '.join(sorted(unknown))}")
    out = {}
    for mark, phrase in audit.marked().items():
        word = by_hand.get(mark) or as_content(phrase or "")
        if word:
            out.setdefault(word, []).append(mark)
    return out


def safe(ref, body):
    """A reading's words in a form that cannot be taken for a part of the brief."""
    body = squeeze(body).replace("`", "'")
    for bad in (ENDS, "{AUTHOR}", "{RECORD}", "{KNOWN}", "**Contents:**", "**Object terms:**"):
        if bad in body:
            raise ValueError(f"the reading {ref} contains {bad!r}, which a brief has a use for of its own")
    return body


def write(objects, contents, audit, readings, by_hand=None):
    """The two paragraphs of a lexicon, and notes on what is not in them. `objects` and `contents` are the paragraphs of the
    lexicon as it was; `readings` are the readings that may be shown, by their refs."""
    marks, out, notes, new = words(audit, by_hand or {}), [], [], {}
    # spellings that this program wrote before are written anew, or left out if their reading is no longer in force
    before = {spelling(word, e) for word in marks for e in audit.rec.entries() if e.act == "precize"}
    for term, gloss in re.findall(r"`([^`]+)`([^`]*)", contents):  # each term with its gloss, as it was
        if term in before:
            continue
        gloss = squeeze(gloss).rstrip(",. ").replace(NONE, "").strip()
        ours = [r for r in readings.values() if audit.rec.mark_of(r.ref) in marks.get(term, ())]
        if term in marks and not ours:
            notes.append(f"{term}: marked, and no reading of it is in force")
        if not ours:
            out.append(f"`{term}`" + (f" {gloss}" if gloss else ""))
            continue
        content(term)
        if gloss:
            notes.append(f"{term}: its gloss is left out, since a reading takes its place: {gloss}")
        out.append(f"`{term}` {NONE}")
        for r in ours:
            word = spelling(term, r)
            if new.setdefault(word, r.ref) != r.ref:
                raise ValueError(f"{r.ref} and {new[word]} would both be spelt {word}")
            names, quotations = audit.held_by(r.ref)
            if quotations:
                notes.append(f"{word}: also named for {', '.join(quotations)}; the lexicon gives only holders named by name")
            part = f"; narrower than {spelling(term, readings[r.narrows])}" if r.narrows in readings else ""
            out.append(f"`{word}` ({safe(r.ref, r.body)}; held by {', '.join(safe(r.ref, n) for n in names) or 'nobody named'}{part}; {r.ref})")
    listed = set(re.findall(r"`([^`]+)`", contents))
    for word, at in marks.items():
        notes.append(f"{word}: " + ("the readings are those of " if word in listed else "not among the case's contents, so not in the lexicon: ") + ", ".join(at))
    return f"**Object terms:** {objects.strip()}\n\n**Contents:** {', '.join(out)}.\n\n", notes


def brief(folder, audit, by_hand=None):
    """The case's brief with the lexicon written from the audit in place of its own; the lexicon alone; and the notes."""
    old = case.Case(str(folder))
    had = old.lexicon()
    if not had:
        raise ValueError(f"{folder}: registrum finds no lexicon in brief.md")
    made, notes = write(*had, audit, audit.readings, by_hand)
    with open(f"{folder}/brief.md", encoding="utf-8") as f:
        text = f.read()
    start = text.index("**Object terms:**", text.index("## Lexicon"))
    # what registrum reads as the contents ends at "Contents may be" or at an empty line
    body = text.index("**Contents:**", start)
    end = min(i for i in (text.find(ENDS, body), text.find("\n\n", body), len(text)) if i >= 0)
    return text[:start] + made + text[end:].lstrip("\n"), made, notes
