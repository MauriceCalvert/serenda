"""What the passage engine's FRAME tests share, for EVERY genre on the engine
(`docs/Tier3_Design/cello_prelude_passage.md` S7.10; `violin_prelude.md` S11.6, S11.10 step 4): the genres and their
expectations, the combination draws, the gate, and the exact walk census.

THE HARNESS. `GENRES` holds one `PassageGenre` per roster genre on the passage line engine
(`genre_fixture.engine_genres`): its slice (`plan_models:`), its walk grammar (`walk_grammar:`), its grain
(`base_subdivision:`, which a brief built in a test states), its INSTRUMENT -- the one voice its `consort:` binds, the
instrument a compose scores the line on -- with that instrument's compass and open strings, and its EXPECTATIONS:
`tests/fixtures/passage/<slice>.yaml`, found through the slice the genre names and never through a name written here
(M010). Every test runs once per genre, its pytest id the genre's file stem; no code branches on the stem.

Every number, key, pitch, seed, combination and text a test asserts, or builds a fixture from, is the genre's
expectation file's. The frame's VOCABULARY stays in the tests: the section roles of the Q11 order, the numerals, the
figures, the timings, and the laws the frame design fixes (a pin passage opens on I, the approach on V). The
COMBINATIONS are DERIVED from the slice's own pools -- mode x metre x timing[mode] x the metre's own heads
(`cello_prelude_passage.md` S5.4 G3) x the mode's middle options (G11; one empty option where the slice states no
middle pool), in the pools' order -- and must EQUAL the file's (`solo_line_frame_test`),
so a pool change fails instead of silently changing what the census covers. A must-reject built from one genre's
own values -- its keys, pitches, records, cycles -- is a DECLARED kind (`must_reject:`, `MUST_REJECT`): it runs under
the genres whose file declares it, and every kind is declared by at least one genre (`declared`), so the engine never
loses one. The surface census's C3 copy laws a genre holds itself to are declared the same way (`census_laws:`, among
`CENSUS_LAWS`; `tests/solo_line_passage_fixtures.py`).

THE CENSUS is exact: the walk chain's own `step` run forward from `start_state` through the live states of
`backward`, counting every walk (never a sample). A walk's free ranks are held to `ranks_hold`, the same function the
walk's conditioning admits on (A007), under the genre's own passage rules.

THE WALK CHAIN'S OWN TESTS (`solo_line_walk_test`, `solo_line_quality_test`, `solo_line_walk_inputs_test`) walk the
same gate plans (`gate_plans`, `DRAWS` draws each): the chain is shared by every solo line, so the frame's plans
exercise it (`docs/Tier3_Design/cello_prelude_passage.md` S7.10; the model-file plans they walked go at the flip).

NOT collected (no `_test` suffix).
"""
from __future__ import annotations

import functools
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import FULL_MIDI_RANGE
from common.domain import FrameDraw, FramePlan
from common.domain_frame import MODES
from common.note_event import midi_name
from composition_model.solo_line_frame import drawn_frame, frame_draw, placed_frame
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_walk import ranks_hold
from composition_model.solo_line_passage_engine import PassageEngine
from composition_model.solo_line_walk import State, backward, start_state, step
from composition_model.solo_line_walk_grammar import WalkGrammar, load_walk_grammar
from composition_model.solo_line_walk_rules import BarRule, bar_rules
from common.testing.scoring_builders import a_lines_scoring
from mix.consort_loader import load_consort_binding
from planner.key_planner import subdominant
from tests.genre_fixture import engine_genres
from theory.harmony_scale import parse_key

_FORM = "solo_line"
ENGINE = PassageEngine.name
EXPECTATIONS = Path(__file__).resolve().parent / "fixtures" / "passage"
SHIFT = -7                         # the swap test's twin: the instrument, and the key, a fifth lower (S11.9)
DRAWS = 200                        # the walks the walk chain's own tests draw on each gate plan
_PITCHES = {midi_name(p): p for p in range(FULL_MIDI_RANGE[0], FULL_MIDI_RANGE[1] + 1)}   # the one spelling, inverted
# Every DECLARED must-reject kind, and the keys its spec states in an expectation file's `must_reject:`.
MUST_REJECT: Mapping[str, frozenset[str]] = {
    "fixture_a": frozenset({"key", "early", "late", "bars", "home", "roots"}),
    "fixture_b": frozenset({"placement", "walker", "walks", "chaz"}),
    "minor_late": frozenset({"key", "draw"}),
    "records": frozenset({"band", "one_witness", "one_piece", "provisional", "door", "record", "cited", "undated",
                          "unquoted", "sentence", "reworded", "stray_clause"}),
    "cycles": frozenset({"falls", "admitted", "stopped"}),
    "fill": frozenset({"fall_beat", "short", "grain", "head", "metre"}),
    "opening_head": frozenset({"placement", "head", "figure"}),
    "pedal": frozenset({"pieces", "stopped"}),
    "lands": frozenset({"placement", "section", "lands", "ends", "walks"}),
    "census_laws": frozenset({"placement"}),
}
# The surface census's C3 laws a genre may declare (`census_laws:`; `tests/solo_line_passage_fixtures.py`,
# `cello_prelude_passage.md` S12): a fall passage's first bar off the home dominant re-sounds no earlier fall bar's
# strands (`fresh_entry`); from the cadence bar no fall bar re-sounds an earlier one, exactly or over another bass
# (`close`); no guarded bar is entered by a hold its pedal's rule refuses (`pedal_holds`).
CENSUS_LAWS = ("fresh_entry", "close", "pedal_holds")
# The one-placement probes every genre states, and the keys of each.
_PROBES: Mapping[str, frozenset[str]] = {
    "late_seam": frozenset({"key", "timing", "pairs"}),
    "conditioning": frozenset({"placement", "falls", "block", "regions"}),
    "placement_lines": frozenset({"placement", "ends", "equals", "contains"}),
}
_TABLES = frozenset({"seeds", "gate", "rules", "surface", "combinations", "placements", "gate_totals", "coordinates",
                     "pins", "one_path", "m2_paths", "home_paths", "registered", "summits", "pedal_keys",
                     "must_reject", "census_laws"})
_RULES = frozenset({"metres", "heads", "timings", "middle", "order", "lengths", "late", "section_timings", "applied",
                    "gestures", "span", "pin_degrees", "walker_step", "dominant", "other", "spacing", "departure_bass",
                    "pedal_holds"})
_JOIN = "+"                        # a combination's middle: its roles joined, written only where it keeps any
_SURFACE = frozenset({"grain", "summit_run", "heads", "fall", "open_pin", "stopped_second_beat"})
_COUNTS = frozenset({"candidate", "skipped", "walks", "realisations"})
_GENRE_KEYS = ("plan_models", "walk_grammar", "base_subdivision", "consort")


# ------------------------------------------------------------------------------------------ the expectation file
@dataclass(frozen=True)
class Combination:
    """A key-free combination a draw can take: its mode, metre, departure timing, head length and middle (the optional
    sections it keeps). An expectation file writes it `<mode> <metre> <timing> <head>`, then the middle's roles joined
    by `+` where it keeps any."""
    mode:   str
    metre:  tuple[int, int]
    timing: str
    head:   int
    middle: tuple[str, ...]


@dataclass(frozen=True)
class Counts:
    """A gate placement's census: the candidate it takes, the candidates it skips, its walks and its realisations."""
    candidate:    int
    skipped:      int
    walks:        int
    realisations: int


@dataclass(frozen=True)
class Registered:
    """A registered piece (S11.12): its gate key and combination, the root paths of each section with more than one,
    and bars of the notes the engine emits (1-based bar -> pitch names)."""
    key:         str
    combination: Combination
    paths:       Mapping[str, int]
    bars:        Mapping[int, tuple[str, ...]]


Metre = tuple[int, int]


@dataclass(frozen=True)
class FrameExpected:
    """The committed frame rules as the loader types them (`load_frame_rules`): the head pool per metre, the middle
    pool per mode (G11: one empty option where the slice states none), and the values of the records every slice must
    state (`cello_prelude_passage.md` S5.4 G4, G5, G7, G8; S12) -- the dominant
    coordinate, the other rank, the fall's spacing, the departure's bass as `{near, member}` and the walk-hold rule
    of each pedal (`pedal_holds`, pedal -> rule)."""
    metres:          tuple[Metre, ...]
    heads:           Mapping[Metre, tuple[int, ...]]
    timings:         Mapping[str, tuple[str, ...]]
    middle:          Mapping[str, tuple[tuple[str, ...], ...]]
    order:           tuple[str, ...]
    lengths:         Mapping[str, int]
    late:            tuple[str, ...]
    section_timings: frozenset[tuple[str, ...]]
    applied:         tuple[str, ...]
    gestures:        tuple[str, ...]
    span:            int
    pin_degrees:     tuple[int, ...]
    walker_step:     int
    dominant:        str
    other:           str
    spacing:         int
    departure_bass:  Mapping[str, object]
    pedal_holds:     Mapping[str, str]


@dataclass(frozen=True)
class SurfaceExpected:
    """The committed surface as `surface_rules` types it: the grain, and per metre the summit's run, each head's
    notes, the fall, the open pin's cycle and the stopped pin's second beat."""
    grain:               Fraction
    summit_run:          Mapping[Metre, int]
    heads:               Mapping[Metre, Mapping[int, int]]
    fall:                Mapping[Metre, tuple[tuple[str, ...], ...]]
    open_pin:            Mapping[Metre, tuple[tuple[str, ...], ...]]
    stopped_second_beat: Mapping[Metre, tuple[str, ...]]


@dataclass(frozen=True)
class Expected:
    """A passage genre's EXACT expectations, `tests/fixtures/passage/<slice>.yaml`, in the tests' own shapes: the
    tables the censuses read, typed once; the probes and the declared must-reject specs as the file states them, each
    held to its keys by the loader."""
    seeds:             range
    gate:              tuple[str, ...]
    rules:             FrameExpected
    surface:           SurfaceExpected
    combinations:      Mapping[Combination, int]
    placements:        Mapping[tuple[str, Combination], Counts]
    gate_walks:        int
    gate_realisations: int
    coordinates:       Mapping[str, tuple[str, ...]]
    pins:              Mapping[tuple[str, str], tuple[str, ...]]
    one_path:          Mapping[str, tuple[str, ...]]
    m2_paths:          frozenset[tuple[str, ...]]
    home_paths:        Mapping[str, tuple[str, ...]]
    registered:        tuple[Registered, ...]
    summits:           Mapping[str, Mapping[Metre, tuple[str, ...]]]
    pedal_keys:        tuple[str, ...]
    census_laws:       tuple[str, ...]
    probes:            Mapping[str, Mapping[str, object]]
    must_reject:       Mapping[str, Mapping[str, object]]


def names(text: object) -> tuple[str, ...]:
    """A space-separated list, as an expectation file writes pitches, numerals, a path or a bar's notes."""
    assert isinstance(text, str) and text.split(), f"expected a space-separated list, got {text!r}"
    return tuple(text.split())


def midi_of(name: str) -> int:
    """The MIDI pitch a name spells, in the house's one spelling (`midi_name`: sharps, C4 = 60)."""
    assert name in _PITCHES, f"{name!r} is no pitch in the house spelling (`midi_name`: sharps, C4 = 60)"
    return _PITCHES[name]


def metre_of(text: object) -> tuple[int, int]:
    """`<beats>/<unit>`, as an expectation file writes a metre."""
    parts = str(text).split("/")
    assert len(parts) == 2 and all(part.isdigit() for part in parts), f"a metre is `<beats>/<unit>`, got {text!r}"
    return int(parts[0]), int(parts[1])


def per_metre(table: object, read: Callable[[object], object]) -> dict[Metre, object]:
    """A per-metre table as an expectation file writes one -- `<beats>/<unit>` to its entry -- each entry read."""
    assert isinstance(table, dict) and table, f"a per-metre table maps `<beats>/<unit>` to its entry, got {table!r}"
    return {metre_of(label): read(entry) for label, entry in table.items()}


def combination_of(text: object) -> Combination:
    """`<mode> <metre> <timing> <head>[ <middle>]`, as an expectation file writes a combination: the middle's roles
    joined by `+`, written only where it keeps any."""
    parts = str(text).split()
    assert len(parts) in (4, 5) and parts[0] in MODES and parts[3].isdigit(), (
        f"a combination is `<mode> <metre> <timing> <head>`, then the middle's roles joined by `{_JOIN}` where it "
        f"keeps any, the mode among {MODES}, got {text!r}")
    return Combination(mode=parts[0], metre=metre_of(parts[1]), timing=parts[2], head=int(parts[3]),
                       middle=tuple(parts[4].split(_JOIN)) if len(parts) == 5 else ())


def placement_of(text: object) -> tuple[str, Combination]:
    """`<gate key> <combination>`, as an expectation file writes a placement."""
    key, _space, combination = str(text).partition(" ")
    return key, combination_of(combination)


def cycle_of(value: object) -> tuple[tuple[str, ...], ...]:
    """A figure as the surface types one: one tuple of rank names per beat."""
    assert isinstance(value, list) and value and all(isinstance(beat, list) for beat in value), (
        f"a cycle is a list of beats, each a list of rank names, got {value!r}")
    return tuple(tuple(beat) for beat in value)


def _held(block: object, keys: frozenset[str], where: str) -> dict:
    """`block`, a mapping stating exactly `keys` -- no silence, no stray key (L031)."""
    stated = set(block) if isinstance(block, dict) else set()
    assert isinstance(block, dict) and stated == keys, (
        f"{where} states exactly {sorted(keys)}: missing {sorted(keys - stated)}, stray {sorted(stated - keys)}")
    return block


def expected_from(*, doc: object, where: str) -> Expected:
    """An expectation file's document, held to its shape and read into the tests' shapes. Every table and probe is
    stated, nothing else is; every declared must-reject is a kind the harness knows, stating exactly its keys."""
    doc = _held(doc, _TABLES | frozenset(_PROBES), where)
    rules = _held(doc["rules"], _RULES, f"{where}: rules")
    surface = _held(doc["surface"], _SURFACE, f"{where}: surface")
    kinds = doc["must_reject"]
    assert isinstance(doc["census_laws"], list) and set(doc["census_laws"]) <= set(CENSUS_LAWS), (
        f"{where}: census_laws lists the surface census's laws the genre declares, among {CENSUS_LAWS}; got "
        f"{doc['census_laws']!r}")
    assert isinstance(kinds, dict) and set(kinds) <= set(MUST_REJECT), (
        f"{where}: must_reject declares kinds among {sorted(MUST_REJECT)}; "
        f"{sorted(set(kinds) - set(MUST_REJECT)) if isinstance(kinds, dict) else kinds!r} is none of them")
    return Expected(
        seeds=range(*doc["seeds"]), gate=tuple(doc["gate"]),
        rules=FrameExpected(
            metres=tuple(metre_of(m) for m in rules["metres"]), heads=per_metre(rules["heads"], tuple),
            timings={mode: tuple(options) for mode, options in rules["timings"].items()},
            middle={mode: tuple(tuple(option) for option in options) for mode, options in rules["middle"].items()},
            order=tuple(rules["order"]),
            lengths=dict(rules["lengths"]), late=tuple(rules["late"]),
            section_timings=frozenset(tuple(t) for t in rules["section_timings"]), applied=tuple(rules["applied"]),
            gestures=tuple(rules["gestures"]), span=rules["span"], pin_degrees=tuple(rules["pin_degrees"]),
            walker_step=rules["walker_step"], dominant=rules["dominant"], other=rules["other"],
            spacing=rules["spacing"], departure_bass=dict(rules["departure_bass"]),
            pedal_holds=dict(rules["pedal_holds"])),
        surface=SurfaceExpected(
            grain=Fraction(surface["grain"]), summit_run=per_metre(surface["summit_run"], int),
            heads=per_metre(surface["heads"], dict), fall=per_metre(surface["fall"], cycle_of),
            open_pin=per_metre(surface["open_pin"], cycle_of),
            stopped_second_beat=per_metre(surface["stopped_second_beat"], tuple)),
        combinations={combination_of(text): bars for text, bars in doc["combinations"].items()},
        placements={placement_of(text): Counts(**_held(row, _COUNTS, f"{where}: placements.{text}"))
                    for text, row in doc["placements"].items()},
        gate_walks=doc["gate_totals"]["walks"], gate_realisations=doc["gate_totals"]["realisations"],
        coordinates={key: names(text) for key, text in doc["coordinates"].items()},
        pins={(key, role): tuple(row) for key, roles in doc["pins"].items() for role, row in roles.items()},
        one_path={role: names(text) for role, text in doc["one_path"].items()},
        m2_paths=frozenset(names(text) for text in doc["m2_paths"]),
        home_paths={key: names(text) for key, text in doc["home_paths"].items()},
        registered=tuple(_registered(text=text, entry=entry, where=where) for text, entry in doc["registered"].items()),
        summits={key: per_metre(table, names) for key, table in doc["summits"].items()},
        pedal_keys=tuple(doc["pedal_keys"]), census_laws=tuple(doc["census_laws"]),
        probes={name: _held(doc[name], keys, f"{where}: {name}") for name, keys in _PROBES.items()},
        must_reject={kind: _held(spec, MUST_REJECT[kind], f"{where}: must_reject.{kind}")
                     for kind, spec in kinds.items()})


def _registered(*, text: object, entry: object, where: str) -> Registered:
    entry = _held(entry, frozenset({"paths", "bars"}), f"{where}: registered.{text}")
    key, combination = placement_of(text)
    return Registered(key=key, combination=combination, paths=dict(entry["paths"]),
                      bars={int(bar): names(notes) for bar, notes in entry["bars"].items()})


def expectation_path(slice_name: str) -> Path:
    """Where the genre whose slice is `slice_name` keeps its expectations."""
    return EXPECTATIONS / f"{slice_name}.yaml"


# ------------------------------------------------------------------------------------------ the genres
@dataclass(frozen=True)
class PassageGenre:
    """One roster genre on the passage engine, as its tests read it: its file STEM (a pytest id and nothing else), its
    slice, walk grammar and grain, the instrument its consort binds, that instrument's compass and open strings, and
    its expectations. Hashed on everything but the expectations, so a memoized census keys on the genre."""
    stem:         str
    slice:        str
    walk_grammar: str
    subdivision:  int
    instrument:   str
    compass:      tuple[int, int]
    open_strings: frozenset[int]
    expected:     Expected = field(compare=False, repr=False)


def paired(*, slices: list[str], files: set[str]) -> None:
    """Every passage genre's slice has its expectation file, once, and every file is some passage genre's slice's: a
    missing file is refused, and so is a stray one, whose numbers nothing would assert."""
    assert len(set(slices)) == len(slices) and set(slices) == files, (
        f"tests/fixtures/passage/ holds one <slice>.yaml per passage-engine genre, each genre on its own slice: the "
        f"genres' slices are {sorted(slices)}, the files {sorted(files)} -- write the missing, delete the stray")


def passage_genres() -> tuple[PassageGenre, ...]:
    """Every roster genre on the passage engine, each paired with its expectation file through the slice it names."""
    found = engine_genres(form=_FORM, engine=ENGINE)
    assert all(doc.get(key) for _stem, doc in found for key in _GENRE_KEYS), (
        f"a passage-engine genre states {list(_GENRE_KEYS)}; the roster gives "
        f"{[(stem, [k for k in _GENRE_KEYS if not doc.get(k)]) for stem, doc in found]}")
    paired(slices=[str(doc["plan_models"]) for _stem, doc in found],
           files={p.stem for p in EXPECTATIONS.glob("*.yaml")})
    return tuple(_passage_genre(stem=stem, doc=doc) for stem, doc in found)


def _passage_genre(*, stem: str, doc: dict) -> PassageGenre:
    instrument = load_consort_binding(str(doc["consort"]), voice_count=1).instruments[0]
    scoring = a_lines_scoring(stems=(instrument,))
    path = expectation_path(str(doc["plan_models"]))
    return PassageGenre(stem=stem, slice=str(doc["plan_models"]), walk_grammar=str(doc["walk_grammar"]),
                        subdivision=int(doc["base_subdivision"]), instrument=instrument,
                        compass=scoring.voice_compass()[0], open_strings=scoring.voice_open_strings()[0],
                        expected=expected_from(doc=yaml.safe_load(path.read_text(encoding="utf-8")), where=str(path)))


GENRES = passage_genres()


def declarers(kind: str) -> tuple[PassageGenre, ...]:
    """Every passage genre whose expectation file declares the must-reject `kind`."""
    assert kind in MUST_REJECT, f"{kind!r} is no must-reject kind the harness knows: {sorted(MUST_REJECT)}"
    return tuple(genre for genre in GENRES if kind in genre.expected.must_reject)


def declared(*, genres: tuple[PassageGenre, ...]) -> None:
    """Every must-reject kind the harness knows is declared by at least one of `genres`, so the engine keeps it."""
    missing = sorted(set(MUST_REJECT) - {kind for genre in genres for kind in genre.expected.must_reject})
    assert not missing, (
        f"no passage genre declares the must-reject kind(s) {missing}, so the engine would lose them -- declare each "
        f"in some genre's expectation file, with that genre's own values")


def each_genre() -> list[object]:
    """Every passage genre, a pytest parameter whose id is its file stem."""
    return [pytest.param(genre, id=genre.stem) for genre in GENRES]


def each_placement() -> list[object]:
    """Every (genre, gate placement index), id `<stem>-<index>`."""
    return [pytest.param(genre, index, id=f"{genre.stem}-{index}") for genre in GENRES
            for index in range(len(genre.expected.placements))]


def declaring(kind: str) -> list[object]:
    """Every genre declaring the must-reject `kind`, a pytest parameter whose id is its file stem."""
    return [pytest.param(genre, id=genre.stem) for genre in declarers(kind)]


# ------------------------------------------------------------------------------------------ draws and placements
def derived_combinations(*, timings: Mapping[str, tuple[str, ...]], metres: tuple[Metre, ...],
                         heads: Mapping[Metre, tuple[int, ...]],
                         middles: Mapping[str, tuple[tuple[str, ...], ...]]) -> tuple[Combination, ...]:
    """Every combination these pools draw: each mode x each metre x the mode's timings x the metre's heads x the
    mode's middle options, in pool order."""
    return tuple(Combination(mode=mode, metre=tuple(metre), timing=timing, head=head, middle=tuple(middle))
                 for mode, options in timings.items() for metre in metres for timing in options
                 for head in heads[metre] for middle in middles[mode])


def combinations(genre: PassageGenre) -> tuple[Combination, ...]:
    """Every key-free combination a draw of the genre's slice can take, DERIVED from its loaded pools."""
    rules = load_frame_rules(slice_name=genre.slice)
    return derived_combinations(timings=rules.timings, metres=rules.metres, heads=rules.heads, middles=rules.middles)


def drawn_combination(draw: FrameDraw) -> Combination:
    return Combination(mode=draw.mode, metre=tuple(draw.metre), timing=draw.timing, head=draw.head,
                       middle=draw.middle)


def combination_draw(genre: PassageGenre, combination: Combination) -> FrameDraw:
    """The BASE frame of the lowest seed in the genre's sweep that takes this combination -- read from the draw alone,
    as a pre-registration reads its seeds (S11.12): its sections at their length records' one values, sounding the
    slice's fixed figures. A slice that pools lengths and figures (violin_prelude.md S13.10) draws them after the
    combination, so the census and the placements keep covering one frame per combination, the base one; the
    pooled lengths and the drawn figures have their own tests (`solo_line_frame_pools_test`)."""
    seeds = genre.expected.seeds
    found = [d for d in (drawn_frame(slice_name=genre.slice, seed=s, mode=combination.mode) for s in seeds)
             if drawn_combination(d) == combination]
    assert found, f"no seed in {seeds} draws {combination}; widen the sweep"
    d = found[0]
    return frame_draw(slice_name=d.slice_name, seed=d.seed, mode=d.mode, metre=d.metre, timing=d.timing,
                      head=d.head, middle=d.middle)


def gate_placements(genre: PassageGenre) -> list[tuple[str, FrameDraw, FramePlan]]:
    """The gate placements: every combination of each gate key's mode, placed in that key, in that order."""
    return [(key, draw, place(genre, draw=draw, home_key=key)) for key in genre.expected.gate
            for draw in (combination_draw(genre, c) for c in combinations(genre) if c.mode == parse_key(key)[1])]


def drawn_placements(genre: PassageGenre) -> list[tuple[str, FrameDraw, FramePlan]]:
    """The gate placements with each combination's seed drawn WHOLE -- its pooled lengths and drawn figures
    included (violin_prelude.md S13.10) -- and placed: the frame a compose of that seed sounds, so a test that
    composes through the engine (which draws the frame from the brief's seed) reads the plan the line was written on.
    For a slice that pools nothing it is the gate placements themselves."""
    out = []
    for key, base, _plan in gate_placements(genre):
        draw = drawn_frame(slice_name=base.slice_name, seed=base.seed, mode=base.mode)
        out.append((key, draw, place(genre, draw=draw, home_key=key)))
    return out


@functools.lru_cache(maxsize=None)
def gate_plans(genre: PassageGenre) -> tuple[FramePlan, ...]:
    """The gate placements' plans, in the gate's order (index as `each_placement`), placed once per genre: the plans
    the walk chain's own tests walk."""
    return tuple(plan for _key, _draw, plan in gate_placements(genre))


def place(genre: PassageGenre, *, draw: FrameDraw, home_key: str) -> FramePlan:
    """`draw` placed in `home_key` on the genre's own instrument."""
    return placed_frame(draw=draw, home_key=home_key, open_strings=genre.open_strings, compass=genre.compass,
                        walk_grammar=genre.walk_grammar)


def fifth_lower(genre: PassageGenre, plan: FramePlan) -> FramePlan:
    """The swap test's TWIN (S11.9): `plan`'s draw placed a fifth lower -- in the key a fifth below, on the genre's
    instrument shifted a fifth down, its compass and open strings `SHIFT` semitones lower, built here and never read
    from another instrument's file."""
    return placed_frame(draw=plan.draw, home_key=subdominant(plan.home_key),
                        open_strings=frozenset(p + SHIFT for p in genre.open_strings),
                        compass=(genre.compass[0] + SHIFT, genre.compass[1] + SHIFT), walk_grammar=genre.walk_grammar)


# ------------------------------------------------------------------------------------------ the walk census
@functools.lru_cache(maxsize=None)
def grammar(genre: PassageGenre) -> WalkGrammar:
    return load_walk_grammar(slice_name=genre.walk_grammar)


def plan_rules(genre: PassageGenre, plan: FramePlan) -> tuple[tuple[BarRule, ...], list[dict[State, float]]]:
    """The placed plan's bar rules under its own conditioning, and the backward pass over them."""
    rules = bar_rules(plan=plan.walk, admits=plan.walk.admits, guarded=plan.walk.guarded, unheld=plan.walk.unheld)
    return rules, backward(rules=rules, grammar=grammar(genre))


def forward(genre: PassageGenre, rules: tuple[BarRule, ...], beta: list[dict[State, float]],
            clean: Callable[[int, int], bool] | None = None) -> list[dict[State, int]]:
    """Per bar (index 0 is bar 1), how many walks reach each live state -- only through bars whose root
    `clean(bar, root)` passes, when it is given."""
    ok = clean or (lambda _bar, _root: True)
    start = start_state(rules=rules)
    counts: list[dict[State, int]] = [{start: 1} if start in beta[0] and ok(1, start[0]) else {}]
    for k in range(len(rules) - 1):
        reached: dict[State, int] = {}
        for state, n in counts[k].items():
            for root in rules[k + 1].roots:
                stepped = step(rule=rules[k], following=rules[k + 1], grammar=grammar(genre), state=state, root=root)
                if stepped is not None and stepped[1] in beta[k + 1] and ok(k + 2, root):
                    reached[stepped[1]] = reached.get(stepped[1], 0) + n
        counts.append(reached)
    return counts


def walks(counts: list[dict[State, int]]) -> int:
    return sum(counts[-1].values())


def ranks_clean(plan: FramePlan) -> Callable[[int, int], bool]:
    """Census assertion (b)'s test of one bar: every free rank of the passage covering it has a pitch, under the
    plan's own slice's passage rules."""
    rules = load_frame_rules(slice_name=plan.draw.slice_name).passages

    def clean(bar: int, root: int) -> bool:
        covering = [p for p in plan.passages if p.first_bar <= bar <= p.last_bar]
        return all(ranks_hold(key=key_at(plan, bar), root=root, passage=p, bar=bar, floor=plan.compass[0],
                              apex=plan.apex, rules=rules) for p in covering)
    return clean


def key_at(plan: FramePlan, bar: int) -> str:
    return next(r.key for r in plan.walk.regions if r.first_bar <= bar <= r.last_bar)


def section_paths(genre: PassageGenre, rules: tuple[BarRule, ...], beta: list[dict[State, float]],
                  counts: list[dict[State, int]], first: int, last: int) -> set[tuple[int, ...]]:
    """Every root path bars `first`..`last` take on some walk."""
    found: set[tuple[int, ...]] = set()

    def extend(bar: int, state: State, path: tuple[int, ...]) -> None:
        if bar == last:
            found.add(path)
            return
        for root in rules[bar].roots:
            stepped = step(rule=rules[bar - 1], following=rules[bar], grammar=grammar(genre), state=state, root=root)
            if stepped is not None and stepped[1] in beta[bar]:
                extend(bar + 1, stepped[1], path + (root,))

    for state in counts[first - 1]:
        extend(first, state, (state[0],))
    return found
