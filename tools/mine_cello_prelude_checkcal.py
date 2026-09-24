# lawcheck: M008 measurement tool, one function per statistic
r"""Calibrate the ENGINE'S PIECE CHECKER on Bach's three solo-cello prelude lines (M-I).

    .venv\Scripts\python.exe tools\mine_cello_prelude_checkcal.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/checker_calibration.yaml. A measurement, never a gate: exit code 0.
Design gap served: M-I of docs/Tier3_Design/cello_prelude.md S5 -- "what a single-line checker may
assert". Every fault kind that fires on Bach is a rule the engine would use to REFUSE a correct cello
prelude; every kind that cannot fire at all is a hole the design must fill.

WHAT IS MEASURED, one statistic per function:
  * the checker's own fault VOCABULARY and its D012 tiers, read from common.constants_piece
    (`_surface_rows`);
  * which kinds can fire on ONE voice, which are structurally unreachable, and which RUN but are
    scoped out by the checker's monophonic exemptions (`_surface_rows`, `_unreachable_rows`);
  * the input REDUCTION Bach's corpus line needs before `check_piece` will accept it
    (`_reduction_row`): how many notes are dropped as chord members and how many durations move;
  * per prelude and per plan VARIANT, every fault `check_piece` returns, by kind, tier and bar
    (`_run_rows`, `_kind_rows`), and the E010 audition verdict (`_verdict_row`);
  * what the two MONOPHONIC exemptions hide (`_exempted_row`): the slots whose hand root never
    sounds, and the cadence onsets whose sounding note is not the root -- the substance of
    `chord_not_stated` and `check_rooted_arrivals`, which are scoped out of every slot on one line;
  * how close Bach sails to the LITERAL-REPEAT error (`_repeat_margin_rows`,
    `_repeat_margin_summary`): every literal (pitch, duration) run the hard scanner finds, and
    whether the #0158 low-distinct OSCILLATION exemption -- bariolage, trill, octave drum -- is
    what keeps it legal;
  * WHY each `unwarranted_chromatic` fired (`_chromatic_rows`, `_chromatic_summary`): the pitch's
    interval above the hand root, and how far its licit semitone partner sits from it IN THE LINE
    (`_semitone_lag`). The checker's figural warrant reads lag 1 only, so a lag of 2 or more says
    the resolution IS present and the ALTERNATION hid it. Chromatic faults are written under
    `chromatic_faults` with their diagnosis instead of being repeated under `faults`.

POPULATION. The PREFERRED movement 1 of BWV 1007, 1008, 1009 (the family, operator ruling R1),
selected by catalogue (tMovement -> tFile -> tWork), never by id. Bars are 1-based.

INPUTS (reused, never re-derived: A007). Each is asserted to carry this DB's corpus stamp and the
movement ids of this catalogue query; the sha256 of each file read is written into the header.
  * the HAND ROOT GRID, `_HAND_ROOTS` of tools/mine_cello_prelude_chains.py -- one functional root
    per chord change for every bar of the family, hand-read twice (cello_prelude.md S0). It is
    IMPORTED from that tool rather than copied: it is one constant with one home. chains.yaml is
    read for the corpus stamp and for the hand-position COUNT, which is asserted against the table.
  * the KEY REGIONS, PHASES and CADENCES, data/mined/cello_preludes/arc.yaml (M1);
  * the engine's own cello, data/instruments/cello.yaml, through `playability.load_instrument_reach`.
  The chord READER's grid (implied_harmony.yaml) is NOT read at all: it is 0.63 strict / 0.67 on
  roots, and its one error class is a spurious seventh (cello_prelude.md S0, S7).

THE INPUT REDUCTION (stated, because the engine would never produce this surface). `check_piece`
splits notes with `theory.voice_line.voice_lines`, which refuses any within-voice overlap and admits
a co-onset group only when its members share a duration. Bach's prelude is ONE merged line
(cello_prelude.md S2.1) carried by two corpus actuators, so the merged stream must be re-read as one
line before the checker will take it:
  * every note is given `voice = 0` -- the piece is one line, and the corpus's second actuator is not
    a voice (S2.1);
  * every note's DURATION is the MERGED inter-onset interval (the next distinct onset minus this
    one), which is the corpus's own `Duration` convention applied to the merged stream; the final
    onset keeps the longest stored duration of its group. `_reduction_row` counts how many notes this
    moves (0 / 5 / 15 of 661 / 649 / 1033 -- the merge is near-inert);
  * a co-onset group therefore has one duration, so `voice_lines` reads it as a chord and keeps its
    LOWEST member (the engine's own head convention). `_reduction_row` counts the members dropped.
  * REST are invisible: the corpus `Duration` is an inter-onset interval, so 1009's closing silences
    do not reach the checker at all.

THE PLAN (constructed, because M-I may not compose). Every check that reads a grid needs one, and
Bach wrote no plan, so the grid is built from the HAND roots and the M1 key regions:
  * SLOT BOUNDARIES are the hand root changes, cut again at every key-region bar line so each slot
    carries one key. Slot start = bar_start + (beat - 1) / metre denominator; the M2 clock's
    `beat_unit_whole` is 1/4 for both metres, and this tool derives the same value from the M1
    metre rather than reading the chord reader's file at all;
  * LOCAL KEY is the M1 region key of the slot's bar, in the engine's key-string form;
  * ROOT_PC is the hand root. It is the only harmonic fact here that is [HAND];
  * CHORD_PCS is CONSTRUCTED -- the hand table reads no quality (chains.py) and the reader's quality
    is not design-grade. Four variants are run so the construction's weight is visible:
      `no_grid`             the grid is withheld (harmonic_grid=None): the checker's floor;
      `root_only`           chord_pcs = {root};
      `triad`               the diatonic triad of the root's degree (theory.grid_harmony.triad_pcs),
                            with the minor leading tone restored on degrees 5 and 7, or a MAJOR
                            triad when the root is chromatic to the region key (an applied dominant);
      `triad_minor_leading` `triad` plus the region's raised 7th declared in every minor slot;
      `applied_dominant`    `triad`, except that a root whose NEXT different root lies a fifth below
                            takes a DOMINANT SEVENTH -- the family's leading root motion (S2.2) read
                            as "a falling fifth makes the leaving chord a dominant". This is the most
                            generous grid of the five, so its fault count is a LOWER bound: a wider
                            chord licenses more pitches and can only remove faults, never add them.
    RAISED_NATURAL_PCS is derived from the chord: every chord pc outside the key's natural scale
    declares the natural a semitone below it. NUMERAL and FUNCTION are constructed for the report
    only -- they reach no verdict, they are printed in fault text.
  * SPANS are the M1 phases, cut so that every graded-cadence bar is its own `cadence_<bar>` span
    (PIECE_CADENCE_SPAN_PREFIX, what the driver names them); CADENCE_ONSETS are those cadence bars;
    VOICE_RANGES is the engine cello's own `range`; VOICE_BODIES is one body; OPEN_STRINGS are the
    engine cello's own open strings (its `reach.strings`, the one declaration the driver threads as
    `Scoring.voice_open_strings`), so the #0491 repeat-run law -- which reads only a one-voice
    bowed solo whose body declares open strings -- runs here exactly as on a composed cello line.

VALIDATION. The corpus stamp of every input is asserted equal to this DB's; each input's movement id
is asserted equal to this catalogue query's; the hand-root position count is asserted against
chains.yaml's own `validation.hand_roots[...].positions`, and every hand position's bar and beat
against the M1 metre; the grid is asserted contiguous and to cover [0, end); the reduced line is
asserted strictly monophonic under `voice_lines` before `check_piece` is called; every fault kind
returned is asserted to be in the vocabulary this tool tabulates.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from mine_cello_prelude_chains import _HAND_ROOTS

from analysis.harmony.journey_mine import parse_key as parse_key_words
from analysis.harmony.journey_mine import roman
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from annotation.vocab import pitch_name
from checker.audition_gate import error_faults
from checker.piece_checker import check_piece
from checker.piece_checker_exposed_sustain import KIND as EXPOSED_SUSTAIN_KIND
from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_proximity import KIND as MASKED_KIND
from checker.piece_checker_render import at
from checker.repetition import find_loops
from checker.repetition_scan import literal_runs
from common.constants import (
    PIECE_CADENCE_SCOPED_KINDS,
    PIECE_CADENCE_SPAN_PREFIX,
    PIECE_ERROR_KINDS,
    PIECE_FAULT_KINDS,
    PIECE_WARNING_KINDS,
)
from common.domain import HarmonicGrid, HarmonicSlot, Note
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_music import name_to_pc
from playability.playability_schema_loader import load_instrument_reach
from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from theory.grid_harmony import natural_scale_pcs, slot_at, triad_pcs
from theory.grid_harmony_warrant import pitch_is_licit
from theory.harmony_scale import parse_key as parse_key_string
from theory.metre import bar_and_beat, bar_length
from theory.voice_line import voice_lines

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "checker_calibration.yaml"
_CHAINS: Path = _DATA / "chains.yaml"
_ARC: Path = _DATA / "arc.yaml"
_CELLO: Path = _REPO / "data" / "instruments" / "cello.yaml"

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_SELECT_SQL: str = (
    "SELECT m.ID, w.catalog_number FROM tMovement m JOIN tFile f ON f.ID = m.file "
    "JOIN tWork w ON w.ID = f.work WHERE m.preferred = 1 AND w.catalog = ? AND m.ordinal = ? "
    "AND w.catalog_number = ?")

_TIME_GRID: int = 7680        # the corpus grids are dyadic at ppq 384 and 480; 7680 holds both exactly
_PCS: int = 12
_VOICE: int = 0               # the piece is ONE line (cello_prelude.md S2.1)
_BODY: str = "cello"
_GRADED: frozenset[str] = frozenset({"cadence", "strong"})
_DOMINANT_DEGREE: int = 5
_LEADING_DEGREE: int = 7
_PREDOMINANT_DEGREES: frozenset[int] = frozenset({2, 4})
_MINOR_THIRD: int = 3
_SCALE_DEGREES: int = 7

# The plan variants (see the module docstring). `no_grid` withholds the grid entirely.
_VARIANTS: tuple[str, ...] = (
    "no_grid", "root_only", "triad", "triad_minor_leading", "applied_dominant")
_PRIMARY_VARIANT: str = "triad"
_FALLING_FIFTH: int = 5       # semitones up, mod 12, from a root to the root a fifth below it
_MAJOR_THIRD: int = 4
_PERFECT_FIFTH: int = 7
_MINOR_SEVENTH: int = 10
_SUBMEDIANT_DEGREE: int = 6
_NEIGHBOUR_LAG: int = 4       # how far either side of a note this tool looks for its semitone partner
_REGION_DOUBT_BARS: int = 3   # the M1 key-region boundary doubt, cello_prelude.md S2.3

# Which kinds `check_piece` can reach with ONE voice, read from the checker's code (HAND).
# A kind RUNS when its producer walks voices singly; it is UNREACHABLE when its producer
# walks voice PAIRS; it is EXEMPT when it runs but a monophonic guard skips every case.
_RUNS_ON_ONE_VOICE: dict[str, str] = {
    "range": "piece_checker_geometry._check_ranges walks each voice's notes against its declared range",
    "literal_repeat": "piece_checker_repetition._check_literal_repeats -> repetition.find_loops, per voice; "
                      "a one-voice bowed line is judged with P1 (repetition_pedal), which spares a "
                      "bariolage over an open-string pedal (D019)",
    "bar_shape_repeat": "piece_checker_repetition._check_repetition_invariant reads the LEAD voice (the "
                        "planned runner where a span texture states one, S1.0 C18); with one voice that "
                        "voice IS the lead",
    "monotone_pitch_field": "piece_checker_pitch_field.check_pitch_field folds the whole piece's pitch classes",
    "span_boundary": "piece_checker_spans._check_span_boundaries tests each note against the span list",
    "unwarranted_chromatic": "piece_checker_chromatic._check_chromatic_warrant tests each note against its slot",
    "final_sonority": "piece_checker_final.check_final_sonority reads every PITCH sounding across the latest "
                      "onset from the note list, not the per-voice lines, so one voice's closing double "
                      "stop is judged; an ending that sounds one pitch is admitted (#0399)",
    "dead_repeat": "piece_checker_repeat_runs.check_repeat_runs reads ONLY a piece of exactly one voice whose "
                   "body declares open strings (check_piece's open_strings), from the NOTES with every "
                   "chord intact, so a chord breaks a run; silent for every other texture and whenever "
                   "open_strings is withheld (#0491)",
    "unseated_repeat": "piece_checker_repeat_runs.check_repeat_runs, the same one-voice bowed-solo reader as "
                       "dead_repeat: a run of two inside one beat (#0491)",
}
_EXEMPT_WHEN_MONOPHONIC: dict[str, str] = {
    "chord_not_stated": "piece_checker_harmony.check_chord_stated skips every slot for which "
                        "_monophonic(slot, notes) is true (<= 1 sounding voice) -- finding 0329",
    "unrooted_arrival": "piece_checker_harmony.check_rooted_arrivals skips an arrival where "
                        "len({n.voice for n in at_onset}) < 2 -- finding 0320",
}
_NEEDS_TWO_VOICES: dict[str, str] = {
    "parallel_perfect": "piece_checker_parallels._check_parallel_perfects -> for_simultaneous_pairs; "
                        "_all_voice_pairs([0]) is empty, so the rule body never runs",
    "unprepared_dissonance": "piece_checker_dissonance._check_strong_beat_dissonance iterates "
                             "voices[i + 1:], empty for one voice",
    "exposed_second": "piece_checker_exposed_seconds._check_exposed_seconds iterates voices[i + 1:], "
                      "empty for one voice",
    "voice_crossing": "piece_checker_crossing._check_voice_crossing -> for_simultaneous_pairs; no pair",
    "voice_unison": "piece_checker_crossing._check_voice_unison -> for_simultaneous_pairs; no pair",
    "cross_relation": "piece_checker_chromatic._check_cross_relations iterates ordered pairs "
                      "(va, vb) with vb != va; empty for one voice",
    MASKED_KIND: "piece_checker_proximity._check_masked_resolutions builds `sounding` from the OTHER "
                 "voices; it is empty, so _nearest_masker returns None at every note",
    EXPOSED_SUSTAIN_KIND: "piece_checker_exposed_sustain.exposed_second_over_sustain iterates "
                          "voices[i + 1:], empty for one voice",
    "beat_octaves": "piece_checker_beat_octaves._check_beat_octaves walks _all_voice_pairs; "
                    "_all_voice_pairs([0]) is empty, so the beat walk never runs",
}


@dataclass(frozen=True)
class Part:
    """One prelude as this tool reads it: its identity, metre and bar extent."""
    label: str
    number: str
    movement: int
    metre: tuple[int, int]
    bar_lo: int
    bar_hi: int

    @property
    def bar_len(self) -> Fraction:
        return bar_length(metre=self.metre)

    @property
    def beat(self) -> Fraction:
        return Fraction(1, self.metre[1])

    @property
    def bars(self) -> int:
        return self.bar_hi - self.bar_lo + 1

    def bar_start(self, bar: int) -> Fraction:
        return (bar - self.bar_lo) * self.bar_len  # lawcheck: L028 bar index to whole notes, one coordinate conversion

    def moment(self, where: str) -> Fraction:
        """'25.3' -> the absolute onset of bar 25 beat 3."""
        bar, beat = (int(x) for x in where.split("."))
        return self.bar_start(bar) + (beat - 1) * self.beat  # lawcheck: L028 beat index to whole notes


def _select(conn: sqlite3.Connection, number: str) -> int:
    rows = conn.execute(_SELECT_SQL, (_CATALOG, _ORDINAL, number)).fetchall()
    assert len(rows) == 1, (
        f"{_CATALOG} {number} movement {_ORDINAL}: {len(rows)} preferred movements, expected exactly one. "
        f"Check tWork/tMovement for the catalogue entry.")
    return int(rows[0][0])


def _load_yaml(path: Path) -> dict:
    assert path.is_file(), f"{path} is missing: regenerate it with its own tool in tools/"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input measured on THIS corpus generation, and addressing THESE movements."""
    for name, doc in docs.items():
        assert doc["meta"]["corpus"] == stamp, (
            f"data/mined/cello_preludes/{name}.yaml was measured on another corpus generation "
            f"({doc['meta']['corpus']}) than this DB ({stamp}); re-run its tool on this DB first")
        for number, movement in ids.items():
            found = doc["meta"]["movement_ids"].get(f"BWV {number}")
            assert found == movement, (
                f"{name}.yaml: BWV {number} is movement {found}, this DB says {movement}")
    for number in _FAMILY:
        stated = int(docs["chains"]["validation"]["hand_roots"][f"BWV {number}"]["positions"])
        assert stated == len(_HAND_ROOTS[number]), (
            f"chains.yaml records {stated} hand root positions for BWV {number} but the tool's "
            f"_HAND_ROOTS table holds {len(_HAND_ROOTS[number])}; re-run mine_cello_prelude_chains.py")


def _part(number: str, movement: int, arc: dict) -> Part:
    block = arc["parts"][f"BWV {number}"]
    num, den = (int(x) for x in str(block["metre"]).split("/"))
    lo, hi = (int(b) for b in block["bars"])
    return Part(label=f"BWV {number}", number=number, movement=movement, metre=(num, den),
                bar_lo=lo, bar_hi=hi)


def _engine_key(words: str) -> str:
    """'G major' -> 'G', 'A minor' -> 'Am' (the engine's key-string convention)."""
    root_pc, mode = parse_key_words(key=words)
    root = words.rpartition(" ")[0]
    key = f"{root}m" if mode == "minor" else root
    assert parse_key_string(key=key) == (root_pc, mode), (
        f"key {words!r} does not round-trip to the engine form (got {key!r})")
    return key


def _keys_by_bar(part: Part, arc_part: dict) -> dict[int, str]:
    """The M1 key region holding each bar, as an engine key string."""
    out: dict[int, str] = {}
    for region in arc_part["regions"]:
        key = _engine_key(str(region["key"]))
        lo, hi = (int(b) for b in region["bars"])
        for bar in range(lo, hi + 1):
            assert bar not in out, f"{part.label}: M1 key regions overlap at bar {bar}"
            out[bar] = key
    missing = [b for b in range(part.bar_lo, part.bar_hi + 1) if b not in out]
    assert not missing, f"{part.label}: M1 key regions leave bars {missing[:5]} without a key"
    return out


def _merged_line(rows: list) -> list[Note]:
    """Bach's prelude as ONE checker-legal line (the module docstring's reduction).

    Every note takes voice 0 and the MERGED inter-onset interval as its duration, so a co-onset
    group shares one duration and `voice_lines` reads it as a chord; the final onset keeps the
    longest stored duration of its group. Degrees are not set from a key here (no check reads
    `Note.degree`), so each note carries degree 1 and no local key -- stated, not guessed."""
    by_onset: dict[Fraction, list] = {}
    for r in rows:
        by_onset.setdefault(Fraction(r.offset).limit_denominator(_TIME_GRID), []).append(r)
    onsets: list[Fraction] = sorted(by_onset)
    notes: list[Note] = []
    for i, onset in enumerate(onsets):
        group = by_onset[onset]
        duration: Fraction = (
            onsets[i + 1] - onset if i + 1 < len(onsets)
            else max(Fraction(r.duration).limit_denominator(_TIME_GRID) for r in group))
        assert duration > 0, f"a merged onset {onset} has non-positive duration {duration}"
        notes.extend(Note(pitch=int(r.midi), onset=onset, duration=duration, voice=_VOICE, degree=1)
                     for r in sorted(group, key=lambda r: int(r.midi)))
    lines = voice_lines(notes=notes)
    assert set(lines) == {_VOICE} and len(lines[_VOICE]) == len(onsets), (
        f"the reduced line is not one monophonic voice: {sorted(lines)} / "
        f"{len(lines.get(_VOICE, []))} heads against {len(onsets)} onsets")
    return notes


def _reduction_row(part: Part, rows: list, notes: list[Note]) -> dict:
    """What the reduction cost: chord members dropped, durations moved, rests lost."""
    merged: dict[Fraction, Fraction] = {n.onset: n.duration for n in notes}
    per_onset: Counter = Counter(n.onset for n in notes)
    moved: int = sum(1 for r in rows
                     if Fraction(r.duration).limit_denominator(_TIME_GRID)
                     != merged[Fraction(r.offset).limit_denominator(_TIME_GRID)])
    heads: list[Note] = voice_lines(notes=notes)[_VOICE]
    return {"corpus_notes": len(rows),
            "corpus_actuators": len({r.track for r in rows}),
            "distinct_onsets": len(merged),
            "co_onset_groups": sum(1 for o in per_onset if per_onset[o] > 1),
            "largest_co_onset_group": max(per_onset.values()),
            "notes_dropped_as_chord_members": len(notes) - len(heads),
            "durations_moved_by_the_merge": moved,
            "checked_notes": len(heads),
            "lowest": pitch_name(min(n.pitch for n in heads)),
            "highest": pitch_name(max(n.pitch for n in heads)),
            "bars": part.bars,
            "metre": f"{part.metre[0]}/{part.metre[1]}",
            "rests": "invisible -- the corpus Duration is an inter-onset interval, so a written "
                     "rest reaches the checker as a longer note"}


def _cut_points(part: Part, keys: dict[int, str]) -> list[Fraction]:
    """Slot boundaries: every hand root change, and every key-region bar line."""
    for where, _root, _alt in _HAND_ROOTS[part.number]:
        bar, beat = (int(x) for x in where.split("."))
        assert part.bar_lo <= bar <= part.bar_hi and 1 <= beat <= part.metre[0], (
            f"{part.label}: hand root position {where!r} is outside bars "
            f"{part.bar_lo}-{part.bar_hi} in {part.metre[0]}/{part.metre[1]}")
    cuts: set[Fraction] = {part.moment(where) for where, _root, _alt in _HAND_ROOTS[part.number]}
    previous: str | None = None
    for bar in range(part.bar_lo, part.bar_hi + 1):
        if keys[bar] != previous:
            cuts.add(part.bar_start(bar))
        previous = keys[bar]
    return sorted(cuts)


def _dominant_seventh(root_pc: int) -> frozenset[int]:
    """The dominant seventh on a root -- the chord a falling-fifth link implies."""
    return frozenset({root_pc, (root_pc + _MAJOR_THIRD) % _PCS,  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
                      (root_pc + _PERFECT_FIFTH) % _PCS, (root_pc + _MINOR_SEVENTH) % _PCS})  # lawcheck: L028 pitch-class wrap -- an identity, not a clock


def _chord_pcs(root_pc: int, next_root_pc: int | None, key: str, variant: str) -> frozenset[int]:
    """The slot's chord under one plan variant (the module docstring's construction)."""
    if variant == "root_only":
        return frozenset({root_pc})
    if (variant == "applied_dominant" and next_root_pc is not None
            and (next_root_pc - root_pc) % _PCS == _FALLING_FIFTH):  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
        return _dominant_seventh(root_pc)
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    if root_pc not in scale:
        return frozenset({root_pc, (root_pc + _MAJOR_THIRD) % _PCS, (root_pc + _PERFECT_FIFTH) % _PCS})  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
    degree: int = scale.index(root_pc) + 1
    pcs: set[int] = set(triad_pcs(key=key, root_degree=degree))
    _mode: str = parse_key_string(key=key)[1]
    if _mode == "minor" and degree in (_DOMINANT_DEGREE, _LEADING_DEGREE):
        pcs = {(scale[_LEADING_DEGREE - 1] + 1) % _PCS if pc == scale[_LEADING_DEGREE - 1] else pc  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
               for pc in pcs}
    return frozenset(pcs)


def _raised_pcs(chord_pcs: frozenset[int], key: str, variant: str) -> frozenset[int]:
    """The naturals the slot declares RAISED: every chord pc outside the key's natural scale
    names the scale pc a semitone below it. `triad_minor_leading` also declares the region's
    raised 7th in every minor slot, whether or not the chord uses it."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    raised: set[int] = set()
    for pc in sorted(chord_pcs):
        if pc in scale:
            continue
        below: int = (pc - 1) % _PCS  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
        assert below in scale, f"chord pc {pc} of {key} raises {below}, which is not in its scale"
        raised.add(below)
    if variant == "triad_minor_leading" and parse_key_string(key=key)[1] == "minor":
        raised.add(scale[_LEADING_DEGREE - 1])
    return frozenset(raised)


def _numeral(root_pc: int, key: str, chord_pcs: frozenset[int]) -> str:
    """The slot's roman numeral -- for the fault REPORT only; it reaches no verdict."""
    tonic_pc, mode = parse_key_string(key=key)
    minor: bool = (root_pc + _MINOR_THIRD) % _PCS in chord_pcs  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
    return roman(root_pc=root_pc, tonic_pc=tonic_pc, tonic_mode=mode,
                 token_mode="minor" if minor else "major")


def _function(root_pc: int, key: str) -> str:
    """T / PD / D from the root's degree -- for the fault REPORT only."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    if root_pc not in scale:
        return "D"
    degree: int = scale.index(root_pc) + 1
    if degree in (_DOMINANT_DEGREE, _LEADING_DEGREE):
        return "D"
    return "PD" if degree in _PREDOMINANT_DEGREES else "T"


def _slot_roots(part: Part, cuts: list[Fraction], alternatives: bool) -> list[int]:
    """One hand root per slot boundary, carried across the cuts a key region adds.

    `alternatives` takes the hand table's SECOND reading wherever it records one -- the
    ambiguity the hand reader wrote down, used to ask whether a chromatic fault sits on a
    position the reader already flagged as readable another way."""
    roots: dict[Fraction, int] = {
        part.moment(where): name_to_pc(alt if alternatives and alt is not None else root)
        for where, root, alt in _HAND_ROOTS[part.number]}
    out: list[int] = []
    root_pc: int = roots[cuts[0]]
    for start in cuts:
        root_pc = roots.get(start, root_pc)
        out.append(root_pc)
    return out


def _next_roots(roots: list[int]) -> list[int | None]:
    """For each slot, the next DIFFERENT root ahead of it (None at the end)."""
    out: list[int | None] = [None] * len(roots)
    for i in range(len(roots) - 2, -1, -1):
        out[i] = roots[i + 1] if roots[i + 1] != roots[i] else out[i + 1]
    return out


def _grid(part: Part, keys: dict[int, str], end: Fraction, variant: str,
          alternatives: bool = False) -> HarmonicGrid:
    """The HAND root grid as the engine's HarmonicGrid, under one plan variant."""
    cuts: list[Fraction] = _cut_points(part, keys)
    roots: list[int] = _slot_roots(part, cuts, alternatives)
    ahead: list[int | None] = _next_roots(roots)
    slots: list[HarmonicSlot] = []
    for i, (start, stop) in enumerate(zip(cuts, list(cuts[1:]) + [end])):
        root_pc = roots[i]
        bar = bar_and_beat(onset=start, metre=part.metre)[0]
        key = keys[bar]
        pcs = _chord_pcs(root_pc, ahead[i], key, variant)
        slots.append(HarmonicSlot(
            start=start, end=stop, local_key=key, function=_function(root_pc, key),
            numeral=_numeral(root_pc, key, pcs), root_pc=root_pc, chord_pcs=pcs,
            raised_natural_pcs=_raised_pcs(pcs, key, variant), is_dominant_prep=False))
    assert slots[0].start == 0 and slots[-1].end == end, (
        f"{part.label}: the grid runs [{slots[0].start}, {slots[-1].end}), not [0, {end})")
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, f"{part.label}: grid gap between {a.end} and {b.start}"
    return HarmonicGrid(slots=tuple(slots))


def _spans(part: Part, arc_part: dict, end: Fraction) -> list[PieceSpan]:
    """The M1 phases as the plan's spans, with every graded-cadence bar carved out as its own
    `cadence_<bar>` span -- the prefix the driver uses and `_assign_severities` reads."""
    cadence_bars: set[int] = {int(c["bar"]) for c in arc_part["cadences"] if c["grade"] in _GRADED}
    named: list[tuple[int, str]] = []
    for phase in arc_part["phases"]:
        lo, hi = (int(b) for b in phase["bars"])
        for bar in range(lo, hi + 1):
            named.append((bar, f"{PIECE_CADENCE_SPAN_PREFIX}_{bar}" if bar in cadence_bars
                          else f"phase{int(phase['phase'])}_{phase['name']}"))
    assert [b for b, _n in named] == list(range(part.bar_lo, part.bar_hi + 1)), (
        f"{part.label}: M1 phases do not tile bars {part.bar_lo}-{part.bar_hi}")
    spans: list[PieceSpan] = []
    for bar, name in named:
        start = part.bar_start(bar)
        stop = part.bar_start(bar + 1) if bar < part.bar_hi else end
        if spans and spans[-1].name == name:
            spans[-1] = PieceSpan(name=name, start=spans[-1].start, end=stop)
            continue
        spans.append(PieceSpan(name=name, start=start, end=stop))
    return spans


def _cadence_onsets(part: Part, arc_part: dict) -> tuple[Fraction, ...]:
    """The graded cadence bars as absolute onsets -- what the driver passes for rooting."""
    return tuple(sorted({part.bar_start(int(c["bar"])) for c in arc_part["cadences"]
                         if c["grade"] in _GRADED}))


def _all_kinds() -> tuple[str, ...]:
    """The checker's whole fault vocabulary: PIECE_FAULT_KINDS, which common.constants_piece
    asserts is exactly the union of its error, warning and cadence-scoped tiers."""
    return tuple(sorted(PIECE_FAULT_KINDS))


def _tier(kind: str) -> str:
    """The D012 tier of a kind, read from the constants, never restated here."""
    if kind in PIECE_ERROR_KINDS:
        return "error"
    if kind in PIECE_WARNING_KINDS:
        return "warning"
    assert kind in PIECE_CADENCE_SCOPED_KINDS, f"no severity rule for fault kind {kind!r}"
    return "cadence_scoped"


def _surface_rows() -> list[dict]:
    """The checker's fault vocabulary: tier, and whether one voice can reach it."""
    rows: list[dict] = []
    for kind in _all_kinds():
        if kind in _RUNS_ON_ONE_VOICE:
            reach, why = "runs_on_one_voice", _RUNS_ON_ONE_VOICE[kind]
        elif kind in _EXEMPT_WHEN_MONOPHONIC:
            reach, why = "exempt_when_monophonic", _EXEMPT_WHEN_MONOPHONIC[kind]
        else:
            reach, why = "needs_two_voices", _NEEDS_TWO_VOICES[kind]
        rows.append({"kind": kind, "tier": _tier(kind), "on_one_voice": reach,
                     "in_PIECE_FAULT_KINDS": kind in PIECE_FAULT_KINDS, "code_reason": why})
    return rows


def _unreachable_rows() -> list[dict]:
    """The checks a single line cannot drive at all -- the gap the design must fill."""
    return [{"kind": kind, "tier": _tier(kind), "code_reason": why}
            for kind, why in sorted(_NEEDS_TWO_VOICES.items())]


def _fault_rows(faults: list[PieceFault], part: Part) -> list[dict]:
    """Every fault as a musician reads it: where, which kind, which tier."""
    return [{"where": at(onset=f.onset, metre=part.metre), "bar": bar_and_beat(
        onset=f.onset, metre=part.metre)[0], "kind": f.kind, "severity": f.severity,
        "detail": f.detail} for f in faults]


def _kind_rows(faults: list[PieceFault], part: Part) -> dict:
    """Fault counts by kind, with the bars each fires in."""
    counts: Counter = Counter(f.kind for f in faults)
    bars: dict[str, list[int]] = {}
    for f in faults:
        bars.setdefault(f.kind, []).append(bar_and_beat(onset=f.onset, metre=part.metre)[0])
    return {kind: {"faults": counts[kind], "severity": sorted({
        f.severity for f in faults if f.kind == kind}), "bars": sorted(set(bars[kind]))}
        for kind in sorted(counts)}


def _repeat_margin_rows(part: Part, heads: list[Note], open_strings: frozenset[int]) -> list[dict]:
    """Every LITERAL run the hard scanner finds, and whether the gate reports it.

    `repetition_scan.literal_runs` finds each maximal (pitch, duration) repeat; `find_loops`
    then drops a low-distinct OSCILLATION -- a bariolage, a trill, an octave drum -- unless it
    drones for several bars (#0158, operator ruling 2026-07-12), and, given the cello's open
    strings as `check_piece` gives them for this one-voice bowed line, a bariolage over an
    open-string pedal (P1, `checker.repetition_pedal`, D019). This measures how close Bach
    sails to the error: a run listed here as `reported: false` is one an exemption saves."""
    bl: Fraction = bar_length(metre=part.metre)
    symbols: list[tuple[int, Fraction]] = [(n.pitch, n.duration) for n in heads]
    reported: list[tuple[int, int]] = [
        (w.start_bar, w.end_bar)
        for w in find_loops(by_voice={_VOICE: heads}, metre=part.metre, hard=True,
                            open_strings={_VOICE: open_strings})]
    rows: list[dict] = []
    for first, after, period in sorted(literal_runs(symbols=symbols, bl=bl, hard=True)):
        lo: int = int(heads[first].onset / bl) + 1        # lawcheck: L028 whole notes to bar index, one coordinate conversion
        hi: int = int(heads[after - 1].onset / bl) + 1    # lawcheck: L028 whole notes to bar index, one coordinate conversion
        cell: list[int] = list(range(first, first + period))
        rows.append({
            "bars": [lo, hi], "period_events": period, "copies": (after - first) // period,
            "distinct_pitches": len({heads[k].pitch for k in cell}),
            "cell": " ".join(pitch_name(heads[k].pitch) for k in cell),
            "reported": any(a <= lo and hi <= b for a, b in reported)})
    return rows


def _repeat_margin_summary(rows: list[dict]) -> dict:
    """How many literal runs Bach writes, and how many the gate lets through."""
    spared: list[dict] = [r for r in rows if not r["reported"]]
    return {"literal_runs": len(rows), "reported_as_literal_repeat": len(rows) - len(spared),
            "spared": len(spared),
            "spared_distinct_pitches": sorted({int(r["distinct_pitches"]) for r in spared}),
            "spared_bar_spans": sorted({int(r["bars"][1]) - int(r["bars"][0]) + 1 for r in spared})}


def _semitone_lag(heads: list[Note], index: int, grid: HarmonicGrid) -> int | None:
    """How far from a chromatic note its LICIT semitone partner sits in the line, in note
    steps, or None when there is none within `_NEIGHBOUR_LAG`.

    The checker's figural warrant (`piece_checker_chromatic._steps_to_licit`) reads lag 1
    ONLY -- the immediately adjacent note. A lag of 2 or more means the resolution IS there
    and the ALTERNATION hid it: a chromatic note that trades beats with a pedal or a see-saw
    partner is never adjacent to the tone it steps into."""
    pitch: int = heads[index].pitch
    for lag in range(1, _NEIGHBOUR_LAG + 1):
        for j in (index - lag, index + lag):
            if not 0 <= j < len(heads) or abs(heads[j].pitch - pitch) != 1:
                continue
            if pitch_is_licit(pitch=heads[j].pitch, slot=slot_at(grid=grid, onset=heads[j].onset)):
                return lag
    return None


def _neighbour_region_licenses(part: Part, keys: dict[int, str], bar: int, pitch: int) -> bool:
    """Whether a nearby key REGION would make this pitch diatonic. The M1 region boundaries
    are READER-set and carry +-1 to 3 bars of doubt (cello_prelude.md S2.3), so a chromatic on
    the wrong side of one is a boundary artefact, not Bach writing outside his key."""
    own: str = keys[bar]
    for other in range(max(part.bar_lo, bar - _REGION_DOUBT_BARS),
                       min(part.bar_hi, bar + _REGION_DOUBT_BARS) + 1):
        if keys[other] != own and pitch % _PCS in natural_scale_pcs(key=keys[other]):  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
            return True
    return False


def _chromatic_rows(part: Part, heads: list[Note], grid: HarmonicGrid, alt_grid: HarmonicGrid,
                    keys: dict[int, str], faults: list[PieceFault]) -> list[dict]:
    """Why each `unwarranted_chromatic` fired: which chord tone the pitch would have been
    under a richer quality, whether the hand table's OWN alternative root licenses it, whether
    a neighbouring key region does, and how far its semitone resolution sits in the line."""
    index: dict[Fraction, int] = {n.onset: i for i, n in enumerate(heads)}
    rows: list[dict] = []
    for f in faults:
        if f.kind != "unwarranted_chromatic":
            continue
        i: int = index[f.onset]
        note: Note = heads[i]
        slot: HarmonicSlot = slot_at(grid=grid, onset=note.onset)
        scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
        above: int = (note.pitch - slot.root_pc) % _PCS  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
        bar: int = bar_and_beat(onset=note.onset, metre=part.metre)[0]
        rows.append({
            "where": at(onset=note.onset, metre=part.metre), "pitch": pitch_name(note.pitch),
            "slot": f"{slot.numeral} of {slot.local_key}", "semitones_above_root": above,
            "is_minor_third_of_root": above == _MINOR_THIRD,
            "is_major_third_of_root": above == _MAJOR_THIRD,
            "is_minor_seventh_of_root": above == _MINOR_SEVENTH,
            "is_raised_6th_of_a_minor_key": (
                parse_key_string(key=slot.local_key)[1] == "minor"
                and note.pitch % _PCS == (scale[_SUBMEDIANT_DEGREE - 1] + 1) % _PCS),  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
            "hand_alternative_root_licenses_it": pitch_is_licit(
                pitch=note.pitch, slot=slot_at(grid=alt_grid, onset=note.onset)),
            "a_neighbouring_key_region_licenses_it": _neighbour_region_licenses(
                part, keys, bar, note.pitch),
            "duration": str(note.duration),
            "over_figural_cap": note.duration > FIGURAL_CHROMATIC_MAX_DURATION,
            "licit_semitone_partner_lag": _semitone_lag(heads, i, grid)})
    return rows


def _chromatic_summary(rows: list[dict]) -> dict:
    """The chromatic faults folded into the causes a design can act on."""
    lags: Counter = Counter(str(r["licit_semitone_partner_lag"]) for r in rows)
    above: Counter = Counter(int(r["semitones_above_root"]) for r in rows)
    return {"faults": len(rows),
            "semitones_above_the_hand_root": {str(k): above[k] for k in sorted(above)},
            "would_be_licit_as_the_minor_third_of_the_hand_root":
                sum(1 for r in rows if r["is_minor_third_of_root"]),
            "would_be_licit_as_the_major_third_of_the_hand_root":
                sum(1 for r in rows if r["is_major_third_of_root"]),
            "would_be_licit_as_the_minor_seventh_of_the_hand_root":
                sum(1 for r in rows if r["is_minor_seventh_of_root"]),
            "raised_6th_of_a_minor_key": sum(1 for r in rows if r["is_raised_6th_of_a_minor_key"]),
            "the_hand_alternative_root_licenses_it":
                sum(1 for r in rows if r["hand_alternative_root_licenses_it"]),
            "a_neighbouring_key_region_licenses_it":
                sum(1 for r in rows if r["a_neighbouring_key_region_licenses_it"]),
            "over_the_figural_duration_cap": sum(1 for r in rows if r["over_figural_cap"]),
            "licit_semitone_partner_lag": {k: lags[k] for k in sorted(lags)},
            "resolution_present_but_not_adjacent":
                sum(1 for r in rows if r["licit_semitone_partner_lag"] not in (None, 1))}


def _exempted_row(part: Part, heads: list[Note], grid: HarmonicGrid,
                  cadences: tuple[Fraction, ...]) -> dict:
    """What the two MONOPHONIC-EXEMPT checks would have asserted, had they run.

    `chord_not_stated` and `check_rooted_arrivals` are scoped out of every slot here (findings
    0329 / 0320), so the engine's harmonic plan is unfalsifiable on one line. This measures the
    substance of each rule directly on Bach so the design knows what a single-line version could
    claim: does the slot's HAND root sound anywhere in it, and is the note sounding at a cadence
    onset the root? Full chord membership is M-A's census, not this tool's."""
    unstated: list[int] = []
    for slot in grid.slots:
        sounding = [n for n in heads if n.onset < slot.end and n.onset + n.duration > slot.start]  # lawcheck: L028 onset + duration, both TIME, one unit
        if slot.root_pc not in {n.pitch % _PCS for n in sounding}:  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
            unstated.append(bar_and_beat(onset=slot.start, metre=part.metre)[0])
    inverted: list[int] = []
    for onset in cadences:
        at_onset = [n for n in heads if n.onset <= onset < n.onset + n.duration]  # lawcheck: L028 onset + duration, both TIME, one unit
        slot = slot_at(grid=grid, onset=onset)
        if at_onset and min(at_onset, key=lambda n: n.pitch).pitch % _PCS != slot.root_pc:  # lawcheck: L028 pitch-class wrap -- an identity, not a clock
            inverted.append(bar_and_beat(onset=onset, metre=part.metre)[0])
    return {"slots": len(grid.slots), "slots_exempt_as_monophonic": len(grid.slots),
            "slots_whose_hand_root_never_sounds": len(unstated), "those_bars": sorted(set(unstated)),
            "cadence_onsets": len(cadences),
            "cadence_onsets_not_on_the_root": len(inverted), "those_cadence_bars": sorted(set(inverted))}


def _verdict_row(faults: list[PieceFault]) -> dict:
    """The E010 verdict: a piece the checker reports ANY error on is not fit for audition."""
    errors: list[PieceFault] = error_faults(faults=faults)
    return {"faults": len(faults), "errors": len(errors), "warnings": len(faults) - len(errors),
            "audition_fit_E010": not errors}


def _run_rows(part: Part, notes: list[Note], spans: list[PieceSpan], cadences: tuple[Fraction, ...],
              keys: dict[int, str], end: Fraction, low: int, high: int,
              open_strings: frozenset[int]) -> dict:
    """`check_piece` over the line once per plan variant, with the engine cello's range, body and
    open strings -- the arguments the driver hands it for a composed cello line."""
    out: dict = {}
    for variant in _VARIANTS:
        grid = None if variant == "no_grid" else _grid(part, keys, end, variant)
        faults = check_piece(
            notes=notes, metre=part.metre, spans=spans, voice_ranges={_VOICE: (low, high)},
            harmonic_grid=grid, voice_bodies={_VOICE: _BODY}, cadence_onsets=cadences,
            open_strings={_VOICE: open_strings})
        for f in faults:
            assert f.kind in _all_kinds(), f"{part.label}: unknown fault kind {f.kind!r}"
        chromatic = ([] if grid is None else _chromatic_rows(
            part, voice_lines(notes=notes)[_VOICE], grid,
            _grid(part, keys, end, variant, alternatives=True), keys, faults))
        out[variant] = {"slots": 0 if grid is None else len(grid.slots),
                        "verdict": _verdict_row(faults), "by_kind": _kind_rows(faults, part),
                        "silent_kinds": [k for k in _all_kinds() if not any(f.kind == k for f in faults)],
                        "chromatic_diagnosis": _chromatic_summary(chromatic),
                        "chromatic_faults": chromatic,
                        "faults": [f for f in _fault_rows(faults, part)
                                   if f["kind"] != "unwarranted_chromatic"]}
    return out


def _plan_row(part: Part, grid: HarmonicGrid, spans: list[PieceSpan],
              cadences: tuple[Fraction, ...], keys: dict[int, str]) -> dict:
    """What had to be CONSTRUCTED to drive the checker at all."""
    return {"hand_root_changes": len(_HAND_ROOTS[part.number]),
            "slots": len(grid.slots),
            "slots_cut_by_a_key_region": len(grid.slots) - len(_HAND_ROOTS[part.number]),
            "key_regions": sorted({keys[b] for b in keys}),
            "spans": len(spans),
            "cadence_spans": sum(1 for s in spans if s.name.startswith(PIECE_CADENCE_SPAN_PREFIX)),
            "cadence_onsets": len(cadences),
            "constructed": ["chord_pcs (the hand table reads no quality)",
                            "raised_natural_pcs (derived from chord_pcs)",
                            "numeral and function (report text only)",
                            "spans from the M1 phases", "cadence onsets from the M1 graded cadences"],
            "hand": ["root_pc (the hand root grid)", "local_key (the M1 key regions)"]}


def _family_row(runs: dict[str, dict]) -> dict:
    """Pooled over the three preludes, under the primary variant: which kinds fire at all."""
    fired: Counter = Counter()
    errors: Counter = Counter()
    for number in _FAMILY:
        by_kind = runs[number][_PRIMARY_VARIANT]["by_kind"]
        for kind, row in by_kind.items():
            fired[kind] += int(row["faults"])
            if "error" in row["severity"]:
                errors[kind] += int(row["faults"])
    return {"variant": _PRIMARY_VARIANT,
            "kinds_that_fire_on_bach": {k: fired[k] for k in sorted(fired)},
            "kinds_that_fire_as_ERRORS": {k: errors[k] for k in sorted(errors)},
            "kinds_silent_on_bach": [k for k in _all_kinds() if k not in fired],
            "preludes_unfit_for_audition_E010": sorted(
                f"BWV {n}" for n in _FAMILY
                if not runs[n][_PRIMARY_VARIANT]["verdict"]["audition_fit_E010"])}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, required=True)
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = {n: _select(conn, n) for n in _FAMILY}
    docs = {"chains": _load_yaml(_CHAINS), "arc": _load_yaml(_ARC)}
    _check_inputs(docs, stamp, ids)
    reach = load_instrument_reach(_CELLO)
    low, high = reach.actuators[0].lo, reach.actuators[0].hi
    geometry = reach.actuators[0].geometry
    assert geometry is not None, f"{_CELLO}: the cello's actuator declares no `reach.strings` -- fix the YAML"
    open_strings: frozenset[int] = frozenset(midi for _name, midi in geometry.strings)

    parts: dict[str, dict] = {}
    runs: dict[str, dict] = {}
    for number in _FAMILY:
        part = _part(number, ids[number], docs["arc"])
        arc_part = docs["arc"]["parts"][part.label]
        rows = load_movement(conn, ids[number]).rows
        notes = _merged_line(rows)
        heads = voice_lines(notes=notes)[_VOICE]
        end: Fraction = max(n.onset + n.duration for n in notes)  # lawcheck: L028 onset + duration, both TIME, one unit
        keys = _keys_by_bar(part, arc_part)
        spans = _spans(part, arc_part, end)
        cadences = _cadence_onsets(part, arc_part)
        margin = _repeat_margin_rows(part, heads, open_strings)
        runs[number] = _run_rows(part, notes, spans, cadences, keys, end, low, high, open_strings)
        parts[number] = {
            "movement": part.movement, "metre": f"{part.metre[0]}/{part.metre[1]}",
            "bars": part.bars, "home_key": _engine_key(str(arc_part["regions"][0]["key"])),
            "input_reduction": _reduction_row(part, rows, notes),
            "literal_runs": _repeat_margin_summary(margin),
            "literal_run_detail": margin,
            "what_the_monophonic_exemptions_hide": _exempted_row(
                part, heads, _grid(part, keys, end, _PRIMARY_VARIANT), cadences),
            "plan": _plan_row(part, _grid(part, keys, end, _PRIMARY_VARIANT), spans, cadences, keys),
            "variants": runs[number]}
    conn.close()

    doc = {"meta": {"measure": "M-I checker calibration: the engine's piece checker over Bach's three "
                               "solo-cello prelude lines",
                    "tool": "tools/mine_cello_prelude_checkcal.py",
                    "slice": {"catalog": _CATALOG, "numbers": list(_FAMILY), "ordinal": _ORDINAL,
                              "preferred": 1, "query": _SELECT_SQL},
                    "movement_ids": {f"BWV {n}": i for n, i in ids.items()}, "corpus": stamp,
                    "interpret_version": INTERPRET_VERSION,
                    "inputs": {"chains": {"path": _CHAINS.relative_to(_REPO).as_posix(),
                                          "sha256": _sha256(_CHAINS), "stamp": "asserted equal"},
                               "arc": {"path": _ARC.relative_to(_REPO).as_posix(),
                                       "sha256": _sha256(_ARC), "stamp": "asserted equal"},
                               "cello": {"path": _CELLO.relative_to(_REPO).as_posix(),
                                         "sha256": _sha256(_CELLO), "range": [low, high],
                                         "open_strings": sorted(open_strings)},
                               "hand_roots": "tools/mine_cello_prelude_chains.py::_HAND_ROOTS "
                                             "(imported, never copied)"},
                    "parameters": {"variants": list(_VARIANTS), "primary_variant": _PRIMARY_VARIANT,
                                   "voice": _VOICE, "voice_body": _BODY,
                                   "graded_cadence_grades": sorted(_GRADED)}},
           "checker_surface": _surface_rows(),
           "not_runnable_on_one_voice": _unreachable_rows(),
           "family": _family_row(runs),
           "parts": {f"BWV {n}": parts[n] for n in _FAMILY}}
    _OUT.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=140,
                                             allow_unicode=False), encoding="utf-8")
    for number in _FAMILY:
        verdict = runs[number][_PRIMARY_VARIANT]["verdict"]
        kinds = ", ".join(sorted(runs[number][_PRIMARY_VARIANT]["by_kind"])) or "none"
        sys.stdout.write(f"BWV {number}: {verdict['errors']} errors, {verdict['warnings']} warnings "
                         f"({_PRIMARY_VARIANT}); kinds: {kinds}\n")
    sys.stdout.write(f"wrote {_OUT}\n")
    return 0


_HEADER: str = (
    "# CHECKER CALIBRATION on Bach's three solo-cello prelude lines (M-I).\n"
    "# Measured by tools/mine_cello_prelude_checkcal.py: the engine's own checker.check_piece run over\n"
    "# BWV 1007/1, 1008/1 and 1009/1 read as ONE line each, with the HAND root grid\n"
    "# (mine_cello_prelude_chains.py::_HAND_ROOTS) and the M1 key regions (arc.yaml) supplied as the plan.\n"
    "# Every kind under `family.kinds_that_fire_on_bach` is a rule the engine would use to refuse a\n"
    "# correct cello prelude. `not_runnable_on_one_voice` is the checker gap the design must fill.\n"
    "# The root grid is [HAND]; chord_pcs, numerals, spans and cadence onsets are CONSTRUCTED (see the\n"
    "# tool docstring and each part's `plan.constructed`). Bars 1-based.\n"
    "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_checkcal.py --db <main>\\corpus\\canonical.db\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
