# lawcheck: M008 measurement tool, one function per statistic
r"""Measure the FIGURE'S NEXT MOVE GIVEN THE HARMONY in Bach's solo-cello preludes, and their SCALE RUNS
(cello-prelude round 2, S1: cello_prelude.md S5 gaps G1 and G8).

    .venv\Scripts\python.exe tools\mine_cello_prelude_succession.py --db D:\projects\serenda\corpus\canonical.db

Writes data/mined/cello_preludes/succession.yaml. A measurement, never a gate: exit code 0.

POPULATION. The family ruled 2026-09-17 (cello_prelude.md S6 R1): the preferred movement 1 of BWV 1007,
1008 and 1009, selected by catalogue with the figures tool's own query, never by id. Each is one metre
segment (asserted).

INPUTS -- REUSED, never re-derived; each is asserted to carry this DB's corpus stamp and movement ids:
  * figures.yaml (M4): the figure unit, each tile's exact / shape / contour id and engine class, the re-fit
    slot moves and kinds, the >= 7-note scale runs. The tiles are rebuilt with the figures tool's own
    functions (`load_sections`, `make_tiles`, `id_map`) so every tile's notes are at hand, and the rebuilt
    tile list is asserted EQUAL row for row to figures.yaml's `tiles_list`; the transition counts, every
    re-fit's slot moves and the re-fit kinds are asserted equal to its `refit` block. BWV 1008 has NO
    unit there (figures tiled it by the bar): it is tiled HERE by the notated BEAT with the same
    functions, its ids are this tool's, and the data says so (`tile_source`).
  * implied_harmony.yaml (M2): the chord grid, read into chord windows by the strands tool's
    `_chord_windows` (its `_harmony_doc` asserts stamp, interpret version and ids). A note's chord is the
    window holding its onset (`_host`); its FUNCTION root / third / fifth / seventh / nct is `_function`.
  * arc.yaml (M1): pedals, cadences, half cadences, tonicisations, phases, key regions.
  * strands.yaml (M3): the chord-window bass / top series (a cross-check on the pedal reading; the
    chord-window role of a scale run's end notes).
  * register.yaml (M5): the apex and nadir pitch and the extreme band.

METHOD.
  * TRANSITION of an adjacent tile pair (A, B), figures' definitions: EXACT REPEAT = one exact id (the id is
    transposition-invariant, so the repeat's shift is reported); REFIT =
    one shape id, different exact ids; NEW SHAPE = different shape ids, with B's COARSE FAMILY read from
    B's engine class through figures' own map (arpeggio and alternation = leaping, scale = stepwise,
    mixed, held and repeat = held).
  * TILE CHORD: the chord window covering the most of the tile (ties to the earlier window).
  * HARMONIC CONTEXT of a pair, exclusive, first rule that fires: UNEXPLAINED (a tile has no chord);
    SAME CHORD (root and quality); QUALITY ONLY (same root); PEDAL ROOT CHANGE (the root changes over a
    HELD BASS: one arc.yaml BASS pedal covers both tiles' bars AND its pitch is the lowest pitch of both
    tiles); else the ROOT MOTION by interval class: fifth_down (+5), fifth_up (+7), step_up (+1/+2),
    step_down (-1/-2), third_up (+3/+4), third_down (-3/-4), tritone. ROOT MOTION is also tabulated
    without the pedal rule, and the context again under the arc bar-level pedal alone (sensitivity).
    The tile-level clause was added after the first run: arc's 2-bar "pedals" are bar-lowest pitches, so
    a falling-fifth chain whose second chord sounds the first chord's bass as its fifth (BWV 1009 bars
    9-10) or a bass that steps (BWV 1008 bars 21-22) read as pedals; hand-read bass-held agreed with the
    arc reading 20/24, with the tile clause 23/24. BAR LINE: B starts a bar.
  * REFITS: per slot (event index; one shape is one onset grid) the TOP-note move B - A, figures'
    reading. A moved note's function in its own old chord and in its own new chord. NEAREST CHORD TONE:
    the new pitch is a tone of its new chord and no tone of that chord lies closer to the old pitch
    (distance 0 counts, so a note that LEAVES a common tone is never nearest); NEAREST OTHER: the same at a
    distance of at least a semitone (M2's seventh readings make many old notes "common"). A pair's KIND,
    first that fires: top_line_held (no top note moves); all_slots_same_move (every slot moves by one
    semitone amount or one GENERIC size, so +1 and +2 are both "a step": figures' transposed /
    diatonic-transposed); one_slot_moves; held_slots_rest_same_move (some slots hold, the rest move by one
    amount or generic size: e.g. every upper note up a step over a held bass); mixed_moves_all_steps
    (different generic moves, all <= 2 semitones); mixed_moves_with_leap. The kinds were settled after the
    first run: its "voice-leading = every moved note on a nearest chord tone" rule failed on every figure
    whose neighbour-note slot moves with its chord tone (BWV 1007 1:3>2:1). The BASS SLOT is A's first slot holding A's
    lowest pitch; B's lowest pitch at that slot HOLDS, or moves to the new chord's ROOT, to another
    chord tone, or to a non-chord tone.
  * NEW-SHAPE COINCIDENCES at the boundary where B starts: the BAR LINE; an ARRIVAL (arc cadence, half
    cadence or tonicisation point) inside B; an arc pedal (any position) STARTING in B or ENDING in the
    bar before B; a REGISTER EXTREME entered (B sounds a pitch within register.yaml's band of the apex or
    nadir and A does not); a PHASE boundary; a KEY REGION change. BASELINE: each event series rotated
    circularly by every whole number of bars (bar-aligned events stay bar-aligned, so the bar line is
    not tested this way but by its own split): the mean coincidence count over rotations and how many
    rotations reach the observed count.
  * SCALE RUNS (G8): every maximal run of >= `_RUN_MIN_NOTES` consecutive top notes stepping 1-2
    semitones in one direction -- figures' scale-run rule (`_scale_runs`) at a lower floor, a run's last
    note free to open the next; the runs of >= 7 notes are asserted equal to figures.yaml's
    `scale_runs`. Per run: start and end FUNCTION in their own chords, span, direction, metric LEVEL of
    start and end (strands' `_level`), the chord move start -> end, and the ROLE of the start and end
    notes in their figure window (the tile: BASS = its lowest pitch, TOP = its highest, INNER, ONLY for a
    one-pitch window) and in their chord window (strands.yaml series); whether the end lies in a later
    window than the start, and whether it is that chord window's first onset. BASELINE: the same roles
    and first-onset counts over every note of the prelude.
  * BAR-LEVEL SENSITIVITY: the transitions and their harmonic context again with the BAR as the tile (for
    1007 and 1009 a coarser unit than figures.yaml's; for 1008 figures.yaml's own tiling, asserted equal).
  * HAND CHECKS (`_HAND_PAIRS`): tile pairs read from a note dump of the DB BEFORE this tool first ran --
    transition, B's family where it is plain, a chord reading by hand, the bass held, the bar line --
    scored against the tool. The hand chord is NOT M2's: a disagreement there measures the reader.

Deterministic: no RNG, sorted iteration, exact Fractions for time.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import yaml

import mine_cello_prelude_figures as FIG
import mine_cello_prelude_strands as STR
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import open_ro, pitch_name

_REPO: Path = Path(__file__).resolve().parents[1]
_DATA: Path = _REPO / "data" / "mined" / "cello_preludes"
_OUT: Path = _DATA / "succession.yaml"
_FIGURES_YAML: Path = _DATA / "figures.yaml"
_ARC_YAML: Path = _DATA / "arc.yaml"
_STRANDS_YAML: Path = _DATA / "strands.yaml"
_REGISTER_YAML: Path = _DATA / "register.yaml"
_HEADER: str = ("# Cello-prelude round 2, S1 -- the figure's next move given the harmony (G1) and scale runs (G8).\n"
                "# Generated by tools/mine_cello_prelude_succession.py; do not hand-edit. Method: the tool's docstring.\n"
                "# Regenerate: .venv\\Scripts\\python.exe tools\\mine_cello_prelude_succession.py --db <main>\\corpus\\canonical.db\n")

_CATALOG: str = "BWV"
_ORDINAL: int = 1
_FAMILY: tuple[str, ...] = ("1007", "1008", "1009")
_OCTAVE: int = 12
_RUN_MIN_NOTES: int = 4
_REFIT_MIN_EVENTS: int = 2          # figures' refit census skips a first tile of fewer events
_FIGURES_RUN_MIN_NOTES: int = 7    # figures.yaml's scale-run floor (FIG._SCALE_MIN_NOTES), the cross-check
_ROUND: int = 2
_TRANSITIONS: tuple[str, ...] = ("exact_repeat", "refit", "new_shape")
# Root motion by the upward pitch-class interval from the old root to the new.
_ROOT_MOTION: dict[int, str] = {1: "step_up", 2: "step_up", 3: "third_up", 4: "third_up", 5: "fifth_down",
                                6: "tritone", 7: "fifth_up", 8: "third_down", 9: "third_down",
                                10: "step_down", 11: "step_down"}
_MOTIONS: tuple[str, ...] = ("same", "fifth_down", "fifth_up", "step_up", "step_down", "third_up",
                             "third_down", "tritone", "unexplained")
_CONTEXTS: tuple[str, ...] = ("same_chord", "quality_only", "pedal_root_change", "fifth_down", "fifth_up",
                              "step_up", "step_down", "third_up", "third_down", "tritone", "unexplained")
_FAMILIES: tuple[str, ...] = ("leaping", "stepwise", "mixed", "held")
_EVENTS: tuple[str, ...] = ("arrival", "pedal_start", "pedal_end", "register_extreme", "phase_boundary",
                            "key_region_change")
_ROLES: tuple[str, ...] = ("bass", "top", "inner", "only")
_REFIT_KINDS: tuple[str, ...] = ("all_slots_same_move", "held_slots_rest_same_move", "one_slot_moves", "mixed_moves_all_steps",
                                 "mixed_moves_with_leap", "top_line_held")
_FUNCTIONS: tuple[str, ...] = ("root", "third", "fifth", "seventh", "nct", "unexplained")
_LEVELS: tuple[str, ...] = ("bar", "half_bar", "beat", "sub_beat", "sub_sub_beat", "finer")
_BASS: str = "bass"
_UNEXPLAINED: str = "unexplained"

# HAND-READ TILE PAIRS, read from a note dump of canonical.db (pitches per onset) BEFORE the first run:
# (work, tile A position 'bar:beat', transition, B's coarse family when plain else None, context by hand,
#  root motion by hand ('same' when the root holds), bass held (one bass pitch re-struck under both tiles, as
#  read by hand), B starts a bar, what was read). Hand chords follow M2's convention for a diminished seventh
#  (the leading tone is the root) and read a third-less dominant as the dominant; None = not readable by hand.
#  One entry was corrected after the first run, a transcription slip, not a re-reading: 1007 37:3 -> 38:1 had
#  "B starts a bar" entered False.
_HAND_PAIRS: tuple[tuple[str, str, str, str | None, str | None, str | None, bool, bool, str], ...] = (
    ("1007", "1:3", "refit", None, "pedal_root_change", "fifth_down", True, True,
     "G2 D3 B3 A3 B3 D3 B3 D3 -> G2 E3 C4 B3 C4 E3 C4 E3: G -> C/G, same profile, G2 re-struck"),
    ("1007", "2:3", "refit", None, "pedal_root_change", "step_up", True, True,
     "G2 E3 C4 B3 C4 E3 C4 E3 -> G2 F#3 C4 B3 C4 F#3 C4 F#3: C/G -> F#+C (rootless D7) over G2"),
    ("1007", "4:1", "refit", None, "same_chord", "same", True, False,
     "G2 G3 B3 A3 B3 G3 B3 G3 -> ... B3 F#3: G throughout, last slot G3 -> F#3"),
    ("1007", "5:1", "new_shape", "mixed", "same_chord", "same", False, False,
     "G2 E3 B3 A3 B3 G3 F#3 G3 -> E3 G3 F#3 G3 B2 D3 C#3 B2: Em (7) both halves, lowest G2 -> B2"),
    ("1007", "6:3", "new_shape", None, "fifth_down", "fifth_down", False, True,
     "C#3 G3 A3 G3 A3 G3 A3 G3 -> F#3 A3 D4 C#4 D4 A3 G3 A3: A7 -> D"),
    ("1007", "14:3", "new_shape", None, "fifth_up", "fifth_up", False, True,
     "G3 F#3 E3 D3 C3 B2 A2 G2 -> F#2 C3 D3 C3 D3 C3 D3 C3: G scale -> D7/F#"),
    ("1007", "17:3", "refit", None, "pedal_root_change", "step_up", True, True,
     "G2 C3 E3 D3 E3 C3 E3 C3 -> G2 F#3 C4 B3 C4 F#3 C4 F#3: C/G -> rootless D7 over G2, up an octave-ish"),
    ("1007", "29:3", "refit", None, "same_chord", "same", False, True,
     "D3 C4 B3 A3 G3 F#3 E3 D3 -> C3 B3 A3 G3 F#3 E3 D3 C3: D7 over a falling bass D -> C (D7/C)"),
    ("1007", "37:3", "refit", None, None, None, True, True,
     "G3 D3 G#3 D3 A3 D3 A#3 D3 -> B3 D3 C4 D3 C#4 D3 D4 D3: chromatic climb over D3, no chord by hand"),
    ("1007", "39:1", "exact_repeat", None, "same_chord", "same", True, False,
     "G4 B3 D3 B3 G4 B3 G4 B3 twice: G/D"),
    ("1007", "39:3", "refit", None, "pedal_root_change", "fifth_up", True, True,
     "G4 B3 D3 B3 G4 B3 G4 B3 -> G4 A3 D3 A3 G4 A3 G4 A3: G/D -> D7 without third over D3"),
    ("1008", "1:1", "new_shape", "held", "same_chord", "same", False, False,
     "D3 F3 (eighths) -> A3 alone: D minor"),
    ("1008", "1:3", "new_shape", None, "fifth_up", "fifth_up", False, True,
     "(A3 held) F3 E3 D3 -> C#3 E3 G3 A3: Dm -> A7 (b9 Bb follows)"),
    ("1008", "21:3", "refit", None, "step_up", "step_up", False, True,
     "D3 B3 A3 G#3 -> C3 A3 G3 F3: E7 -> F, lowest D3 -> C3"),
    ("1008", "43:3", "new_shape", None, "quality_only", "same", True, True,
     "E4 A3 F4 A3 -> G4 E4 C#4 E4: A over A3 -> A7, A3 re-struck in bar 44"),
    ("1008", "54:3", "new_shape", None, "step_up", "step_up", False, True,
     "A2 G2 F2 E2 -> D2 A2 D3 E3: C#dim7 (C#2+A#2+G3 on the downbeat) -> Dm; the scale lands on D2"),
    ("1009", "1:3", "new_shape", "held", "same_chord", "same", False, True,
     "C3 G2 E2 G2 -> C2 held: C major"),
    ("1009", "9:3", "new_shape", None, "fifth_down", "fifth_down", False, True,
     "G3 B3 F#3 B3 -> E3 D3 E3 F#3: Bm7 -> Em7"),
    ("1009", "10:1", "new_shape", "stepwise", "same_chord", "same", False, False,
     "E3 D3 E3 F#3 -> G3 F#3 E3 D3: Em7"),
    ("1009", "10:3", "new_shape", None, "fifth_down", "fifth_down", False, True,
     "C3 E3 B2 E3 -> A2 G3 A3 B3: Em7 -> Am7"),
    ("1009", "45:1", "exact_repeat", None, "same_chord", "same", True, False,
     "G2 B3 F4 B3 twice: G7"),
    ("1009", "45:3", "refit", None, "pedal_root_change", "fifth_down", True, True,
     "G2 B3 F4 B3 -> G2 C4 E4 C4: G7 -> C/G, B3 -> C4 and F4 -> E4"),
    ("1009", "46:3", "new_shape", None, "pedal_root_change", "step_up", True, True,
     "G2 C4 E4 C4 -> G2 C4 D4 C4: C/G -> D7/G (C4 the seventh, A3 by beat 3)"),
    ("1009", "47:1", "new_shape", None, "same_chord", "same", True, False,
     "G2 C4 D4 C4 -> G2 B3 D4 B3: D7/G, C4 -> B3 passing"),
)


@dataclass(frozen=True)
class Prelude:
    """One prelude's tiles, chord windows and reused round-1 blocks."""
    number: str
    label: str
    movement: int
    section: FIG.Section
    part: STR.Part
    tiles: tuple[FIG.Tile, ...]
    exact_ids: tuple[int, ...]
    shape_ids: tuple[int, ...]
    tile_source: str
    windows: tuple[STR.Window, ...]
    starts: tuple[Fraction, ...]
    fig: dict
    arc: dict
    register: dict
    series: dict

    @property
    def length(self) -> Fraction:
        return self.tiles[0].length

    @property
    def bars(self) -> int:
        return self.section.bar_hi - self.section.bar_lo + 1

    def tile_index(self, offset: Fraction) -> int:
        return int((offset - self.section.start) / self.length)  # lawcheck: L028 time over the tile length, a coordinate conversion to a tile index

    def where(self, bar: int) -> float:
        return round((bar - self.section.bar_lo) / self.bars, _ROUND + 1)


@dataclass(frozen=True)
class Pair:
    """Two adjacent tiles and what lies between them."""
    index: int                   # tile index of A
    a: FIG.Tile
    b: FIG.Tile
    transition: str
    family_a: str
    family: str                  # B's coarse family
    chord_a: STR.Chord | None
    chord_b: STR.Chord | None
    context: str
    motion: str
    arc_pedal: bool              # one arc.yaml bass pedal covers both tiles' bars
    pedal: bool                  # ... and its pitch is the lowest pitch of both tiles (a held bass)
    context_arc_pedal: str       # the context with the arc bar-level pedal alone (sensitivity)
    tile_bass_same: bool         # A's lowest pitch is B's lowest pitch
    strands_bass_same: bool | None   # the two tile starts lie in different chord windows with one bass pitch
    bar_line: bool


# ------------------------------------------------------------------------------------------ inputs


def _load(path: Path) -> dict:
    assert path.is_file(), (f"{path} is missing. It is an input of this measurement: regenerate it with its "
                            f"round-1 tool (tools\\mine_cello_prelude_*.py) first.")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path}: expected a YAML mapping at the top"
    return doc


def check_inputs(docs: dict[str, dict], stamp: dict, ids: dict[str, int]) -> None:
    """Every reused YAML was mined from THIS corpus generation, with these movement ids."""
    for name, got in (("figures", docs["figures"]["meta"]["corpus"]), ("arc", docs["arc"]["meta"]["corpus"]),
                      ("strands", docs["strands"]["meta"]["corpus"]),
                      ("register", docs["register"]["meta"]["corpus_stamp"])):
        assert got == stamp, (f"{name}.yaml was mined from another corpus generation ({got}) than this DB "
                              f"({stamp}); re-run tools\\mine_cello_prelude_{name}.py on this DB first")
    for number, movement in ids.items():
        label = f"BWV {number}"
        for name, got in (("figures", docs["figures"]["meta"]["movement_ids"][number]),
                          ("arc", docs["arc"]["meta"]["movement_ids"][label]),
                          ("strands", docs["strands"]["meta"]["movements"][label]),
                          ("register", docs["register"]["meta"]["movement_ids"][number])):
            assert got == movement, f"{name}.yaml: {label} is movement {got}, the DB says {movement}"


def tile_rows(section: FIG.Section, tiles: tuple[FIG.Tile, ...]) -> list[str]:
    """figures.yaml's `tiles_list` rows for these tiles (its own format, ids numbered by first appearance)."""
    exact = FIG.id_map([t.exact for t in tiles])
    shape = FIG.id_map([t.shape for t in tiles])
    contour = FIG.id_map([FIG.contour_key(t) for t in tiles])
    return [f"{FIG.tile_pos(section, tiles, i)} E{exact[t.exact]} S{shape[t.shape]} C{contour[FIG.contour_key(t)]} "
            f"{t.engine} {pitch_name(t.events[0].top) if t.events else '-'}" for i, t in enumerate(tiles)]


def tiles_of(section: FIG.Section, fig: dict) -> tuple[tuple[FIG.Tile, ...], tuple[int, ...], tuple[int, ...], str]:
    """The tiles by figures.yaml's unit (its tile list asserted equal), else by the notated beat."""
    lag = fig["unit"]["lag_whole_notes"]
    length = Fraction(lag) if lag is not None else FIG.beat_unit(section)
    tiles = FIG.make_tiles(section, length)
    exact = FIG.id_map([t.exact for t in tiles])
    shape = FIG.id_map([t.shape for t in tiles])
    if lag is not None:
        assert tile_rows(section, tiles) == fig["figures"]["tiles_list"], (
            "the rebuilt tiles differ from figures.yaml's tiles_list; figures.yaml is stale against the "
            "figures tool: re-run tools\\mine_cello_prelude_figures.py")
        source = f"figures.yaml unit ({lag} whole note); tile list asserted equal to its tiles_list"
    else:
        assert fig["tile_whole_notes"] == FIG._fmt(section.bar_len), (
            f"figures.yaml has no unit but tiles by {fig['tile_whole_notes']}, not the bar; its method changed")
        source = (f"figures.yaml has NO unit (tiled there by the bar); tiled here by the notated beat "
                  f"({FIG._fmt(length)} whole note) with the figures tool's functions; ids are this tool's")
    return tiles, tuple(exact[t.exact] for t in tiles), tuple(shape[t.shape] for t in tiles), source


def build(conn: sqlite3.Connection, number: str, movement: int, docs: dict[str, dict]) -> Prelude:
    """One prelude: figures' section and tiles, strands' part and chord windows, the round-1 blocks."""
    label = f"{_CATALOG} {number}"
    _grid, sections = FIG.load_sections(conn, movement)
    assert len(sections) == 1, f"{label}: {len(sections)} metre segments; this measurement expects one"
    section = sections[0]
    fig = docs["figures"]["movements"][number]["sections"][0]
    assert fig["bars"] == [section.bar_lo, section.bar_hi], f"{label}: figures.yaml bars {fig['bars']}"
    tiles, exact_ids, shape_ids, source = tiles_of(section, fig)
    assert len(tiles) == section.bar_len / tiles[0].length * (section.bar_hi - section.bar_lo + 1), (  # lawcheck: L028 tiles per bar times bars, a count
        f"{label}: the tile length does not divide the bar")
    tones, grid, _counts = STR._tones(conn, movement)
    parts = STR._parts(conn, number, movement, docs["harmony"]["parts"], tones, grid)
    assert len(parts) == 1, f"{label}: {len(parts)} implied_harmony parts"
    part, block = parts[0]
    windows = tuple(STR._chord_windows(part, block))
    registers = [p for p in docs["register"]["preludes"] if p["catalog_number"] == number]
    assert len(registers) == 1 and len(registers[0]["parts"]) == 1, f"{label}: register.yaml has no single part"
    columns = docs["strands"]["parts"][label]["chord_window_series"]["columns"]
    series = {row[0]: dict(zip(columns, row)) for row in docs["strands"]["parts"][label]["chord_window_series"]["rows"]}
    return Prelude(number=number, label=label, movement=movement, section=section, part=part, tiles=tiles,
                   exact_ids=exact_ids, shape_ids=shape_ids, tile_source=source, windows=windows,
                   starts=tuple(w.lo for w in windows), fig=fig, arc=docs["arc"]["parts"][label],
                   register=registers[0]["parts"][0]["register"], series=series)


# ----------------------------------------------------------------------------------------- reading


def note_chord(p: Prelude, onset: Fraction) -> STR.Chord | None:
    host = STR._host(list(p.windows), list(p.starts), onset)
    return host.chord if host is not None else None


def function_of(p: Prelude, onset: Fraction, midi: int) -> str:
    return STR._function(note_chord(p, onset), midi) or _UNEXPLAINED


def tile_chord(p: Prelude, tile: FIG.Tile) -> STR.Chord | None:
    """The chord window covering the most of the tile, ties to the earlier."""
    end = tile.start + tile.length
    cover = [(min(w.hi, end) - max(w.lo, tile.start), -i, w) for i, w in enumerate(p.windows)  # lawcheck: L028 overlap of two time spans, same unit
             if w.lo < end and w.hi > tile.start]
    if not cover:
        return None
    return max(cover, key=lambda c: (c[0], c[1]))[2].chord


def chord_name(chord: STR.Chord | None) -> str:
    return chord.name if chord is not None else "-"


def lowest(tile: FIG.Tile) -> int | None:
    """The tile's lowest pitch; None for a silent tile (a held final chord, a rest)."""
    return min((p for e in tile.events for p in e.pitches), default=None)


def highest(tile: FIG.Tile) -> int | None:
    return max((p for e in tile.events for p in e.pitches), default=None)


def family_of(tile: FIG.Tile) -> str:
    return FIG._FAMILY_OF[tile.engine]


def bass_pedal(p: Prelude, bar_a: int, bar_b: int) -> str | None:
    """The pitch of an arc.yaml bass pedal covering both bars, None when there is none."""
    found = [q["pitch"] for q in p.arc["pedals"]
             if q["position"] == _BASS and q["bars"][0] <= bar_a and bar_b <= q["bars"][1]]
    return found[0] if found else None


def held_bass(pitch: str | None, a: FIG.Tile, b: FIG.Tile) -> bool:
    """The arc pedal pitch is the lowest pitch of both tiles."""
    return pitch is not None and bool(a.events) and bool(b.events) and pitch_name(lowest(a)) == pitch == pitch_name(lowest(b))


def strands_bass_same(p: Prelude, a: FIG.Tile, b: FIG.Tile) -> bool | None:
    """Whether the chord windows holding the two tile starts (when different) share one bass pitch."""
    wa = STR._host(list(p.windows), list(p.starts), a.start)
    wb = STR._host(list(p.windows), list(p.starts), b.start)
    if wa is None or wb is None or wa is wb:
        return None
    ra, rb = p.series.get(f"{wa.bar}.{wa.index}"), p.series.get(f"{wb.bar}.{wb.index}")
    if ra is None or rb is None:
        return None
    return ra["bass"] == rb["bass"]


def root_motion(a: STR.Chord | None, b: STR.Chord | None) -> str:
    if a is None or b is None:
        return _UNEXPLAINED
    if a.root == b.root:
        return "same"
    return _ROOT_MOTION[(b.root - a.root) % _OCTAVE]  # lawcheck: L028 pitch-class interval fold


def context_of(a: STR.Chord | None, b: STR.Chord | None, pedal: bool) -> str:
    """The exclusive harmonic context (module docstring)."""
    motion = root_motion(a, b)
    if motion == _UNEXPLAINED:
        return motion
    if motion == "same":
        return "same_chord" if a.quality == b.quality else "quality_only"
    return "pedal_root_change" if pedal else motion


def transition_of(p: Prelude, i: int) -> str:
    if p.exact_ids[i] == p.exact_ids[i + 1]:
        return "exact_repeat"
    return "refit" if p.shape_ids[i] == p.shape_ids[i + 1] else "new_shape"


def pairs_of(p: Prelude) -> list[Pair]:
    out: list[Pair] = []
    for i, (a, b) in enumerate(zip(p.tiles, p.tiles[1:])):
        ca, cb = tile_chord(p, a), tile_chord(p, b)
        arc_pitch = bass_pedal(p, a.bar, b.bar)
        pedal = held_bass(arc_pitch, a, b)
        out.append(Pair(index=i, a=a, b=b, transition=transition_of(p, i), family_a=family_of(a), family=family_of(b),
                        chord_a=ca, chord_b=cb, context=context_of(ca, cb, pedal), motion=root_motion(ca, cb),
                        arc_pedal=arc_pitch is not None, pedal=pedal,
                        context_arc_pedal=context_of(ca, cb, arc_pitch is not None), tile_bass_same=lowest(a) is not None and lowest(a) == lowest(b), strands_bass_same=strands_bass_same(p, a, b),
                        bar_line=b.bar != a.bar))
    return out


def pos(p: Prelude, tile: FIG.Tile) -> str:
    return FIG.position(p.section, tile.start)


# --------------------------------------------------------------------------- agreement with figures


def agreement_with_figures(p: Prelude, pairs: list[Pair]) -> dict:
    """Transition counts, re-fit slot moves and re-fit kinds equal to figures.yaml (where it tiled this unit)."""
    counts = Counter(q.transition for q in pairs)
    if p.fig["unit"]["lag_whole_notes"] is None:
        return {"applies": False, "why": "figures.yaml has no unit for this prelude; tiled here by the beat"}
    ref = p.fig["figures"]["refit"]
    assert figures_counts(pairs) == (ref["exact_repeat"], ref["shape_kept_refit"], ref["shape_changed"]), (
        f"{p.label}: transition counts {dict(counts)} differ from figures.yaml's refit block")
    mine = [refit_example(p, q) for q in pairs if q.transition == "refit" and len(q.a.events) >= _REFIT_MIN_EVENTS]
    assert mine == ref["examples"], f"{p.label}: re-fit slot moves differ from figures.yaml's refit examples"
    kinds = Counter(figures_refit_kind(q) for q in pairs if q.transition == "refit" and len(q.a.events) >= _REFIT_MIN_EVENTS)
    assert dict(sorted(kinds.items())) == ref["refit_kinds"], f"{p.label}: re-fit kinds {dict(kinds)} differ"
    return {"applies": True, "tiles_list_rows_equal": len(p.tiles), "transition_counts_equal": True,
            "single_onset_refits_figures_census_skips": single_onset_refits(pairs),
            "refit_examples_equal": len(mine), "refit_kinds_equal": dict(sorted(kinds.items()))}


def single_onset_refits(pairs: list[Pair]) -> int:
    """Same-shape pairs whose first tile holds one onset: a refit here, counted by neither of figures' census
    columns (its `refit_census` skips a tile of < 2 events)."""
    return sum(1 for q in pairs if q.transition == "refit" and len(q.a.events) < _REFIT_MIN_EVENTS)


def figures_counts(pairs: list[Pair]) -> tuple[int, int, int]:
    """(exact repeats, re-fits, shape changes) as figures.yaml's census counts them."""
    return (sum(1 for q in pairs if q.transition == "exact_repeat"),
            sum(1 for q in pairs if q.transition == "refit" and len(q.a.events) >= _REFIT_MIN_EVENTS),
            sum(1 for q in pairs if q.transition == "new_shape"))


def refit_example(p: Prelude, q: Pair) -> str:
    deltas = slot_moves(q)
    return f"{pos(p, q.a)}->{pos(p, q.b)} [{' '.join(f'{d:+d}' for d in deltas)}]"


def slot_moves(q: Pair) -> list[int]:
    return [eb.top - ea.top for ea, eb in zip(q.a.events, q.b.events)]


def figures_refit_kind(q: Pair) -> str:
    """figures.yaml's own re-fit kind rule (`refit_census`), for the equality check."""
    deltas = slot_moves(q)
    if len(set(deltas)) == 1:
        return "transposed"
    if 0 not in deltas and len({FIG.generic(d) for d in deltas}) == 1:
        return "diatonic-transposed"
    return "partial" if 0 in deltas else "free"


# ------------------------------------------------------------------------------ conditional tables


def _transition_counts(pairs: list[Pair]) -> dict[str, int]:
    c = Counter(q.transition for q in pairs)
    return {t: c[t] for t in _TRANSITIONS} | {"n": len(pairs)}


def stat_transition_given(pairs: list[Pair], key: str, order: tuple[str, ...]) -> dict:
    """Per value of a pair field (context / motion): the transition counts."""
    return {v: _transition_counts(sub) for v in order if (sub := [q for q in pairs if getattr(q, key) == v])}


def stat_field_given_transition(pairs: list[Pair], key: str, order: tuple[str, ...]) -> dict:
    """The reverse: per transition class, the counts of a pair field's values."""
    out: dict[str, dict] = {}
    for t in _TRANSITIONS:
        c = Counter(getattr(q, key) for q in pairs if q.transition == t)
        out[t] = {"n": sum(c.values())} | {v: c[v] for v in order if c[v]}
    return out


def stat_bar_line(pairs: list[Pair]) -> dict:
    """Transitions at a bar line and inside a bar, overall and per context."""
    out: dict[str, dict] = {"all": {"at_bar_line": _transition_counts([q for q in pairs if q.bar_line]),
                                    "inside_bar": _transition_counts([q for q in pairs if not q.bar_line])}}
    for ctx in _CONTEXTS:
        sub = [q for q in pairs if q.context == ctx]
        if sub:
            out[ctx] = {"at_bar_line": _transition_counts([q for q in sub if q.bar_line]),
                        "inside_bar": _transition_counts([q for q in sub if not q.bar_line])}
    return out


def stat_root_change_by_pedal(pairs: list[Pair]) -> dict:
    """Root-changing pairs split by whether the bass is held (the pedal rule)."""
    moving = [q for q in pairs if q.motion not in ("same", _UNEXPLAINED)]
    return {"bass_pedal": _transition_counts([q for q in moving if q.pedal]),
            "no_bass_pedal": _transition_counts([q for q in moving if not q.pedal]),
            "bass_pedal_by_root_motion": stat_transition_given([q for q in moving if q.pedal], "motion", _MOTIONS)}


def stat_new_shape_family(pairs: list[Pair]) -> dict:
    """New shapes: B's coarse family per context, and the family change A -> B."""
    new = [q for q in pairs if q.transition == "new_shape"]
    by_context: dict[str, dict] = {}
    for ctx in _CONTEXTS:
        c = Counter(q.family for q in new if q.context == ctx)
        if c:
            by_context[ctx] = {"n": sum(c.values())} | {f: c[f] for f in _FAMILIES if c[f]}
    moves = Counter(f"{q.family_a}>{q.family}" for q in new)
    return {"family": {f: sum(1 for q in new if q.family == f) for f in _FAMILIES},
            "family_given_context": by_context,
            "family_kept": sum(1 for q in new if q.family == q.family_a),
            "family_changed": sum(1 for q in new if q.family != q.family_a),
            "family_moves": {k: moves[k] for k in sorted(moves)}}


def stat_pedal_crosscheck(pairs: list[Pair]) -> dict:
    """Root-changing pairs: arc.yaml's bar-level bass pedal against the tile lowest pitch, the pedal rule and
    strands' chord-window bass."""
    moving = [q for q in pairs if q.motion not in ("same", _UNEXPLAINED)]
    tile = Counter((q.arc_pedal, q.tile_bass_same) for q in moving)
    strands = Counter((q.arc_pedal, q.strands_bass_same) for q in moving if q.strands_bass_same is not None)
    return {"root_changing_pairs": len(moving),
            "arc_pedal": sum(1 for q in moving if q.arc_pedal), "pedal_rule_held_bass": sum(1 for q in moving if q.pedal),
            "arc_pedal_vs_tile_lowest_same": {f"pedal={a},lowest_same={b}": tile[(a, b)] for a, b in sorted(tile)},
            "arc_pedal_vs_strands_window_bass_same": {f"pedal={a},bass_same={b}": strands[(a, b)]
                                                      for a, b in sorted(strands)}}


def stat_exact_repeat_shift(pairs: list[Pair]) -> dict:
    """Exact ids are transposition-invariant: the shift (B's first top note - A's) of every exact repeat, per context."""
    out: dict[str, dict] = {}
    for ctx in _CONTEXTS:
        shifts = Counter(q.b.events[0].top - q.a.events[0].top for q in pairs
                         if q.transition == "exact_repeat" and q.context == ctx and q.a.events and q.b.events)
        if shifts:
            out[ctx] = dict(sorted(shifts.items()))
    return out


def pair_rows(p: Prelude, pairs: list[Pair]) -> list[str]:
    return [f"{pos(p, q.a)}>{pos(p, q.b)} {q.transition}{'/' + q.family if q.transition == 'new_shape' else ''} "
            f"{chord_name(q.chord_a)}>{chord_name(q.chord_b)} {q.context} {q.motion}"
            f"{' bar' if q.bar_line else ''}{' pedal' if q.pedal else ''}" for q in pairs]


# ---------------------------------------------------------------------------------------- re-fits


def nearest_chord_tone(chord: STR.Chord | None, old: int, new: int, floor: int) -> bool | None:
    """The new pitch is a chord tone and no tone of the chord at >= `floor` semitones from the old pitch lies
    closer (floor 0: strict, a note leaving a common tone is never nearest; floor 1: the nearest OTHER tone)."""
    if chord is None:
        return None
    pcs = chord.pcs
    if new % _OCTAVE not in pcs:  # lawcheck: L028 pitch-class fold
        return False
    nearest = min(abs(d) for d in range(-_OCTAVE, _OCTAVE + 1)
                  if abs(d) >= floor and (old + d) % _OCTAVE in pcs)  # lawcheck: L028 pitch-class fold of a candidate pitch
    return abs(new - old) == nearest


def bass_slot_outcome(p: Prelude, q: Pair) -> tuple[str, str, bool]:
    """(outcome, the B note's function in its chord, B's lowest pitch sits at A's bass slot)."""
    lows_a = [e.pitches[0] for e in q.a.events]
    lows_b = [e.pitches[0] for e in q.b.events]
    slot = lows_a.index(min(lows_a))
    event = q.b.events[slot]
    new = event.pitches[0]
    chord = note_chord(p, event.onset)
    function = STR._function(chord, new) or _UNEXPLAINED
    kept = lows_b.index(min(lows_b)) == slot
    if new == lows_a[slot]:
        return "held", function, kept
    if chord is None:
        return _UNEXPLAINED, function, kept
    return ("to_new_root" if function == "root" else "to_nct" if function == "nct" else "to_other_chord_tone"), function, kept


def _one_amount(moves: list[int]) -> bool:
    """Every move is one semitone amount or one generic step."""
    return len(set(moves)) == 1 or len({FIG.generic(d) for d in moves}) == 1


def refit_kind(deltas: list[int]) -> str:
    """How the top line is re-seated (module docstring, REFITS)."""
    moved = [d for d in deltas if d != 0]
    if not moved:
        return "top_line_held"
    if len(moved) == len(deltas) and _one_amount(moved):
        return "all_slots_same_move"
    if len(moved) == 1:
        return "one_slot_moves"
    if _one_amount(moved):
        return "held_slots_rest_same_move"
    return "mixed_moves_all_steps" if all(abs(d) <= FIG._STEP_MAX for d in moved) else "mixed_moves_with_leap"


def refit_row(p: Prelude, q: Pair) -> dict:
    deltas = slot_moves(q)
    moved = [s for s, d in enumerate(deltas) if d != 0]
    notes: list[dict] = []
    for s in moved:
        ea, eb = q.a.events[s], q.b.events[s]
        new_chord = note_chord(p, eb.onset)
        notes.append({"slot": s, "move": deltas[s], "old": function_of(p, ea.onset, ea.top),
                      "new": function_of(p, eb.onset, eb.top),
                      "nearest": nearest_chord_tone(new_chord, ea.top, eb.top, 0),
                      "nearest_other": nearest_chord_tone(new_chord, ea.top, eb.top, 1),
                      "left_common_tone": new_chord is not None and ea.top % _OCTAVE in new_chord.pcs})  # lawcheck: L028 pitch-class fold
    outcome, function, kept = bass_slot_outcome(p, q)
    return {"at": f"{pos(p, q.a)}>{pos(p, q.b)}", "chords": f"{chord_name(q.chord_a)}>{chord_name(q.chord_b)}",
            "context": q.context, "motion": q.motion, "moves": " ".join(f"{d:+d}" for d in deltas),
            "kind": refit_kind(deltas), "bass_slot": outcome,
            "bass_function": function, "bass_slot_kept": kept,
            "moved": [f"{n['slot']}:{n['move']:+d}:{n['old']}>{n['new']}{':nearest' if n['nearest'] else ''}"
                      f"{':nearest_other' if n['nearest_other'] and not n['nearest'] else ''}"
                      f"{':left_common' if n['left_common_tone'] else ''}" for n in notes],
            "_notes": notes}


def note_landings(notes: list[dict]) -> dict[str, int]:
    """Moved notes: by step, from / onto a chord tone, onto the nearest chord tone (strict / other), off a common tone."""
    return {"n": len(notes), "by_step": sum(1 for n in notes if abs(n["move"]) <= FIG._STEP_MAX),
            "from_chord_tone": sum(1 for n in notes if n["old"] not in ("nct", _UNEXPLAINED)),
            "to_chord_tone": sum(1 for n in notes if n["new"] not in ("nct", _UNEXPLAINED)),
            "to_nearest_chord_tone": sum(1 for n in notes if n["nearest"] is True),
            "to_nearest_other_chord_tone": sum(1 for n in notes if n["nearest_other"] is True),
            "off_a_common_tone": sum(1 for n in notes if n["left_common_tone"])}


def stat_refits(rows: list[dict]) -> dict:
    """Re-fit census: kinds, slots, sizes, function pairs, nearest-tone landings, the bass slot."""
    notes = [n for r in rows for n in r["_notes"]]
    changing = [r for r in rows if r["motion"] not in ("same", _UNEXPLAINED)]
    holding = [r for r in rows if r["motion"] == "same"]
    kinds = Counter(r["kind"] for r in rows)
    functions = Counter(f"{n['old']}>{n['new']}" for n in notes)
    return {
        "refits": len(rows),
        "kind": {k: kinds[k] for k in _REFIT_KINDS if kinds[k]},
        "kind_given_root_change": dict(sorted(Counter(r["kind"] for r in changing).items())),
        "kind_given_same_root": dict(sorted(Counter(r["kind"] for r in holding).items())),
        "kind_given_context": {c: dict(sorted(Counter(r["kind"] for r in rows if r["context"] == c).items()))
                               for c in _CONTEXTS if any(r["context"] == c for r in rows)},
        "moved_slot": dict(sorted(Counter(n["slot"] for n in notes).items())),
        "held_slot": dict(sorted(Counter(s for r in rows for s, d in enumerate(r["moves"].split()) if int(d) == 0).items())),
        "move_semitones": dict(sorted(Counter(n["move"] for n in notes).items())),
        "moved_notes_all": note_landings(notes),
        "moved_notes_given_root_change": note_landings([n for r in changing for n in r["_notes"]]),
        "moved_notes_given_same_root": note_landings([n for r in holding for n in r["_notes"]]),
        "function_old_to_new": {k: functions[k] for k, _v in sorted(functions.items(), key=lambda kv: (-kv[1], kv[0]))},
        "bass_slot_given_root_change": dict(sorted(Counter(r["bass_slot"] for r in changing).items())),
        "bass_slot_given_same_root": dict(sorted(Counter(r["bass_slot"] for r in holding).items())),
        "held_bass_function_given_root_change": dict(sorted(Counter(r["bass_function"] for r in changing
                                                                    if r["bass_slot"] == "held").items())),
        "bass_slot_kept_as_lowest": sum(1 for r in rows if r["bass_slot_kept"]),
    }


# ------------------------------------------------------------------------- new-shape coincidences


def _mark(p: Prelude, flags: list[bool], offset: Fraction) -> None:
    index = p.tile_index(offset)
    if 1 <= index < len(flags):
        flags[index] = True


def arrival_offsets(p: Prelude) -> list[Fraction]:
    """Arc cadences, half cadences and tonicisation points as offsets."""
    points = [(int(c["bar"]), Fraction(c["beat"])) for c in p.arc["cadences"]]
    points += [(int(h["bar"]), Fraction(h.get("beat") or 1)) for h in p.arc["half_cadences"]]
    for text in p.arc["tonicisations"]:
        bar, _sep, beat = text.split(" ")[0].partition(":")
        points.append((int(bar), Fraction(beat)))
    return sorted(p.part.bar_start(bar) + (beat - 1) * p.part.beat for bar, beat in points)  # lawcheck: L028 beat index to time, a coordinate conversion


def extreme_tiles(p: Prelude) -> list[bool]:
    """Tiles sounding a pitch within register.yaml's band of the apex or nadir."""
    apex, nadir = p.register["apex"], p.register["nadir"]
    top, bottom = apex["midi"] - apex["band_semitones"], nadir["midi"] + nadir["band_semitones"]
    return [bool(t.events) and (highest(t) >= top or lowest(t) <= bottom) for t in p.tiles]


def event_flags(p: Prelude) -> dict[str, list[bool]]:
    """Per tile index (the boundary where that tile starts), which events fall there."""
    n = len(p.tiles)
    flags = {name: [False] * n for name in _EVENTS}
    for offset in arrival_offsets(p):
        _mark(p, flags["arrival"], offset)
    for ped in p.arc["pedals"]:
        lo, hi = ped["bars"]
        _mark(p, flags["pedal_start"], p.part.bar_start(lo))
        if hi < p.section.bar_hi:
            _mark(p, flags["pedal_end"], p.part.bar_start(hi + 1))
    extreme = extreme_tiles(p)
    flags["register_extreme"] = [i > 0 and extreme[i] and not extreme[i - 1] for i in range(n)]
    for phase in p.arc["phases"][1:]:
        _mark(p, flags["phase_boundary"], p.part.bar_start(phase["bars"][0]))
    for region in p.arc["regions"][1:]:
        _mark(p, flags["key_region_change"],
              p.part.bar_start(region["bars"][0]) + (int(region["beat_lo"]) - 1) * p.part.beat)  # lawcheck: L028 beat index to time
    return flags


def stat_coincidence(p: Prelude, pairs: list[Pair], flags: dict[str, list[bool]]) -> dict:
    """New shapes at each event, against whole-bar circular rotations of the event series."""
    n = len(p.tiles)
    new = [False] + [q.transition == "new_shape" for q in pairs]
    per_bar = n // p.bars
    out: dict[str, dict] = {}
    for name in _EVENTS:
        ev = flags[name]
        observed = sum(1 for i in range(n) if new[i] and ev[i])
        counts = [sum(1 for i in range(n) if new[i] and ev[(i - k * per_bar) % n]) for k in range(1, p.bars)]  # lawcheck: L028 tile index rotation by whole bars, a count
        at_event = Counter(pairs[i - 1].transition for i in range(1, n) if ev[i])
        out[name] = {"events": sum(ev), "at_new_shape": observed,
                     "rotation_mean": round(sum(counts) / len(counts), _ROUND),
                     "rotations_reaching_observed": f"{sum(1 for c in counts if c >= observed)}/{len(counts)}",
                     "transitions_at_event": {t: at_event[t] for t in _TRANSITIONS}}
    return out


def stat_new_shape_bar_line(pairs: list[Pair]) -> dict:
    new = [q for q in pairs if q.transition == "new_shape"]
    return {"new_shapes": len(new), "new_shapes_at_bar_line": sum(1 for q in new if q.bar_line),
            "boundaries": len(pairs), "boundaries_at_bar_line": sum(1 for q in pairs if q.bar_line)}


def new_shape_rows(p: Prelude, pairs: list[Pair], flags: dict[str, list[bool]]) -> list[str]:
    return [f"{pos(p, q.b)} {q.family} {q.context}{' bar' if q.bar_line else ''}"
            f"{''.join(' ' + e for e in _EVENTS if flags[e][q.index + 1])}"
            for q in pairs if q.transition == "new_shape"]


# ------------------------------------------------------------------------------------ scale runs


def level_of(p: Prelude, i: int) -> str:
    """The metric level of event i's onset by strands' `_level` (it reads only onset and bar)."""
    e = p.section.events[i]
    tone = STR.Tone(midi=e.top, onset=e.onset, release=e.onset + e.ioi, group=i, bar=e.bar, ioi=e.ioi)
    return STR._level(p.part, tone)


def tile_role(tile: FIG.Tile, midi: int) -> str:
    lo, hi = lowest(tile), highest(tile)
    if lo == hi:
        return "only"
    return _BASS if midi == lo else "top" if midi == hi else "inner"


def window_role(p: Prelude, onset: Fraction, midi: int) -> tuple[str, STR.Window | None]:
    """The note's role in its chord window by strands.yaml's bass / top series."""
    host = STR._host(list(p.windows), list(p.starts), onset)
    row = p.series.get(f"{host.bar}.{host.index}") if host is not None else None
    if row is None:
        return _UNEXPLAINED, host
    name = pitch_name(midi)
    if row["bass"] == row["top"]:
        return "only", host
    return (_BASS if name == row["bass"] else "top" if name == row["top"] else "inner"), host


def chord_move(a: STR.Chord | None, b: STR.Chord | None) -> str:
    return context_of(a, b, pedal=False)


def run_spans(p: Prelude, floor: int) -> list[tuple[int, int]]:
    """Maximal one-direction stepwise top-note runs of >= floor notes (figures' `_scale_runs` rule)."""
    evs = p.section.events
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(evs) - 1:
        d = evs[i + 1].top - evs[i].top
        if not 0 < abs(d) <= FIG._STEP_MAX:
            i += 1
            continue
        j = i + 1
        while (j + 1 < len(evs) and 0 < abs(evs[j + 1].top - evs[j].top) <= FIG._STEP_MAX
               and (evs[j + 1].top - evs[j].top > 0) == (d > 0)):
            j += 1
        if j - i + 1 >= floor:
            out.append((i, j))
        i = j
    return out


def agreement_scale_runs(p: Prelude, spans: list[tuple[int, int]]) -> dict:
    """The >= 7-note runs equal figures.yaml's scale_runs."""
    evs = p.section.events
    mine = [{"at": FIG.position(p.section, evs[i].onset), "notes": j - i + 1,
             "direction": "up" if evs[j].top > evs[i].top else "down",
             "from": pitch_name(evs[i].top), "to": pitch_name(evs[j].top)}
            for i, j in spans if j - i + 1 >= _FIGURES_RUN_MIN_NOTES]
    theirs = [{k: r[k] for k in ("at", "notes", "direction", "from", "to")} for r in p.fig["rhythm"]["scale_runs"]]
    assert mine == theirs, f"{p.label}: >= 7-note scale runs differ from figures.yaml ({len(mine)} vs {len(theirs)})"
    return {"runs_of_7_plus_equal_to_figures_yaml": len(mine)}


def first_onset_in(p: Prelude, window: STR.Window) -> Fraction | None:
    return min((e.onset for e in p.section.events if window.lo <= e.onset < window.hi), default=None)


def run_row(p: Prelude, i: int, j: int) -> dict:
    evs = p.section.events
    first, last = evs[i], evs[j]
    ta, tb = p.tile_index(first.onset), p.tile_index(last.onset)
    ca, cb = note_chord(p, first.onset), note_chord(p, last.onset)
    start_window_role, wa = window_role(p, first.onset, first.top)
    end_window_role, wb = window_role(p, last.onset, last.top)
    return {"at": FIG.position(p.section, first.onset), "to_at": FIG.position(p.section, last.onset),
            "where": p.where(first.bar), "notes": j - i + 1,
            "direction": "up" if last.top > first.top else "down",
            "from": pitch_name(first.top), "to": pitch_name(last.top), "span": abs(last.top - first.top),
            "ioi": FIG._fmt(FIG.currency(evs[i:j + 1])),
            "start_level": level_of(p, i), "end_level": level_of(p, j),
            "start_function": STR._function(ca, first.top) or _UNEXPLAINED,
            "end_function": STR._function(cb, last.top) or _UNEXPLAINED,
            "chords": f"{chord_name(ca)}>{chord_name(cb)}", "chord_move": chord_move(ca, cb),
            "start_role": tile_role(p.tiles[ta], first.top), "end_role": tile_role(p.tiles[tb], last.top),
            "end_in_later_window": tb > ta, "end_on_window_first_onset": last.onset == p.tiles[tb].events[0].onset,
            "start_role_chord_window": start_window_role, "end_role_chord_window": end_window_role,
            "end_in_later_chord_window": wa is not wb,
            "end_on_chord_window_first_onset": wb is not None and last.onset == first_onset_in(p, wb)}


def stat_runs(rows: list[dict]) -> dict:
    """Scale-run census (counts)."""
    later = [r for r in rows if r["end_in_later_window"]]
    later_chord = [r for r in rows if r["end_in_later_chord_window"]]
    return {
        "runs": len(rows),
        "notes": dict(sorted(Counter(r["notes"] for r in rows).items())),
        "direction": dict(sorted(Counter(r["direction"] for r in rows).items())),
        "span_semitones": dict(sorted(Counter(r["span"] for r in rows).items())),
        "start_function": {f: sum(1 for r in rows if r["start_function"] == f) for f in _FUNCTIONS},
        "end_function": {f: sum(1 for r in rows if r["end_function"] == f) for f in _FUNCTIONS},
        "start_level": {v: sum(1 for r in rows if r["start_level"] == v) for v in _LEVELS},
        "end_level": {v: sum(1 for r in rows if r["end_level"] == v) for v in _LEVELS},
        "chord_move": dict(sorted(Counter(r["chord_move"] for r in rows).items())),
        "connects_figure_window": dict(sorted(Counter(f"{r['start_role']}>{r['end_role']}" for r in rows).items())),
        "end_in_later_figure_window": len(later),
        "end_role_when_later_figure_window": {v: sum(1 for r in later if r["end_role"] == v) for v in _ROLES},
        "end_on_first_onset_when_later_figure_window": sum(1 for r in later if r["end_on_window_first_onset"]),
        "end_role_when_later_figure_window_by_direction": {
            d: {v: sum(1 for r in later if r["end_role"] == v and r["direction"] == d) for v in _ROLES}
            for d in ("down", "up")},
        "connects_chord_window": dict(sorted(Counter(f"{r['start_role_chord_window']}>{r['end_role_chord_window']}"
                                                     for r in rows).items())),
        "end_in_later_chord_window": len(later_chord),
        "end_role_when_later_chord_window": dict(sorted(Counter(r["end_role_chord_window"] for r in later_chord).items())),
        "end_on_first_onset_when_later_chord_window": sum(1 for r in later_chord if r["end_on_chord_window_first_onset"]),
        "end_is_bass_on_first_onset_when_later_chord_window": sum(
            1 for r in later_chord if r["end_on_chord_window_first_onset"] and r["end_role_chord_window"] == _BASS),
    }


def stat_role_baseline(p: Prelude) -> dict:
    """Every note's top pitch: its role in its figure window and in its chord window; first-onset share."""
    tile_roles: Counter = Counter()
    window_roles: Counter = Counter()
    first_onsets = 0
    window_first = 0
    for e in p.section.events:
        tile = p.tiles[p.tile_index(e.onset)]
        tile_roles[tile_role(tile, e.top)] += 1
        role, host = window_role(p, e.onset, e.top)
        window_roles[role] += 1
        first_onsets += e.onset == tile.events[0].onset
        window_first += host is not None and e.onset == first_onset_in(p, host)
    return {"notes": len(p.section.events), "figure_window_role": {v: tile_roles[v] for v in _ROLES},
            "chord_window_role": dict(sorted(window_roles.items())), "on_figure_window_first_onset": first_onsets,
            "on_chord_window_first_onset": window_first}


def run_text(row: dict) -> str:
    return (f"{row['at']}-{row['to_at']} {row['notes']}n {row['direction']} {row['from']}>{row['to']} span {row['span']} "
            f"fn {row['start_function']}>{row['end_function']} lvl {row['start_level']}>{row['end_level']} "
            f"{row['chords']} {row['chord_move']} fig {row['start_role']}>{row['end_role']}"
            f"{' later' if row['end_in_later_window'] else ''} chw {row['start_role_chord_window']}>"
            f"{row['end_role_chord_window']}{' later' if row['end_in_later_chord_window'] else ''}")


# ---------------------------------------------------------------------------- bar-level sensitivity


def bar_level(p: Prelude) -> dict:
    """The same succession read with the BAR as the tile (every prelude): where figures.yaml tiled by the bar
    (BWV 1008) the bar tiles and transition counts are asserted equal to it."""
    tiles = FIG.make_tiles(p.section, p.section.bar_len)
    exact = FIG.id_map([t.exact for t in tiles])
    shape = FIG.id_map([t.shape for t in tiles])
    by_bar = replace(p, tiles=tiles, exact_ids=tuple(exact[t.exact] for t in tiles),
                     shape_ids=tuple(shape[t.shape] for t in tiles), tile_source="the bar")
    pairs = pairs_of(by_bar)
    source = "the bar, ids this tool's (figures.yaml tiles this prelude by its unit)"
    if p.fig["tile_whole_notes"] == FIG._fmt(p.section.bar_len):
        ref = p.fig["figures"]["refit"]
        assert tile_rows(p.section, tiles) == p.fig["figures"]["tiles_list"], f"{p.label}: bar tiles differ from figures.yaml"
        assert figures_counts(pairs) == (ref["exact_repeat"], ref["shape_kept_refit"], ref["shape_changed"]), (
            f"{p.label}: bar transitions differ from figures.yaml")
        source = (f"the bar; tiles and transition counts asserted equal to figures.yaml (it tiled this prelude by the "
                  f"bar), plus {single_onset_refits(pairs)} single-onset re-fits its census skips")
    kinds = Counter(refit_kind(slot_moves(q)) for q in pairs if q.transition == "refit")
    return {"tile_source": source, "transitions": _transition_counts(pairs),
            "transition_given_context": stat_transition_given(pairs, "context", _CONTEXTS),
            "root_change_by_bass_pedal": {k: v for k, v in stat_root_change_by_pedal(pairs).items()
                                          if k != "bass_pedal_by_root_motion"},
            "refit_kind": {k: kinds[k] for k in _REFIT_KINDS if kinds[k]},
            "pair_rows": pair_rows(by_bar, pairs)}


# ------------------------------------------------------------------------------------ hand checks


def validate_hand(preludes: dict[str, Prelude], pairs: dict[str, list[Pair]]) -> dict:
    rows: list[dict] = []
    agree: Counter = Counter()
    scored: Counter = Counter()
    for number, at, transition, family, context, motion, held, bar_line, reading in _HAND_PAIRS:
        p = preludes[number]
        found = [q for q in pairs[number] if pos(p, q.a) == at]
        assert len(found) == 1, f"hand pair BWV {number} {at}: no tile starts there"
        q = found[0]
        checks = {"transition": (transition, q.transition), "family": (family, q.family),
                  "context": (context, q.context), "root_motion": (motion, q.motion),
                  "bass_held_vs_tile_lowest": (held, q.tile_bass_same), "bass_held_vs_arc_pedal": (held, q.arc_pedal),
                  "bass_held_vs_pedal_rule": (held, q.pedal),
                  "bar_line": (bar_line, q.bar_line)}
        for name, (expected, measured) in checks.items():
            if expected is None:
                continue
            scored[name] += 1
            agree[name] += expected == measured
        rows.append({"pair": f"BWV {number} {at}>{pos(p, q.b)}", "read": reading,
                     "chords_m2": f"{chord_name(q.chord_a)}>{chord_name(q.chord_b)}",
                     "disagree": {k: f"hand {e} / tool {m}" for k, (e, m) in checks.items() if e is not None and e != m}})
    return {"pairs": len(rows), "agree": {k: f"{agree[k]}/{scored[k]}" for k in scored}, "rows": rows}


# ------------------------------------------------------------------------------------------ report


def measure(p: Prelude, pairs: list[Pair]) -> dict:
    flags = event_flags(p)
    refits = [refit_row(p, q) for q in pairs if q.transition == "refit"]
    spans = run_spans(p, _RUN_MIN_NOTES)
    runs = [run_row(p, i, j) for i, j in spans]
    return {
        "movement": p.movement, "bars": [p.section.bar_lo, p.section.bar_hi],
        "metre": f"{p.section.num}/{p.section.den}", "tile_whole_notes": FIG._fmt(p.length),
        "tile_source": p.tile_source, "tiles": len(p.tiles), "pairs": len(pairs),
        "agreement_with_figures_yaml": agreement_with_figures(p, pairs) | agreement_scale_runs(p, spans),
        "transitions": _transition_counts(pairs),
        "tiles_over_two_or_more_chord_windows": sum(
            1 for t in p.tiles if sum(1 for w in p.windows if w.lo < t.start + t.length and w.hi > t.start) > 1),
        "transition_given_context": stat_transition_given(pairs, "context", _CONTEXTS),
        "context_given_transition": stat_field_given_transition(pairs, "context", _CONTEXTS),
        "exact_repeat_shift_semitones_given_context": stat_exact_repeat_shift(pairs),
        "transition_given_context_arc_pedal_only": stat_transition_given(pairs, "context_arc_pedal", _CONTEXTS),
        "transition_given_root_motion_no_pedal_rule": stat_transition_given(pairs, "motion", _MOTIONS),
        "root_motion_given_transition_no_pedal_rule": stat_field_given_transition(pairs, "motion", _MOTIONS),
        "root_change_by_bass_pedal": stat_root_change_by_pedal(pairs),
        "bar_line": stat_bar_line(pairs),
        "new_shape_family": stat_new_shape_family(pairs),
        "pedal_crosscheck": stat_pedal_crosscheck(pairs),
        "refits": {"summary": stat_refits(refits),
                   "rows": [{k: v for k, v in r.items() if not k.startswith("_")} for r in refits]},
        "new_shapes": {"bar_line": stat_new_shape_bar_line(pairs),
                       "coincidence": stat_coincidence(p, pairs, flags),
                       "rows": new_shape_rows(p, pairs, flags)},
        "scale_runs": {"summary": stat_runs(runs), "role_baseline_every_note": stat_role_baseline(p),
                       "rows": [run_text(r) for r in runs]},
        "pair_rows": pair_rows(p, pairs),
        "bar_level_sensitivity": bar_level(p),
    }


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
    docs = {"figures": _load(_FIGURES_YAML), "arc": _load(_ARC_YAML), "strands": _load(_STRANDS_YAML),
            "register": _load(_REGISTER_YAML), "harmony": STR._harmony_doc(conn, args.db, ids)}
    check_inputs(docs, stamp, ids)
    preludes = {number: build(conn, number, movement, docs) for number, movement in ids.items()}
    pairs = {number: pairs_of(p) for number, p in preludes.items()}
    doc = {
        "meta": {"measure": "S1 the figure's next move given the harmony (G1) and scale runs (G8)",
                 "tool": "tools/mine_cello_prelude_succession.py",
                 "slice": {"catalog": _CATALOG, "catalog_numbers": list(_FAMILY), "ordinal": _ORDINAL,
                           "preferred": True, "query": " ".join(FIG._SLICE_SQL.split())},
                 "movement_ids": dict(ids), "corpus": stamp, "interpret_version": STR.INTERPRET_VERSION,
                 "inputs": {name: f"data/mined/cello_preludes/{name}.yaml (stamp and ids asserted equal)"
                            for name in ("figures", "implied_harmony", "arc", "strands", "register")},
                 "parameters": {"run_min_notes": _RUN_MIN_NOTES, "step_max_semitones": FIG._STEP_MAX,
                                "figures_run_min_notes_cross_check": _FIGURES_RUN_MIN_NOTES},
                 "notes": ["Bars are 1-based; positions bar:beat with the beat in denominator units; `where` = (bar - 1) / bars.",
                           "Chords are M2's reader (implied_harmony.yaml), with its known errors; hand checks score it.",
                           "pair_rows: A>B transition[/B family] chordA>chordB context root_motion [bar] [pedal].",
                           "refit moved: slot:move:old function>new function[:nearest][:left_common].",
                           "scale run rows: at-to_at notes direction from>to span, functions, levels, chords, chord move, "
                           "figure-window roles [later], chord-window roles [later]."]},
        "validation": {"hand_pairs": validate_hand(preludes, pairs)},
        "preludes": {p.label: measure(p, pairs[number]) for number, p in preludes.items()},
    }
    conn.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_HEADER + yaml.safe_dump(doc, sort_keys=False, default_flow_style=None, width=160,
                                                 allow_unicode=False), encoding="utf-8")
    print(f"hand pairs: {doc['validation']['hand_pairs']['agree']}")
    for label, block in doc["preludes"].items():
        print(label, block["transitions"], block["refits"]["summary"]["kind"], block["scale_runs"]["summary"]["runs"])
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
