# lawcheck: M008 measurement tool, one function per statistic
r"""Measure WHAT THE FIGURE DOES FROM TILE TO TILE in Bach's solo-cello preludes (M-B, M-C, M-D).

    .venv\Scripts\python.exe tools\mine_cello_prelude_shape.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/shape.yaml. A measurement, never a gate: exit code 0.
Design gap served: cello_prelude.md S5 decision (c), the line realiser -- "which figure next" is today
not predictable, and its majority outcome is the bare class NEW SHAPE.

WHAT IS MEASURED.
  M-B HOW NEW A NEW SHAPE IS. For every adjacent tile pair, what the second tile KEEPS of the first:
      the CONTOUR (two readings -- the contour id of figures.yaml, which is rhythm + onset grid + chord
      sizes + the sign string, and the bare sign STRING alone), the COARSE FAMILY (leaping / stepwise /
      mixed / held), and the SLOT-TO-CHORD-MEMBER MAP; and whether the tile RETURNS to the tile two back
      (the period-2 alternation of BWV 1009 bars 47-56). Each is broken down by harmonic context and by
      the bar line, and summed into a GRADED DISTANCE so a design can draw "how far to move".
  M-C TILE PATTERNS INSIDE THE BAR. Every bar's tiles as a pattern string over its own tiles (BWV 1007
      half-bar pairs AA / AA' / AB; BWV 1008 and 1009 beat triples AAA / AA'A'' / ABA / ABB' / ABC),
      split by what the bar line carries (a hand-root change, a bass pedal, neither), by phase type, by
      whether the bar changes root INSIDE itself, and by chain membership.
  M-D TILE SEAM INTERVALS. For every tile boundary the signed semitone interval from the last note of
      the tile to the first note of the next, whether the landing note is the new tile's lowest note,
      and whether the seam continues the direction the leaving tile was moving; per prelude, at bar
      lines against inside the bar, and per harmonic context. A tile id excludes its seam, so this is
      the one thing a generator must supply to join two tiles.

POPULATION. The family ruled 2026-09-17 (cello_prelude.md S6 R1): the preferred movement 1 of BWV 1007,
1008 and 1009, selected by catalogue query (figures' `resolve_slice`), never by a hard-coded id. Each is
one metre segment (asserted). n = 3 PRELUDES: several devices below occur once or twice, and the rows
say so.

THE HARMONIC AUTHORITY IS THE HAND ROOT GRID. The M2 chord reader is 0.63 strict / 0.67 on roots on hard
core bars (cello_prelude.md S0, S7), so its quality and seventh counts are not design-grade. Every chord
fact here comes from `_HAND_ROOTS` in `tools/mine_cello_prelude_chains.py`, IMPORTED (never copied) and
asserted equal to what `chains.yaml` published, through the census tool's own `validate_hand_grid`. The
reader's grid is not read at all; succession.yaml's transition counts, which rest on its own tiling and
not on its chords, are read only to be asserted equal to the transitions rebuilt here.

INPUTS -- REUSED, never re-derived (A007); each asserted to carry this DB's corpus stamp and movement ids:
  * TILES: figures' `load_sections` / `make_tiles` / `id_map` / `contour_key` through succession's
    `tiles_of`, which asserts the rebuilt tile list equal to figures.yaml's `tiles_list` row for row.
    BWV 1008 has NO unit there (figures tiled it by the bar); succession tiles it by the notated BEAT
    with figures' own functions, and this tool takes that same tiling, so the three preludes are tiled
    half bar (1007, 8 sixteenths), beat (1008, 4 sixteenths), beat (1009, 4 sixteenths).
  * TRANSITION CLASS: succession's `transition_of` -- EXACT REPEAT (one exact id; the id is
    transposition-invariant), REFIT (one shape id, different exact ids), NEW SHAPE (different shape ids).
    The per-prelude counts are asserted equal to succession.yaml's published `transitions`.
  * COARSE FAMILY: figures' `_FAMILY_OF` through succession's `family_of` (arpeggio and alternation are
    one LEAPING family: the engine's boundary cuts through these broken-chord figures bar by bar).
  * CHORD MEMBERS: the census tool's `_MEMBER_OF_INTERVAL` and `_interval` -- the interval above the
    hand root as root / third / fifth / seventh / ninth / fourth / sixth. census.yaml is read for each
    span's weighted member census and quality, so a tile's map can be read beside what actually sounds.
  * HAND SPANS: chains' `_HAND_ROOTS`, `_time` and `_part`; a span runs from its hand root change to the
    next, the last to the part's end. The span list is asserted equal to census.yaml's published rows.
  * PHASES and PEDALS: chains.yaml's published `phase_types` bar ranges and its `hand_two_chord_bars`;
    arc.yaml's BASS pedals.

METHOD.
  * A TILE'S ROOT is the hand span covering the most of the tile, ties to the earlier span. Tiles
    straddling two hand spans are counted and listed, and take the covering span's root throughout.
  * HARMONIC CONTEXT of a pair, exclusive: SAME ROOT; ROOT CHANGE OVER A HELD BASS (the two tiles'
    lowest pitches are one pitch -- succession's tile-level pedal clause, which its hand check scored
    23/24 against arc.yaml's bar-level pedals at 20/24); else ROOT CHANGE, BASS MOVES. arc.yaml's
    bass-pedal bars are carried beside it as a sensitivity.
  * SLOT-TO-CHORD-MEMBER MAP of a tile: per onset (a SLOT is one onset of the tile, figures' reading),
    the member its TOP note makes above the tile's own hand root. Two tiles keep the map when they have
    the same number of onsets and every slot's member is equal -- so under a root change a kept map IS
    the figure transposed onto the new chord functionally.
  * GRADED DISTANCE between two tiles, defined only where they have the SAME onset count:
        distance = (slots whose chord-member role changes) + (interval positions whose PROFILE token
                    changes), the profile being figures' sign x (repeat / step <= 2 st / leap).
    So a tile of k onsets has k + (k - 1) places to differ and the distance runs 0 .. 2k - 1. A pair of
    different onset counts gets no distance and is counted apart, with both counts. RHYTHM CHANGED (the
    onset grid or the clipped IOIs differ) is carried as its own flag, never folded into the distance:
    a pair can be at distance 0 and still be a new shape, because the shape id reads rhythm too.
  * A RETURN TO THE TILE TWO BACK: the second tile of the pair against the tile before the first, at
    three strengths (exact id, shape id, contour id).
  * BAR PATTERN: the bar's tiles lettered by first appearance of the SHAPE id (A, B, C ...) and primed
    by first appearance of the EXACT id inside that letter (A, A', A''). So AAA is three identical
    tiles, AA'A'' one shape three seatings, ABA a period-2 alternation inside the bar, ABC three shapes.
    The labelling is general: no pattern is forced into a named class.
  * THE BAR LINE carries, exclusively: a PEDAL (one arc.yaml bass pedal covers the bar and the bar
    before it), else a CHORD CHANGE (the hand root of the bar's first tile differs from that of the
    previous bar's last tile), else NEITHER. The 2 x 2 cross-tabulation is published beside it, so the
    two overlapping facts are both readable. The part's first bar has no bar line.
  * SEAM: the signed semitone interval from the LAST onset's top note of one tile to the FIRST onset's
    top note of the next (top to top, figures' reading of a melodic interval). The LANDING NOTE is that
    first top note; a multi-stop onset contributes its highest note and those onsets are counted apart.
    CONTINUES DIRECTION: the seam's sign equals the sign of the leaving tile's last interior interval.
    The interior intervals of every tile are published as the baseline the seam is read against.
  * A SILENT TILE (the held final chord's tail) has no seam and no distance; every such tile is counted.

  M-E THE TILES AS A LINE DRAWS THEM (cello_prelude.md S8.14). Every tile as a TEMPLATE: its onsets in the
      part's currency from the tile's start; each onset's TOP note as a DIATONIC step above the tile's hand
      root in the bar's local key (arc.yaml's regions, as chains reads them), counted from the root's step at
      the octave at or below the tile's lowest note -- so the lowest note sits 0-6 steps up and a template
      seats on any root of any key; each note's ALTERATION against the key's natural scale (+1: a semitone
      above its step; every non-scale pitch class of a major or natural-minor scale is one), which carries a
      chord's own accidental (an applied dominant's raised third) and a chromatic inflection alike; the
      phase type of its bar and whether it opens the bar. A silent tile is a template with no onsets. The
      MOVES: every pair's transition by its harmonic context and by whether it crosses a bar line. The
      SEAMS: every seam's signed size by harmonic context.

VALIDATION. `_HAND_PAIRS` holds tile pairs read from a note dump of the DB before this tool first ran:
the seam in semitones, whether the landing note is the new tile's lowest, the new tile's coarse family,
whether the bare contour string is kept, the bar line, the hand root motion and whether the bass is
held -- each scored against the tool with both tiles' notes printed beside it. A field left None is not
scored. The transition counts are scored against succession.yaml, the hand grid against chains.yaml,
and every input's corpus stamp against the DB.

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

import mine_cello_prelude_census as CEN
import mine_cello_prelude_chains as CH
import mine_cello_prelude_figures as FIG
import mine_cello_prelude_succession as SUC
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION
from corpus.tools.canonical.decorate_music import name_to_pc
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "shape.yaml"
_INPUTS: dict[str, Path] = {"figures": _DATA / "figures.yaml", "succession": _DATA / "succession.yaml",
                            "chains": _DATA / "chains.yaml", "census": _DATA / "census.yaml",
                            "arc": _DATA / "arc.yaml", "implied_harmony": _DATA / "implied_harmony.yaml"}
_HEADER: str = ("# Cello-prelude round 3 -- M-B (how new a new shape is), M-C (tile patterns inside the bar),\n"
                "# M-D (tile seam intervals). Generated by tools/mine_cello_prelude_shape.py; do not hand-edit.\n"
                "# Method: the tool's docstring. The harmonic authority is the HAND root grid, never the reader.\n"
                "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_shape.py --db <main>\\corpus\\canonical.db\n")

_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_OCTAVE: int = 12
_ROUND: int = 3
_BASS: str = "bass"
_SAME_ROOT: str = "same_root"
_HELD: str = "root_change_bass_held"
_MOVES: str = "root_change_bass_moves"
_CONTEXTS: tuple[str, ...] = (_SAME_ROOT, _HELD, _MOVES)
_TRANSITIONS: tuple[str, ...] = ("exact_repeat", "refit", "new_shape")
_DIATONIC_STEPS: int = 7
_CONTEXTS: tuple[str, ...] = (_SAME_ROOT, _HELD, _MOVES)
_BAR_LINE_KINDS: tuple[str, ...] = ("pedal", "chord_change", "neither")
_LETTERS: str = "ABCDEFGHIJ"
_PRIME: str = "'"
_PROFILE_NAMES: dict[int, str] = {0: "repeat", 1: "step", 2: "leap"}   # figures' profile sizes
_PERIOD_2_BARS: dict[str, tuple[int, int]] = {"1009": (47, 56)}   # the doc's named alternation passage


# ----------------------------------------------------------------------------------------------
# HAND READINGS (read from a note dump of the DB before this tool first ran; both tiles are printed).
# ----------------------------------------------------------------------------------------------

# (work, tile A position 'bar:beat', seam semitones top-to-top, landing note is B's lowest, B's coarse
#  family, the bare contour STRING is kept, B starts a bar, hand root motion 'same' or 'change', the bass
#  is held across the seam, what was read). None = not scored.
_HAND_PAIRS: tuple[tuple[str, str, int | None, bool | None, str | None, bool | None, bool, str, bool, str], ...] = (
    ("1007", "1:1", -7, True, "leaping", True, False, "same", True,
     "G2 D3 B3 A3 B3 D3 B3 D3 -> the same again; D3(50) to G2(43)"),
    ("1007", "1:3", -7, True, "leaping", True, True, "change", True,
     "G2 D3 B3 A3 B3 D3 B3 D3 -> G2 E3 C4 B3 C4 E3 C4 E3; G -> C over the re-struck G2"),
    ("1007", "2:3", -9, True, "leaping", True, True, "change", True,
     "G2 E3 C4 B3 C4 E3 C4 E3 -> G2 F#3 C4 B3 C4 F#3 C4 F#3; C -> D (rootless) over G2, E3(52) to G2(43)"),
    ("1007", "4:3", -11, True, "mixed", False, True, "change", True,
     "G2 G3 B3 A3 B3 G3 B3 F#3 -> G2 E3 B3 A3 B3 G3 F#3 G3; G -> E over G2, F#3(54) to G2(43)"),
    ("1007", "5:1", -3, False, "mixed", False, False, "same", False,
     "G2 E3 B3 A3 B3 G3 F#3 G3 -> E3 G3 F#3 G3 B2 D3 C#3 B2; G3(55) to E3(52), B2 is the lower note"),
    ("1007", "6:3", -1, True, "mixed", False, True, "change", False,
     "C#3 G3 A3 G3 A3 G3 A3 G3 -> F#3 A3 D4 C#4 D4 A3 G3 A3; A7 -> D, G3(55) to F#3(54)"),
    ("1007", "14:3", -1, True, "stepwise", False, True, "change", False,
     "G3 F#3 E3 D3 C3 B2 A2 G2 -> F#2 C3 D3 C3 D3 C3 D3 C3; the scale's G2(43) to F#2(42)"),
    ("1007", "17:3", -5, True, "leaping", True, True, "change", True,
     "G2 C3 E3 D3 E3 C3 E3 C3 -> G2 F#3 C4 B3 C4 F#3 C4 F#3; C -> D over G2, C3(48) to G2(43)"),
    ("1007", "39:1", 8, False, "leaping", True, False, "same", True,
     "G4 B3 D3 B3 G4 B3 G4 B3 twice; B3(59) up to G4(67), and D3 is the tile's lowest note"),
    ("1007", "39:3", 8, False, "leaping", True, True, "change", True,
     "G4 B3 D3 B3 G4 B3 G4 B3 -> G4 A3 D3 A3 G4 A3 G4 A3; G -> D over the D3 pedal"),
    ("1007", "41:3", 7, False, "held", False, True, "change", False,
     "F#4 C4 D3 C4 F#4 C4 F#4 C4 -> the final chord G2+B3+G4; C4(60) to the chord's top G4(67)"),
    ("1008", "1:1", 4, True, "held", False, False, "same", False,
     "D3 F3 -> A3 alone; F3(53) to A3(57), the only note of its tile"),
    ("1008", "2:3", -1, True, "leaping", False, True, "same", False,
     "A3 G3 F3 -> E3 G3 A#3 C#4; F3(53) to E3(52), still the A chord"),
    ("1008", "4:3", 1, True, "leaping", False, True, "change", False,
     "A#2 A2 -> A#2 D3 F3 A3; A2(45) to A#2(46), D -> Bb"),
    ("1009", "1:2", -2, False, "leaping", False, False, "same", False,
     "G3 F3 E3 D3 -> C3 G2 E2 G2; D3(50) to C3(48), and E2 is the tile's lowest note"),
    ("1009", "9:3", -7, False, "stepwise", False, True, "change", False,
     "G3 B3 F#3 B3 -> E3 D3 E3 F#3; B3(59) to E3(52), D3 is the lower note"),
    ("1009", "47:1", -17, True, "leaping", True, False, "same", True,
     "G2 C4 D4 C4 -> G2 B3 D4 B3; C4(60) down to G2(43), both UUD over the G2 pedal"),
    ("1009", "47:3", -14, True, "leaping", True, True, "change", True,
     "G2 A3 D4 A3 -> G2 B3 D4 B3; A3(57) to G2(43), D -> G over the G2 pedal"),
    ("1009", "48:3", -16, True, "stepwise", True, True, "change", True,
     "G2 B3 D4 B3 -> G2 B3 C4 B3; B3(59) to G2(43), G -> C over the G2 pedal, contour UUD kept"),
    ("1009", "50:3", -14, True, "stepwise", True, True, "change", True,
     "G2 A3 C4 A3 -> G2 A3 B3 A3; A3(57) to G2(43), F -> B over the G2 pedal, contour UUD kept"),
    ("1009", "52:1", -12, True, "leaping", True, False, "same", True,
     "G2 G3 B3 G3 -> G2 G3 E4 G3; G3(55) to G2(43), the same E chord re-voiced upward"),
)

# BAR PATTERNS read by eye from the same note dump, applying the shape rule (same onset grid, same
# clipped IOIs, same chord sizes, same profile tokens = one shape) and the exact rule (same intervals
# too). Unlike the seam figures these are INTERPRETIVE: a mis-read profile gives the wrong letter.
# (work, bar, hand pattern, what was read).
_HAND_BARS: tuple[tuple[str, int, str, str], ...] = (
    ("1007", 1, "AA", "G2 D3 B3 A3 B3 D3 B3 D3 twice: identical"),
    ("1007", 4, "AA'", "G2 G3 B3 A3 B3 G3 B3 G3 | G2 G3 B3 A3 B3 G3 B3 F#3: the last note moves a step, "
                       "so the profile tokens hold and only the exact id changes"),
    ("1007", 5, "AB", "G2 E3 B3 A3 B3 G3 F#3 G3 (+2+2-1+1-2-1+1) | E3 G3 F#3 G3 B2 D3 C#3 B2 (+2-1+1-2+2-1-1)"),
    ("1007", 16, "AA", "G2 B2 F3 E3 F3 B2 F3 B2 twice"),
    ("1007", 29, "AB", "D2 C4 B3 A3 G3 F#3 E3 (SEVEN onsets) | D3 C4 B3 A3 G3 F#3 E3 D3 (eight): the "
                       "onset grids differ, so the shapes cannot be equal"),
    ("1007", 39, "AA", "G4 B3 D3 B3 G4 B3 G4 B3 twice, over the D3 pedal"),
    ("1008", 1, "ABC", "D3 F3 (two onsets) | A3 (one) | F3 E3 D3 (three)"),
    ("1008", 5, "ABC", "A#2 D3 F3 A3 | D4 C4 | A#3 A3 G3 F3: four onsets, two, four with another profile"),
    ("1009", 1, "ABC", "C4 B3 A3 (three onsets) | G3 F3 E3 D3 (-1-1-1) | C3 G2 E2 G2 (-2-2+2)"),
    ("1009", 4, "ABB", "E3 F3 E3 D3 (+1-1-1) | C3 D3 E3 F3 (+2+2+1) | G3 A3 B3 C4 (+2+2+1): beats 2 and 3 "
                       "are the same tile transposed, and the exact id is transposition-invariant"),
    ("1009", 47, "ABB'", "G2 C4 D4 C4 (+2+1-1) | G2 B3 D4 B3 (+2+2-2) | G2 A3 D4 A3 (+2+2-2): beat 1 steps "
                         "where beats 2 and 3 leap, and beat 3 re-seats beat 2"),
    ("1009", 48, "AA'A", "G2 B3 D4 B3 | G2 B3 G4 B3 | G2 B3 D4 B3: one shape, the middle tile re-seated, "
                         "the third identical to the first"),
    ("1009", 50, "AA'A", "G2 A3 C4 A3 | G2 A3 F4 A3 | G2 A3 C4 A3: the same period-2 bar a fifth down"),
)


# ----------------------------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class HandSpan:
    """One hand-read chord span: from its hand root change to the next."""
    index: int
    where: str
    bar: int
    start: Fraction
    end: Fraction
    root: int
    root_name: str
    alternative: str | None


@dataclass(frozen=True)
class Prelude:
    """One prelude: its tiles, their ids, the hand spans under them and the published context."""
    number: str
    label: str
    movement: int
    section: FIG.Section
    part: CH.Part
    tiles: tuple[FIG.Tile, ...]
    exact_ids: tuple[int, ...]
    shape_ids: tuple[int, ...]
    contour_ids: tuple[int, ...]
    tile_source: str
    spans: tuple[HandSpan, ...]
    span_of_tile: tuple[int, ...]
    straddling: tuple[int, ...]
    pedal_bars: frozenset[int]
    pedal_lines: frozenset[int]
    phase_of_bar: dict[int, str]
    chain_bars: frozenset[int]
    in_bar_change: frozenset[int]
    census_rows: dict[str, dict]

    @property
    def tiles_per_bar(self) -> int:
        count = self.section.bar_len / self.tiles[0].length  # lawcheck: L028 bar length over tile length, tiles per bar
        assert count.denominator == 1, f"{self.label}: the tile length does not divide the bar"
        return int(count)

    def root_of(self, index: int) -> int:
        return self.spans[self.span_of_tile[index]].root

    def pos(self, index: int) -> str:
        return FIG.tile_pos(self.section, self.tiles, index)


@dataclass(frozen=True)
class Pair:
    """Two adjacent tiles: what the second keeps of the first, and how it joins on."""
    index: int
    a: FIG.Tile
    b: FIG.Tile
    at: str
    transition: str
    context: str
    bar_line: bool
    arc_pedal_line: bool
    root_a: int
    root_b: int
    family_a: str
    family_b: str
    family_kept: bool
    contour_id_kept: bool
    contour_string_kept: bool
    members_a: tuple[str, ...]
    members_b: tuple[str, ...]
    map_kept: bool | None
    role_changes: int | None
    profile_changes: int | None
    distance: int | None
    rhythm_changed: bool
    onsets_changed: bool
    returns_exact: bool
    returns_shape: bool
    returns_contour: bool
    seam: int | None
    landing_is_lowest: bool | None
    landing_is_highest: bool | None
    landing_multi_stop: bool
    continues_direction: bool | None
    phase: str


def _load_yaml(name: str) -> dict:
    path = _INPUTS[name]
    assert path.is_file(), (f"{path} is missing. It is an input of this measurement: run its own tool "
                            f"(tools\\mine_cello_prelude_*.py) on this DB first.")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and "meta" in doc, f"{path}: not a cello-prelude measurement (no meta block)"
    return doc


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every input measured on THIS corpus generation, and naming THESE movements."""
    for name, doc in docs.items():
        assert doc["meta"]["corpus"] == stamp, (
            f"{_INPUTS[name]} was measured on another corpus generation ({doc['meta']['corpus']}) than this "
            f"DB ({stamp}); re-run its tool on this DB first")
    for number, movement in ids.items():
        for name, key in (("figures", number), ("succession", number), ("census", number),
                          ("chains", f"BWV {number}"), ("arc", f"BWV {number}")):
            got = docs[name]["meta"]["movement_ids"].get(key)
            assert got == movement, f"{_INPUTS[name]}: BWV {number} is movement {got}, this DB says {movement}"


def _phase_of_bar(part: CH.Part, block: dict) -> dict[int, str]:
    """chains.yaml's published phase-type bar ranges, expanded bar by bar."""
    out: dict[int, str] = {}
    for kind in CH._PHASE_TYPES:
        for text in block["phase_types"][kind]:
            lo, _sep, hi = str(text).partition("-")
            for bar in range(int(lo), int(hi or lo) + 1):
                assert bar not in out, f"{part.label}: chains.yaml phase ranges overlap at bar {bar}"
                out[bar] = kind
    missing = [b for b in range(part.bar_lo, part.bar_hi + 1) if b not in out]
    assert not missing, f"{part.label}: chains.yaml phase ranges leave bars {missing[:5]} untyped"
    return out


def _pedal_bars(arc_part: dict) -> frozenset[int]:
    """Every bar covered by an arc.yaml BASS pedal."""
    return frozenset(bar for q in arc_part["pedals"] if q["position"] == _BASS
                     for bar in range(int(q["bars"][0]), int(q["bars"][1]) + 1))


def _pedal_lines(arc_part: dict) -> frozenset[int]:
    """Bars whose bar line lies INSIDE one arc.yaml bass pedal (it covers this bar and the one before)."""
    return frozenset(bar for q in arc_part["pedals"] if q["position"] == _BASS
                     for bar in range(int(q["bars"][0]) + 1, int(q["bars"][1]) + 1))


def _chain_bars(hand: dict) -> frozenset[int]:
    """Bars inside a HAND-root chain, as chains.yaml's validation block published them."""
    return frozenset(bar for c in hand["hand_reading"]["chains"]
                     for bar in range(int(c["bars"][0]), int(c["bars"][1]) + 1))


def _in_bar_change_bars(hand: dict) -> frozenset[int]:
    """Bars the HAND grid changes root inside, as chains.yaml's validation block published them."""
    return frozenset(int(row["bar"]) for row in hand["hand_two_chord_bars"]["rows"])


def _hand_spans(number: str, part: CH.Part, census_block: dict) -> tuple[HandSpan, ...]:
    """chains' hand root grid as spans, asserted equal to census.yaml's published span list."""
    table = CH._HAND_ROOTS[number]
    starts = [CH._time(part, where) for where, _r, _a in table]
    finish = part.bar_start(part.bar_hi) + part.bar_len
    out: list[HandSpan] = []
    for i, (where, root, alternative) in enumerate(table):
        hi = starts[i + 1] if i + 1 < len(starts) else finish
        assert hi > starts[i], f"BWV {number} {where}: the hand grid does not advance in time"
        out.append(HandSpan(index=i, where=where, bar=int(where.split(".")[0]), start=starts[i], end=hi,
                            root=name_to_pc(root), root_name=root, alternative=alternative))
    published = [str(row["where"]) for row in census_block["rows"]]
    assert [s.where for s in out] == published, (
        f"BWV {number}: the hand spans built here differ from census.yaml's rows; one of the two is stale")
    return tuple(out)


def _span_index(spans: tuple[HandSpan, ...], tile: FIG.Tile) -> int:
    """The hand span covering the most of the tile, ties to the earlier."""
    end = tile.start + tile.length
    cover = [(min(s.end, end) - max(s.start, tile.start), -i, i)  # lawcheck: L028 overlap of two time spans, same unit
             for i, s in enumerate(spans) if s.start < end and s.end > tile.start]
    assert cover, f"tile at {tile.start} lies under no hand span; the grid must cover the part"
    return max(cover, key=lambda c: (c[0], c[1]))[2]


def _straddling(spans: tuple[HandSpan, ...], tiles: tuple[FIG.Tile, ...]) -> tuple[int, ...]:
    """Tile indices covered by more than one hand span (a root change inside the tile)."""
    return tuple(i for i, t in enumerate(tiles)
                 if sum(1 for s in spans if s.start < t.start + t.length and s.end > t.start) > 1)


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Prelude:
    """One prelude: succession's tiles, the hand spans under them, the published phases and pedals."""
    label = f"BWV {number}"
    _grid, sections = FIG.load_sections(conn, movement)
    assert len(sections) == 1, f"{label}: {len(sections)} metre segments; this measurement expects one"
    section = sections[0]
    fig = docs["figures"]["movements"][number]["sections"][0]
    tiles, exact_ids, shape_ids, source = SUC.tiles_of(section, fig)
    contour = FIG.id_map([FIG.contour_key(t) for t in tiles])
    part = CH._part(number, movement, docs["implied_harmony"])
    spans = _hand_spans(number, part, docs["census"]["preludes"][label])
    hand = docs["chains"]["validation"]["hand_roots"][label]
    return Prelude(
        number=number, label=label, movement=movement, section=section, part=part, tiles=tiles,
        exact_ids=exact_ids, shape_ids=shape_ids, contour_ids=tuple(contour[FIG.contour_key(t)] for t in tiles),
        tile_source=source, spans=spans, span_of_tile=tuple(_span_index(spans, t) for t in tiles),
        straddling=_straddling(spans, tiles), pedal_bars=_pedal_bars(docs["arc"]["parts"][label]),
        pedal_lines=_pedal_lines(docs["arc"]["parts"][label]),
        phase_of_bar=_phase_of_bar(part, docs["chains"]["parts"][label]),
        chain_bars=_chain_bars(hand), in_bar_change=_in_bar_change_bars(hand),
        census_rows={str(row["where"]): row for row in docs["census"]["preludes"][label]["rows"]})


# ----------------------------------------------------------------------------------------------
# Pairs
# ----------------------------------------------------------------------------------------------

def member_map(root: int, tile: FIG.Tile) -> tuple[str, ...]:
    """Per slot (one onset), the chord member its TOP note makes above the tile's hand root."""
    return tuple(CEN._MEMBER_OF_INTERVAL[CEN._interval(e.top, root)] for e in tile.events)


def context_of(root_a: int, root_b: int, a: FIG.Tile, b: FIG.Tile) -> str:
    """The exclusive harmonic context of a pair (module docstring)."""
    if root_a == root_b:
        return _SAME_ROOT
    low_a, low_b = SUC.lowest(a), SUC.lowest(b)
    return _HELD if low_a is not None and low_a == low_b else _MOVES


def profiles(tile: FIG.Tile) -> tuple[int, ...]:
    """figures' profile token of every interior interval: sign x (repeat / step / leap)."""
    return tuple(FIG.profile(i) for i in tile.intervals)


def role_changes(members_a: tuple[str, ...], members_b: tuple[str, ...]) -> int | None:
    """Slots whose chord-member role differs; None when the two tiles have different onset counts."""
    if len(members_a) != len(members_b):
        return None
    return sum(1 for x, y in zip(members_a, members_b) if x != y)


def profile_changes(a: FIG.Tile, b: FIG.Tile) -> int | None:
    """Interval positions whose profile token differs; None at different onset counts."""
    if len(a.events) != len(b.events):
        return None
    return sum(1 for x, y in zip(profiles(a), profiles(b)) if x != y)


def seam_of(a: FIG.Tile, b: FIG.Tile) -> int | None:
    """The signed semitone interval from the last top note of A to the first top note of B."""
    if not a.events or not b.events:
        return None
    return b.events[0].top - a.events[-1].top


def landing_is_lowest(b: FIG.Tile) -> bool | None:
    """Whether the landing note is the arriving tile's lowest pitch."""
    if not b.events:
        return None
    return b.events[0].top == SUC.lowest(b)


def landing_is_highest(b: FIG.Tile) -> bool | None:
    if not b.events:
        return None
    return b.events[0].top == SUC.highest(b)


def continues_direction(a: FIG.Tile, seam: int | None) -> bool | None:
    """Whether the seam moves the way the leaving tile's last interior interval moved."""
    if seam is None or not a.intervals or a.intervals[-1] == 0 or seam == 0:
        return None
    return (seam > 0) == (a.intervals[-1] > 0)


def rhythm_changed(a: FIG.Tile, b: FIG.Tile) -> bool:
    """The onset grid or the clipped IOIs differ (the shape id reads both)."""
    return a.rhythm != b.rhythm or a.exact[1] != b.exact[1]


def make_pair(p: Prelude, i: int) -> Pair:
    """Tile i against tile i + 1: what is kept, how far it moves and how it joins on."""
    a, b = p.tiles[i], p.tiles[i + 1]
    root_a, root_b = p.root_of(i), p.root_of(i + 1)
    members_a, members_b = member_map(root_a, a), member_map(root_b, b)
    roles, prof = role_changes(members_a, members_b), profile_changes(a, b)
    seam = seam_of(a, b)
    return Pair(
        index=i, a=a, b=b, at=f"{p.pos(i)}>{p.pos(i + 1)}", transition=SUC.transition_of(p, i),
        context=context_of(root_a, root_b, a, b), bar_line=b.bar != a.bar,
        arc_pedal_line=b.bar in p.pedal_lines and b.bar != a.bar, root_a=root_a, root_b=root_b,
        family_a=SUC.family_of(a), family_b=SUC.family_of(b),
        family_kept=SUC.family_of(a) == SUC.family_of(b),
        contour_id_kept=p.contour_ids[i] == p.contour_ids[i + 1], contour_string_kept=a.contour == b.contour,
        members_a=members_a, members_b=members_b,
        map_kept=None if roles is None else roles == 0, role_changes=roles, profile_changes=prof,
        distance=None if roles is None or prof is None else roles + prof,
        rhythm_changed=rhythm_changed(a, b), onsets_changed=len(a.events) != len(b.events),
        returns_exact=i > 0 and p.exact_ids[i + 1] == p.exact_ids[i - 1],
        returns_shape=i > 0 and p.shape_ids[i + 1] == p.shape_ids[i - 1],
        returns_contour=i > 0 and p.contour_ids[i + 1] == p.contour_ids[i - 1],
        seam=seam, landing_is_lowest=landing_is_lowest(b), landing_is_highest=landing_is_highest(b),
        landing_multi_stop=bool(b.events) and len(b.events[0].pitches) > 1,
        continues_direction=continues_direction(a, seam), phase=p.phase_of_bar[b.bar])


def pairs_of(p: Prelude) -> list[Pair]:
    return [make_pair(p, i) for i in range(len(p.tiles) - 1)]


def pair_rows(p: Prelude, pairs: list[Pair]) -> list[str]:
    """One compact row per pair: the whole measurement, readable without the blocks."""
    return [f"{q.at} {q.transition} {q.context}{' bar' if q.bar_line else ''} "
            f"{q.family_a}>{q.family_b} d={q.distance if q.distance is not None else '-'} "
            f"roles={q.role_changes if q.role_changes is not None else '-'} "
            f"prof={q.profile_changes if q.profile_changes is not None else '-'} "
            f"{'C' if q.contour_string_kept else 'c'}{'M' if q.map_kept else 'm'}"
            f"{'R' if q.rhythm_changed else '-'}{'2' if q.returns_exact else '-'} "
            f"seam={q.seam if q.seam is not None else '-'}"
            f"{' low' if q.landing_is_lowest else ''} {' '.join(q.members_b)}" for q in pairs]


# ----------------------------------------------------------------------------------------------
# M-B: how new a new shape is
# ----------------------------------------------------------------------------------------------

def _kept_counts(sub: list[Pair]) -> dict:
    """What a set of pairs keeps: contour (two readings), family, the slot-to-member map."""
    mapped = [q for q in sub if q.map_kept is not None]
    both = [q for q in sub if q.members_a and q.members_b]
    return {"n": len(sub),
            "slot_0_member_kept": f"{sum(1 for q in both if q.members_a[0] == q.members_b[0])}/{len(both)}",
            "contour_id_kept": sum(1 for q in sub if q.contour_id_kept),
            "contour_string_kept": sum(1 for q in sub if q.contour_string_kept),
            "family_kept": sum(1 for q in sub if q.family_kept),
            "same_onset_count": len(mapped),
            "member_map_kept": sum(1 for q in mapped if q.map_kept),
            "rhythm_changed": sum(1 for q in sub if q.rhythm_changed),
            "returns_to_tile_two_back_exact": sum(1 for q in sub if q.returns_exact),
            "returns_to_tile_two_back_shape": sum(1 for q in sub if q.returns_shape)}


def stat_newness(pairs: list[Pair]) -> dict:
    """Per transition class, what the arriving tile keeps of the leaving one."""
    out = {t: _kept_counts([q for q in pairs if q.transition == t]) for t in SUC._TRANSITIONS}
    return out | {"all": _kept_counts(pairs)}


def stat_newness_by_context(pairs: list[Pair]) -> dict:
    """NEW SHAPES only: what they keep, per harmonic context."""
    new = [q for q in pairs if q.transition == "new_shape"]
    out = {c: _kept_counts([q for q in new if q.context == c]) for c in _CONTEXTS}
    return out | {"at_bar_line": _kept_counts([q for q in new if q.bar_line]),
                  "inside_bar": _kept_counts([q for q in new if not q.bar_line])}


def _distance_block(sub: list[Pair]) -> dict:
    """The graded distance over a set of pairs: histogram, mean and its two components."""
    graded = [q for q in sub if q.distance is not None]
    roles = [q.role_changes for q in graded]
    prof = [q.profile_changes for q in graded]
    shares = [q.distance / (2 * len(q.a.events) - 1) for q in graded if q.a.events]  # lawcheck: L028 distance over its own maximum, both counts of places to differ
    return {"n": len(sub), "graded": len(graded), "onset_count_changed": len(sub) - len(graded),
            "distance_histogram": _histogram([q.distance for q in graded]),
            "distance_mean": round(sum(q.distance for q in graded) / len(graded), _ROUND) if graded else None,
            "distance_share_of_maximum_mean": round(sum(shares) / len(shares), _ROUND) if shares else None,
            "role_changes_histogram": _histogram(roles),
            "role_changes_mean": round(sum(roles) / len(roles), _ROUND) if roles else None,
            "profile_changes_histogram": _histogram(prof),
            "profile_changes_mean": round(sum(prof) / len(prof), _ROUND) if prof else None,
            "distance_zero_but_new_shape": sum(1 for q in graded if q.distance == 0 and q.transition == "new_shape")}


def stat_distance(pairs: list[Pair]) -> dict:
    """The graded distance per transition class and, for new shapes, per context and bar line."""
    new = [q for q in pairs if q.transition == "new_shape"]
    return {"by_transition": {t: _distance_block([q for q in pairs if q.transition == t])
                              for t in SUC._TRANSITIONS},
            "new_shape_by_context": {c: _distance_block([q for q in new if q.context == c]) for c in _CONTEXTS},
            "new_shape_by_bar_line": {"at_bar_line": _distance_block([q for q in new if q.bar_line]),
                                      "inside_bar": _distance_block([q for q in new if not q.bar_line])},
            "new_shape_by_phase": {k: _distance_block([q for q in new if q.phase == k])
                                   for k in CH._PHASE_TYPES if any(q.phase == k for q in new)}}


def stat_role_moves(pairs: list[Pair]) -> dict:
    """NEW SHAPES: which member a changed slot leaves and which it lands on, and the slot it sits in."""
    new = [q for q in pairs if q.transition == "new_shape" and q.map_kept is False]
    moves: Counter = Counter()
    slots: Counter = Counter()
    for q in new:
        for slot, (x, y) in enumerate(zip(q.members_a, q.members_b)):
            if x != y:
                moves[f"{x}>{y}"] += 1
                slots[slot] += 1
    return {"new_shapes_with_a_changed_map": len(new), "changed_slots": sum(moves.values()),
            "member_moves": {k: moves[k] for k, _v in sorted(moves.items(), key=lambda kv: (-kv[1], kv[0]))},
            "changed_slot_index": {str(k): slots[k] for k in sorted(slots)},
            "slot_0_landing_member": _histogram([q.members_b[0] for q in new if q.members_b])}


def stat_slot_0(pairs: list[Pair]) -> dict:
    """The chord member the ARRIVING tile opens on -- the census found the SPAN opens on the third."""
    read = [q for q in pairs if q.members_b]
    new = [q for q in read if q.transition == "new_shape"]
    return {"tiles_scored": len(read), "opening_member": _histogram([q.members_b[0] for q in read]),
            "opening_member_new_shape": _histogram([q.members_b[0] for q in new]),
            "opening_member_by_context": {c: _histogram([q.members_b[0] for q in read if q.context == c])
                                          for c in _CONTEXTS},
            "opening_member_at_bar_line": _histogram([q.members_b[0] for q in read if q.bar_line]),
            "opening_member_inside_bar": _histogram([q.members_b[0] for q in read if not q.bar_line]),
            "opening_member_kept_by_transition": {t: f"{sum(1 for q in read if q.transition == t and q.members_a and q.members_a[0] == q.members_b[0])}/"
                                                     f"{sum(1 for q in read if q.transition == t and q.members_a)}"
                                                  for t in SUC._TRANSITIONS}}


def stat_period_2(p: Prelude, pairs: list[Pair]) -> dict:
    """The return to the tile two back, per transition class and context, and over the named passage."""
    named = _PERIOD_2_BARS.get(p.number)
    inside = [q for q in pairs if named is not None and named[0] <= q.b.bar <= named[1]]
    return {"pairs_with_a_tile_two_back": sum(1 for q in pairs if q.index > 0),
            "returns_exact": sum(1 for q in pairs if q.returns_exact),
            "returns_shape": sum(1 for q in pairs if q.returns_shape),
            "returns_contour": sum(1 for q in pairs if q.returns_contour),
            "by_transition": {t: {"n": sum(1 for q in pairs if q.transition == t and q.index > 0),
                                  "returns_exact": sum(1 for q in pairs if q.transition == t and q.returns_exact)}
                              for t in SUC._TRANSITIONS},
            "by_context": {c: {"n": sum(1 for q in pairs if q.context == c and q.index > 0),
                               "returns_exact": sum(1 for q in pairs if q.context == c and q.returns_exact)}
                           for c in _CONTEXTS},
            "named_passage": None if named is None else {
                "bars": list(named), "pairs": len(inside),
                "returns_exact": sum(1 for q in inside if q.returns_exact),
                "returns_shape": sum(1 for q in inside if q.returns_shape),
                "rows": [f"{q.at} {q.transition} {'AXA' if q.returns_exact else '-'}" for q in inside]}}


def stat_family_moves(pairs: list[Pair]) -> dict:
    """NEW SHAPES: the coarse family before and after, overall and per context."""
    new = [q for q in pairs if q.transition == "new_shape"]
    moves = Counter(f"{q.family_a}>{q.family_b}" for q in new)
    leaving = Counter(q.family_a for q in new)
    arriving = Counter(q.family_b for q in new)
    agree = sum(leaving[f] * arriving[f] for f in SUC._FAMILIES)
    return {"new_shapes": len(new), "family_kept": sum(1 for q in new if q.family_kept),
            "family_kept_share": round(sum(1 for q in new if q.family_kept) / len(new), _ROUND) if new else None,
            "family_kept_expected_share_from_the_marginals": round(agree / len(new) ** 2, _ROUND) if new else None,  # lawcheck: L028 an agreement count over the square of a count, an expected share
            "moves": {k: moves[k] for k in sorted(moves)},
            "family_kept_by_context": {c: f"{sum(1 for q in new if q.context == c and q.family_kept)}/"
                                          f"{sum(1 for q in new if q.context == c)}" for c in _CONTEXTS}}


def stat_member_census_beside_map(p: Prelude, pairs: list[Pair]) -> dict:
    """How a tile's slot map sits against census.yaml's WEIGHTED member census of its own hand span."""
    rows = 0
    covered = 0
    extra = 0
    for i, tile in enumerate(p.tiles):
        span = p.spans[p.span_of_tile[i]]
        census = p.census_rows[span.where]
        weighted = {CEN._MEMBER_OF_INTERVAL[step] for step in census["sounding_weighted"]}
        if not tile.events:
            continue
        rows += 1
        members = set(member_map(span.root, tile))
        covered += members <= weighted
        extra += bool(members - weighted)
    return {"tiles_scored": rows, "tiles_whose_members_all_carry_span_weight": covered,
            "tiles_sounding_a_member_the_span_census_leaves_under_the_floor": extra,
            "note": "a tile is a quarter of a bar or less: a passing note under the SPAN's weight floor "
                    "still sounds inside the tile, so this is a coverage reading, not a fault count"}


# ----------------------------------------------------------------------------------------------
# M-C: tile patterns inside the bar
# ----------------------------------------------------------------------------------------------

def bar_pattern(exact_ids: tuple[int, ...], shape_ids: tuple[int, ...]) -> str:
    """The bar's tiles lettered by shape id and primed by exact id (module docstring)."""
    letters: dict[int, str] = {}
    seatings: dict[int, list[int]] = {}
    out: list[str] = []
    for exact, shape in zip(exact_ids, shape_ids):
        if shape not in letters:
            assert len(letters) < len(_LETTERS), "a bar holds more tiles than there are pattern letters"
            letters[shape] = _LETTERS[len(letters)]
            seatings[shape] = []
        if exact not in seatings[shape]:
            seatings[shape].append(exact)
        out.append(letters[shape] + _PRIME * seatings[shape].index(exact))
    return "".join(out)


def bar_tiles(p: Prelude, bar: int) -> tuple[int, ...]:
    """The tile indices of one bar, in order."""
    return tuple(i for i, t in enumerate(p.tiles) if t.bar == bar)


def bar_line_kind(p: Prelude, bar: int) -> str:
    """What this bar's bar line carries, exclusively: a pedal, else a chord change, else neither."""
    if bar in p.pedal_lines:
        return "pedal"
    first = bar_tiles(p, bar)[0]
    last = bar_tiles(p, bar - 1)[-1]
    return "chord_change" if p.root_of(first) != p.root_of(last) else "neither"


def bar_row(p: Prelude, bar: int) -> dict:
    """One bar: its pattern, what its bar line carries, its phase and its hand roots."""
    tiles = bar_tiles(p, bar)
    roots = [CH.PITCH_CLASS_NAMES[p.root_of(i)] for i in tiles]
    return {"bar": bar, "at": p.part.at(bar),
            "pattern": bar_pattern(tuple(p.exact_ids[i] for i in tiles), tuple(p.shape_ids[i] for i in tiles)),
            "bar_line": "first_bar" if bar == p.part.bar_lo else bar_line_kind(p, bar),
            "root_change_at_bar_line": bar != p.part.bar_lo and p.root_of(tiles[0]) != p.root_of(bar_tiles(p, bar - 1)[-1]),
            "arc_bass_pedal": bar in p.pedal_bars, "phase": p.phase_of_bar[bar],
            "in_hand_chain": bar in p.chain_bars,
            "in_bar_root_change": bar in p.in_bar_change, "roots": " ".join(roots)}


def stat_bar_patterns(rows: list[dict]) -> dict:
    """The pattern histogram overall and split by what the bar line carries, the phase and the bar's own
    root change; the cross-tabulation of pedal against chord change is published beside it."""
    return {"bars": len(rows), "tiles_per_bar": len(rows[0]["pattern"].replace(_PRIME, "")),
            "pattern": _histogram([r["pattern"] for r in rows]),
            "by_bar_line": {k: _histogram([r["pattern"] for r in rows if r["bar_line"] == k])
                            for k in ("first_bar",) + _BAR_LINE_KINDS},
            "by_phase": {k: _histogram([r["pattern"] for r in rows if r["phase"] == k])
                         for k in CH._PHASE_TYPES if any(r["phase"] == k for r in rows)},
            "by_in_bar_root_change": {"changes": _histogram([r["pattern"] for r in rows if r["in_bar_root_change"]]),
                                      "one_chord": _histogram([r["pattern"] for r in rows
                                                               if not r["in_bar_root_change"]])},
            "by_hand_chain": {"in_chain": _histogram([r["pattern"] for r in rows if r["in_hand_chain"]]),
                              "outside": _histogram([r["pattern"] for r in rows if not r["in_hand_chain"]])},
            "pedal_by_chord_change": _histogram([f"pedal={r['arc_bass_pedal']},change={r['root_change_at_bar_line']}"
                                                 for r in rows if r["bar_line"] != "first_bar"])}


def stat_pattern_shapes(rows: list[dict]) -> dict:
    """The pattern reduced to its LETTERS (the shape run) and to its first-tile repeat, which is what a
    plan draws before it seats anything."""
    letters = [r["pattern"].replace(_PRIME, "") for r in rows]
    return {"letters": _histogram(letters),
            "one_shape_all_bar": sum(1 for s in letters if len(set(s)) == 1),
            "returns_to_the_first_tile_shape": sum(1 for s in letters if len(s) > 2 and s[0] == s[-1] and s[0] != s[1]),
            "every_tile_a_new_shape": sum(1 for s in letters if len(set(s)) == len(s)),
            "letters_by_bar_line": {k: _histogram([s for s, r in zip(letters, rows) if r["bar_line"] == k])
                                    for k in ("first_bar",) + _BAR_LINE_KINDS}}


# ----------------------------------------------------------------------------------------------
# M-D: tile seam intervals
# ----------------------------------------------------------------------------------------------

def _median(values: list[int]) -> int | None:
    """The lower median (an even count takes the lower of the two middles), so the value is a real one."""
    if not values:
        return None
    return sorted(values)[(len(values) - 1) // 2]


def _seam_block(sub: list[Pair]) -> dict:
    """The seam census over a set of pairs: sizes, direction, where it lands, whether it carries on."""
    read = [q for q in sub if q.seam is not None]
    seams = [q.seam for q in read]
    sizes = [abs(s) for s in seams]
    turns = [q for q in read if q.continues_direction is not None]
    return {"n": len(sub), "seams_read": len(read), "silent_tile": len(sub) - len(read),
            "histogram": _histogram(seams),
            "down": sum(1 for s in seams if s < 0), "up": sum(1 for s in seams if s > 0),
            "repeat": sum(1 for s in seams if s == 0),
            "abs_median": _median(sizes), "abs_mean": round(sum(sizes) / len(sizes), _ROUND) if sizes else None,
            "profile": _histogram([_PROFILE_NAMES[abs(FIG.profile(s))] for s in seams]),
            "abs_over_an_octave": sum(1 for s in sizes if s > _OCTAVE),
            "landing_is_lowest": sum(1 for q in read if q.landing_is_lowest),
            "landing_is_highest": sum(1 for q in read if q.landing_is_highest),
            "landing_is_a_multi_stop": sum(1 for q in read if q.landing_multi_stop),
            "continues_direction": f"{sum(1 for q in turns if q.continues_direction)}/{len(turns)}"}


def stat_seams(pairs: list[Pair]) -> dict:
    """The seam census overall, at bar lines against inside the bar, per context and per transition."""
    return {"all": _seam_block(pairs),
            "at_bar_line": _seam_block([q for q in pairs if q.bar_line]),
            "inside_bar": _seam_block([q for q in pairs if not q.bar_line]),
            "by_context": {c: _seam_block([q for q in pairs if q.context == c]) for c in _CONTEXTS},
            "by_transition": {t: _seam_block([q for q in pairs if q.transition == t]) for t in SUC._TRANSITIONS},
            "by_context_at_bar_line": {c: _seam_block([q for q in pairs if q.context == c and q.bar_line])
                                       for c in _CONTEXTS},
            "by_phase": {k: _seam_block([q for q in pairs if q.phase == k])
                         for k in CH._PHASE_TYPES if any(q.phase == k for q in pairs)}}


def stat_seam_landing(pairs: list[Pair]) -> dict:
    """The seam split by where it lands: on the arriving tile's lowest note or not."""
    read = [q for q in pairs if q.seam is not None]
    low = [q for q in read if q.landing_is_lowest]
    other = [q for q in read if not q.landing_is_lowest]
    return {"landing_is_lowest": _seam_block(low), "landing_is_not_lowest": _seam_block(other),
            "landing_is_lowest_by_context": {c: f"{sum(1 for q in low if q.context == c)}/"
                                                f"{sum(1 for q in read if q.context == c)}" for c in _CONTEXTS},
            "landing_is_lowest_at_bar_line": f"{sum(1 for q in low if q.bar_line)}/"
                                             f"{sum(1 for q in read if q.bar_line)}",
            "landing_is_lowest_inside_bar": f"{sum(1 for q in low if not q.bar_line)}/"
                                            f"{sum(1 for q in read if not q.bar_line)}"}


def stat_seam_direction(pairs: list[Pair]) -> dict:
    """The 2 x 2 of the leaving tile's last interior direction against the seam's, so "the seam carries
    on" can be read against what the two marginals alone would give."""
    read = [q for q in pairs if q.continues_direction is not None]
    cells = Counter(f"leaving={'up' if q.a.intervals[-1] > 0 else 'down'},"
                    f"seam={'up' if q.seam > 0 else 'down'}" for q in read)
    down_seam = sum(1 for q in read if q.seam < 0)
    down_leaving = sum(1 for q in read if q.a.intervals[-1] < 0)
    same = sum(1 for q in read if q.continues_direction)
    agree = down_seam * down_leaving + (len(read) - down_seam) * (len(read) - down_leaving)
    return {"pairs_scored": len(read), "cells": {k: cells[k] for k in sorted(cells)},
            "continues_direction": same,
            "observed_share": round(same / len(read), _ROUND) if read else None,
            "expected_share_from_the_marginals": round(agree / len(read) ** 2, _ROUND) if read else None}  # lawcheck: L028 an agreement count over the square of a count, an expected share


def stat_interior_intervals(p: Prelude) -> dict:
    """Every tile's INTERIOR intervals: the baseline a seam is read against."""
    interior = [i for t in p.tiles for i in t.intervals]
    sizes = [abs(i) for i in interior]
    return {"intervals": len(interior), "histogram": _histogram(interior),
            "abs_median": _median(sizes), "abs_mean": round(sum(sizes) / len(sizes), _ROUND) if sizes else None,
            "down": sum(1 for i in interior if i < 0), "up": sum(1 for i in interior if i > 0),
            "repeat": sum(1 for i in interior if i == 0),
            "profile": _histogram([_PROFILE_NAMES[abs(FIG.profile(i))] for i in interior]),
            "last_interior_interval_histogram": _histogram([t.intervals[-1] for t in p.tiles if t.intervals])}


def seam_rows(p: Prelude, pairs: list[Pair]) -> list[str]:
    """One row per seam: the two notes, the interval and where it lands."""
    return [f"{q.at} {pitch_name(q.a.events[-1].top)}>{pitch_name(q.b.events[0].top)} {q.seam:+d} "
            f"{q.context}{' bar' if q.bar_line else ''}{' low' if q.landing_is_lowest else ''}"
            for q in pairs if q.seam is not None]


# ----------------------------------------------------------------------------------------------
# Shared
# ----------------------------------------------------------------------------------------------

def _histogram(values: list) -> dict[str, int]:
    """Counts by value: integers in numeric order, anything else in lexical order."""
    counts = Counter(values)
    ordered = sorted(counts) if all(isinstance(v, int) for v in counts) else sorted(counts, key=str)
    return {str(k): counts[k] for k in ordered}


def notes_of(tile: FIG.Tile) -> str:
    return " ".join("+".join(pitch_name(m) for m in e.pitches) for e in tile.events)


# ----------------------------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------------------------

def validate_transitions(p: Prelude, pairs: list[Pair], succession: dict) -> dict:
    """The transition counts rebuilt here are succession.yaml's published counts."""
    published = succession["preludes"][p.label]["transitions"]
    mine = Counter(q.transition for q in pairs)
    for name in SUC._TRANSITIONS:
        assert mine[name] == published[name], (
            f"{p.label}: {mine[name]} {name} pairs here against succession.yaml's {published[name]}; "
            f"one of the two is stale -- re-run tools\\mine_cello_prelude_succession.py")
    assert len(pairs) == published["n"], f"{p.label}: {len(pairs)} pairs against succession.yaml's {published['n']}"
    return {"pairs_equal": len(pairs)} | {t: mine[t] for t in SUC._TRANSITIONS}


def validate_tiling(p: Prelude, pairs: list[Pair]) -> dict:
    """The tiles partition the part's onsets, and every adjacent pair of SOUNDING tiles has a seam -- so
    the interior intervals and the seams together account for the part's melodic intervals."""
    held = sum(len(t.events) for t in p.tiles)
    assert held == len(p.section.events), (
        f"{p.label}: the tiles hold {held} onsets but the part has {len(p.section.events)}; the tiling "
        f"does not partition the surface")
    interior = sum(len(t.intervals) for t in p.tiles)
    adjacent = sum(1 for a, b in zip(p.tiles, p.tiles[1:]) if a.events and b.events)
    seams = sum(1 for q in pairs if q.seam is not None)
    assert seams == adjacent, f"{p.label}: {seams} seams read against {adjacent} adjacent sounding tile pairs"
    return {"onsets": held, "melodic_intervals_of_the_part": len(p.section.events) - 1,
            "interior_intervals": interior, "seams": seams,
            "intervals_spanning_a_silent_tile": len(p.section.events) - 1 - interior - seams}


def validate_hand(preludes: dict[str, Prelude], pairs: dict[str, list[Pair]]) -> dict:
    """The hand-read tile pairs scored against the tool, with both tiles' notes printed."""
    rows: list[dict] = []
    agree: Counter = Counter()
    scored: Counter = Counter()
    for number, at, seam, low, family, contour, bar_line, motion, held, reading in _HAND_PAIRS:
        p = preludes[number]
        found = [q for q in pairs[number] if q.at.split(">")[0] == at]
        assert len(found) == 1, f"hand pair BWV {number} {at}: {len(found)} tiles start there"
        q = found[0]
        checks = {"seam_semitones": (seam, q.seam), "landing_is_lowest": (low, q.landing_is_lowest),
                  "family_b": (family, q.family_b), "contour_string_kept": (contour, q.contour_string_kept),
                  "bar_line": (bar_line, q.bar_line),
                  "root_motion": (motion, "same" if q.root_a == q.root_b else "change"),
                  "bass_held": (held, SUC.lowest(q.a) is not None and SUC.lowest(q.a) == SUC.lowest(q.b))}
        for name, (expected, measured) in checks.items():
            if expected is None:
                continue
            scored[name] += 1
            agree[name] += expected == measured
        rows.append({"pair": f"BWV {number} {q.at}", "read": reading,
                     "notes": f"{notes_of(q.a)} -> {notes_of(q.b)}",
                     "tool": f"{q.transition} {q.context} d={q.distance} seam={q.seam}",
                     "disagree": {k: f"hand {e} / tool {m}" for k, (e, m) in checks.items()
                                  if e is not None and e != m}})
    return {"pairs": len(rows), "agree": {k: f"{agree[k]}/{scored[k]}" for k in sorted(scored)},
            "disagreements": sum(len(r["disagree"]) for r in rows), "rows": rows}


def validate_hand_bars(preludes: dict[str, Prelude]) -> dict:
    """The hand-read BAR PATTERNS scored against the tool, with every tile of the bar printed."""
    rows: list[dict] = []
    agree = 0
    for number, bar, pattern, reading in _HAND_BARS:
        p = preludes[number]
        measured = bar_row(p, bar)["pattern"]
        agree += measured == pattern
        rows.append({"bar": f"BWV {number} bar {bar}", "hand": pattern, "tool": measured, "read": reading,
                     "notes": " | ".join(notes_of(p.tiles[i]) for i in bar_tiles(p, bar))})
    return {"bars": len(rows), "agree": f"{agree}/{len(rows)}",
            "disagreements": [r for r in rows if r["hand"] != r["tool"]], "rows": rows}


# ----------------------------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------------------------

# ----------------------------------------------------------------------------------------------
# M-E: the tiles as a line draws them
# ----------------------------------------------------------------------------------------------

def _diatonic(midi: int, key: CH.Key) -> tuple[int, int]:
    """(diatonic index, alteration) of a pitch in `key`'s natural scale. The index counts scale steps from the
    key's tonic at MIDI octave 0; a pitch off the scale is the step a semitone below it, raised (+1)."""
    steps = MAJOR_SCALE_ST if key.mode == "major" else MINOR_SCALE_ST
    rel = (midi - key.tonic) % _OCTAVE  # lawcheck: L028 pitch-class fold
    alteration = 0 if rel in steps else 1
    assert (rel - alteration) % _OCTAVE in steps, f"{midi} is neither on nor a semitone above {key.name}'s scale"  # lawcheck: L028 pitch-class fold
    step = steps.index((rel - alteration) % _OCTAVE)  # lawcheck: L028 pitch-class fold
    octave = (midi - alteration - key.tonic - steps[step]) // _OCTAVE  # lawcheck: L028 pitch to octave, one unit
    return octave * _DIATONIC_STEPS + step, alteration


def template_row(p: Prelude, i: int, keys: dict[int, CH.Key]) -> dict:
    """Tile i as a template: onsets in the currency, diatonic steps above its root, alterations (docstring M-E)."""
    tile, key = p.tiles[i], keys[p.tiles[i].bar]
    unit = FIG.currency(p.section.events)
    marks = [_diatonic(e.top, key) for e in tile.events]
    root_step, root_alteration = _diatonic(p.root_of(i), key)
    assert root_alteration == 0, f"{p.label} {p.pos(i)}: the hand root is off {key.name}'s natural scale"
    low = min((index for index, _a in marks), default=root_step)
    base = low - (low - root_step) % _DIATONIC_STEPS  # lawcheck: L028 diatonic-degree wrap
    return {"at": p.pos(i), "bar": tile.bar, "opens_bar": tile.start == p.section.bar_start(tile.bar),
            "phase": p.phase_of_bar[tile.bar],
            "onsets": [str((e.onset - tile.start) / unit) for e in tile.events],  # lawcheck: L028 time over time, in currency units
            "offsets": [index - base for index, _a in marks],
            "alterations": [alteration for _index, alteration in marks],
            "multi_stops": sum(1 for e in tile.events if len(e.pitches) > 1)}


def stat_moves(pairs: list[Pair]) -> dict:
    """Every pair's transition by harmonic context and bar position (docstring M-E)."""
    return {context: {place: {move: sum(1 for q in pairs if q.context == context and q.transition == move
                                        and q.bar_line == (place == "bar_line")) for move in _TRANSITIONS}
                      for place in ("bar_line", "inside")} for context in _CONTEXTS}


def stat_seam_sizes(pairs: list[Pair]) -> dict:
    """Every seam's signed size in semitones, by harmonic context (docstring M-E)."""
    return {context: dict(sorted(Counter(q.seam for q in pairs if q.context == context and q.seam is not None).items()))
            for context in _CONTEXTS}


def measure(p: Prelude, pairs: list[Pair], docs: dict[str, dict]) -> dict:
    rows = [bar_row(p, bar) for bar in range(p.part.bar_lo, p.part.bar_hi + 1)]
    keys = CH._keys_by_bar(p.part, docs["arc"]["parts"][p.label])
    return {
        "movement": p.movement, "bars": [p.section.bar_lo, p.section.bar_hi],
        "metre": f"{p.section.num}/{p.section.den}", "tile_whole_notes": FIG._fmt(p.tiles[0].length),
        "tile_source": p.tile_source, "tiles": len(p.tiles), "tiles_per_bar": p.tiles_per_bar,
        "pairs": len(pairs), "hand_spans": len(p.spans),
        "tiles_over_two_hand_spans": [p.pos(i) for i in p.straddling],
        "silent_tiles": [p.pos(i) for i, t in enumerate(p.tiles) if not t.events],
        "agreement_with_succession_yaml": validate_transitions(p, pairs, docs["succession"]),
        "tiling_partitions_the_surface": validate_tiling(p, pairs),
        "context_counts": _histogram([q.context for q in pairs]),
        "m_b_newness": stat_newness(pairs),
        "m_b_newness_by_context": stat_newness_by_context(pairs),
        "m_b_distance": stat_distance(pairs),
        "m_b_role_moves": stat_role_moves(pairs),
        "m_b_slot_0": stat_slot_0(pairs),
        "m_b_period_2": stat_period_2(p, pairs),
        "m_b_family_moves": stat_family_moves(pairs),
        "m_b_map_against_census": stat_member_census_beside_map(p, pairs),
        "m_c_bar_patterns": stat_bar_patterns(rows),
        "m_c_pattern_shapes": stat_pattern_shapes(rows),
        "m_c_bar_rows": [f"{r['bar']} {r['pattern']} {r['bar_line']} {r['phase']}"
                         f"{' in_bar_change' if r['in_bar_root_change'] else ''} {r['roots']}" for r in rows],
        "m_d_seams": stat_seams(pairs),
        "m_d_seam_landing": stat_seam_landing(pairs),
        "m_d_seam_direction": stat_seam_direction(pairs),
        "m_d_interior_intervals": stat_interior_intervals(p),
        "m_d_seam_rows": seam_rows(p, pairs),
        "pair_rows": pair_rows(p, pairs),
        "m_e_templates": [template_row(p, i, keys) for i in range(len(p.tiles))],
        "m_e_moves": stat_moves(pairs),
        "m_e_seam_sizes": stat_seam_sizes(pairs),
    }


def family_block(preludes: dict[str, Prelude], pairs: dict[str, list[Pair]]) -> dict:
    """The three preludes pooled -- printed only where pooling is honest (n = 3 pieces)."""
    everything = [q for number in _FAMILY for q in pairs[number]]
    new = [q for q in everything if q.transition == "new_shape"]
    return {"pairs": len(everything), "transitions": _histogram([q.transition for q in everything]),
            "context": _histogram([q.context for q in everything]),
            "newness": stat_newness(everything), "new_shape_newness_by_context": stat_newness_by_context(everything),
            "distance": stat_distance(everything), "role_moves": stat_role_moves(everything),
            "family_moves": stat_family_moves(everything), "slot_0": stat_slot_0(everything),
            "seams": stat_seams(everything),
            "seam_landing": stat_seam_landing(everything), "seam_direction": stat_seam_direction(everything),
            "m_e_seam_sizes": stat_seam_sizes(everything),
            "new_shapes": len(new),
            "note": "n = 3 pieces on three different tilings (half bar, beat, beat): pooled counts are a "
                    "convenience, and every design number should be read per prelude above."}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, required=True, help="canonical.db (opened read-only)")
    ap.add_argument("--out", type=Path, default=_OUT, help="output YAML path")
    args = ap.parse_args(argv)
    assert args.db.is_file(), f"corpus DB not found: {args.db} (it lives in the main checkout's corpus/)"
    conn = open_ro(str(args.db))
    require_current_interpret(conn, str(args.db))
    stamp = to_json(stamp_of(conn, str(args.db)))
    ids = FIG.resolve_slice(conn, _FAMILY)
    docs = {name: _load_yaml(name) for name in _INPUTS}
    _check_inputs(docs, stamp, ids)
    preludes = {number: build(conn, number, movement, docs) for number, movement in ids.items()}
    pairs = {number: pairs_of(p) for number, p in preludes.items()}
    doc = {
        "meta": {"measure": "M-B how new a new shape is, M-C tile patterns inside the bar, M-D tile seam intervals",
                 "tool": "tools/mine_cello_prelude_shape.py",
                 "slice": {"catalog": "BWV", "catalog_numbers": list(_FAMILY), "ordinal": 1, "preferred": True,
                           "query": " ".join(FIG._SLICE_SQL.split())},
                 "movement_ids": dict(ids), "corpus": stamp, "interpret_version": INTERPRET_VERSION,
                 "harmonic_authority": "the HAND root grid (_HAND_ROOTS in tools/mine_cello_prelude_chains.py, "
                                       "imported, published by chains.yaml); the M2 chord reader is not read here",
                 "inputs": {name: {"path": f"data/mined/cello_preludes/{path.name}", "sha256": _sha256(path)}
                            for name, path in sorted(_INPUTS.items())},
                 "parameters": {"step_max_semitones": FIG._STEP_MAX,
                                "distance": "slots whose chord-member role changes + interval positions whose "
                                            "profile token changes; defined only at equal onset counts"},
                 "notes": ["Bars are 1-based; positions are bar:beat with the beat in denominator units.",
                           "A SLOT is one onset of the tile; a member is read from its TOP note over the hand root.",
                           "pair_rows: A>B transition context [bar] familyA>familyB d= roles= prof= "
                           "C/c contour string kept, M/m member map kept, R rhythm changed, 2 returns to the "
                           "tile two back, seam= [low landing is the tile's lowest note], then B's member map.",
                           "n = 3 preludes: several devices occur once, and the rows say so."]},
        "validation": {"hand_grid": CEN.validate_hand_grid(docs["chains"]),
                       "hand_pairs": validate_hand(preludes, pairs),
                       "hand_bar_patterns": validate_hand_bars(preludes)},
        "family": family_block(preludes, pairs),
        "preludes": {p.label: measure(p, pairs[number], docs) for number, p in preludes.items()},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=160,
                                                 allow_unicode=False), encoding="utf-8")
    print(f"hand pairs: {doc['validation']['hand_pairs']['agree']} "
          f"({doc['validation']['hand_pairs']['disagreements']} disagreements)")
    print(f"hand bar patterns: {doc['validation']['hand_bar_patterns']['agree']}")
    for label, block in doc["preludes"].items():
        print(label, block["m_c_bar_patterns"]["pattern"], "| new shapes keeping the contour string:",
              block["m_b_newness"]["new_shape"]["contour_string_kept"], "/",
              block["m_b_newness"]["new_shape"]["n"])
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
