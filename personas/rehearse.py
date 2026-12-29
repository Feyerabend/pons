"""Rehearses the practice case with a program in the agents' place, in a copy that is thrown away. No model is called.

  python3 rehearse.py          runs a round without faults and rounds with faults planted, and checks what the programs make of them
  python3 rehearse.py --show   also prints what each forester is given, and the results

It shows that the programs do what they should with given answers. It says nothing about what agents would answer."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import asking  # noqa: E402
from case import ANSWERS, AUTHORS, WOODS, WORDS, expected, sense  # noqa: E402

TEXT = {"map": "Trees are drawn at the place on the county map of 1650.", "trees": "The thickest trunk has more than 200 rings.",
        "wet": "Water stands on the path on the first Monday in May.", "fenced": "The fence goes all the way round without a gap.",
        "grazed": "Cattle have been in the wood since last autumn."}
BOTH = "In the north district: trees are drawn on the map of 1650. In the south district: the thickest trunk has more than 200 rings."


def author(config, faults):
    """Writes through registrum's own MCP server, as an agent would."""
    s = config["registrum"]
    who = s["args"][-1]
    p = subprocess.Popen([s["command"], *s["args"]], env={**os.environ, **s["env"]}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def call(method, n=None, **params):
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **({} if n is None else {"id": n})}) + "\n")
        p.stdin.flush()
        return None if n is None else json.loads(p.stdout.readline())

    call("initialize", 0, protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "rehearsal", "version": "0"})
    call("notifications/initialized")
    for n, ((x, w), yes) in enumerate(expected(who).items(), 1):
        if "miswritten" in faults and (who, x, w) == ("Nils", "birch", "old"):
            yes = not yes
        r = call("tools/call", n, name="register", arguments=dict(author=who, record="woods", object=x, content=w if yes else f"~{w}"))
        if "error" in r or r["result"].get("isError") or "refused" in json.dumps(r)[:300].lower():
            sys.exit(f"registrum: {r}")
    p.stdin.close()
    p.wait()
    return f"{n} entries."


def glossary(who):
    old = {"Edda": TEXT["map"], "Nils": TEXT["trees"], "Marit": BOTH}[who]
    return "```\nGLOSSARY\n" + "\n".join(f"{w} | {old if w == 'old' else TEXT[w] if who == 'Edda' else 'As Edda.'}" for w in WORDS) + "\n```"


def bridge(prompt, who, faults):
    listed = {(w, body): r for r, w, body in re.findall(r"^(R\d+) \| (\w+) \| (.+)$", prompt, re.M)}
    n, new, rows = int(re.search(r"numbered on from R(\d+)", prompt)[1]), [], []
    for i, x, w in re.findall(r"^\[(\d+)\] (\w+)⟨~?\w+⟩: how did you use \*(\w+)\*", prompt, re.M):
        body = TEXT[sense(who, x, w)]
        if "talked away" in faults and (who, x) in (("Marit", "cedar"), ("Marit", "holly")) and w == "old":
            body = "The map of 1650 shows even the faintest wood there."
        if "wrong sense" in faults and (who, x, w) == ("Nils", "yew", "old"):
            body = TEXT["map"]
        if (w, body) not in listed:
            listed[w, body] = f"R{n}"
            new.append(f"R{n} | {w} | {body}")
            n += 1
        rows.append(f"{i} | " + ("unknown" if "unknown" in faults and (who, x) == ("Edda", "hazel") else listed[w, body]))
    if "malformed" in faults and who == "Edda":
        rows.pop()
    return "```\nREADINGS\n" + "\n".join(new) + "\nENTRIES\n" + "\n".join(rows) + "\n```"


def forester(prompt, faults):
    """Goes by the entries that what it was given says are made by the map, and by all of them if it was given nothing. The glossary
    does not say which woods Marit's districts hold: a wood gets an answer only if it is the same whichever way Marit went."""
    text = prompt.split("## The register", 1)[1]
    arm = "bridge" if "## The report" in text else "glossary" if "## The glossary" in text else "register"
    entries = {int(i): (a, x, c) for i, a, x, c in re.findall(r"^\[(\d+)\] (\w+) registers (\w+)⟨(~?old)⟩$", text, re.M)}
    ways = [set(entries)]
    if arm == "glossary":
        ways = [{i for i in entries if entries[i][0] in by} for by in (("Edda",), ("Edda", "Marit"))]
    if arm == "bridge":
        maps = set(re.findall(r"^  (R\d+): .*map of 1650", text, re.M))
        ways = [{int(i) for i, r in re.findall(r"^  \[(\d+)\] .*: goes by (R\d+), says", text, re.M) if r in maps}]
    out = []
    for x in WOODS:
        said = {{("old",): "leave", ("~old",): "cut"}.get(tuple({c for i, (_, y, c) in entries.items() if y == x and i in by_map}), "not known") for by_map in ways}
        out.append((x, ANSWERS[x] if "too easy" in faults and arm == "register" else said.pop() if len(said) == 1 else "not known"))
    return "```\nANSWERS\n" + "\n".join(f"{x} | {a} | rehearsed" for x, a in out) + "\n```"


def stub():
    prompt, faults = sys.stdin.read(), os.environ["REHEARSE"].split(",")
    config = json.loads(sys.argv[sys.argv.index("--mcp-config") + 1])["mcpServers"]
    assert not re.search(r"\{[A-Z]+\}", prompt), "a field is not filled in"
    assert not os.listdir(".") and not any(k.startswith(("CLAUDE", "ANTHROPIC")) for k in os.environ)
    who = (re.match(r"You are \*\*(\w+)\*\*", prompt) or [None, None])[1]
    tokens = 60_000 if "too long" in faults and who == "Nils" and config else 1
    text = author(config, faults) if config else forester(prompt, faults) if not who else glossary(who) if "\nGLOSSARY\n" in prompt else bridge(prompt, who, faults)
    print(json.dumps({"type": "system", "subtype": "init", "model": "none: a rehearsal"}))
    print(json.dumps({"type": "result", "result": text, "is_error": False, "usage": {"input_tokens": tokens, "output_tokens": 0}, "total_cost_usd": 0}))


def main():
    done = 0

    def check(what, ok, more=""):
        nonlocal done
        if not ok:
            sys.exit(f"WRONG: {what}\n{more}")
        done += 1
        print("ok:", what)

    for name in ("PRECIZE", "REGISTRUM"):
        os.environ.setdefault(name, str(HERE.parents[1] / name.lower()))
    with tempfile.TemporaryDirectory() as t:
        top = Path(t).resolve()
        for d in ("personas", "package"):
            shutil.copytree(HERE.parent / d, top / d, ignore=shutil.ignore_patterns("__pycache__", "fixed.txt", "round-*"))
        home = top / "personas"
        (top / "bin").mkdir()
        (top / "bin" / "claude").write_text(f"#!/bin/sh\nexec '{sys.executable}' '{home / 'rehearse.py'}' --stub \"$@\"\n", encoding="utf-8")
        (top / "bin" / "claude").chmod(0o755)
        env = {**os.environ, "PATH": f"{top / 'bin'}:{os.environ['PATH']}", "PYTHONDONTWRITEBYTECODE": "1"}

        def run(*what, faults="", program="run.py"):
            r = subprocess.run([sys.executable, home / program, *map(str, what)], env={**env, "REHEARSE": faults}, capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr

        def fine(*what, **k):
            code, said = run(*what, **k)
            if code:
                sys.exit(f"WRONG: {what} ended with {code}\n{said}")
            return said

        def whole(out, faults=""):
            """A round to its end, going on after a stop for tokens as if the user had said yes. Returns the result."""
            fine("prepare", out)
            for step, names in (("author", AUTHORS), ("glossary", AUTHORS), ("bridge", AUTHORS), ("enter", [""]), ("forester", ("register", "glossary", "bridge"))):
                for n in names:
                    code, said = run(out, step, *filter(None, [n]), faults=faults)
                    if code and (code, n, step) != (3, "Nils", "author"):
                        sys.exit(f"WRONG: {step} {n} ended with {code}\n{said}")
                    if code == 3:
                        check("a run above the limit stops", "too long" in faults and "STOP" in said, said)
            fine("sheet", out, program="score.py")
            p = out / "matching.md"
            rows = p.read_text(encoding="utf-8").splitlines()
            for k, row in enumerate(rows[2:], 2):
                m, t = "map" in row, "rings" in row
                rows[k] = row[:-5] + f"| {('both' if m and t else 'map' if m else 'trees') if '| old |' in row else 'same'} | |"
            p.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return fine("score", out, program="score.py")

        a, b, c = top / "a", top / "b", top / "c"
        check("nothing runs without fixed.txt", run("prepare", a)[0] == 1 and not a.exists())
        (home / "fixed.txt").write_text(fine("hashes"), encoding="utf-8")
        with ThreadPoolExecutor(2) as two:
            rounds = two.submit(whole, a), two.submit(whole, b, "miswritten,talked away,wrong sense,unknown,too easy,too long")
            good, bad = (r.result() for r in rounds)
        check("without faults: 6, 9 and 12 right", "| **all** | 12 | 6 | 9 | 12 |" in good, good)
        check("without faults: two wrong orders from the register alone, none otherwise", "| **wrong orders** | 12 | 2 | 0 | 0 |" in good, good)
        check("without faults: nothing talked away, spelt apart, joined or answered wrongly", good.count(": none.") == 8 and "None of the rules" in good, good)
        check("the author's notes and its answers never tell the forester that it is a trial",
              not any(re.search(r"invented|trial|agent|district\b.*:.*form", (a / f"forester-{n}-prompt.md").read_text(encoding="utf-8")) for n in ("register", "glossary", "bridge")))
        report = (a / "forester-bridge-prompt.md").read_text(encoding="utf-8").split("## The report")[1]
        check("the report to the forester has each entry that was asked about once, and once more in its new spelling",
              sorted(re.findall(r"^  (\[\d+\])", report, re.M)) == sorted(set(re.findall(r"^  (\[\d+\])", report, re.M))) and report.count(": goes by R") == 36
              and "Not asked" not in report, report)
        check("no author is told what another entered", not any(re.search(rf"\] {o} registers", (a / f"{s}-{n}-prompt.md").read_text(encoding="utf-8"))
              for s in ("author", "glossary", "bridge") for n in AUTHORS for o in AUTHORS))
        code, said = run(a, "author", "Edda")
        check("nothing is run twice", code == 1 and "exists" in said, said)
        fine("prepare", c)
        code, said = run(c, "author", "Marit")
        check("nothing runs before its turn", code == 1 and "Not yet" in said and not (c / "author-Marit.jsonl").exists(), said)
        code, said = run(c, "forester", "bridge")
        check("no forester before the authors", code == 1 and "Not yet" in said, said)
        for n in AUTHORS:
            fine(c, "author", n)
        code, said = run(c, "bridge", "Edda", faults="malformed")
        check("an answer not in the form asked for stops", code == 4 and "STOP" in said, said)
        code, said = run(c, "bridge", "Nils")
        check("and the next author is not asked", code == 1 and "not in the form" in said and not (c / "bridge-Nils.jsonl").exists(), said)

        for what, sign in (("a wood with a miswritten entry is left out", "Left out: birch ("), ("and the entry is named", "Boxes entered otherwise than in the packets: Nils ["),
                           ("a real disagreement talked away is found", "talked away: cedar⟨old⟩."), ("one sense spelt twice is found", "in an agreement: holly⟨old⟩."),
                           ("two senses given one reading are found", "given one reading: yew⟨old⟩."), ("an answer in another sense is found", "Nils yew."),
                           ("*unknown* is counted", "Answered *unknown*: ["), ("a case that is too easy is to be rebuilt", "The case is too easy"),
                           ("a run above the limit is in the result", "more than 50,000 tokens in author-Nils")):
            check(what, sign in bad, bad)
        with open(home / "briefs" / "forester.md", "a", encoding="utf-8") as f:
            f.write("\n")
        code, said = run("prepare", top / "d")
        check("a changed file stops everything", code == 1 and "forester.md" in said, said)
        if "--show" in sys.argv:
            print(good, bad, *((a / f"forester-{n}-prompt.md").read_text(encoding="utf-8") for n in ("glossary", "bridge")), (a / "bridge-Marit-prompt.md").read_text(encoding="utf-8"),
                  (a / "author-Edda-prompt.md").read_text(encoding="utf-8"), sep="\n\n========\n\n")
    print(f"\n{done} checks passed. No model was called.")


if __name__ == "__main__":
    stub() if "--stub" in sys.argv else main()
