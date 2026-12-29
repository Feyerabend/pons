"""The command line. Everything goes to standard output, and notes to standard error; no file is written."""
import argparse
import sys


def main(argv=None):
    p = argparse.ArgumentParser(prog="pons", description="Reads a register (registrum) beside an audit of a word in it (precize). Writes nothing.")
    sub = p.add_subparsers(dest="part", required=True)
    t = sub.add_parser("text", help="the register as text that an audit can quote, one entry to a line")
    t.add_argument("register", help="the register's JSON file")
    x = sub.add_parser("lexicon", help="the lexicon of a case, with the readings in an audit")
    x.add_argument("audit", help="the audit's folder")
    x.add_argument("case", help="the case's folder, with a brief.md that has a lexicon")
    x.add_argument("--mark", action="append", default=[], metavar="REF=CONTENT", help="which content a mark is of, where the first words it quotes do not say")
    x.add_argument("--brief", action="store_true", help="the whole brief, with the new lexicon in its place")
    r = sub.add_parser("report", help="the register beside the audit")
    r.add_argument("register", help="the register's JSON file")
    r.add_argument("audit", help="the audit's folder")
    r.add_argument("word", help="the word, as the register spells it")
    r.add_argument("--source", default="register.txt", help="the name of the register's text among the audit's sources (default: %(default)s)")
    s = sub.add_parser("serve", help="an MCP server with the same three as tools, for a reader; it reads only in the folders named")
    s.add_argument("folder", nargs="+", help="a folder with registers, audits or cases")
    a = p.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        run(a)
    except ModuleNotFoundError as e:
        sys.exit(f"pons: {e}. Install registrum-mcp and precize (which brings mcp), or set REGISTRUM and PRECIZE to their repositories.")
    except (OSError, ValueError, KeyError) as e:  # a fault in what was given, not in the program
        sys.exit(f"pons: {type(e).__name__ + ': ' if isinstance(e, KeyError) else ''}{e}")


def run(a):
    if a.part == "serve":
        from . import serve
        serve.run(a.folder)
        return
    if a.part == "text":
        from . import registers
        print("\n".join(registers.lines(registers.load(a.register))))
        return
    from .audits import Audit
    audit = Audit(a.audit)
    if a.part == "lexicon":
        from . import lexicon
        by_hand = dict(m.rpartition("=")[::2] for m in a.mark)
        whole, made, notes = lexicon.brief(a.case, audit, by_hand)
        print(whole if a.brief else made, end="")
        print("\n".join(f"note: {n}" for n in notes), file=sys.stderr)
        return
    from . import registers, report
    from registrum.content import IDENT
    if not IDENT.fullmatch(a.word):
        raise ValueError(f"{a.word!r} is not a word as a register spells it: small letters, digits and _")
    print("\n".join(report.text(registers.load(a.register), audit, a.word, a.source)))


if __name__ == "__main__":
    main()
