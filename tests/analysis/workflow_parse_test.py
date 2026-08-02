"""Every `src/analysis/workflows/*.js` PARSES (#0270, E007).

A workflow script is the one artefact in the tree that no test ran and no import
touched: it is not Python, so the suite never saw it, and it is not executed until an
operator launches a banalysis -- at which point a syntax error is not a red test but a
refused run, with the engine's eight phases already spent.

`form.js` shipped unparseable at b9658f70 and stayed that way through two commits. The
fault was one line of prompt prose:

    ... a da capo? Say `no return stated` where the corpus states none ...

inside a BACKTICK-delimited template literal. The first inner backtick closed the
literal, `no return stated` became bare identifiers, and the file could not parse.
Nothing noticed, because nothing looked.

The check is a PARSE, not a lint: it asserts the file is JavaScript the runtime can
accept, and says nothing about whether the analysis it describes is any good. That
bound is the point -- faithfulness of the artefact, not of the musicology.

`node` is an external oracle, gated exactly as LilyPond and MuseScore are elsewhere in
this suite. Without it the module skips; with it, the reject fixtures below make the
checker falsifiable -- each is a script that MUST fail, so a checker that silently
accepts everything fails its own tests.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

_WORKFLOWS = Path(__file__).resolve().parents[2] / "src" / "analysis" / "workflows"
_NODE = shutil.which("node")

# The Workflow runtime evaluates the script body in an ASYNC context -- top-level `await`
# and a trailing `return` are both legal there and both illegal in a bare ES module. node
# has no flag for that shape, so the check reproduces it: drop the `export` keyword (the
# runtime reads `meta` itself) and wrap the body in an async function. The opening brace
# carries no newline so reported line numbers still index the real file.
_OPEN = "async function __wf(){"
_CLOSE = "\n}\n"
_EXPORTED_META = "export const meta"
_META = "const meta"

# Scripts that MUST be rejected. Each is a real failure mode the Workflow tool names, and
# the first is #0270 itself, reduced.
_REJECT: dict[str, str] = {
    "nested-backtick": _EXPORTED_META + " = { name: 'x', description: 'x' }\n"
                       "const n = 1\n"
                       "await agent(`Say `no return stated` where none is stated. ${n}`)\n",
    "typescript-annotation": _EXPORTED_META + " = { name: 'x', description: 'x' }\n"
                             "const names: string[] = []\n"
                             "await agent(`profile ${names.length}`)\n",
    "unclosed-template": _EXPORTED_META + " = { name: 'x', description: 'x' }\n"
                         "await agent(`profile the opening)\n",
}


def _parses(source: str) -> tuple[bool, str]:
    """Does `source` parse as the runtime's async body? -> (ok, node's complaint)."""
    assert _NODE is not None, "guarded by the module-level skipif"
    wrapped = _OPEN + source.replace(_EXPORTED_META, _META, 1) + _CLOSE
    done = subprocess.run([_NODE, "--input-type=module", "--check"],
                          input=wrapped, capture_output=True, text=True)
    return done.returncode == 0, done.stderr.strip()


# The Workflow tool's permission layer refuses a script carrying control characters, and
# refuses it BEFORE the parse -- so this is a separate gate from _parses() and cannot be
# folded into it. TAB and LF are the two C0 bytes legitimately present in source.
_ALLOWED_CONTROL = frozenset({9, 10})


def _has_control_chars(raw: bytes) -> bool:
    """Would the permission layer refuse these bytes? CR is the one that bites (#0271)."""
    return any(b < 32 and b not in _ALLOWED_CONTROL for b in raw)


def _scripts() -> list[Path]:
    assert _WORKFLOWS.is_dir(), f"no workflows package at {_WORKFLOWS}"
    found = sorted(_WORKFLOWS.glob("*.js"))
    assert found, f"no workflow scripts under {_WORKFLOWS} -- the checker has no subject"
    return found


class CheckWorkflowScriptsAreLaunchable:
    """#0271: the launch is refused before the parse, so this gate needs no node."""

    def check_shipped_scripts_carry_no_control_characters(self) -> None:
        """`.gitattributes` pins these to eol=lf; this is what that pin is FOR.

        The blob was always LF -- it is the WORKING TREE that carried CR, because
        `core.eol` defaults to `native` on Windows. So the fault is invisible to any
        check that reads git rather than the filesystem, and this one reads the files.
        """
        fouled = [f"{s.name}: {sum(1 for b in s.read_bytes() if b == 13)} CR"
                  for s in _scripts() if _has_control_chars(s.read_bytes())]
        assert not fouled, (
            "workflow script(s) the Workflow permission layer will refuse before it "
            f"parses them -- check .gitattributes pins {_WORKFLOWS.name}/*.js to "
            f"eol=lf, then re-checkout: {fouled}")

    def check_the_control_char_gate_rejects_crlf(self) -> None:
        """Falsifiability: the gate must fail on the bytes that caused #0271."""
        assert _has_control_chars(b"const a = 1\r\nconst b = 2\r\n"), "CRLF accepted"
        assert not _has_control_chars(b"const a = 1\n\tconst b = 2\n"), "LF+TAB rejected"


@pytest.mark.skipif(_NODE is None, reason="node not installed (external oracle)")
class CheckWorkflowScriptsParse:

    def check_every_shipped_workflow_parses(self) -> None:
        broken: list[str] = []
        for script in _scripts():
            ok, complaint = _parses(script.read_text(encoding="utf-8"))
            if not ok:
                broken.append(f"{script.name}: {complaint}")
        assert not broken, (
            "workflow script(s) the runtime cannot parse -- a banalysis launched against "
            "these spends the engine's phases and then refuses:\n" + "\n".join(broken))

    def check_meta_is_the_first_declaration(self) -> None:
        """The runtime reads `export const meta` before it runs anything else."""
        missing = [s.name for s in _scripts()
                   if not s.read_text(encoding="utf-8").lstrip().startswith(_EXPORTED_META)]
        assert not missing, f"scripts not opening with {_EXPORTED_META!r}: {missing}"

    @pytest.mark.parametrize("name", sorted(_REJECT))
    def check_the_checker_rejects_a_broken_script(self, name: str) -> None:
        """Falsifiability: a checker that has never failed proves nothing (E008)."""
        ok, _ = _parses(_REJECT[name])
        assert not ok, (
            f"reject fixture {name!r} PARSED -- the parse check accepts a script the "
            f"runtime refuses, so it certifies nothing")
