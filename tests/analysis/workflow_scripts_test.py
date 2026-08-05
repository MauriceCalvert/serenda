"""The JS half of the workflow contract (#0276, #0277).

A workflow script cannot import Python, so the `payload/<kind>/<n>` layout and the shape of
what a run returns exist in two languages. No compiler can hold the two spellings together,
so this does -- built FROM the Python constants, which is what makes moving the layout fail
here rather than at an operator's launch.

These read the scripts as TEXT. `workflow_parse_test.py` is the other script-side gate and
asks a different question (does node accept the file); neither subsumes the other.
"""
from __future__ import annotations

from pathlib import Path

from analysis.workflow_args import KINDS, PAYLOAD

_WORKFLOWS = Path(__file__).resolve().parents[2] / "src" / "analysis" / "workflows"


class CheckTheScriptsSpellTheSameLayout:
    """The one duplication this design adds: a workflow script cannot import Python, so
    the path rule exists in two languages. Neither compiler can hold them together, so
    this does -- built FROM the Python constants, so moving the layout fails here."""

    def check_each_script_derives_the_paths_the_loader_writes(self) -> None:
        wanted = {
            "opening.js": ["opening", "feats"],
            "form.js": ["form", "tier2", "feats"],
        }
        missing: list[str] = []
        for name, kinds in wanted.items():
            source = (_WORKFLOWS / name).read_text(encoding="utf-8")
            assert "data/mined/${SLICE}" in source, (
                f"{name} does not build the slice folder from the launch address")
            for kind in kinds:
                fragment = f"{PAYLOAD}/{kind}/${{n}}{KINDS[kind]}"
                if fragment not in source:
                    missing.append(f"{name}: {fragment}")
        assert not missing, (
            "workflow script(s) whose derived paths no longer match "
            f"analysis.workflow_args.payload_path: {missing}")

    def check_no_script_returns_the_profiles_or_a_dossier(self) -> None:
        """#0277, the return path. The profiles are an intermediate the lens phases consume
        in-runtime, and the agent-written dossier duplicated what `dossier.py` renders --
        together 81KB of the inventions' 154KB result, and per-movement. A script returning
        either has put the wall back."""
        offenders: list[str] = []
        for script in sorted(_WORKFLOWS.glob("*.js")):
            tail = script.read_text(encoding="utf-8").rsplit("return", 1)[-1]
            offenders += [f"{script.name}: {key}" for key in ("profiles", "dossier")
                          if key in tail]
        assert not offenders, (
            f"workflow script(s) returning a per-movement or prose payload: {offenders}")

    def check_each_script_reads_the_sample(self) -> None:
        """The sample is chosen in Python; a script profiling `nums` ignores it and spends
        one agent per movement again."""
        missing = [s.name for s in sorted(_WORKFLOWS.glob("*.js"))
                   if "sample" not in s.read_text(encoding="utf-8")]
        assert not missing, f"workflow script(s) not reading the sample: {missing}"

    def check_no_script_still_expects_the_payload_by_value(self) -> None:
        """#0276's whole subject. A script reading `A.feats` is one that must be handed
        60KB of floats to launch."""
        gone = ("A.feats", "A.opening_notes", "A.form_digests", "A.tier2_reports",
                "A.canonical")
        offenders = [f"{s.name}: {key}" for s in sorted(_WORKFLOWS.glob("*.js"))
                     for key in gone if key in s.read_text(encoding="utf-8")]
        assert not offenders, (
            f"workflow script(s) still reading the payload out of `args`: {offenders}")
