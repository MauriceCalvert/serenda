"""Falsifiable guard for #0088: each music-theory constant has ONE definition.

The defect #0088 closes is verbatim copies of theory constants drifting from
their canonical home. This guard counts *definitions* (an assignment with a
type annotation, e.g. ``NAME: <type> = ...``) of each consolidated constant
across ``src/`` and fails if any appears in more than one module -- which is
exactly what a reintroduced copy would do. A bare re-import
(``from ... import NAME``) is NOT a definition and is allowed (that is the
single-home pattern these modules use).

It also forbids the specific inline perfect-class literals the finding called
out, so a re-typed ``(0, 7)`` in the figuration family or a re-typed semitone
table cannot creep back without tripping the guard.

Finding 0373 extends the same single-home rule to the MIDI data-byte bounds and
the full-MIDI-range compass built on them (``MIDI_DATA_MIN``, ``MIDI_DATA_MAX``,
``FULL_MIDI_RANGE``), and forbids re-typing the ``(0, 127)`` sentinel anywhere
under ``src/`` -- it had been copied into each new subsystem.

The guard is itself checked by a self-test below that builds a throwaway
module text containing a duplicate definition and asserts the detector flags
it (a validator that never fails proves nothing).
"""

import re
from pathlib import Path

_SRC: Path = Path(__file__).resolve().parents[1] / "src"

# Constants that #0088 consolidated to a single home. Each must be DEFINED
# (annotated assignment) in exactly one module; everywhere else it is imported.
_SINGLE_HOME_CONSTANTS: tuple[str, ...] = (
    "MAJOR_SEMITONES",
    "MINOR_SEMITONES",
    "MAJOR_SCALE_ST",
    "MINOR_SCALE_ST",
    # The descending-fifths circle, consolidated to one primitive (finding 0305): the
    # STEP is named once and the two "fifths" tuples are DERIVED from it (each still a
    # single annotated definition, so this guard forbids a re-typed copy of any of them).
    "DESCENDING_FIFTH_STEP",
    "DIATONIC_DEGREE_COUNT",
    "DESCENDING_FIFTHS_DEGREE_CYCLE",
    "STATIONS_SPIN",
    # The MIDI data-byte bounds and the full-range compass built on them (finding 0373): the
    # "no range constraint" compass was re-typed as a literal in each new subsystem, and the
    # data-byte floor was a module-private copy in humanisation.target.
    "MIDI_DATA_MIN",
    "MIDI_DATA_MAX",
    "FULL_MIDI_RANGE",
    # The keyswitch arm's reserved velocity and the played floor above it: the writer, the
    # validators and every reader of Serenda's MIDI must agree on ONE value.
    "KEYSWITCH_VELOCITY",
    "MIN_PLAYED_VELOCITY",
)

# An annotated module-level definition: NAME at column 0 followed by ': <type> ='.
def _definition_re(name: str) -> re.Pattern[str]:
    return re.compile(rf"^{re.escape(name)}\s*:[^=\n]+=", re.MULTILINE)


def _modules_defining(name: str) -> list[str]:
    pat: re.Pattern[str] = _definition_re(name)
    hits: list[str] = []
    for path in _SRC.rglob("*.py"):
        text: str = path.read_text(encoding="utf-8")
        if pat.search(text):
            hits.append(str(path.relative_to(_SRC)))
    return hits


def check_each_theory_constant_has_exactly_one_definition() -> None:
    """No consolidated theory constant is defined (annotated assignment) in
    more than one module under src/."""
    for name in _SINGLE_HOME_CONSTANTS:
        homes: list[str] = _modules_defining(name)
        assert len(homes) == 1, (
            f"theory constant {name!r} is defined in {len(homes)} modules "
            f"{homes} -- #0088 requires a single home with every other site "
            f"importing it. A second definition is a verbatim copy that can "
            f"drift; delete it and import the canonical one."
        )


def check_no_inline_perfect_class_literal_in_figure_renderers() -> None:
    """A figure renderer must not re-type the MIDI perfect-class literal inline -- it sources
    PIECE_PERFECT_SEMITONE_CLASSES (#0088) and delegates parallel detection to the checker
    (#0087). A reintroduced ``(0, 7)`` is the drift this rejects. The budget figuration family
    (`figuration_renderer`, `ground_renderer`) was EXCISED at T10; the surviving figure surface
    is the gait/dance renderer (`gait/renderer.py` until the M006 prefix rename, 256a6739)."""
    family: tuple[str, ...] = (
        "gait/gait_renderer.py",
    )
    literal: re.Pattern[str] = re.compile(r"\(\s*0\s*,\s*7\s*\)")
    for rel in family:
        path: Path = _SRC / rel
        text: str = path.read_text(encoding="utf-8")
        offenders: list[str] = [
            ln for ln in text.splitlines() if literal.search(ln)
        ]
        assert not offenders, (
            f"{rel} re-types the perfect-class literal (0, 7) inline: "
            f"{offenders}. Import PIECE_PERFECT_SEMITONE_CLASSES from "
            f"common.constants instead (#0088)."
        )


def check_descending_fifths_circle_derivations() -> None:
    """The gate #0305 ships: the derived "fifths" tuples must equal the literals they
    replaced, so consolidating them to one STEP primitive did not rotate any ear-approved
    music (the SPIN stations and the #0207 climax panel both run on these). A derivation
    off by a rotation trips here before it can move a note."""
    from common.constants import (
        DESCENDING_FIFTH_STEP,
        DESCENDING_FIFTHS_DEGREE_CYCLE,
        DIATONIC_DEGREE_COUNT,
    )
    from common.constants_phase_bank_arch import STATIONS_SPIN
    from composition_model.device_schedule_climax import _descending_fifth

    assert DESCENDING_FIFTH_STEP == 3
    assert DIATONIC_DEGREE_COUNT == 7
    assert DESCENDING_FIFTHS_DEGREE_CYCLE == (1, 4, 7, 3, 6, 2, 5)   # was the literal
    assert STATIONS_SPIN == (4, 7, 3, 6, 2)                          # was the literal
    # The climax panel's per-degree step chains through the same circle.
    chain: tuple[int, ...] = tuple(
        _descending_fifth(degree=d) for d in (1, 4, 7, 3, 6, 2))
    assert chain == (4, 7, 3, 6, 2, 5)


def check_detector_rejects_a_duplicate_definition() -> None:
    """Self-test: the annotated-definition regex must match a duplicate
    definition (so the guard above is not vacuous)."""
    sample: str = "MAJOR_SEMITONES: dict[int, int] = {1: 0, 2: 2}\n"
    assert _definition_re("MAJOR_SEMITONES").search(sample) is not None, (
        "the definition detector failed to match an annotated assignment -- "
        "the single-home guard would never fire"
    )
    # A bare re-import must NOT count as a definition.
    reimport: str = "from theory.sg_constants import MAJOR_SEMITONES\n"
    assert _definition_re("MAJOR_SEMITONES").search(reimport) is None, (
        "the detector wrongly counts a re-import as a definition; it would "
        "forbid the single-home import pattern #0088 mandates"
    )


# The re-typed full-MIDI-range sentinel (finding 0373): a parenthesised `0, 127` pair. Bracketed
# `[0, 127]` is left alone -- it is assert-message prose in the theory realisers, not a compass.
_FULL_MIDI_RANGE_LITERAL: re.Pattern[str] = re.compile(r"\(\s*0\s*,\s*127\s*\)")


def _full_midi_range_literal_lines(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if _FULL_MIDI_RANGE_LITERAL.search(ln)]


def check_full_midi_range_is_the_midi_data_byte_span() -> None:
    """FULL_MIDI_RANGE is exactly the 7-bit data byte, built on its two named bounds -- the value
    every certification compass and the walk-window sentinel carried as a literal before #0373."""
    from common.constants import FULL_MIDI_RANGE, MIDI_DATA_MAX, MIDI_DATA_MIN

    assert (MIDI_DATA_MIN, MIDI_DATA_MAX) == (0, 127)
    assert FULL_MIDI_RANGE == (MIDI_DATA_MIN, MIDI_DATA_MAX)


def check_no_src_module_retypes_the_full_midi_range() -> None:
    """No module under src/ re-types the full-MIDI-range literal: a compass that means "no range
    constraint" is built from common.constants.FULL_MIDI_RANGE (#0373)."""
    offenders: dict[str, list[str]] = {}
    for path in _SRC.rglob("*.py"):
        lines: list[str] = _full_midi_range_literal_lines(path.read_text(encoding="utf-8"))
        if lines:
            offenders[str(path.relative_to(_SRC))] = lines
    assert not offenders, (
        f"the full-MIDI-range literal (0, 127) is re-typed in {offenders}. Build the compass from "
        f"FULL_MIDI_RANGE (common.constants), e.g. dict.fromkeys(voices, FULL_MIDI_RANGE) (#0373)."
    )


def check_full_midi_range_detector_rejects_a_retyped_sentinel() -> None:
    """Self-test: the literal detector flags a re-typed sentinel in either spacing, and passes the
    named build and the realisers' bracketed message prose (so the guard is neither vacuous nor
    over-broad)."""
    retyped: str = "_UNBOUNDED = {0: (0, 127), 1: (0,127)}\n"
    assert _full_midi_range_literal_lines(retyped) == [retyped.rstrip("\n")], (
        "the full-MIDI-range detector missed a re-typed (0, 127) -- the guard would never fire"
    )
    named: str = "_UNBOUNDED = dict.fromkeys((0, 1), FULL_MIDI_RANGE)\n"
    prose: str = 'assert 0 <= m <= 127, f"target MIDI {m} outside [0, 127]"\n'
    assert not _full_midi_range_literal_lines(named + prose), (
        "the full-MIDI-range detector flags the named build or bracketed message prose"
    )
