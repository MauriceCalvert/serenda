"""A generic indented tree for the .trace (device_schedule_executor.md S8).

A frozen ``TraceNode`` (label + children) and ``render_tree`` -- a pure box-drawing serialiser
that knows NOTHING about music (A006 keeps the sink domain-agnostic): the device model builds the
tree from its plan and hands the root, with its ``legend``, to the tracer's ``trace_tree`` port.
``legend`` is the S8.3 abbreviation block, emitted above the tree; the two lines that name parts
read the piece's formation (nvoice_parts.md S10.6 item 87).

L019: the source stays ASCII; the box-drawing connectors and the middle-dot separator are produced
from their code points via ``chr()``, never the literal glyphs.
"""
from __future__ import annotations

from dataclasses import dataclass

from tracer_faults import Fault, format_fault


@dataclass(frozen=True)
class TraceNode:
    """One node of the trace tree: a display *label* and ordered *children*."""
    label: str
    children: tuple["TraceNode", ...] = ()


# Box-drawing connectors from their code points (U+2502 vertical, U+251C tee, U+2514 elbow,
# U+2500 horizontal) -- ASCII source (L019); these render as the tree glyphs at runtime.
_TEE: str = chr(0x251C) + chr(0x2500) + " "     # a branch to an interior child
_ELBOW: str = chr(0x2514) + chr(0x2500) + " "   # a branch to the last child
_PIPE: str = chr(0x2502) + "  "                  # an ancestor line continues below
_GAP: str = "   "                                # a cleared column -- the ancestor was last
# The middle-dot separator (human-facing), U+00B7: its one home, read by the plan tree's node builders too.
DOT: str = chr(0x00B7)

# Where each part sits in the formation's part order, as the legend states it: the FIRST part sings high on the
# upper voice, the LAST (the foundation) low on the lower, any part between them in the inner register.
_REGISTER_WORDS: tuple[str, str, str] = ("high", "mid", "low")
_VOICE_WORDS: tuple[str, str, str] = ("upper", "inner", "lower")


def _placed(words: tuple[str, str, str], parts: int) -> list[str]:
    """*words* (first, between, last) laid over *parts* parts in part order."""
    return [words[0]] + [words[1]] * (parts - 2) + [words[2]]


def legend(*, labels: tuple[str, ...]) -> str:
    """The trace's abbreviation legend (S8.3), emitted as ``# `` comment lines above the tree, for a formation whose
    parts carry *labels* in part order. The `led` line names each part by its label and the register its place in
    part order gives it; the `v<i>` line spells the index the tree's tallies print. At every two-part formation
    labelled soprano / bass (keyboard_2, duo_2) it is the block the trace has always printed."""
    assert len(labels) >= 2, (
        f"a device-schedule trace names a figure handed between parts, and parts {list(labels)} are fewer than two")
    led = ", ".join(f"{label} = {word}" for label, word in zip(labels, _placed(_REGISTER_WORDS, len(labels))))
    index = " / ".join(f"v{i}" for i in range(len(labels)))
    return "\n".join((
        "# Serenda device-schedule trace -- one indented tree; top-to-bottom == bar-to-bar.",
        "# LEGEND",
        "#   D.*  device (multi-bar sequencer)   V.*  figure (intra-bar gesture)   R.*  rule (constraint)",
        f"#   scope: global = every note {DOT} {{phase:X}} = within a phase {DOT} {{device:X}} = within a device",
        f"#   led  = which voice carries the running figure ({led}; a swap hands it over)",
        f"#   develop: state = cell rotates in place {DOT} descend/ascend = rosalia, restates a step lower/higher",
        f"#   T / PD / D = tonic / pre-dominant / dominant function   {DOT}   PAC = perfect authentic cadence",
        f"#   {index} = {' / '.join(_placed(_VOICE_WORDS, len(labels)))} voice   {DOT}   st = semitones   {DOT}   "
        f"b = bar   {DOT}   d^ = scale degree pedal",
    )) + "\n"


class TraceTreeSink:
    """A device model's plan tree plus the gate's faults/scores, rendered as the whole .trace
    document (legend + tree + FAULTS/SCORES footer, S8.4). Held by the PipelineTracer in tree mode
    so the tracer stays small (M008); a plain mutable sink, like the tracer itself (not a frozen
    dataclass). The faults/scores arrive after the tree (the gate runs after render), so they are
    fed in later via ``set_faults``/``set_scores``. *legend* is the block ``legend`` builds for the
    piece's formation, rendered as handed over."""

    def __init__(self, root: TraceNode, legend: str) -> None:
        self._root: TraceNode = root
        self._legend: str = legend
        self._faults: tuple[Fault, ...] = ()
        self._scores: dict[str, float] = {}

    def set_faults(self, *, faults: list[Fault]) -> None:
        self._faults = tuple(faults)

    def set_scores(self, scores: dict[str, float]) -> None:
        self._scores = dict(scores)

    def render(self) -> str:
        errors: int = sum(1 for f in self._faults if f.severity == "error")
        warnings: int = len(self._faults) - errors
        # The count line, then ONE line per fault (D003: the .trace explains the gate verdict
        # without the source). A clean piece lists none, so the footer is unchanged for it.
        fault_lines: str = "".join(f"  {format_fault(f)}\n" for f in self._faults)
        scores: str = "  ".join(f"{name}={value:.3f}" for name, value in self._scores.items())
        footer: str = (
            f"FAULTS  {errors} error {DOT} {warnings} warning\n"
            f"{fault_lines}SCORES  {scores}\n"
        )
        return self._legend + render_tree(self._root) + footer


def register_footer(lines: list[str]) -> str:
    """The register-authority S1 table (register_authority_specs.md S4.6), appended to the .trace
    in BOTH flat and tree mode; empty when no register plan ran. Lives here so PipelineTracer stays
    at its M008 cap."""
    return "REGISTER (S1, dark)\n" + "\n".join(lines) + "\n" if lines else ""


def render_tree(root: TraceNode) -> str:
    """Serialise *root* to an indented box-drawing tree (no trailing whitespace on any line,
    one trailing newline). Pure; a fixed function of the node labels."""
    lines: list[str] = [root.label.rstrip()]
    _emit(children=root.children, prefix="", lines=lines)
    return "\n".join(lines) + "\n"


def _emit(*, children: tuple[TraceNode, ...], prefix: str, lines: list[str]) -> None:
    """Append each child under *prefix*, recursing with the continuation column."""
    last: int = len(children) - 1
    for i, child in enumerate(children):
        connector: str = _ELBOW if i == last else _TEE
        lines.append(f"{prefix}{connector}{child.label}".rstrip())
        extension: str = _GAP if i == last else _PIPE
        _emit(children=child.children, prefix=prefix + extension, lines=lines)
