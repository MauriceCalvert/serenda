"""Falsifiable tests for the cheap-tier law checkers (E007/N12).

Every checker ships a fixture it REJECTS (a bad source it must flag) and one it
PASSES (clean source it must not flag). A checker that never rejects proves
nothing; remove the detection and the reject-test fails.

Sibling imports (flat script dir, no package __init__), matching findings_lib_test.
"""
import check_ascii_only
import check_frozen_dataclass
import check_no_print
import check_no_try


# ---- L001: no try -----------------------------------------------------------

def check_no_try_rejects_try_block() -> None:
    src = "def f(x):\n    try:\n        return g(x)\n    except ValueError:\n        return 0\n"
    vs = check_no_try.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L001"], vs


def check_no_try_passes_clean_source() -> None:
    src = "def f(x):\n    assert x is not None, 'x required'\n    return x + 1\n"
    assert check_no_try.check(path="x.py", source=src) == []


# ---- L019: ASCII only -------------------------------------------------------

def check_ascii_rejects_non_ascii_comment() -> None:
    arrow = chr(0x2192)  # built at runtime so THIS test file stays ASCII (L019)
    src = f"X = 1  # plain ascii line\nY = 2  # arrow {arrow} here\n"
    vs = check_ascii_only.check(path="x.py", source=src)
    assert any(v.law == "L019" and v.line == 2 for v in vs), vs


def check_ascii_passes_plain_ascii() -> None:
    src = "X = 1  # plain ascii comment\nY = 2\n"
    assert check_ascii_only.check(path="x.py", source=src) == []


# ---- L016: no print in library code -----------------------------------------

def check_print_rejects_library_print() -> None:
    src = "def f():\n    print('hello')\n    return 1\n"
    vs = check_no_print.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L016"], vs


def check_print_passes_main_guard_and_stderr() -> None:
    src = (
        "import sys\n"
        "def f():\n"
        "    print('dbg', file=sys.stderr)\n"
        "if __name__ == '__main__':\n"
        "    print('cli output')\n"
    )
    assert check_no_print.check(path="x.py", source=src) == []


# ---- L022: frozen dataclasses -----------------------------------------------

def check_frozen_rejects_unfrozen_dataclass() -> None:
    src = "from dataclasses import dataclass\n@dataclass\nclass Spec:\n    x: int\n"
    vs = check_frozen_dataclass.check(path="x.py", source=src)
    assert [v.law for v in vs] == ["L022"], vs


def check_frozen_passes_frozen_and_exempt() -> None:
    src = (
        "from dataclasses import dataclass\n"
        "@dataclass(frozen=True)\n"
        "class A:\n    x: int\n"
        "# L022-exempt: local mutable scratch\n"
        "@dataclass\n"
        "class B:\n    y: int\n"
    )
    assert check_frozen_dataclass.check(path="x.py", source=src) == []
