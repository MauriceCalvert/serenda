"""tools/research/nvoice_parts_census and its modules: the PARTS census (definitions: docs/Tier4_Specs/nvoice_parts_census.md).

Falsifiers first (E007): every loader and validator is shown REJECTING a malformed input, and every
measure is shown giving the answer a hand-built texture makes obvious -- a crossing whose length is
known, two lines in parallel thirds, a unison doubling, a lead that changes hands. The proposer is
exercised on synthetic movements shaped like the four the ruling's probes named: BWV 525.1 (five
actuators for three parts), 1039.1 (a realisation and a doubled bass), 1014.1 (a violin whose double
and triple stops must stay a part) and 1048.1 (a reduced source). No corpus is read: the end-to-end
case builds a tiny legacy DB in a temp folder.
"""
from __future__ import annotations

import sqlite3
import sys
from dataclasses import fields, replace
from pathlib import Path
from typing import Callable

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_formation_load as fl  # noqa: E402
from common.pair_relations_load import PairRelations  # noqa: E402
import nvoice_part_map_load as pl  # noqa: E402
from nvoice_formation import (CensusParams, FormationClass, FormationMember, Formations,  # noqa: E402
                              PartTemplate)
from nvoice_legacy_read import CLOCK_QUANTISED, CLOCK_RAW, read_legacy  # noqa: E402
from nvoice_movement_key import MovementKey  # noqa: E402
from nvoice_part_map import (KIND_DOUBLING, KIND_REALISATION, KIND_UNRESOLVED, REVIEW_AUTO,  # noqa: E402
                             DroppedActuator, MappedPart, PartMapEntry)
from nvoice_part_propose import propose  # noqa: E402
from nvoice_parts_address import CANONICAL_DB, PartsAddress, address_from  # noqa: E402
from nvoice_parts_census import _q, run_census, run_propose  # noqa: E402
from nvoice_parts_fusion import fusion_stats  # noqa: E402
from nvoice_parts_homes import part_home  # noqa: E402
from nvoice_parts_lead import MARK_ECHO, MARK_YIELD, lead_stats  # noqa: E402
from nvoice_parts_pairs import home_sign, pair_stats  # noqa: E402
from nvoice_parts_piece import (PAIR_DISTINCT, PAIR_SHARED, PAIR_SHARED_SPLIT, bar_lines,  # noqa: E402
                                build_piece)
from nvoice_stream_read import TickNote  # noqa: E402

PPQ = 480
WHOLE = 4 * PPQ
P = CensusParams(coincidence_tolerance=0.03125, doubling_onset_share=0.95, doubling_pc_share=0.9,
                 near_miss_margin=0.1, stray_notes_below=16, sparse_part_share=0.25, realisation_chord_size=3,
                 realisation_chord_share=0.3, proximity_semitones=12, fused_coverage_min=0.75, fused_sync_min=0.8,
                 fused_semblant_min=0.8, sustained_fusion_bars=2, tenure_bars=2, cue_window_beats=1, cue_asynchrony_min=0.5,
                 echo_intervals=4, floor_movements=16)
KEY = MovementKey("BWV", "9999", 1)
ADDRESS = PartsAddress(CANONICAL_DB, KEY, "")


# --- builders -------------------------------------------------------------------------------------------------------

def _rows(notes: list[tuple[float, float, int]]) -> tuple[TickNote, ...]:
    """(offset, duration, pitch) in whole notes -> the tick rows every reader produces."""
    return tuple(TickNote(o, round(o * WHOLE), round((o + d) * WHOLE), p, None) for o, d, p in notes)


def _line(start: float, dur: float, pitches: list[int]) -> list[tuple[float, float, int]]:
    return [(start + i * dur, dur, p) for i, p in enumerate(pitches)]


def _part(name: str, actuator: int, body: str = "", division: str = "", instrument: str = "",
          aux: bool = False) -> MappedPart:
    return MappedPart(name, actuator, body or name, division, instrument, aux)


def _piece(parts: list[MappedPart], notes: dict[int, list[tuple[float, float, int]]], *,
           metre: tuple[int, int] = (4, 4), changes: tuple = (), topology: str = "bodies"):
    entry = PartMapEntry(ADDRESS, "test", REVIEW_AUTO, tuple(parts), (), "", (), "")
    return build_piece(entry, {o: _rows(n) for o, n in notes.items()}, PPQ, metre, changes, "test", topology)


Q = 0.25   # a quarter note, in whole notes (4/4: one beat)


# --- the address: a DB name is never a path --------------------------------------------------------------------------

@pytest.mark.parametrize("db", ["../canonical", "a/b", "a\\b", ".", "..", ""])
def check_a_db_name_that_is_a_path_is_refused(db: str) -> None:
    with pytest.raises(AssertionError):
        PartsAddress(db, None, "piece.mid")


@pytest.mark.parametrize("raw", [
    {"legacy": ["canonical", "x.mid"]},                       # the canonical corpus is addressed by catalogue
    {"canonical": ["BWV", "1039", 1], "legacy": ["c", "x"]},  # two kinds
    {"legacy": ["corelli"]},                                  # no file
    {"canonical": ["BWV", 1039, 1]},                          # a number that is not a string
    {"population": "fig3"},                                   # not an address kind
])
def check_a_malformed_address_is_refused(raw: dict) -> None:
    with pytest.raises(AssertionError):
        address_from(raw, source="test")


def check_a_canonical_address_carries_a_key_and_no_file() -> None:
    with pytest.raises(AssertionError):
        PartsAddress(CANONICAL_DB, KEY, "piece.mid")
    with pytest.raises(AssertionError):
        PartsAddress("corelli", KEY, "piece.mid")


# --- the part map's own invariants ------------------------------------------------------------------------------------

def _entry(**kw) -> PartMapEntry:
    base = dict(address=ADDRESS, formation="trio", review=REVIEW_AUTO,
                parts=(_part("a", 1), _part("b", 2)), dropped=(), refused="", flags=(), note="")
    base.update(kw)
    return PartMapEntry(**base)


@pytest.mark.parametrize("kw", [
    {"parts": (_part("a", 1), _part("b", 1))},                                           # one actuator twice
    {"parts": (_part("a", 1), _part("a", 2))},                                           # one name twice
    {"dropped": (DroppedActuator(3, KIND_DOUBLING, "", "x"),)},                          # a doubling names no part
    {"dropped": (DroppedActuator(3, KIND_REALISATION, "a", "x"),)},                      # only a doubling names one
    {"dropped": (DroppedActuator(3, KIND_DOUBLING, "zz", "x"),)},                        # it doubles no part
    {"dropped": (DroppedActuator(3, KIND_UNRESOLVED, "", "x"),)},                        # unresolved, yet measured
    {"dropped": (DroppedActuator(3, "chordal", "", "x"),)},                              # not a drop kind
    {"parts": (_part("a", 1),)},                                                         # one part is no texture
    {"review": "maybe"},
])
def check_a_part_map_entry_that_breaks_an_invariant_is_refused(kw: dict) -> None:
    with pytest.raises(AssertionError):
        _entry(**kw)


def check_a_refused_entry_may_hold_unresolved_actuators_and_no_parts() -> None:
    e = _entry(parts=(), dropped=(DroppedActuator(1, KIND_UNRESOLVED, "", "x"),), refused="unresolved: x")
    assert e.refused and not e.parts


# --- the bar clock --------------------------------------------------------------------------------------------------

def check_a_metre_change_starts_a_new_bar_grid_at_its_own_time() -> None:
    lines, beats = bar_lines((3, 4), [(1.5, 4, 4)], last_onset=2.6)
    assert lines == (0.0, 0.75, 1.5, 2.5, 3.5)
    assert beats == (0.25, 0.25, 0.25, 0.25)


def check_a_compound_metre_beats_in_dotted_units() -> None:
    _, beats = bar_lines((6, 8), [], last_onset=0.1)
    assert beats == (3 / 8,)


def check_an_anacrusis_row_makes_the_pickup_bar_one() -> None:
    lines, _ = bar_lines((4, 4), [(0.25, 4, 4)], last_onset=1.0)
    assert lines[:3] == (0.0, 0.25, 1.25)


# --- crossing -------------------------------------------------------------------------------------------------------

def check_a_part_that_drops_under_its_partner_for_a_whole_bar_is_one_exchange() -> None:
    a = _line(0, Q, [72] * 8 + [62] * 4)          # bars 1-2 above, bar 3 below
    b = _line(0, 3 * 4 * Q / 3, [67, 67, 67])      # a whole-bar 67 in each of three bars
    s = pair_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), 0, 1, P)
    assert len(s.crossings) == 1
    c = s.crossings[0]
    assert c.start == pytest.approx(2.0) and c.length_beats == pytest.approx(4.0)   # bar 3 starts at 2 wholes
    assert c.length_beats >= c.beats_in_bar                     # a bar long: an exchange
    assert s.inverted_time / s.both_time == pytest.approx(1 / 3)


def check_home_order_comes_from_the_movement_not_from_the_map_order() -> None:
    low, high = _line(0, Q, [60] * 8), _line(0, Q, [67] * 8)
    s = pair_stats(_piece([_part("a", 1), _part("b", 2)], {1: low, 2: high}), 0, 1, P)
    assert s.inverted_time == 0 and not s.crossings            # a sits BELOW b throughout: that is its home, not a crossing


def check_a_unison_neither_breaks_nor_extends_a_crossing() -> None:
    a = _line(0, Q, [72, 72, 64, 67, 64, 72, 72, 72])            # under, unison, under, then home
    b = _line(0, Q, [67] * 8)
    s = pair_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), 0, 1, P)
    assert len(s.crossings) == 1
    assert s.crossings[0].length_beats == pytest.approx(2.0)   # two inverted quarters; the unison adds nothing
    assert s.unison_time == pytest.approx(Q)


def check_a_crossing_reads_its_identity_cues() -> None:
    a = _line(0, Q, [72, 71, 70, 64])                            # steps down into the crossing
    b = [(0, 3 * Q, 67), (3 * Q, Q, 69)]                         # holds, then steps UP into it: contrary, asynchronous
    s = pair_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), 0, 1, P)
    c = s.crossings[0]
    assert c.contrary is True
    assert c.asynchrony is not None and c.asynchrony > 0


def check_home_order_is_antisymmetric_when_the_median_is_a_unison() -> None:
    """BWV 1039.2's shape: the weighted median of the difference is exactly a unison. The side the pair spends
    longer on decides, and swapping the pair flips the answer (it once returned +1 both ways)."""
    a = _line(0, Q, [72, 72, 72, 74, 70, 70, 70, 72])        # unison half the time, below three quarters of the rest
    b = _line(0, Q, [72, 72, 72, 72, 72, 72, 72, 72])
    piece = _piece([_part("a", 1), _part("b", 2)], {1: a, 2: b})
    both = list(range(len(piece.pitch)))
    assert home_sign(piece, 0, 1, both) == -1 == -home_sign(piece, 1, 0, both)
    assert pair_stats(piece, 0, 1, P).inverted_time == pytest.approx(Q)     # the minority side is the inverted one


def check_a_count_in_bar_where_no_part_sounds_is_not_counted() -> None:
    piece = _piece([_part("a", 1), _part("b", 2)], {1: _line(1.0, Q, [72] * 4), 2: _line(1.0, Q, [60] * 4)})
    assert piece.n_bars == 1 and piece.bar_start(0) == 1.0


def check_quantiles_are_nearest_rank() -> None:
    assert _q([float(x) for x in range(1, 11)]) == {"p10": 1.0, "p50": 5.0, "p90": 9.0}
    assert _q([]) is None


def check_pair_topology_is_read_from_bodies_and_divisions() -> None:
    notes = {1: _line(0, Q, [72] * 4), 2: _line(0, Q, [67] * 4), 3: _line(0, Q, [48] * 4)}
    piece = _piece([_part("m1", 1, "organ", "manual_1"), _part("m2", 2, "organ", "manual_2"),
                    _part("ped", 3, "violin")], notes)
    assert piece.topology(0, 1) == PAIR_SHARED_SPLIT
    assert piece.topology(0, 2) == PAIR_DISTINCT
    same = _piece([_part("rh", 1, "kbd"), _part("lh", 2, "kbd")], {1: notes[1], 2: notes[2]})
    assert same.topology(0, 1) == PAIR_SHARED


# --- fusion ---------------------------------------------------------------------------------------------------------

def _fusion(a: list, b: list):
    return fusion_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), 0, 1, P)


def check_two_lines_in_parallel_thirds_for_two_bars_are_sustained_fusion() -> None:
    top = [76, 77, 79, 81, 79, 77, 76, 74]
    s = _fusion(_line(0, Q, top), _line(0, Q, [p - 4 if p in (76, 81) else p - 3 for p in top]))
    assert (s.eligible_bars, s.fused_bars, s.doubled_bars) == (2, 2, 0)
    assert s.spans == (2,)


def check_a_unison_doubling_is_doubled_not_fused() -> None:
    line = _line(0, Q, [72, 74, 76, 77, 79, 77, 76, 74])
    s = _fusion(line, line)
    assert (s.fused_bars, s.doubled_bars) == (0, 2) and s.spans == ()


def check_an_octave_doubling_is_doubled_not_fused() -> None:
    line = [72, 74, 76, 77, 79, 77, 76, 74]
    s = _fusion(_line(0, Q, line), _line(0, Q, [p - 12 for p in line]))
    assert s.doubled_bars == 2 and s.fused_bars == 0


def check_close_lines_in_independent_rhythm_are_not_fused() -> None:
    s = _fusion(_line(0, Q / 2, [72, 74] * 8), _line(0, 2 * Q, [67, 69, 67, 69]))
    assert s.eligible_bars == 2 and s.fused_bars == 0


def check_close_synchronous_lines_in_contrary_motion_are_not_fused() -> None:
    s = _fusion(_line(0, Q, [72, 73, 74, 75] * 2), _line(0, Q, [70, 69, 68, 67] * 2))
    assert s.fused_bars == 0


def check_synchronous_lines_further_apart_than_the_proximity_are_not_fused() -> None:
    top = [84, 86, 88, 89]
    s = _fusion(_line(0, Q, top), _line(0, Q, [p - 16 for p in top]))
    assert s.eligible_bars == 1 and s.fused_bars == 0


def check_a_part_that_sounds_under_the_coverage_is_not_eligible() -> None:
    s = _fusion(_line(0, Q, [72, 74, 76, 77]), [(0, Q / 2, 69)])
    assert s.eligible_bars == 0


# --- lead, turn, hand-off ---------------------------------------------------------------------------------------------

def check_the_lead_changes_hands_and_the_handoff_is_marked() -> None:
    run = [72, 74, 76, 77, 79, 77, 76, 74]
    a = _line(0, Q / 2, run * 2) + [(2.0, 2.0, 72)]              # runs bars 1-2, then holds bars 3-4
    b = [(0, 2.0, 60)] + _line(2.0, Q / 2, [p - 12 for p in run] * 2)
    stats = lead_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), P)
    assert stats.leads == (0, 0, 1, 1)
    assert [(t.part, t.first_bar, t.last_bar) for t in stats.turns] == [(0, 0, 1), (1, 2, 3)]
    (h,) = stats.handoffs
    assert h.outgoing == "a" and h.incoming == "b"
    assert MARK_YIELD in h.marks and MARK_ECHO in h.marks      # a holds under b; b answers with a's own intervals


def check_a_tied_bar_is_shared_and_an_aux_part_never_leads() -> None:
    even = _line(0, Q, [72] * 4)
    piece = _piece([_part("a", 1), _part("b", 2), _part("c", 3, aux=True)],
                   {1: even, 2: _line(0, Q, [60] * 4), 3: _line(0, Q / 4, [48] * 16)})
    assert lead_stats(piece, P).leads == (None,)


def check_a_shared_bar_between_two_bars_of_one_lead_is_absorbed() -> None:
    busy, calm = _line(0, Q / 2, [72] * 8), _line(0, Q, [60] * 4)
    a = busy + _line(1.0, Q, [72] * 4) + _line(2.0, Q / 2, [72] * 8)
    b = calm + _line(1.0, Q, [60] * 4) + _line(2.0, Q, [60] * 4)
    stats = lead_stats(_piece([_part("a", 1), _part("b", 2)], {1: a, 2: b}), P)
    assert stats.leads == (0, None, 0)
    assert [(t.part, t.first_bar, t.last_bar) for t in stats.turns] == [(0, 0, 2)]


# --- homes and rests --------------------------------------------------------------------------------------------------

def check_a_home_reads_its_instruments_compass_and_counts_rest_spans() -> None:
    a = _line(0, 1.0, [67]) + _line(3.0, 1.0, [79])            # bars 2-3 silent: one rest span
    piece = _piece([_part("vn", 1, instrument="violin"), _part("b", 2)], {1: a, 2: _line(0, 1.0, [48] * 4)})
    h = part_home(piece, 0)
    assert h.compass == (55, 96)
    assert h.home == 67 and h.position == pytest.approx((67 - 55) / (96 - 55))
    assert h.rest_spans == 1 and h.silent_bar_share == pytest.approx(0.5)


def check_a_part_with_no_instrument_gets_no_compass_figure() -> None:
    piece = _piece([_part("a", 1), _part("b", 2)], {1: _line(0, 1.0, [67]), 2: _line(0, 1.0, [48])})
    assert part_home(piece, 0).position is None


# --- the proposer, on the probes' four shapes ------------------------------------------------------------------------

def _template(*parts: tuple[str, str, str, str]) -> tuple[PartTemplate, ...]:
    return tuple(PartTemplate(*p) for p in parts)


TRIO = FormationClass("trio_sonata", "test", "bodies", True, "", _template(
    ("treble_1", "order", "own", ""), ("treble_2", "order", "own", ""), ("bass", "lowest", "own", "")), ())
OBBLIGATO = FormationClass("obbligato", "test", "bodies", False, "", _template(
    ("solo", "order", "own", ""), ("rh", "order", "keyboard", ""), ("lh", "lowest", "keyboard", "")), ())
ORGAN = FormationClass("two_manual", "test", "bodies", False, "", _template(
    ("manual_1", "order", "organ", "manual_1"), ("manual_2", "order", "organ", "manual_2"),
    ("pedal", "lowest", "organ", "pedal")), ())
CONCERTO = FormationClass("concerto", "test", "bodies", True, "own", (), ())
MEMBER = FormationMember((ADDRESS,), {}, None, 0, "")


def _melody(seed: int, n: int = 32, base: int = 72) -> list[tuple[float, float, int]]:
    steps = [0, 2, 4, 5, 7, 5, 4, 2, 0, -1, -3, -1]
    return _line(0, Q / 2, [base + steps[(i * seed + seed) % len(steps)] for i in range(n)])


def _proposal(cls: FormationClass, actuators: dict[int, list], member: FormationMember = MEMBER,
              programs: dict[int, str] | None = None) -> PartMapEntry:
    return propose(ADDRESS, cls, member, [(o, _rows(n)) for o, n in actuators.items()], programs or {}, PPQ, P,
                   ("harpsichord", "organ"))


def check_525_shape_five_actuators_are_three_parts_with_the_eight_foot_pedal_kept() -> None:
    pedal = _melody(5, base=48)
    entry = _proposal(ORGAN, {1: _melody(1), 2: _melody(3, base=65), 3: [(o, d, p - 12) for o, d, p in pedal],
                              4: [(o, d, p - 12) for o, d, p in pedal], 5: pedal})
    assert not entry.refused
    assert {p.name: p.actuator for p in entry.parts} == {"manual_1": 1, "manual_2": 2, "pedal": 5}
    assert {d.actuator: (d.kind, d.of) for d in entry.dropped} == {3: (KIND_DOUBLING, "pedal"), 4: (KIND_DOUBLING, "pedal")}


def check_1039_shape_the_realisation_and_the_doubled_bass_are_dropped() -> None:
    chords = [(i * Q, Q, p) for i in range(16) for p in (60, 64, 67)]
    bass = _melody(7, base=48)
    entry = _proposal(TRIO, {1: _melody(1), 2: _melody(3, base=70), 3: chords, 4: bass, 5: list(bass)})
    assert {p.name: p.actuator for p in entry.parts} == {"treble_1": 1, "treble_2": 2, "bass": 4}
    kinds = {d.actuator: d.kind for d in entry.dropped}
    assert kinds == {3: KIND_REALISATION, 5: KIND_DOUBLING}


def check_1014_shape_a_violin_in_triple_stops_stays_a_part_where_no_keyboard_realises() -> None:
    stops = [(i * Q, Q, p) for i in range(16) for p in (67, 71, 74)]     # every onset a three-note chord
    entry = _proposal(OBBLIGATO, {1: stops, 2: _melody(3, base=67), 3: _melody(5, base=50)})
    assert not entry.refused and entry.parts[0].actuator == 1


def check_a_double_stop_never_reaches_the_realisation_threshold() -> None:
    stops = [(i * Q, Q, p) for i in range(16) for p in (67, 71)]
    entry = _proposal(TRIO, {1: stops, 2: _melody(3, base=70), 3: _melody(5, base=48)})
    assert not entry.refused and 1 in {p.actuator for p in entry.parts}


def check_1048_shape_a_reduced_source_is_refused_with_its_scored_count() -> None:
    upper, lower = _melody(1, base=67), _melody(5, base=48)
    member = FormationMember((ADDRESS,), {}, None, 10, "")
    entry = _proposal(CONCERTO, {1: upper, 2: list(upper), 3: lower, 4: list(lower)}, member)
    assert entry.refused.startswith("reduced: 2 lines survive for 10 scored parts")


def check_a_class_with_no_scored_count_names_what_it_needed() -> None:
    entry = _proposal(CONCERTO, {1: [(i * Q, Q, p) for i in range(16) for p in (60, 64, 67)]})
    assert entry.refused.startswith("reduced: 0 lines survive for the two a texture needs")


def check_a_line_the_formation_does_not_declare_refuses_the_movement() -> None:
    entry = _proposal(TRIO, {1: _melody(1), 2: _melody(3, base=70), 3: _melody(9, base=62), 4: _melody(5, base=48)})
    assert entry.refused.startswith("unresolved")
    assert any(d.kind == KIND_UNRESOLVED for d in entry.dropped)


def check_a_sparse_part_and_keyboard_program_names_are_flagged_not_decided() -> None:
    sparse = [(float(i), 1.0, p) for i in range(4) for p in (67, 71, 74, 79)]    # 16 notes on 4 onsets
    entry = _proposal(OBBLIGATO, {1: _melody(1), 2: sparse, 3: _melody(5, base=50)},
                      programs={1: "Harpsichord", 3: "Harpsichord"})
    assert not entry.refused and {p.name: p.actuator for p in entry.parts}["rh"] == 2
    assert any("auxiliary line bound in a principal's place" in f for f in entry.flags)
    assert any("keyboard program names" in f for f in entry.flags)


def check_a_line_joined_to_a_group_only_through_a_third_actuator_is_kept() -> None:
    """BWV 1066.6's shape: the violin doubles oboe 1 AND oboe 2 while they play in unison (Bourree I), then rests
    while they part (Bourree II). The oboes are two lines; union-find alone made oboe 2 a copy of oboe 1."""
    unison = _melody(1)
    later_1 = [(o + 4.0, d, p) for o, d, p in _melody(3)]
    later_2 = [(o + 4.0, d, p) for o, d, p in _melody(7, base=64)]
    entry = _proposal(CONCERTO, {1: unison + later_1, 2: unison + later_2, 3: list(unison), 4: _melody(5, base=48)})
    assert {p.actuator for p in entry.parts} == {1, 2, 4}
    assert {d.actuator: d.kind for d in entry.dropped} == {3: KIND_DOUBLING}
    assert any("only through another actuator" in f for f in entry.flags)


def check_a_keyboard_dyad_does_not_join_the_two_voices_it_carries() -> None:
    """BWV 244.54's shape: an organ hand attacks soprano-and-alto dyads. Its TOP line is the soprano's, so the
    soprano and the dyads are one line; the alto is not (it once was, through "any note of the chord")."""
    soprano, alto = _melody(1, base=72), _melody(3, base=64)
    dyads = [n for pair in zip(soprano, alto) for n in pair]
    entry = _proposal(CONCERTO, {1: soprano, 2: alto, 3: dyads, 4: _melody(5, base=48)})
    assert {p.actuator for p in entry.parts} == {1, 2, 4}
    assert {d.actuator: (d.kind, d.of) for d in entry.dropped} == {3: (KIND_DOUBLING, "part_1")}


def check_a_near_miss_doubling_is_flagged_and_kept() -> None:
    line = _melody(1)
    near = [(o, d, p if i % 8 else p + 1) for i, (o, d, p) in enumerate(line)]   # one pitch class in eight differs
    entry = _proposal(TRIO, {1: line, 2: near, 3: _melody(5, base=48)})
    assert not entry.refused and len(entry.parts) == 3
    assert any("nearly doubles" in f for f in entry.flags)


# --- the loaders: every malformed file is refused --------------------------------------------------------------------

def _write(tmp: Path, name: str, data: object) -> Path:
    path = tmp / name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _formations_doc() -> dict:
    """A well-formed formations file: its `census:` block holds only the keys that stay there -- the fusion and
    collision definitions moved to data/formations/_pair_relations.yaml at K9d, so a moved key here is an unknown one."""
    stay = [k for k in P.__dataclass_fields__ if k not in {f.name for f in fields(PairRelations)}]
    return {"schema": fl.SCHEMA, "census": {k: getattr(P, k) for k in stay},
            "keyboard_program_hints": ["harpsichord"],
            "classes": {"trio": {"why": "t", "topology": "bodies", "continuo_keyboard": True,
                                 "parts": [{"name": "t1", "bind": "order", "body": "own"},
                                           {"name": "b", "bind": "lowest", "body": "own"}],
                                 "members": [{"canonical": ["BWV", "1039"], "ordinals": [1],
                                              "instruments": {"t1": "violin", "b": "cello"}}]}}}


def check_the_formations_fixture_itself_loads(tmp_path: Path) -> None:
    f = fl.load_formations(_write(tmp_path, "f.yaml", _formations_doc()))
    assert list(f.classes) == ["trio"] and len(f.membership()) == 1


def check_the_committed_formations_and_part_map_load_and_agree() -> None:
    formations = fl.load_formations()
    part_map = pl.load_part_map()
    assert set(formations.membership()) == set(part_map)


def _mutations() -> list[tuple[str, object]]:
    def at(path: list, value: object) -> object:
        def apply(doc: dict) -> None:
            node = doc
            for k in path[:-1]:
                node = node[k]
            if value is _DELETE:
                del node[path[-1]]
            else:
                node[path[-1]] = value
        return apply
    trio = ["classes", "trio"]
    return [
        ("unknown top key", at(["extra"], 1)),
        ("census param typo", at(["census", "floor_movement"], 16)),
        ("census param missing", at(["census", "floor_movements"], _DELETE)),
        ("a moved definition restated in census", at(["census", "fused_sync_min"], 0.8)),
        ("parts AND bind_all", at(trio + ["bind_all"], "own")),
        ("a bind that is no bind", at(trio + ["parts", 0, "bind"], "rank")),
        ("an instrument that is no file", at(trio + ["members", 0, "instruments", "t1"], "theorbo")),
        ("an actuator the instrument does not declare", at(trio + ["members", 0, "instruments", "t1"], "violin:left_hand")),
        ("an instrument for a part the template lacks", at(trio + ["members", 0, "instruments", "alto"], "violin")),
        ("two address kinds", at(trio + ["members", 0, "legacy"], "corelli")),
        ("a legacy DB named by path", at(trio + ["members", 0], {"legacy": "../canonical", "files": ["x.mid"]})),
        ("a topology that is none", at(trio + ["topology"], "ranks")),
        ("continuo not a bool", at(trio + ["continuo_keyboard"], "yes")),
        ("a movement in two classes", at(["classes", "again"], {"why": "t", "topology": "bodies", "continuo_keyboard": False,
                                                                  "bind_all": "own",
                                                                  "members": [{"canonical": ["BWV", "1039"], "ordinals": [1]}]})),
    ]


_DELETE = object()


@pytest.mark.parametrize("what,mutate", _mutations(), ids=[m[0] for m in _mutations()])
def check_a_malformed_formations_file_is_refused(tmp_path: Path, what: str, mutate) -> None:
    doc = _formations_doc()
    mutate(doc)
    with pytest.raises(AssertionError):
        fl.load_formations(_write(tmp_path, "f.yaml", doc))


def _map_doc() -> dict:
    return {"schema": pl.SCHEMA, "movements": [_entry().as_record()]}


def check_the_part_map_fixture_itself_loads(tmp_path: Path) -> None:
    assert list(pl.load_part_map(_write(tmp_path, "m.yaml", _map_doc()))) == [ADDRESS]


def _set_schema(doc: dict) -> None:
    doc["schema"] = "nvoice_part_map/0"


def _add_key(doc: dict) -> None:
    doc["movements"][0]["reviewed_by"] = "me"


def _twice(doc: dict) -> None:
    doc["movements"].append(dict(doc["movements"][0]))


def _aux_text(doc: dict) -> None:
    doc["movements"][0]["parts"][0]["aux"] = "no"


def _unresolved_kept(doc: dict) -> None:
    doc["movements"][0]["dropped"] = [{"actuator": 9, "kind": "unresolved", "of": "", "evidence": "x"}]


def _one_part(doc: dict) -> None:
    doc["movements"][0]["parts"] = doc["movements"][0]["parts"][:1]


@pytest.mark.parametrize("mutate", [_set_schema, _add_key, _twice, _aux_text, _unresolved_kept, _one_part])
def check_a_malformed_part_map_is_refused(tmp_path: Path, mutate) -> None:
    doc = _map_doc()
    mutate(doc)
    with pytest.raises(AssertionError):
        pl.load_part_map(_write(tmp_path, "m.yaml", doc))


# --- a legacy DB, end to end ------------------------------------------------------------------------------------------

_LEGACY_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, file TEXT);
CREATE TABLE tInstrument (ID INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER, number INTEGER, instrument INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, Offset REAL, Duration REAL, rawOffset REAL, midiNote INTEGER);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""
FILE = "Trio Sonata in C.mid"


Raw = Callable[[float, int], float]
ON_TIME: Raw = lambda offset, i: offset


def _legacy_db(folder: Path, name: str = "testlegacy", *, raw: dict[int, Raw] | None = None,
               extra_piece: bool = False) -> Path:
    """A four-track legacy trio (the fourth a continuo copy of the bass); `raw` maps a track to its rawOffset as a
    function of (quantised Offset, note index) -- the file's own clock, which the quantiser shifted."""
    path = folder / f"{name}.db"
    conn = sqlite3.connect(path)
    conn.executescript(_LEGACY_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1, ?)", (FILE,))
    if extra_piece:
        conn.execute("INSERT INTO tPiece VALUES (2, ?)", (FILE,))
    conn.executemany("INSERT INTO tMeta VALUES (1, ?, ?)", [("timenum", "4"), ("timeden", "4")])
    conn.execute("INSERT INTO tInstrument VALUES (1, 'Violin')")
    tracks = {1: _melody(1), 2: _melody(3, base=69), 3: _melody(5, base=48)}
    tracks[4] = list(tracks[3])                                   # a continuo copy of the bass
    for number, notes in tracks.items():
        conn.execute("INSERT INTO tTrack VALUES (?, 1, ?, 1)", (number, number))
        clock = (raw or {}).get(number, ON_TIME)
        conn.executemany("INSERT INTO tNote (track, Offset, Duration, rawOffset, midiNote) VALUES (?, ?, ?, ?, ?)",
                         [(number, o, d, clock(o, i), p) for i, (o, d, p) in enumerate(notes)])
    conn.commit()
    conn.close()
    return path


def check_a_track_on_a_clean_raw_grid_is_placed_on_the_raw_clock_whatever_the_quantiser_did(tmp_path: Path) -> None:
    """HWV313/1's shape: the quantiser shifted track 2 by 0.75 for its first half and by 0 after (its Offset even
    runs backwards against rawOffset). The raw clock sits on the grid, so it is used, and the shift is moot."""
    varying: Raw = lambda offset, i: offset + (0.75 if i < 16 else 0.0)
    conn = sqlite3.connect(_legacy_db(tmp_path, raw={2: varying}))
    piece = read_legacy(conn, FILE)
    tracks, clocks = dict(piece.tracks), {n: (k, stray) for n, k, stray in piece.clocks}
    assert tracks[1][0].offset == 0.0 and tracks[2][0].offset == pytest.approx(0.75)
    assert sorted(n.offset for n in tracks[2]) == [n.offset for n in tracks[2]]     # ordered on the raw clock
    assert clocks[2] == (CLOCK_RAW, 0.0)


def check_a_track_a_tick_off_the_grid_throughout_is_still_on_the_raw_clock(tmp_path: Path) -> None:
    """HWV313/1's track 6: every raw onset 0.001 of a whole note early, a constant offset, not a live performance."""
    early: Raw = lambda offset, i: offset + (0.75 if i < 16 else 0.0) - 0.001
    conn = sqlite3.connect(_legacy_db(tmp_path, raw={2: early}))
    piece = read_legacy(conn, FILE)
    assert {n: k for n, k, _ in piece.clocks}[2] == CLOCK_RAW
    assert dict(piece.tracks)[2][0].offset == pytest.approx(0.75)


def check_a_live_played_track_is_placed_on_its_quantised_clock_and_its_stray_recorded(tmp_path: Path) -> None:
    """Telemann's F-major trio's shape: raw onsets jitter off every grid; the quantised onsets are the line."""
    jitter: Raw = lambda offset, i: offset + (0.0013 if i % 3 == 1 else 0.0)     # half a grid step off, on a third of the notes
    conn = sqlite3.connect(_legacy_db(tmp_path, raw={2: jitter}))
    piece = read_legacy(conn, FILE)
    kind, stray = {n: (k, st) for n, k, st in piece.clocks}[2]
    assert kind == CLOCK_QUANTISED and stray == pytest.approx(0.0013)
    assert dict(piece.tracks)[2][0].offset == 0.0


def check_a_legacy_file_named_twice_is_refused(tmp_path: Path) -> None:
    conn = sqlite3.connect(_legacy_db(tmp_path, extra_piece=True))
    with pytest.raises(AssertionError):
        read_legacy(conn, FILE)


def _legacy_formations(cls: FormationClass = TRIO) -> Formations:
    address = PartsAddress("testlegacy", None, FILE)
    return Formations(P, ("harpsichord",), {cls.name: replace(cls, members=(FormationMember((address,), {}, None, 0, ""),))})


def check_a_part_that_strays_from_the_raw_clock_refuses_its_movement(tmp_path: Path) -> None:
    """A live-played track whose quantiser moved one note a half-bar off its raw time: that part's onsets
    cannot be trusted against the others', so the movement is refused, never measured."""
    stray: Raw = lambda offset, i: offset + (0.0013 if i % 3 == 1 else 0.0) + (0.5 if i == 5 else 0.0)
    _legacy_db(tmp_path, raw={2: stray})
    formations = _legacy_formations()
    (entry,) = run_propose(tmp_path, formations)
    block = run_census(tmp_path, formations, {entry.address: entry})["trio_sonata"]
    assert block["measured"] == 0 and block["refused"][0]["reason"].startswith("clock:")


def check_a_class_with_untyped_lines_pools_nothing_by_name(tmp_path: Path) -> None:
    """In a bind_all class `part_4` is a bass in one movement and an alto in the next: no by-name block."""
    _legacy_db(tmp_path)
    formations = _legacy_formations(CONCERTO)
    (entry,) = run_propose(tmp_path, formations)
    scope = run_census(tmp_path, formations, {entry.address: entry})["concerto"]["scopes"]["testlegacy"]
    assert scope["homes"] is None and scope["lead"]["led_bar_share_by_part"] is None and "by_pair" not in scope
    assert scope["by_topology_per_movement"]["distinct"]["movements"] == 1


def check_propose_then_census_measures_a_legacy_trio(tmp_path: Path) -> None:
    _legacy_db(tmp_path)
    formations = _legacy_formations()
    (entry,) = run_propose(tmp_path, formations)
    assert {p.name: p.actuator for p in entry.parts} == {"treble_1": 1, "treble_2": 2, "bass": 3}
    report = run_census(tmp_path, formations, {entry.address: entry})
    block = report["trio_sonata"]
    assert block["measured"] == 1 and not block["refused"]
    assert set(block["scopes"]["testlegacy"]["by_pair"]) == {"treble_1~treble_2", "treble_1~bass", "treble_2~bass"}


def check_the_census_stops_when_an_unreviewed_entry_drifts_from_the_proposer(tmp_path: Path) -> None:
    _legacy_db(tmp_path)
    formations = _legacy_formations()
    (entry,) = run_propose(tmp_path, formations)
    drifted = replace(entry, parts=tuple(reversed(entry.parts)))
    with pytest.raises(AssertionError, match="no longer match the proposer"):
        run_census(tmp_path, formations, {entry.address: drifted})


def check_the_census_stops_when_the_map_and_the_formations_disagree(tmp_path: Path) -> None:
    _legacy_db(tmp_path)
    with pytest.raises(AssertionError, match="disagree"):
        run_census(tmp_path, _legacy_formations(), {})
