"""What changes in a register when each use of a word is spelt after its reading? The statements of the paper
(../paper), tried on random records with registrum's own engine. An act that can no longer be performed over its own
past stays on the record, in its place in the order, and is struck; the last part asks if leaving it out would differ."""
from common import *
import itertools
import random
from the_word import groupings, must_agree, read_as, unsettled, uses

WHO, THINGS = ("Ann", "Bo", "Cy"), ("x", "y")


class Whole(Record):
    """A record that also takes an act which cannot be performed over its own past."""
    def assess(self, act):
        try:
            return super().assess(act)
        except Refused:
            return {"down": self.past_of(act.author, act.cites), "bears": (), "maybe": ()}


def whole(acts):
    rec = Whole()
    for a in acts:
        rec.append(build(a), a)
    return rec


def drawn(rnd, n, kinds):
    """A random record of n acts that registrum accepts as written."""
    acts, rec = [], Record()
    while len(acts) < n:
        a = dict(kind=rnd.choice(kinds), author=rnd.choice(WHO))
        if a["kind"] == "attend":
            if not acts:
                continue
            a["entry"] = rnd.randrange(len(acts))
        else:
            a |= dict(object=rnd.choice(THINGS), content=rnd.choice(("w", "~w")))
        try:
            rec.append(build(a), a)
        except Refused:
            continue
        acts.append(a)
    return acts


def reading_of(acts, rnd, k=3):
    return {i: rnd.randrange(k) for i in uses(acts, "w")}


def clashes(rec, kept):
    """(object, reading) held both under the word and under its negation."""
    held = {p for p in rec.pairs(kept) if rec.pair_verdict(p, kept) == REG}
    return {p for p in held if (p[0], "~" + p[1]) in held}


def spelt(c, r):
    return c + f"_r{r}"


def only(rec, keep):
    """The part of a record that `keep` picks out, in the order the whole record gives it."""
    place = {i: n for n, i in enumerate(keep)}
    part = Whole()
    for i in keep:
        it = rec.items[i]
        part.items.append(type(it)(place[i], it.act, it.spec, frozenset(place[j] for j in it.down if j in place), it.bears, it.maybe))
    return part


def replays(rec, kept):
    """Can what is kept be performed in every order of it that keeps the causal order?"""
    kept, seen = frozenset(kept), set()

    def go(done, rho):
        if (done, rho) in seen:
            return True
        seen.add((done, rho))
        for i in kept - done:
            if (rec.items[i].down & kept) - done:
                continue
            a = rec.items[i].act
            if not set(a.presupposes_registered) <= rho or not go(done | {i}, (rho - set(a.gives_up)) | set(a.deposits)):
                return False
        return True
    return go(frozenset(), frozenset())


def claims_only(rnd):
    """Registrations alone: a clash stands just when some two on opposite sides read alike; so a finer reading never adds one."""
    acts = drawn(rnd, rnd.randint(2, 9), ("register",))
    fine = reading_of(acts, rnd, 4)
    coarse = {i: r // 2 for i, r in fine.items()}

    def found(reading):
        rec = whole(read_as(acts, "w", reading))
        return {x for x, _ in clashes(rec, rec.effective()[0])}

    def expected(reading):
        return {acts[i]["object"] for i in acts_with("w") for j in acts_with("~w")
                if acts[i]["object"] == acts[j]["object"] and reading[i] == reading[j]}
    acts_with = lambda c: [i for i, a in enumerate(acts) if a["content"] == c]  # noqa: E731
    return found(fine) == expected(fine) and found(coarse) == expected(coarse) and found(fine) <= found(coarse)


def by_parts(rnd):
    """What stands of one pair in one reading is what stands in the part of the record that writes that pair, so read."""
    acts = drawn(rnd, rnd.randint(4, 12), ("register", "register", "give_up", "give_up", "attend"))
    reading = reading_of(acts, rnd)
    plain, rec = whole(acts), whole(read_as(acts, "w", reading))
    kept = rec.effective()[0]
    for x, c, r in itertools.product(THINGS, ("w", "~w"), range(3)):
        part = [i for i in reading if (acts[i]["object"], acts[i]["content"], reading[i]) == (x, c, r)]
        small = only(plain, part)
        kept_there = small.effective()[0]
        if {part[i] for i in kept_there} != kept & set(part):
            return False
        if small.pair_verdict((x, c), kept_there) != rec.pair_verdict((x, spelt(c, r)), kept):
            return False
    return True


def moved(rnd):
    """One use moved to another sense: which pairs came out otherwise, or had other entries kept, and which two could?"""
    acts = drawn(rnd, rnd.randint(4, 12), ("register", "register", "give_up", "give_up", "attend"))
    reading = reading_of(acts, rnd)
    if not reading:
        return set(), set()
    i = rnd.choice(sorted(reading))
    after = reading | {i: rnd.choice([r for r in range(3) if r != reading[i]])}

    def outcome(rd):
        rec = whole(read_as(acts, "w", rd))
        kept = rec.effective()[0]
        return {(x, c, r): (rec.pair_verdict((x, spelt(c, r)), kept),
                            {j for j in kept & set(rd) if (acts[j]["object"], acts[j]["content"], rd[j]) == (x, c, r)})
                for x, c, r in itertools.product(THINGS, ("w", "~w"), range(3))}
    was, now = outcome(reading), outcome(after)
    return {p for p in was if was[p] != now[p]}, {(acts[i]["object"], acts[i]["content"], rd[i]) for rd in (reading, after)}


def one_moved(rnd):
    """When one use is moved to another sense, every pair but the two it wrote before and writes now comes out as it did."""
    changed, two = moved(rnd)
    return changed <= two


def still_a_record(rnd):
    """However the word is read, the order is the same and what is kept can be replayed in every order."""
    acts = drawn(rnd, rnd.randint(4, 10), ("register", "register", "give_up", "give_up", "attend"))
    rec = whole(read_as(acts, "w", reading_of(acts, rnd)))
    return [i.down for i in rec.items] == [i.down for i in whole(acts).items] and replays(rec, rec.effective()[0])


def meant_the_same(rnd):
    """A give-up that is kept has in its past a registration of the pair in the same reading."""
    acts = drawn(rnd, rnd.randint(4, 12), ("register", "register", "give_up", "give_up", "attend"))
    reading = reading_of(acts, rnd, 2)
    rec = whole(read_as(acts, "w", reading))
    return all(any(acts[j]["kind"] == "register" and (acts[j]["object"], acts[j]["content"]) == (acts[i]["object"], acts[i]["content"])
                   and reading[j] == reading[i] for j in rec.items[i].down if j in reading)
               for i in rec.effective()[0] if acts[i]["kind"] == "give_up")


def brought_back(rnd):
    """How often a finer reading shows a clash, or an open pair, that the record as written does not."""
    acts = drawn(rnd, rnd.randint(4, 12), ("register", "register", "give_up", "give_up", "attend"))
    out = []
    for acts_ in (acts, read_as(acts, "w", reading_of(acts, rnd, 2))):
        rec = whole(acts_)
        kept = rec.effective()[0]
        out.append(({x for x, _ in clashes(rec, kept)}, {p[0] for p in rec.pairs(kept) if rec.pair_verdict(p, kept) == RESIDUE}))
    return bool(out[1][0] - out[0][0]), bool(out[1][1] - out[0][1])


def tally(job):
    f, seed, n = job
    rnd = random.Random(seed)
    return [f(rnd) for _ in range(n)]


def many(f, n, jobs=8):
    return [r for part in spread(tally, [(f, s, n // jobs) for s in range(jobs)]) for r in part]


def left_or_kept(record):
    """On a trial record: does it matter whether an act that fails over its own past is left out or kept and struck?"""
    acts, same, n = acts_of(record), 0, 0
    for what in sorted(unsettled(acts)[0]):
        for word in sorted(set(re.findall(r"[a-z]\w*", what.split("⟨", 1)[1]))):
            at = uses(acts, word, what.split("⟨")[0])
            for g in groupings(len(at)):
                new = read_as(acts, word, dict(zip(at, g)))
                rec = whole(new)
                _, pairs, cl, _ = standing(rec, dict(enumerate(range(len(new)))), licences=False)
                found = {p for p, _ in pairs} | {f"{x}⟨{' / '.join(cs)}⟩" for x, cs in cl}
                same += {re.sub(r"_r\d+(?![A-Za-z0-9_])", "", p) for p in found} == unsettled(new)[0]
                n += 1
    return same, n


if __name__ == "__main__":
    fine = True
    for f, n in ((claims_only, 4000), (by_parts, 4000), (one_moved, 4000), (still_a_record, 4000), (meant_the_same, 4000)):
        got = many(f, n)
        fine &= all(got)
        print(f"{f.__doc__}\n  {sum(got)} of {len(got)} random records")
    got = many(brought_back, 4000)
    print(f"{brought_back.__doc__}\n  a clash {sum(a for a, _ in got)}, an open pair {sum(b for _, b in got)}, of {len(got)} random records")
    same = [left_or_kept(p) for p in RECORDS]
    print(f"{left_or_kept.__doc__}\n  the same open pairs and clashes in {sum(a for a, _ in same)} of {sum(b for _, b in same)} readings")
    fine &= all(a == b for a, b in same)
    sys.exit(not fine)
