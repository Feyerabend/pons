"""An audit, as far as a register beside it is concerned: the readings of a word, who goes by them, and what they settle."""
import re
from collections import defaultdict
from pathlib import Path

try:
    from precize.audit import fetch, report, store
    from precize.audit.record import is_nescio
except ImportError:  # the repository keeps the folder `audit` beside its server.py
    from audit import fetch, report, store
    from audit.record import is_nescio

UNSETTLED, SETTLES = "unsettled", ("settles", "does not settle")


def squeeze(s):
    return " ".join(s.split())


class Audit:
    def __init__(self, folder):
        if not any(Path(folder).glob("*.jsonl")):
            raise ValueError(f"{folder} is not an audit: there is no log in it")
        self.rec = store.load(Path(folder))
        self.report = report(self.rec)
        self.live = [e for e in self.rec.entries() if e.ref in self.report.stands]
        self.readings = {e.ref: e for e in self.live if e.act == "precize"}

    def signer(self, e):
        return e.author + (", unsigned" if e.ref in self.report.unverified else "")

    def quoted(self, lines, source="register.txt"):
        """Which entry of the register each quotation is of: {quotation: entry}, and {quotation: why not} for those that
        cite the register's text but whose words are not in it at that place."""
        entry, astray = {}, {}
        for e in self.rec.entries():
            for s in e.sources if e.act == "quote" else ():
                if source not in s:
                    continue
                at = fetch.parse(s)
                if not at:
                    astray[e.ref] = f"it cites {s!r}, which names no lines"
                elif Path(at[0]).name == source:
                    fits = [n for n in range(at[1], min(at[2], len(lines)) + 1) if n > 0 and self.fits(e.body, lines[n - 1])]
                    if len(fits) == 1:
                        entry[e.ref] = fits[0] - 1
                    else:
                        astray[e.ref] = f"its words are in {len(fits) or 'none'} of the lines it cites ({s})"
        return entry, {r: why for r, why in astray.items() if r not in entry}

    @staticmethod
    def fits(body, line):
        if re.search('["“]', body):
            return fetch.unquoted(body, (squeeze(line),)) is None
        return bool(body.strip()) and squeeze(body) in squeeze(line)

    def named(self, entry):
        """For each entry of the register, who says which reading it goes by, or that its source says that the use is unsettled (a
        holder entry with the value "unsettled"): {entry: [(what, reading or None, who, on what ground)]}. And the questions that
        wait for an answer: {entry: question}."""
        says, asked = defaultdict(list), {}
        for e in self.live:
            if e.act != "holder" or e.object not in entry:
                continue
            reading = self.readings.get(e.value)
            what = ("not known which reading" if is_nescio(e) else f"goes by {reading.id}" if reading
                    else "the source itself says that the use is unsettled" if e.value.strip().lower() == UNSETTLED else None)
            if what:
                says[entry[e.object]].append((what, reading, self.signer(e), e.body))
        for e in self.rec.entries():  # precize's report does not count a question among what stands
            if e.ref in self.report.open_asks:
                asked.update({entry[r]: e.body for r in e.rests if r in entry})
        return says, asked

    def settling(self):
        """Who says whether a reading settles an object, and on what ground: {(reading, object): [line, ...]}.
        Such a judgement is a verdict on `READING|object` with the value "settles" or "does not settle"."""
        out = defaultdict(list)
        for e in self.live:
            ref, _, x = (e.object or "").partition("|")
            x, value = x.strip(), (e.value or "").strip().lower()
            if e.act == "verdict" and ref in self.readings and value in SETTLES:
                who = f"proposes {e.author}, an agent; no person has said so" if e.kind == "agent" else f"says {self.signer(e)}"
                out[ref, x].append(f"{self.readings[ref].id} {value} {x}, {who}. {e.body}")
        return out

    def marked(self):
        """The marks in force, each with what it marks: the first words in quotation marks in its body."""
        out = {}
        for e in self.live:
            if e.act == "mark":
                m = re.search(r'"([^"]+)"|“([^”]+)”', e.body)
                out[e.ref] = squeeze(m[1] or m[2]) if m else None
        return out

    def held_by(self, ref):
        """The holders of a reading that persons have named by name, and the quotations they say go by it. A holder entry has
        the reading as its value and the holder as its object, or, as in most of precize's own audits, the other way about."""
        names, quotations = set(), set()
        for e in self.live:
            if e.act == "holder" and ref in (e.object, e.value):
                who = e.object if e.value == ref else e.value
                (quotations if who in self.rec.by_ref else names).add(who + (" (unsigned)" if e.ref in self.report.unverified else ""))
        return sorted(names), sorted(quotations)


def spelling(word, reading):
    """How a register spells a word after a reading: with the first eight characters of the hash of the reading's entry."""
    return f"{word}_{reading.hash[:8]}"
