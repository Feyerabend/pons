"""The step from the register to the authors and back: which entries to ask about, how an answer is read, and how it is entered.

An agent answers for the entries it wrote itself. This program copies the answer, word for word, into an audit kept for the trial alone, under a key
made for the invented author and thrown away. Every entry in it says that the author is invented and that an agent answered. An answer
also goes back to the register, as a new entry by the same author in the spelling of the reading. The old entries stay."""
import os
import re
import sys
import tempfile
from pathlib import Path

from case import AUTHORS, WORDS

NOTE = "The author is invented, and an agent answered in its place."


def pons():
    """The program of stage 1, beside this folder."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "package"))
    from pons import audits, registers, report
    return registers, audits, report


def block(text, *heads):
    """The rows under each heading in the last fenced block, or in the whole text if there is none."""
    fenced = re.findall(r"```[a-z]*\n(.*?)```", text, re.S)
    rows, head = {h: [] for h in heads}, None
    for line in (fenced[-1] if fenced else text).splitlines():
        line = line.strip()
        if line in rows:
            head = line
        elif line and head:
            rows[head].append([c.strip(" `") for c in line.split("|", 2 if head != "ENTRIES" else 1)])
    return rows, len((fenced[-1] if fenced else text).split())


def asked(acts):
    """The entries where something turns on a word: {entry: word}. Those that meet nobody's are not asked about."""
    reg = pons()[0]
    out = {}
    for item in reg.shows(acts):
        for w in WORDS:
            for i in reg.uses(acts, w, item[1]):
                if i in reg.concern(acts, *item[1:]):
                    out[i] = w
    return dict(sorted(out.items()))


def glossary(text):
    """[(word, how it is used)], and what is wrong with the form."""
    rows, n = block(text, "GLOSSARY")
    got = [(r[0].strip("*").lower(), " | ".join(r[1:])) for r in rows["GLOSSARY"] if len(r) > 1]
    wrong = [] if [w for w, _ in got] and set(w for w, _ in got) == set(WORDS) and len(got) == len(WORDS) else ["not one line for each word"]
    return got, wrong, n


def bridge(text, mine, known):
    """New readings {R4: (word, sentence)} and {entry: reading or "unknown"}, and what is wrong with the form.
    `mine` is what was asked, {entry: word}, and `known` the readings listed before."""
    rows, n = block(text, "READINGS", "ENTRIES")
    wrong, new, named = [], {}, {}
    for r in rows["READINGS"]:
        if len(r) != 3 or not re.fullmatch(r"R\d+", r[0]) or r[1].lower() not in WORDS or r[0] in known or r[0] in new:
            wrong.append(f"reading: {' | '.join(r)}")
        else:
            new[r[0]] = (r[1].lower(), r[2])
    readings = {**known, **new}
    for r in rows["ENTRIES"]:
        i = int(m[0]) if len(r) == 2 and (m := re.search(r"\d+", r[0])) else None
        if i not in mine or i in named or not (r[1] == "unknown" or r[1] in readings and readings[r[1]][0] == mine[i]):
            wrong.append(f"entry: {' | '.join(r)}")
        else:
            named[i] = r[1]
    if set(mine) - set(named):
        wrong.append(f"no answer for {sorted(set(mine) - set(named))}")
    return new, named, wrong, n


def enter(out, acts, answers, write):
    """The answers of all three, in turn, in one audit for each word, and in the register through `write(author, object, content)`.
    `answers` is {author: (new readings, {entry: reading})}. Returns the audits' folders, {word: folder}."""
    root = Path(out).resolve()
    os.environ.update(AUDIT_SOURCES=str(root / "sources"), AUDIT_DATA=str(root / "audits"), AUDIT_OUT=str(root / "audits"))
    reg, audits, _ = pons()
    import server
    from audit import person
    (root / "sources").mkdir()
    (root / "sources" / "register.txt").write_text("\n".join(reg.lines(acts)) + "\n", encoding="utf-8")
    ask, folders, spelt = asked(acts), {}, []
    with tempfile.TemporaryDirectory() as keys:
        for w in dict.fromkeys(ask.values()):
            folder, at = root / "audits" / w, [i for i in ask if ask[i] == w]

            def program(**f):
                r = server.write(w, "program", kind="agent", **f)
                if "refused" in r:
                    sys.exit(f"precize refuses {f['id']}: {r}")

            for i in at:
                program(id=f"q{i}", act="quote", body=f'"{reg.lines(acts)[i]}"', sources=[server.read(w, "program", "register.txt", i + 1, i + 1)["source"]])
            program(id="m", act="mark", body=f'"{w}"', object=f"q{at[0]}", rests=[f"q{i}" for i in at])
            where = {}
            for a in AUTHORS:
                new, named = answers[a]
                key = Path(keys, f"{w}-{a}.pem")
                person.init(folder, a, key)
                for r, (word, body) in new.items():
                    if word == w:
                        person.write(folder, a, key, dict(id=r, act="precize", body=body, narrows="program:m", rests=["program:m"]))
                        where[r] = f"{a}:{r}"
                for i, r in named.items():
                    if ask[i] != w:
                        continue
                    if r == "unknown":
                        program(id=f"a{i}", act="ask", body=f"{a} was asked, and answered: unknown. {NOTE}", rests=[f"q{i}"])
                        continue
                    person.write(folder, a, key, dict(id=f"h{i}", act="holder", object=f"program:q{i}", value=where[r], rests=[f"program:q{i}", where[r]], body=NOTE))
                    spelt.append((a, i, w, where[r]))
            folders[w] = folder
    for a, i, w, ref in spelt:
        e = audits.Audit(folders[w]).readings[ref]
        write(a, acts[i]["object"], acts[i]["content"].replace(w, audits.spelling(w, e)))
    return folders


def register_text(acts):
    """The register as the forester gets it: the entries, and what the register shows between them."""
    reg = pons()[0]
    out = [reg.says(i, a) for i, a in enumerate(acts)] + ["", "What the register shows:"]
    for kind, x, c in sorted(reg.shows(acts), key=lambda s: (s[1], s[2], s[0])):
        yes = [i for i in reg.concern(acts, x, c) if not acts[i]["content"].startswith("~")]
        no = [i for i in reg.concern(acts, x, c) if i not in yes]
        nums = lambda s: " and ".join(f"[{i}]" for i in s)
        out.append(f"{x}⟨{c}⟩: {nums(yes)} against {nums(no)}" if kind == "disagreement" else f"{x}⟨{c}⟩: {nums(yes or no)} agree")
    return "\n".join(out)


def report_text(acts, folders):
    """The bridge's report on each word, without two things: the note that the authors are invented, which would tell the forester that it
    is a trial, and what does not turn on the word. The report lists the whole register for every word, so with four words
    each entry would come four times, mostly to say that the word is not in it."""
    _, audits, report = pons()
    idle = ("Its entries do not use the word.", "Its entries spell the word after a reading (see the end).", "It stays so however the entries read")
    out = []
    for w, f in folders.items():
        parts = "\n".join(report.text(acts, audits.Audit(f), w)).split("\n\n")
        out += [p for p in parts if not any(s in p.split("\n")[0] for s in idle)]
    return "\n\n".join(out).replace(" " + NOTE, "").replace(NOTE, "")
