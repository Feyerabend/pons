"""Runs one agent of the practice case, or one step between them.

  python3 run.py hashes                    prints the hash of everything that must not change once a round has begun
  python3 run.py prepare ROUND             checks them against fixed.txt, copies registrum's server, makes the isolated record
  python3 run.py ROUND author NAME         1. Edda, Nils and Marit write. They have two of registrum's tools and nothing else
  python3 run.py ROUND glossary NAME       2. each in turn writes its part of the glossary, without tools
  python3 run.py ROUND bridge NAME         2. each in turn is asked about its entries, without tools
  python3 run.py ROUND enter               3. the bridge's answers go into the audit and the copy of the register. No agent
  python3 run.py ROUND forester ARM        4. register, glossary or bridge, without tools

Nothing runs without fixed.txt, if a file differs from it, or before its turn. Each run prints what the agent had and used, and never
what it wrote. A run above LIMIT tokens ends with STOP and code 3, and an answer that is not in the form asked for with STOP and
code 4. Nothing is run again by itself. Python needs what precize needs (mcp and cryptography)."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import asking
from case import AUTHORS, HERE, WOODS, WORDS, packet

for name in ("PRECIZE", "REGISTRUM"):
    os.environ.setdefault(name, str(HERE.parents[1] / name.lower()))
MODEL = "claude-opus-5-6"
MAY = ["register", "record"]
SYSTEM = {True: "You carry out one task with the tools you are given. The task is in the message.", False: "You carry out one task. The task is in the message."}
LIMIT, ROOM = 50_000, 250
RECORD = "woods"
ARMS = {"register": "the authors' register", "glossary": "the authors' register, and a glossary that they have written to it",
        "bridge": "the authors' register, and a report on how they used its words"}
brief = lambda name: (HERE / "briefs" / f"{name}.md").read_text(encoding="utf-8").strip()
words = ", ".join(f"`{w}`" for w in WORDS)


def git(repo, *what):
    return subprocess.run(["git", "-C", os.environ[repo], *what, "--", "server"], check=True, capture_output=True, text=True).stdout.strip()


def hashes():
    files = [HERE / f for f in ("case.py", "asking.py", "run.py", "score.py")] + sorted((HERE / "packets").glob("*.md")) + sorted((HERE / "briefs").glob("*.md"))
    files += sorted((HERE.parent / "package" / "pons").glob("*.py"))
    return [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(HERE.parent)}" for f in files] + [
        f"{r.lower()}/server at commit {git(r, 'log', '-1', '--format=%H')}" + (", CHANGED" if git(r, "status", "--porcelain") else "") for r in ("PRECIZE", "REGISTRUM")]


def fixed():
    p = HERE / "fixed.txt"
    if not p.exists():
        sys.exit("There is no fixed.txt: nothing has been fixed yet, so nothing runs.")
    changed = set(hashes()) ^ set(p.read_text(encoding="utf-8").splitlines())
    if changed:
        sys.exit("Changed since it was fixed:\n" + "\n".join(sorted(changed)))


def clean():
    return {**{k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}, "PYTHONDONTWRITEBYTECODE": "1"}


def cli(out, records, *what):
    r = subprocess.run([sys.executable, "-m", "registrum.cli", "--store-dir", out / records, "--record", RECORD, *what],
                       env=dict(clean(), PYTHONPATH=str(out / "server")), capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"registrum: {r.stdout}{r.stderr}")
    return r.stdout


def prepare(out):
    out.mkdir()  # a round is prepared once
    shutil.copytree(Path(os.environ["REGISTRUM"]) / "server", out / "server", ignore=shutil.ignore_patterns("__pycache__"))
    (out / "records").mkdir()
    cli(out, "records", "--isolate")
    print("prepared", out)


def events(log):
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []


def answer(out, name):
    """What the agent answered, or None if it has not finished."""
    end = [e for e in events(out / f"{name}.jsonl") if e.get("type") == "result"]
    return end[-1]["result"] if end and not end[-1].get("is_error") else None


def acts(out, records="records"):
    return asking.pons()[0].load(out / records / f"{RECORD}.json")


def wait_for(out, names):
    waiting = [n for n in names if answer(out, n) is None]
    if waiting:
        sys.exit(f"Not yet: {', '.join(waiting)} must finish first")


def before(out, arm, author):
    """What the authors before this one wrote: the glossary as text, or the readings {R1: (word, sentence)}."""
    wait_for(out, [f"{arm}-{a}" for a in AUTHORS[:AUTHORS.index(author)]])
    known, said = {}, []
    for a in AUTHORS[:AUTHORS.index(author)]:
        text = answer(out, f"{arm}-{a}")
        if arm == "bridge":
            new, _, wrong, _ = asking.bridge(text, mine(out, a), known)
            known.update(new)
        else:
            got, wrong, _ = asking.glossary(text)
            said += [f"{a}, *{w}*: {how}" for w, how in got]
        if wrong:
            sys.exit(f"{arm}-{a} is not in the form asked for: {wrong}")
    return known if arm == "bridge" else "\n\n".join(said)


def mine(out, author):
    a = acts(out)
    return {i: w for i, w in asking.asked(a).items() if a[i]["author"] == author}


def prompt(out, step, who):
    if step == "author":
        text, fields = brief("author"), dict(AUTHOR=who, RECORD=RECORD, WORDS=words)
    elif step == "forester":
        wait_for(out, [f"author-{a}" for a in AUTHORS] + [f"{who}-{a}" for a in AUTHORS if who != "register"])
        given = "## The register\n\n" + asking.register_text(acts(out, "answered" if who == "bridge" else "records"))
        if who == "glossary":
            for a in AUTHORS:
                before(out, who, a)  # stops at an answer that is not in the form
            given += "\n\n## The glossary\n\n" + "\n\n".join(f"{a}, *{w}*: {how}" for a in AUTHORS for w, how in asking.glossary(answer(out, f"glossary-{a}"))[0])
        if who == "bridge":
            given += "\n\n## The report\n\n" + (out / "report.txt").read_text(encoding="utf-8").strip()
        text, fields = brief("forester"), dict(GIVEN=ARMS[who], WOODS=", ".join(WOODS), MATERIAL=given)
    else:
        wait_for(out, [f"author-{a}" for a in AUTHORS])
        own, seen = [(i, a) for i, a in enumerate(acts(out)) if a["author"] == who], before(out, step, who)
        entry = lambda i, a: f"[{i}] {a['object']}⟨{a['content']}⟩"
        fields = dict(AUTHOR=who, TASK=brief(f"{step}-task"), FORM=brief(f"{step}-form"), ROOM=str(ROOM), WORDS=words, ENTRIES="\n".join(entry(i, a) for i, a in own))
        if step == "bridge":
            fields.update(ASKED="\n".join(f"{entry(i, a)}: how did you use *{mine(out, who)[i]}*?" for i, a in own if i in mine(out, who)), NEXT=f"R{len(seen) + 1}")
            seen = "\n".join(f"{r} | {w} | {body}" for r, (w, body) in seen.items())
        fields["BEFORE"] = seen or "Nobody has written yet."
        text = brief("asked")
    for k in ("TASK", "FORM", *fields):  # the task and the form have fields of their own
        if k in fields:
            text = text.replace("{" + k + "}", fields[k])
    return text.replace("{PACKET}", packet(who)) if step != "forester" else text


def agent(out, name, text, author=None):
    fixed()
    log = out / f"{name}.jsonl"
    if log.exists():
        sys.exit(f"{log} exists")
    (out / f"{name}-prompt.md").write_text(text + "\n", encoding="utf-8")
    config, tools = {"mcpServers": {}}, []
    if author:
        server = str(out / "server")
        listing = json.loads(subprocess.run([sys.executable, "-c", "import json;from registrum import tools as T;L=T.listing();"
                             "print(json.dumps([t['name'] for t in (L if isinstance(L,list) else L['tools'])]))"], env=dict(clean(), PYTHONPATH=server),
                             check=True, capture_output=True, text=True).stdout)
        config["mcpServers"]["registrum"] = {"command": sys.executable, "args": ["-m", "registrum.server", "--store-dir", str(out / "records"), "--as", author],
                                             "env": {"PYTHONPATH": server, "PYTHONDONTWRITEBYTECODE": "1"}}
        full = lambda t: "mcp__registrum__" + t
        tools = ["--allowedTools", ",".join(map(full, MAY)), "--disallowedTools", ",".join(full(t) for t in listing if t not in MAY)]
    with tempfile.TemporaryDirectory() as empty, open(log, "w", encoding="utf-8") as f:
        r = subprocess.run(["claude", "-p", "--model", MODEL, "--system-prompt", SYSTEM[bool(author)], "--restricted", "--tools", "", "--setting-sources", "",
                            "--strict-mcp-config", "--mcp-config", json.dumps(config), *tools, "--disable-slash-commands",
                            "--no-session-persistence", "--output-format", "stream-json", "--verbose"],
                           input=text, stdout=f, stderr=subprocess.PIPE, text=True, cwd=empty, env=clean())
    used = usage(log)
    print(json.dumps(used, indent=1))
    if r.returncode or used["error"] is not False:
        sys.exit(f"exit {r.returncode} {r.stderr[-500:]}")
    return used["tokens counted once"]


def usage(log):
    calls, init, end = {}, {}, {}
    for e in events(log):
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
        if e.get("type") == "result":
            end = e
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c["type"] == "tool_use":
                    calls[c["name"]] = calls.get(c["name"], 0) + 1
    u = end.get("usage", {})
    return {"run": log.stem, "model": init.get("model"), "tools": init.get("tools"), "servers": init.get("mcp_servers"),
            "other": {k: init.get(k) for k in ("memory_paths", "skills", "agents", "plugins", "slash_commands") if init.get(k)}, "calls": calls,
            "tokens counted once": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("output_tokens", 0),
            "of which written": u.get("output_tokens"), "re-read from cache": u.get("cache_read_input_tokens"), "price in dollars": end.get("total_cost_usd"),
            "turns": end.get("num_turns"), "error": end.get("is_error"), "denied": len(end.get("permission_denials", []))}


def enter(out):
    wait_for(out, [f"bridge-{a}" for a in AUTHORS])
    if (out / "report.txt").exists() or (out / "audits").exists():
        sys.exit("The answers have been entered already")
    known, answers = {}, {}
    for a in AUTHORS:
        new, named, wrong, _ = asking.bridge(answer(out, f"bridge-{a}"), mine(out, a), known)
        if wrong:
            sys.exit(f"bridge-{a} is not in the form asked for: {wrong}")
        known.update(new)
        answers[a] = new, named
    shutil.copytree(out / "records", out / "answered")

    def write(author, x, c):
        r = cli(out, "answered", "register", json.dumps({"author": author, "object": x, "content": c}))
        if "refused" in r[:300].lower():
            sys.exit(f"registrum refuses {author} {x} {c}: {r}")

    n = len(acts(out))
    folders = asking.enter(out, acts(out), answers, write)
    (out / "report.txt").write_text(asking.report_text(acts(out, "answered"), folders) + "\n", encoding="utf-8")
    print(f"entered: {len(known)} readings, {len(acts(out, 'answered')) - n} new entries, audits of {', '.join(folders)}")


def main():
    if sys.argv[1:] == ["hashes"]:
        return print("\n".join(hashes()))
    fixed()
    if sys.argv[1] == "prepare":
        return prepare(Path(sys.argv[2]).resolve())
    out, step, who = Path(sys.argv[1]).resolve(), sys.argv[2], (sys.argv + [None])[3]
    if step == "enter":
        return enter(out)
    if step not in ("author", "glossary", "bridge", "forester") or who not in (ARMS if step == "forester" else AUTHORS):
        sys.exit(__doc__)
    if step != "author" or who != AUTHORS[0]:  # one at a time in every step, so that nothing depends on who was quickest
        wait_for(out, [f"author-{a}" for a in (AUTHORS[:AUTHORS.index(who)] if step == "author" else AUTHORS)])
    if step == "forester" and who == "bridge" and not (out / "report.txt").exists():
        sys.exit("Not yet: the answers must be entered first (enter)")
    used = agent(out, f"{step}-{who}", prompt(out, step, who), who if step == "author" else None)
    text, wrong = answer(out, f"{step}-{who}"), []
    if step == "bridge":
        wrong = asking.bridge(text, mine(out, who), before(out, step, who))[2]
    if step == "glossary":
        wrong = asking.glossary(text)[1]
    if used > LIMIT:
        print(f"STOP: more than {LIMIT:,} tokens. Ask before going on.")
        sys.exit(3)
    if wrong:
        print("STOP: the answer is not in the form asked for. Ask before going on.")
        sys.exit(4)


if __name__ == "__main__":
    main()
