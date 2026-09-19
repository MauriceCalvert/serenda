"""Reading a mining tool's argv, once, for every `tools/mine_*.py` that takes a slice.

Four mining templates each carried their own `_flag(argv, name)` -- the same eight lines,
the same assertion, four usage strings (A007). This is that function, with the two variants
the newer tools need: an optional flag with a default, and a bare presence flag.

No `argparse`. The mining tools deliberately read argv by hand: a mine takes two or three
REQUIRED arguments and must refuse a missing one with a message naming the usage (L021),
where argparse would print its own usage and exit 2 from inside a library call.

It lives under `src/` rather than beside the tools because a helper imported by four entry
points is a library, and `check_a010` rejects only a `__main__` guard under `src/` -- the
precedent is `analysis.io.selection.add_slice_args`, which the analysis CLIs share the same
way. The tools keep their own `main(argv)` and their own usage strings; only the parsing
moved.
"""
from __future__ import annotations


def _value_after(argv: list[str], name: str, *, usage: str) -> str:
    """The token after `name`, asserting that the flag is there and is followed by one."""
    assert name in argv, f"missing required argument {name}; usage: {usage}"
    index: int = argv.index(name)
    assert index + 1 < len(argv), (
        f"{name} needs a value; usage: {usage}")
    return argv[index + 1]


def required_flag(argv: list[str], name: str, *, usage: str) -> str:
    """The value of a REQUIRED flag, or throw naming the flag and the tool's usage (L021)."""
    return _value_after(argv, name, usage=usage)


def optional_flag(argv: list[str], name: str, *, default: str, usage: str) -> str:
    """The value of an optional flag, or `default` when the flag is absent. A flag that IS
    present still needs a value -- `--population` at the end of the line is a typo, not a
    request for the default, and answering it with one would hide the typo."""
    if name not in argv:
        return default
    return _value_after(argv, name, usage=usage)


def flag_present(argv: list[str], name: str) -> bool:
    """Whether a bare switch is on the line. It takes no value, so nothing follows it."""
    return name in argv
