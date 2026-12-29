"""The package against registrum's and precize's own checks, and on what the prototypes did not deal with. It needs what
precize needs, and REGISTRUM pointing at registrum's repository. It writes only in a temporary folder. `python tests/check.py`
runs everything; with names after it (lexicons, reports, faults, reads_only, served), only those parts."""
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = tempfile.TemporaryDirectory()
T = Path(ROOT.name)
(T / "sources").mkdir()
os.environ.update(AUDIT_SOURCES=str(T / "sources"), AUDIT_DATA=str(T), AUDIT_OUT=str(T))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pons import lexicon, registers, report  # noqa: E402
from pons.audits import Audit, spelling  # noqa: E402
from registrum import case  # noqa: E402

try:
    from precize import server
    from precize.audit import person
except ImportError:
    import server
    from audit import person

fine = True


def ok(what, true, more=""):
    global fine
    fine &= bool(true)
    print("ok " if true else "BAD", what, "" if true else more)


def refuses(call, *a, **k):
    try:
        call(*a, **k)
    except ValueError as e:
        return str(e)


def write(name, **f):
    r = server.write(name, "g1", kind="agent", **f)
    assert "refused" not in r, r
    return r


def sign(name, who, **f):
    if not (T / f"{name}-{who}.pem").exists():
        person.init(T / name, who, T / f"{name}-{who}.pem")
    person.write(T / name, who, T / f"{name}-{who}.pem", f)


def files(folder):
    return {str(p.relative_to(folder)): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) if p.is_file() else None
            for p in Path(folder).rglob("*")}


act = lambda a, k, c=None, x="pluto", **f: dict(kind=k, author=a, **({"object": x, "content": c} if c else {}), **f)
ACTS = [act("Book", "register", "planet"), act("IAU", "register", "~planet"), act("Letter", "attend", entry=0),
        act("Letter", "register", "(planet & ninth_planet)"), act("Book", "register", "planet", "eris")]
REGISTER = T / "register.json"
REGISTER.write_text(json.dumps({"model": None, "isolated": True, "salt": "s", "specs": ACTS}), encoding="utf-8")
LINES = registers.lines(ACTS)
(T / "sources" / "register.txt").write_text("\n".join(LINES) + "\n", encoding="utf-8")


def quotations():
    """precize takes a quotation of every line, whole, and none that is false."""
    for i, line in enumerate(LINES):
        src = server.read("a", "g1", "register.txt", i + 1, i + 1)["source"]
        r = server.write("a", "g1", kind="agent", id=f"q{i}", act="quote", body=f'"{line}"', sources=[src])
        ok(f"precize takes line {i + 1}", "refused" not in r, r)
    src = server.read("a", "g1", "register.txt", 1, 1)["source"]
    r = server.write("a", "g1", kind="agent", id="false", act="quote", body='"[0] Book registers pluto⟨dwarf_planet⟩"', sources=[src])
    ok("precize refuses a false quotation", r.get("refused") == "verbatim", r)
    other = registers.lines([act("Book", "register", "planet", "ceres")] + ACTS[1:])
    ok("a change in an entry changes the later lines of its author, and those that cite it, and no others",
       [a.split("sha256")[1] != b.split("sha256")[1] for a, b in zip(LINES, other)] == [True, False, True, True, True])


def readings():
    """An audit with what the prototype would have got wrong: a reading and a holder taken back, awkward words, a narrower reading."""
    write("a", id="m1", act="mark", body='The word "planet": two readers may differ.', object="q0", rests=["q0", "q1"])
    write("a", id="m2", act="mark", body='"ninth planet"', object="q3", rests=["q3"])
    write("a", id="m3", act="mark", body='"body"', object="q3", rests=["q3"])
    write("a", id="P1", act="precize", body="a `round` body\n\nthat has cleared its orbit", narrows="m1", rests=["m1"])
    write("a", id="P2", act="precize", body="one of the nine", narrows="m1", rests=["m1"])
    write("a", id="P3", act="precize", body="taken back", narrows="m1", rests=["m1"])
    write("a", id="P4", act="precize", body="as P1, and round the Sun", narrows="P1", rests=["P1"])
    write("a", id="w", act="withdraw", withdraws="P3", reason="mistake", body="wrong")
    sign("a", "Asta", id="h0", act="holder", object="IAU", value="g1:P1", rests=["g1:P1"], body="Resolution B5.")
    sign("a", "Asta", id="h1", act="holder", object="Book", value="g1:P1", rests=["g1:P1"], body="A mistake.")
    sign("a", "Asta", id="w1", act="withdraw", withdraws="h1", reason="mistake", body="Not the book.")
    sign("a", "Asta", id="h2", act="holder", object="g1:q0", value="g1:P2", rests=["g1:q0", "g1:P2"], body="p. 1.")


def a_case(parent):
    """A copy of registrum's Pluto case."""
    folder = Path(parent) / "c"
    shutil.copytree(Path(os.environ["REGISTRUM"]) / "trials" / "pluto", folder, ignore=shutil.ignore_patterns("runs"))
    (folder / "runs").mkdir()
    return folder


def lexicons():
    audit, folder = Audit(T / "a"), a_case(T / "cases")
    ok("the case is without faults before", not case.check(str(folder))[0])
    whole, made, notes = lexicon.brief(folder, audit)
    old = (folder / "brief.md").read_text(encoding="utf-8")
    (folder / "brief.md").write_text(whole, encoding="utf-8")
    faults, _ = case.check(str(folder))
    ok("registrum's check finds no fault in the lexicon", not faults, faults)
    terms = lambda s: re.findall(r"`([^`]+)`", s)
    p = {i: spelling("planet", audit.readings[f"g1:{i}"]) for i in ("P1", "P2", "P4")}
    got = terms(case.Case(str(folder)).lexicon()[1])
    ok("registrum reads back the three readings in force, and not the one taken back", {s for s in got if s.startswith("planet_")} == set(p.values()), got)
    ok("a holder taken back is not named", "held by IAU; g1:P1)" in made and "Book" not in made.split("**Contents:**")[1], made)
    ok("a holder that is a quotation is noted", any("g1:q0" in n for n in notes), notes)
    ok("a narrower reading says of what", f"narrower than {p['P1']}" in made, made)
    ok("a marked word outside the case is noted", any(n.startswith("body: not among") for n in notes), notes)
    ok("a marked word without a reading is noted", any(n.startswith("ninth_planet: marked") for n in notes), notes)
    a, b = old.index("**Object terms:**"), old.index("Contents may be")
    ok("the rest of the brief is as it was", whole.startswith(old[:a]) and whole.endswith(old[b:]))
    ok("written a second time, it is the same", lexicon.brief(folder, audit)[0] == whole)
    bad = Audit(T / "a")
    bad.readings["g1:P1"].body = "Contents may be anything"
    ok("a reading that would break the brief is refused", refuses(lexicon.brief, a_case(T / "cases2"), bad))
    ok("a mark that is not there is refused", refuses(lexicon.brief, folder, audit, {"g1:m9": "planet"}))
    _, by_hand, _ = lexicon.brief(a_case(T / "cases3"), audit, {"g1:m1": "ninth_planet"})
    ok("--mark puts the readings under another content", f"`ninth_planet_{p['P1'][-8:]}`" in by_hand and p["P1"] not in by_hand.replace("ninth_" + p["P1"], ""), by_hand)


def reports():
    audit = Audit(T / "a")
    spelt = spelling("planet", audit.readings["g1:P1"])
    out = "\n".join(report.text(ACTS, audit, "planet"))
    ok("the reading of the entry quoted is shown", "[0] Book registers pluto⟨planet⟩: goes by P2, says Asta. p. 1." in out, out)
    ok("no quotation is astray", "DO NOT FIT" not in out, out)
    more = ACTS + [act("IAU", "register", f"~{spelt}")]
    out = "\n".join(report.text(more, audit, "planet"))
    ok("an entry spelt after a reading is shown, last", f"[5] IAU registers pluto⟨~{spelt}⟩: {spelt} is P1." in out, out)
    ok("and makes no disagreement", out.split("SPELT")[0].count("a disagreement") == 1, out)
    other = [act("Other", "register", "moon")] + ACTS[1:]
    out = "\n".join(report.text(other, audit, "planet"))
    ok("a quotation that is not of this register is left out, and said to be", "g1:q0: its words are in none of the lines" in out and "goes by P2" not in out, out)
    ten = [act(f"A{i}", "register", "planet") for i in range(registers.MOST + 1)]
    ok("too many uses: said, not tried", "has not been tried" in "\n".join(report.text(ten, audit, "planet")))
    start = time.time()
    list(report.text(ten[:-1], audit, "planet"))
    print(f"    {registers.MOST} uses about one object take {time.time() - start:.0f} s")


def faults():
    def load(d):
        (T / "x.json").write_text(json.dumps(d), encoding="utf-8")
        return refuses(registers.load, T / "x.json")
    ok("not a register: a list", load([1]))
    ok("not a register: no entries", load({"a": 1}))
    ok("not a register: an unknown act", load({"specs": [{"kind": "sings", "author": "A"}]}))
    ok("a register with a model", load({"specs": ACTS, "model": {"W": []}}))
    ok("an entry that registrum refuses", load({"specs": [act("A", "attend", entry=4)]}))
    (T / "empty").mkdir()
    ok("a folder that is no audit", refuses(Audit, T / "empty"))


def reads_only():
    """The three commands, run as a user would, leave every file as it was."""
    if not (T / "cases" / "c").exists():
        a_case(T / "cases")
    before, env = files(T), {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    run = lambda *a: subprocess.run([sys.executable, "-m", "pons", *map(str, a)], cwd=Path(__file__).resolve().parents[1], env=env, capture_output=True, text=True, encoding="utf-8")
    t, x, r = run("text", REGISTER), run("lexicon", T / "a", T / "cases" / "c"), run("report", REGISTER, T / "a", "planet")
    ok("the commands run", not any(p.returncode for p in (t, x, r)), t.stderr + x.stderr + r.stderr)
    ok("text is the text", t.stdout == "\n".join(LINES) + "\n")
    ok("no file was written, changed or removed", files(T) == before)
    bad = run("report", REGISTER, T / "nowhere", "planet")
    ok("a mistake gives one line, not a traceback", bad.returncode and bad.stderr.count("\n") == 1, bad.stderr)


def served():
    """The server, started as a client starts it and spoken to through the mcp package's own client."""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from pons import serve
    home, outside = T / "home", T / "outside.json"
    (home / "far" / ".hidden").mkdir(parents=True)
    shutil.copytree(T / "a", home / "a")
    shutil.copytree(a_case(T / "cases4"), home / "c")
    for at in (home / "register.json", outside, home / "far" / ".hidden" / "r.json"):
        shutil.copy(REGISTER, at)
    (home / "link.json").symlink_to(outside)
    long = [act(f"A{i}", "register", "planet", f"thing_{i}") for i in range(400)]
    (home / "far" / "long.json").write_text(json.dumps({"specs": long}), encoding="utf-8")
    (home / "other.json").write_text("[1, 2]", encoding="utf-8")
    before = files(home)

    async def talk():
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(Path(__file__).resolve().parents[1])}
        async with stdio_client(StdioServerParameters(command=sys.executable, args=["-m", "pons", "serve", str(home)], env=env)) as (r, w), ClientSession(r, w) as c:
            hello = await c.initialize()
            tools = (await c.list_tools()).tools

            async def ask(tool, **a):
                got = await c.call_tool(tool, a)
                return got.is_error, got.content[0].text

            ok("it says who it is, and what a reader must not say", hello.server_info.name == "pons" and "Do not say that two uses" in (hello.instructions or ""))
            ok("four tools, and each says that it only reads", [t.name for t in tools] == ["books", "register_text", "word_report", "word_list"] and all(t.annotations.read_only_hint for t in tools), tools)
            listed = (await ask("books"))[1]
            ok("books lists what is there, and neither what is hidden nor what a link leads out to",
               {"audit: a", "case: c", "register: register.json", "register: far/long.json"} <= set(listed.split("\n")) and "link" not in listed and "hidden" not in listed and "other" not in listed, listed)
            ok("register_text is the text", await ask("register_text", register="register.json") == (False, "\n".join(LINES)))
            audit = Audit(T / "a")
            ok("word_report is the report", await ask("word_report", register="register.json", audit="a", word="planet") == (False, "\n".join(report.text(ACTS, audit, "planet"))))
            got = await ask("word_list", audit="a", case="c")
            ok("word_list is the lexicon, with its notes", not got[0] and got[1].startswith(lexicon.brief(home / "c", audit)[1].rstrip()) and "note: body" in got[1], got)
            got = await ask("word_list", audit="a", case="c", marks={"g1:m1": "ninth_planet"})
            ok("marks are taken", not got[0] and "`ninth_planet_" in got[1], got)
            whole, start, parts = [], 1, 0
            while start:
                bad, text = await ask("register_text", register="far/long.json", from_line=start)
                body, _, more = text.partition("\n\nNOT ALL")
                parts, start = parts + 1, int(re.search(r"from_line=(\d+)", more)[1]) if more else 0
                whole += body.split("\n")
                ok("a part is not too long", not bad and len(text) < serve.PAGE + 500, len(text))
            ok("the parts make up the whole", parts > 1 and whole == registers.lines(long))
            for what, name in (("above the folder", "../outside.json"), ("outside, by its whole path", str(outside)), ("a link that leads out", "link.json"),
                               ("in a hidden folder", "far/.hidden/r.json"), ("not there", "nothing.json")):
                bad, text = await ask("register_text", register=name)
                ok(f"refused: {what}", bad and "may read" in text and "Book" not in text, text)
            for what, call in (("not a register", ("register_text", dict(register="other.json"))), ("not an audit", ("word_report", dict(register="register.json", audit="c", word="planet"))),
                               ("a word that is not used", ("word_report", dict(register="register.json", audit="a", word="moon"))),
                               ("a word wrongly spelt", ("word_report", dict(register="register.json", audit="a", word="A planet"))),
                               ("a folder for a register", ("register_text", dict(register="a"))),
                               ("a line that is not there", ("register_text", dict(register="register.json", from_line=99)))):
                bad, text = await ask(call[0], **call[1])
                ok(f"an error that says what is wrong: {what}", bad and "Traceback" not in text and len(text) < 400, text)

    asyncio.run(talk())
    ok("the server has written, changed and removed nothing", files(home) == before)


if __name__ == "__main__":
    parts = {f.__name__: f for f in (lexicons, reports, faults, reads_only, served)}
    if set(sys.argv[1:]) - set(parts):
        sys.exit(f"the parts are {', '.join(parts)}")
    for part in (quotations, readings, *(parts[n] for n in sys.argv[1:] or parts)):
        part()
    sys.exit(not fine)
