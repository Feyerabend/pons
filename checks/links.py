"""When the senses are related (Prop. 8). A link says that one sense is narrower than another, or that two exclude each other.
On random records of registrations, give-ups and attendings in four senses of one word, judged by registrum:
the claims left standing can all be true together just when no two of them clash through the links. `True together` is found by
trying every way of putting the object under the four senses, without using the rule."""
from common import *
import random
from collections import Counter
from itertools import combinations, product

SENSES = range(4)


def closed(narrower):
    """The links `a is narrower than b`, followed through; each sense counts as within itself."""
    up = {(s, s) for s in SENSES} | set(narrower)
    while True:
        more = up | {(a, d) for a, b in up for c, d in up if b == c}
        if more == up:
            return up
        up = more


def clash(p, q, up, excl):
    """Do two standing claims (sense, yes or no) clash through the links?"""
    (a, yes), (b, also) = p, q
    if yes and also:
        return any((a, c) in up and (b, d) in up or (a, d) in up and (b, c) in up for c, d in excl)
    return yes != also and ((a, b) if yes else (b, a)) in up


def worlds(narrower, excl):
    """Every way an object can fall under the senses that obeys the links."""
    return [w for w in product((False, True), repeat=len(SENSES))
            if all(w[b] or not w[a] for a, b in narrower) and not any(w[a] and w[b] for a, b in excl)]


def record(rng):
    acts = []
    for i in range(rng.randint(2, 8)):
        who, content = rng.choice("ABC"), rng.choice(("", "~")) + f"old{rng.choice(SENSES)}"
        kind = rng.choice(("register", "register", "give_up", "attend"))
        if kind == "attend":
            if i:
                acts.append(dict(kind=kind, author=who, entry=rng.randrange(i)) if len(acts) == i else
                            dict(kind="register", author=who, object="lime", content=content))
                continue
            kind = "register"
        acts.append(dict(kind=kind, author=who, object="lime", content=content))
    return acts


def main(n=3000):
    rng, right, bad, skipped, seen, acts = random.Random(8), 0, 0, 0, Counter(), Counter()
    while right + bad < n:
        links = [(a, b) for a, b in product(SENSES, repeat=2) if a != b and rng.random() < .15]
        excl = [p for p in combinations(SENSES, 2) if rng.random() < .2]
        ways, up = worlds(links, excl), closed(links)
        if not all(any(w[s] for w in ways) for s in SENSES):  # a sense that nothing can fall under
            skipped += 1
            continue
        rec, number, _ = replay(record(rng))
        kept, stands = rec.effective()[0], set()
        for s, yes in product(SENSES, (True, False)):
            pair = ("lime", ("" if yes else "~") + f"old{s}")
            if any(tuple(map(str, p)) == pair and rec.pair_verdict(p, kept) == "registered" for p in rec.pairs(kept)):
                stands.add((s, yes))
        together = any(all(w[s] == yes for s, yes in stands) for w in ways)
        found = any(clash(p, q, up, excl) for p, q in combinations(sorted(stands), 2))
        seen[together] += 1
        acts["struck or refused"] += len(rec.items) > len(kept)
        right, bad = right + (together != found), bad + (together == found)
    print(f"{right} of {n} as Proposition 8 says; {bad} not ({skipped} sets of links left out, where nothing can fall under some sense)")
    print("could all be true together / could not:", seen[True], seen[False], "; records with something struck:", acts["struck or refused"])
    return bad


if __name__ == "__main__":
    raise SystemExit(bool(main()))
