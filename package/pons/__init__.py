"""A register (registrum) read beside an audit of a word in it (precize). It only reads: every step across is an act
by a named author, written in one of the two, and nothing here writes in either.

registrum and precize are used as installed, or from their repositories where REGISTRUM and PRECIZE point."""
import os
import sys
from pathlib import Path

__version__ = "0.0.1"

for _name in ("PRECIZE", "REGISTRUM"):
    if _name in os.environ:
        _server = Path(os.environ[_name]).resolve() / "server"
        if not _server.is_dir():
            raise SystemExit(f"{_name} is {os.environ[_name]!r}, and there is no folder 'server' in it")
        sys.path.insert(0, str(_server))
