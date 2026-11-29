"""tools/research/nvoice_finals_census: the S0 finals census's port, readers and validators.

Falsifiers first (E007): every reader and validator is shown REJECTING a malformed input. The one ported
computation -- sec 4.9's gathered N-line shift -- is held to production's two-line `_octave_shift` over a sweep
of transpositions and gather targets. No corpus: fixtures are hand-built finals; the instrument file is the
repo's own data, and the key-refusal checks draw from the repo's own finals vocabulary
(`data/cadences/bach_finals.json`, through production's walk) at the smallest pools -- a draw, never a compose.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_corpus as nc  # noqa: E402
import nvoice_finals_census as census  # noqa: E402
from cadence.cadence_gesture_render import _octave_shift  # noqa: E402
from cadence.cadence_retrieval import _library  # noqa: E402
from common.constants import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_LANDING_FRAME, INSTRUMENTS_DIR  # noqa: E402
from common.domain import RetrievedFinal  # noqa: E402

Q = Fraction(1, 4)
H = Fraction(1, 2)
RH = (53, 89)
LH = (29, 65)
PORT_TOP_AMBIT_MAX = 24   # the module docstring's boundary: the RH compass (36) less an octave


def _line(*notes: tuple[Fraction, Fraction, int]) -> tuple[tuple[Fraction, Fraction, int], ...]:
    return tuple(notes)


def _final(*lines: tuple[tuple[Fraction, Fraction, int], ...], tonic: int = 0, bwv: str = "1") -> RetrievedFinal:
    return RetrievedFinal(bwv=bwv, source_tonic_pc=tonic, bars=2, lines=tuple(lines),
                          line_source=CLOSE_ROW_LANDING_FRAME if len(lines) == 2 else CLOSE_ROW_ACTUATOR_VOICES)


TWO_LINE_FIXTURES = (
    _final(_line((0, Q, 71), (Q, Q, 74), (H, H, 72)), _line((0, H, 55), (H, H, 48))),          # mid register
    _final(_line((0, Q, 91), (Q, Q, 96), (H, H, 93)), _line((0, H, 50), (H, H, 45))),          # top over ceiling
    _final(_line((0, Q, 40), (Q, Q, 43), (H, H, 36)), _line((0, H, 20), (H, H, 24))),          # under both floors
    _final(_line((0, Q, 79), (Q, Q, 83), (H, H, 84)), _line((0, H, 60), (H, H, 60))),          # high bass
)


def check_gathered_shift_is_production_octave_shift_at_two_lines() -> None:
    for final in TWO_LINE_FIXTURES:
        assert max(m for _o, _d, m in final.hi) - min(m for _o, _d, m in final.hi) <= PORT_TOP_AMBIT_MAX
        for delta in range(nc.PITCH_CLASSES):
            for top in range(58, 90, 5):
                for bass in range(36, 66, 4):
                    port = census.gathered_shift(final.lines, delta=delta, targets=(top, bass), compasses=(RH, LH))
                    head = _octave_shift(retrieved=final, delta_pc=delta, bass_floor=LH[0], top_floor=RH[0],
                                         targets=(top, bass), top_ceiling=RH[1])
                    assert port == head, (final.lines, delta, top, bass, port, head)


def check_gathered_shift_holds_the_port_boundary_the_docstring_states() -> None:
    """The docstring's boundary, both sides. Production's lower loop guards only the BASS floor; the port guards
    every line's, so the two agree exactly while the top line's ambit fits the RH compass less an octave."""
    assert PORT_TOP_AMBIT_MAX == RH[1] - RH[0] - 12
    # ambit 24, resolving over the ceiling: both sides lower by an octave (the top clears its floor at 66 - 12).
    at_boundary = _final(_line((0, H, 90), (H, H, 66)), _line((0, H, 48), (H, H, 48)))
    assert max(m for _o, _d, m in at_boundary.hi) - min(m for _o, _d, m in at_boundary.hi) == PORT_TOP_AMBIT_MAX
    assert census.gathered_shift(at_boundary.lines, delta=0, targets=(66, 48), compasses=(RH, LH)) == -12
    assert _octave_shift(retrieved=at_boundary, delta_pc=0, bass_floor=LH[0], top_floor=RH[0],
                         targets=(66, 48), top_ceiling=RH[1]) == -12
    # ambit 28: lowering would put the top line's own lowest note at 50, under RH 53. The port REFUSES to lower
    # (every line keeps its floor); production lowers, because it asks only whether the bass keeps its own.
    beyond = _final(_line((0, H, 90), (H, H, 62)), _line((0, H, 48), (H, H, 48)))
    assert max(m for _o, _d, m in beyond.hi) - min(m for _o, _d, m in beyond.hi) > PORT_TOP_AMBIT_MAX
    assert census.gathered_shift(beyond.lines, delta=0, targets=(62, 48), compasses=(RH, LH)) == 0
    assert _octave_shift(retrieved=beyond, delta_pc=0, bass_floor=LH[0], top_floor=RH[0],
                         targets=(62, 48), top_ceiling=RH[1]) == -12


def check_gathered_shift_refuses_a_target_per_line_mismatch() -> None:
    final = TWO_LINE_FIXTURES[0]
    with pytest.raises(AssertionError):
        census.gathered_shift(final.lines, delta=0, targets=(72,), compasses=(RH, LH))
    with pytest.raises(AssertionError):
        census.gathered_shift(final.lines, delta=0, targets=(72, 54), compasses=(RH,))
    with pytest.raises(AssertionError):
        census.gathered_shift(final.lines[:1], delta=0, targets=(72,), compasses=(RH,))


def check_gathered_shift_lowers_only_while_every_line_keeps_its_floor() -> None:
    # top peaks at 95 (over 89), the middle's lowest note is 58: one octave down puts it at 46 < 53, so it stays.
    final = _final(_line((0, H, 95), (H, H, 91)), _line((0, H, 58), (H, H, 60)), _line((0, H, 36), (H, H, 36)))
    shift = census.gathered_shift(final.lines, delta=0, targets=(91, 60, 36), compasses=(RH, RH, LH))
    assert shift == 0
    # the same gesture with a free middle drops an octave
    roomy = _final(_line((0, H, 95), (H, H, 91)), _line((0, H, 70), (H, H, 72)), _line((0, H, 48), (H, H, 48)))
    assert census.gathered_shift(roomy.lines, delta=0, targets=(91, 72, 48), compasses=(RH, RH, LH)) == -12


def check_attack_verticals_carry_held_notes() -> None:
    lines = (_line((0, H, 72)), _line((0, Q, 60), (Q, Q, 62)), _line((0, Fraction(1, 8), 48)))
    assert census.attack_verticals(lines) == [(72, 60, 48), (72, 62)]


def check_hold_models_read_the_instrument_and_apply_r8() -> None:
    """The 2026-10-09 ruling (G3d, "hand span 12"; docs/Tier3_Design/scarlatti_grips/design.md S5.2) made R8's span
    the harpsichord file's own, so the file model now states R8's span: an octave stretch fits both, and a stretch
    over 12 is refused by both (before the ruling the file's 10 refused the octave)."""
    models = census.hold_models(census.keyboard_reach())
    assert {a.span for a in models[census.HOLD_FILE].actuators} == {census.R8_HAND_SPAN}
    wide = (48, 60, 64, 67, 72)          # LH 48..60 is an octave stretch: 12 st, the ruled span
    assert census.body_can_hold(wide, models[census.HOLD_R8])
    assert census.body_can_hold(wide, models[census.HOLD_FILE])
    wider = (47, 60, 64, 67, 72)         # LH 47..60: 13 st, over the ruled span (and four keys if the RH took 60)
    assert not census.body_can_hold(wider, models[census.HOLD_R8])
    assert not census.body_can_hold(wider, models[census.HOLD_FILE])
    too_many = (40, 43, 47, 50, 55, 59, 62)
    assert not census.body_can_hold(too_many, models[census.HOLD_R8])
    off_keys = (95, 98)
    assert not census.body_can_hold(off_keys, models[census.HOLD_R8])
    assert census.body_can_hold(off_keys, models[census.HOLD_UNRANGED])


def check_keyboard_reach_refuses_hands_it_does_not_state(tmp_path: Path) -> None:
    raw = yaml.safe_load((INSTRUMENTS_DIR / census.HARPSICHORD_FILE).read_text(encoding="utf-8"))
    raw["actuators"][0]["range"] = [48, 89]
    (tmp_path / census.HARPSICHORD_FILE).write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(AssertionError):
        census.keyboard_reach(instruments_dir=tmp_path)
    raw["actuators"][0]["range"] = [53, 89]
    raw["actuators"][0]["max_simultaneous"] = 4
    (tmp_path / census.HARPSICHORD_FILE).write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(AssertionError):
        census.keyboard_reach(instruments_dir=tmp_path)


def check_parse_metres() -> None:
    assert census.parse_metres("2/2 4/4") == ((2, 2), (4, 4))
    for bad in ("", "   ", "4-4", "4/4 4/4", "0/4", "4/", "x/4"):
        with pytest.raises(AssertionError):
            census.parse_metres(bad)


def check_genre_inputs_rejects_paths_missing_files_and_missing_keys(tmp_path: Path) -> None:
    for bad in ("", ".", "..", "../x", "a/b", "a\\b"):
        with pytest.raises(AssertionError):
            census.genre_inputs(bad, genres_dir=tmp_path)
    with pytest.raises(AssertionError):
        census.genre_inputs("absent", genres_dir=tmp_path)
    (tmp_path / "listy.yaml").write_text("- 1\n- 2\n", encoding="utf-8")
    with pytest.raises(AssertionError):
        census.genre_inputs("listy", genres_dir=tmp_path)
    (tmp_path / "short.yaml").write_text("metre: [4, 4]\nschedule_type: x\n", encoding="utf-8")
    with pytest.raises(AssertionError):
        census.genre_inputs("short", genres_dir=tmp_path)
    (tmp_path / "whole.yaml").write_text("metre: [4, 4]\nschedule_type: ''\nregister_slice: r\n", encoding="utf-8")
    assert census.genre_inputs("whole", genres_dir=tmp_path)["register_slice"] == "r"


def check_renderable_palette_refuses_a_palette_it_was_not_asked_about() -> None:
    declared_only = {"metre": [4, 4], "schedule_type": ""}     # no figure pool: the declared metre alone
    assert census.renderable_palette(declared_only, [(4, 4)]) == ((4, 4),)
    with pytest.raises(AssertionError):
        census.renderable_palette(declared_only, [(3, 4)])
    with pytest.raises(AssertionError):
        census.renderable_palette(declared_only, [(4, 4), (3, 4)])


def _entry(bwv: str, voices: list[list[list[float]]], *, tonic: int = 0, metre: tuple[int, int] = (4, 4)) -> dict:
    return {"bwv": bwv, "tonic_pc": tonic, "bars": 2, "mode": "major", "metre": list(metre), "voices": voices,
            "movement_id": 1}


def check_match_entry_names_exactly_one_vocabulary_entry() -> None:
    voices = [[[0.0, 0.5, 72], [0.5, 0.5, 72]], [[0.0, 0.5, 67], [0.5, 0.5, 64]], [[0.0, 1.0, 48]]]
    final = _final(_line((0, H, 72), (H, H, 72)), _line((0, 1, 48)))
    cell = census.Cell(2, "major", (4, 4))
    other_key = _entry("1", voices, tonic=7)
    other_metre = _entry("1", voices, metre=(3, 4))
    assert census.match_entry(final, [other_key, _entry("1", voices), other_metre], cell) == 1
    with pytest.raises(AssertionError):
        census.match_entry(final, [_entry("1", voices), _entry("1", voices)], cell)
    with pytest.raises(AssertionError):
        census.match_entry(final, [other_key, other_metre, _entry("2", voices)], cell)
    missing_note = _final(_line((0, H, 72), (H, H, 74)), _line((0, 1, 48)))
    with pytest.raises(AssertionError):
        census.match_entry(missing_note, [_entry("1", voices)], cell)


def check_unique_key_never_guesses() -> None:
    a, b = nc.MovementKey("BWV", "1", 1), nc.MovementKey("BWV", "1", 2)
    assert census.unique_key([]) is None
    assert census.unique_key([a, a]) == a
    assert census.unique_key([a, b]) is None


def check_nearest_rank_quantile_and_its_refusals() -> None:
    pairs = [(3.0, 1.0), (1.0, 1.0), (2.0, 1.0), (10.0, 1.0)]
    assert census.nearest_rank_quantile(pairs, 0.5) == 2.0
    assert census.nearest_rank_quantile(pairs, 0.9) == 10.0
    assert census.nearest_rank_quantile([(1.0, 3.0), (5.0, 1.0)], 0.75) == 1.0
    for bad_pairs, q in (([], 0.5), ([(1.0, -1.0), (2.0, 2.0)], 0.5), ([(1.0, 0.0)], 0.5), (pairs, 0.0), (pairs, 1.5)):
        with pytest.raises(AssertionError):
            census.nearest_rank_quantile(bad_pairs, q)


def _two_rank_frame() -> SimpleNamespace:
    """The 2-row genre frame as the loader returns it since K7: each entry keyed by ROW (top -> upper, bass ->
    lower)."""
    movements = [SimpleNamespace(params={"upper": SimpleNamespace(gather=g_up), "lower": SimpleNamespace(gather=g_lo)})
                 for g_up, g_lo in ((-4.0, -8.0), (0.0, -6.0), (2.0, 0.0))]
    return SimpleNamespace(movements=movements, slice_name="preludes", population=3,
                           corpus=SimpleNamespace(schema="canonical", db_label="canonical.db",
                                                  derivations=("select@1@t",)))


def check_stated_target_sets_add_the_bass_offset_to_the_bass_only() -> None:
    sets, record = census.stated_target_sets(_two_rank_frame())
    three = sets[census.PRELUDE3_VOICES]
    assert three[census.TARGET_HOME] == (73, 66, 54)
    assert three["gather_p50"] == (73, 66, 48)
    assert three["gather_p10"] == (69, 62, 46)
    assert three["gather_p90"] == (75, 68, 54)
    assert record["gather"]["ranks_stated"] == 2 and record["gather"]["slice"] == "preludes"


_BY_RANK = ("upper", "middle", "lower")      # the rows the ranks top/mid/bass are written under (K7)
_HOMES = ((74.0, 66.0, 54.0), (73.0, 66.0, 54.0), (70.0, 62.0, 50.0))   # bar_median_home per movement, top down


def _rank_params(gather: float | None) -> SimpleNamespace:
    """A rank's parameters as production's loader returns them: an unstated (null) gather imputed to 0.0 and
    named in `imputed` (planner.register_rank_rows)."""
    unstated = frozenset({census.GATHER_FIELD}) if gather is None else frozenset()
    return SimpleNamespace(gather=0.0 if gather is None else gather, imputed=unstated)


def _rank_frame(gathers: tuple[tuple[float | None, float | None, float | None], ...],
                rows: tuple[str, ...] = _BY_RANK) -> SimpleNamespace:
    """The 3-row rank frame as the loader returns it since K7: the ranks top/mid/bass keyed by their rows, which
    `rows` may re-order (the loader admits any order) to prove the census refuses it."""
    movements = [SimpleNamespace(params={r: _rank_params(g) for r, g in zip(_BY_RANK, row_g)}) for row_g in gathers]
    return SimpleNamespace(rows=rows, movements=movements, slice_name="preludes_3v", population=3,
                           floor_exception="ruling", corpus=SimpleNamespace(schema="canonical", db_label="canonical.db",
                                                                            derivations=("select@1@t",)))


def _rank_fields(homes: tuple[tuple[float, float, float], ...] = _HOMES) -> SimpleNamespace:
    """The frame's staged rank fields as `register_frame_ranks_load` returns them (the parts core's K8): each
    movement's `bar_median_home` by row, one to one with `_rank_frame`'s movements."""
    return SimpleNamespace(movements=[SimpleNamespace(rows={r: SimpleNamespace(bar_median_home=h)
                                                            for r, h in zip(_BY_RANK, row_h)}) for row_h in homes])


def check_rank_frame_target_sets_read_each_rank_s_own_gather() -> None:
    sets, record = census.rank_frame_target_sets(
        _rank_frame(((-4.0, -6.0, -8.0), (-2.0, -4.0, -6.0), (0.0, -2.0, -4.0))), _rank_fields())
    three = sets[census.PRELUDE3_VOICES]
    assert three[census.TARGET_HOME] == (73, 66, 54)          # bar_median_home p50, nearest rank
    assert three["gather_p50"] == (71, 62, 48)                 # each rank's OWN p50 offset, not the upper's
    assert record["gather"]["movements_stating_gather"] == {"top": 3, "mid": 3, "bass": 3}
    # a rank whose gather is unstated on some movement is read on the movements that state it, and counted
    thin, thin_record = census.rank_frame_target_sets(
        _rank_frame(((-4.0, None, -8.0), (-2.0, -4.0, -6.0), (0.0, -2.0, -4.0))), _rank_fields())
    assert thin_record["gather"]["movements_stating_gather"] == {"top": 3, "mid": 2, "bass": 3}
    assert thin[census.PRELUDE3_VOICES]["gather_p50"] == (71, 62, 48)


def check_rank_frame_target_sets_refuse_a_rank_that_states_no_gather() -> None:
    with pytest.raises(AssertionError):
        census.rank_frame_target_sets(_rank_frame(((None, -6.0, -8.0), (None, -4.0, -6.0), (None, -2.0, -4.0))),
                                      _rank_fields())


@pytest.mark.parametrize("rows", [("lower", "middle", "upper"), ("upper", "alto", "lower"), ("top", "mid", "bass")],
                         ids=["the rank rows bottom up", "a row no rank is written under", "the pre-K7 rank names"])
def check_rank_frame_target_sets_refuse_rows_that_are_not_the_ranks_top_down(rows: tuple[str, ...]) -> None:
    """The census reads a rank frame top down, each rank under its row (K7): the loader admits any row order, the
    census refuses every row list that is not a rank set under its rows, by name."""
    assert census.frame_ranks(_rank_frame(((-4.0, -6.0, -8.0),) * 3)) == ("top", "mid", "bass")
    with pytest.raises(AssertionError, match="not a census rank set under its rows"):
        census.rank_frame_target_sets(_rank_frame(((-4.0, -6.0, -8.0),) * 3, rows=rows), _rank_fields())


def check_the_rank_frame_homes_are_the_staged_rank_fields() -> None:
    """Since the parts core's K8 the homes are the STAGED `bar_median_home`s, one to one with the frame's movements:
    moving them moves the home targets and nothing else. Falsifiable against homes read anywhere but the staged
    fields (production's parameter sets no longer carry them)."""
    gathers = ((-4.0, -6.0, -8.0), (-2.0, -4.0, -6.0), (0.0, -2.0, -4.0))
    lifted = tuple(tuple(h + 12.0 for h in row) for row in _HOMES)
    base, _ = census.rank_frame_target_sets(_rank_frame(gathers), _rank_fields())
    up, _ = census.rank_frame_target_sets(_rank_frame(gathers), _rank_fields(lifted))
    assert up[census.PRELUDE3_VOICES][census.TARGET_HOME] == tuple(
        h + 12 for h in base[census.PRELUDE3_VOICES][census.TARGET_HOME])


def check_the_target_sets_read_the_real_row_keyed_frames() -> None:
    """Both frames the census reads load through production's loader, keyed by row since K7, the fig13 frame with
    its staged rank fields joined to it (K8), and each target source reads them under its rank words (structure
    only: no mined value is compared, E008)."""
    rank_frame = census.load_register_frame(slice_name=census.SLICE_3V)
    fig13, record = census.rank_frame_target_sets(rank_frame, census.load_frame_ranks(frame=rank_frame))
    assert set(record["gather"]["by_rank"]) == {"top", "mid", "bass"}                     # type: ignore[index]
    assert len(fig13[census.PRELUDE3_VOICES][census.TARGET_HOME]) == census.PRELUDE3_VOICES
    stated, _record = census.stated_target_sets(census.load_register_frame(slice_name="preludes"))
    assert set(stated) == set(census.SEATED_VOICE_COUNTS)


def check_qualified_refuses_a_name_carrying_the_separator() -> None:
    assert census.qualified("a", "b") == f"a{census.TARGET_SOURCE_SEPARATOR}b"
    for source, name in (("a:b", "c"), ("a", "b:c"), ("", "c"), ("a", "")):
        with pytest.raises(AssertionError):
            census.qualified(source, name)


def check_primary_source_is_the_rank_frame_only_where_it_states_the_ranks() -> None:
    assert census.primary_source(census.PRELUDE3_VOICES) == census.TARGET_SOURCE_FIG13
    assert census.primary_source(census.PRELUDE4_VOICES) == census.TARGET_SOURCE_STATED
    with pytest.raises(AssertionError):
        census.primary_source(2)


def check_stamp_record_reads_the_loader_s_stamp_and_refuses_an_undated_one() -> None:
    """Both frames are read through production's loader since S2.2, so the stamp has ONE spelling (its
    `CorpusStampFields`), recorded in the live stamp's shape; a stamp with a blank field is refused."""
    fields = SimpleNamespace(schema="canonical", db_label="canonical.db", derivations=("select@1@t",))
    assert census.stamp_record(fields, source="fixture") == {
        "schema": "canonical", "db_label": "canonical.db", "derivations": ["select@1@t"]}
    for bad in (SimpleNamespace(schema="canonical", db_label="canonical.db", derivations=()),
                SimpleNamespace(schema="canonical", db_label="", derivations=("x",)),
                SimpleNamespace(schema="", db_label="canonical.db", derivations=("x",))):
        with pytest.raises(AssertionError, match="undated"):
            census.stamp_record(bad, source="fixture")


def check_holdable_somewhere_reads_the_seat_invariant_span_model() -> None:
    def candidate(unranged: float, ranged: float) -> dict:
        shares = {census.HOLD_R8: ranged, census.HOLD_UNRANGED: unranged, census.HOLD_FILE: 0.0}
        return {"by_compass_model_and_target_set": {census.COMPASS_R14: {"home": {"fully_holdable_share": shares}}}}
    assert census._holdable_somewhere(candidate(unranged=0.25, ranged=0.0))
    assert not census._holdable_somewhere(candidate(unranged=0.0, ranged=0.0))


def check_resolving_order() -> None:
    assert census.resolving_order(_final(_line((0, 1, 72)), _line((0, 1, 64)), _line((0, 1, 48)))) == "descending"
    assert census.resolving_order(_final(_line((0, 1, 64)), _line((0, 1, 64)), _line((0, 1, 48)))) == "unison"
    assert census.resolving_order(_final(_line((0, 1, 60)), _line((0, 1, 64)), _line((0, 1, 48)))) == "crossed"


def check_rank_compasses_seat_inner_ranks_by_model() -> None:
    reach = census.keyboard_reach()
    assert census.rank_compasses(4, reach, census.COMPASS_R14) == ((53, 89), (29, 89), (29, 89), (29, 65))
    assert census.rank_compasses(4, reach, census.COMPASS_HEAD) == ((53, 89), (53, 89), (53, 89), (29, 65))
    assert census.rank_compasses(2, reach, census.COMPASS_R14) == ((53, 89), (29, 65))
    with pytest.raises(AssertionError):
        census.rank_compasses(3, reach, "one_hand_each")
    with pytest.raises(AssertionError):
        census.rank_compasses(1, reach, census.COMPASS_R14)


SET_3V = f"{census.TARGET_SOURCE_FIG13}{census.TARGET_SOURCE_SEPARATOR}gather_p50"
SET_4V = f"{census.TARGET_SOURCE_STATED}{census.TARGET_SOURCE_SEPARATOR}gather_p50"


def _held() -> dict:
    return {m: 0.5 for m in census.HOLD_MODELS}


def _dist(ranks: int) -> dict:
    rank = {"p10": -3.0, "p50": 0.0, "p90": 4.0, "abs_p90": 5.0, "abs_max": 9.0, "compass_escape_share": 0.0}
    return {"n_seatings": 12, census.REFUSED_SHARE_FIELD: 0.25, "by_rank": [dict(rank) for _ in range(ranks)],
            "fully_holdable_share": _held(), "instant_holdable_share": _held()}


REFUSED_KEY = 5


def _model_record() -> dict:
    return {"refused_keys": [REFUSED_KEY],
            "draws_0_40_by_key": {t: [{"bwv": "1", "vocabulary_index": 0, "count": 41}]
                                  for t in census.HOME_TONICS if t != REFUSED_KEY}}


def _valid_census() -> dict:
    three = {SET_3V: _dist(3)}
    four = {SET_4V: _dist(4)}
    empty = {SET_4V: {"n_seatings": 0, census.REFUSED_SHARE_FIELD: 1.0}}
    rows = {name: {"voices": voices, "metres": [f"{m[0]}/{m[1]}" for m in metres], "cells": ["x"],
                   "refused_cells": [], "primary_target_set": SET_3V if voices == 3 else SET_4V,
                   "by_compass_model_and_target_set": {model: (three if voices == 3 else four)
                                                       for model in census.COMPASS_MODELS}}
            for name, voices, metres, _cite in census.RULED_ROWS}
    return {"schema": census.SCHEMA,
            "cells": [{"voices": 3, "mode": "major", "metre": "4/4", "drawable": True,
                       "by_compass_model": {m: _model_record() for m in census.COMPASS_MODELS}},
                      {"voices": 4, "mode": "minor", "metre": "9/8", "drawable": False, "by_compass_model": {}}],
            "candidates": [], "flags": {}, "consequences": {},
            "residuals": {3: {census.COMPASS_R14: three, census.COMPASS_HEAD: three},
                          4: {census.COMPASS_R14: empty, census.COMPASS_HEAD: empty}},
            "ruled_metre_residuals": {"rows": rows}}


def check_validate_census_accepts_the_written_shape_and_rejects_malformed_ones(tmp_path: Path) -> None:
    assert census.validate_census(_valid_census(), source="fixture")["schema"] == census.SCHEMA
    path = tmp_path / census.CENSUS_FILE
    path.write_text(yaml.safe_dump(_valid_census(), sort_keys=False), encoding="utf-8")
    assert census.read_census(path)["residuals"][3][census.COMPASS_R14][SET_3V]["n_seatings"] == 12

    def broken(mutate) -> dict:
        raw = _valid_census()
        mutate(raw)
        return raw

    faults = [
        [1, 2],
        broken(lambda r: r.update(schema="nvoice_finals_census/0")),
        broken(lambda r: r.update(schema="nvoice_finals_census/2")),    # the key-free census, before #0481
        broken(lambda r: r["cells"][0].pop("by_compass_model")),
        broken(lambda r: r["cells"][0]["by_compass_model"].pop(census.COMPASS_HEAD)),
        broken(lambda r: r["cells"][1].update(by_compass_model={census.COMPASS_R14: _model_record()})),
        broken(lambda r: r["cells"][0]["by_compass_model"][census.COMPASS_R14]["draws_0_40_by_key"].update(
            {REFUSED_KEY: []})),                                         # a refused key is never drawn
        broken(lambda r: r["cells"][0]["by_compass_model"][census.COMPASS_R14]["draws_0_40_by_key"].pop(0)),
        broken(lambda r: r["cells"][0]["by_compass_model"][census.COMPASS_R14].update(refused_keys=[12])),
        broken(lambda r: r["cells"][0]["by_compass_model"][census.COMPASS_R14].update(refused_keys=[True])),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].pop(census.REFUSED_SHARE_FIELD)),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].update({census.REFUSED_SHARE_FIELD: 1.5})),
        broken(lambda r: r["residuals"][4][census.COMPASS_R14][SET_4V].pop(census.REFUSED_SHARE_FIELD)),
        broken(lambda r: r.pop("candidates")),
        broken(lambda r: r.update(candidates={})),                      # present but not a list
        broken(lambda r: r.pop("ruled_metre_residuals")),
        broken(lambda r: r.update(cells=[])),
        broken(lambda r: r["cells"][0].update(voices=5)),
        broken(lambda r: r["cells"][0].update(metre="4-4")),
        broken(lambda r: r["cells"][0].update(drawable="yes")),
        broken(lambda r: r.update(residuals={3: r["residuals"][3]})),
        broken(lambda r: r["residuals"][3].pop(census.COMPASS_HEAD)),
        broken(lambda r: r["residuals"][3].update({census.COMPASS_R14: {}})),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"].pop()),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"][0].update(abs_p90="wide")),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"][0].update(abs_p90=None)),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"][0].update(abs_p90=True)),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"][0].pop("compass_escape_share")),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"].__setitem__(0, [1, 2, 3])),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["by_rank"].__setitem__(0, None)),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].update(by_rank={})),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].update(n_seatings=-1)),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].update(n_seatings="many")),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V].pop("fully_holdable_share")),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["fully_holdable_share"].update(
            {census.HOLD_R8: 1.5})),
        broken(lambda r: r["residuals"][3][census.COMPASS_R14][SET_3V]["fully_holdable_share"].pop(census.HOLD_FILE)),
        broken(lambda r: r["residuals"][4][census.COMPASS_R14].update({SET_4V: {"n_seatings": 0,
                                                                               "by_rank": [_dist(4)]}})),
        broken(lambda r: r["ruled_metre_residuals"].update(rows={})),
        broken(lambda r: r["ruled_metre_residuals"]["rows"]["S5"].update(voices=2)),
        broken(lambda r: r["ruled_metre_residuals"]["rows"]["S5"].update(primary_target_set="absent:set")),
        broken(lambda r: r["ruled_metre_residuals"]["rows"]["S5"]["by_compass_model_and_target_set"].pop(
            census.COMPASS_HEAD)),
    ]
    for raw in faults:
        with pytest.raises(AssertionError):
            census.validate_census(raw, source="fixture")


# --- the keyed draw census (#0481) ---------------------------------------------------------------------------------

NARROW_2 = ((60, 61), (40, 41))              # no Bach final fits a two-semitone compass at any whole-octave seat
NARROW_3 = ((60, 61), (50, 51), (40, 41))
SMALL_2V = census.Cell(2, "major", (2, 2))   # the smallest drawable pools: a draw census costs (41 + pool) per key
SMALL_3V = census.Cell(3, "major", (3, 8))   # 3-line 2/2 finals are no longer drawn: 3/8 is the smallest drawable 3-line pool


def _compasses(voices: int) -> dict[str, tuple[tuple[int, int], ...]]:
    reach = census.keyboard_reach()
    return {m: census.rank_compasses(voices, reach, m) for m in census.COMPASS_MODELS}


def check_the_draw_is_asked_with_the_checkers_body_compass_not_the_hand_seats() -> None:
    """#0481: production's FinalCadenceRequest carries common.close_order.close_compasses -- the per-BODY range
    the checker gates on, in close order, the keyboard's whole union for every voice -- so the census draws with
    that, never with the per-hand seats the seating reads (which would drop finals production draws)."""
    reach = census.keyboard_reach()
    for voices in census.VOICE_COUNTS:
        seats = census.rank_compasses(voices, reach, census.COMPASS_R14)
        union = (min(lo for lo, _hi in seats), max(hi for _lo, hi in seats))
        assert census.draw_compasses(voices) == (union,) * voices, voices
        assert census.draw_compasses(voices) != seats, "the draw must not be asked with the hand seats"


def check_key_closable_is_the_draw_s_walk_under_its_own_seat_predicate() -> None:
    for cell, narrow in ((SMALL_2V, NARROW_2), (SMALL_3V, NARROW_3)):
        seats = _compasses(cell.voices)[census.COMPASS_R14]
        assert any(census.key_closable(cell, t, seats) for t in census.HOME_TONICS), cell.label
        assert not any(census.key_closable(cell, t, narrow) for t in census.HOME_TONICS), cell.label


def check_a_key_with_no_seatable_final_is_a_key_refusal_and_is_never_drawn(monkeypatch: pytest.MonkeyPatch) -> None:
    real_draw = census.draw_retrieved_final
    calls: list[tuple[int, tuple[tuple[int, int], ...]]] = []

    def spy(**request: object) -> RetrievedFinal:
        calls.append((request["tonic_pc"], request["compasses"]))
        return real_draw(**request)

    monkeypatch.setattr(census, "draw_retrieved_final", spy)
    compasses = {**_compasses(2), census.COMPASS_R14: NARROW_2}
    draws = census.census_cell(SMALL_2V, _library(), compasses)
    assert draws.drawable
    assert draws.refused_keys(census.COMPASS_R14) == census.HOME_TONICS      # every key refused under the narrow seat
    assert draws.drawn_keys(census.COMPASS_R14) == {}
    assert all(c != NARROW_2 for _t, c in calls)                             # ... and never drawn there
    head = draws.drawn_keys(census.COMPASS_HEAD)
    assert head and {t for t, _c in calls} == set(head)
    assert len(calls) == len(head) * (census.VARIANTS_SAMPLED + draws.pool)
    # one key refused by the predicate alone: that key is recorded and never drawn, every other one is
    real_closable = census.key_closable
    monkeypatch.setattr(census, "key_closable", lambda cell, t, cs: t != REFUSED_KEY and real_closable(cell, t, cs))
    calls.clear()
    draws = census.census_cell(SMALL_2V, _library(), _compasses(2))
    for model in census.COMPASS_MODELS:
        assert REFUSED_KEY in draws.refused_keys(model) and REFUSED_KEY not in draws.drawn_keys(model)
    assert REFUSED_KEY not in {t for t, _c in calls}
    # both models give the 2-voice frame the same seats, so the cell is drawn once, not once per model
    assert len(calls) == len(draws.drawn_keys(census.COMPASS_R14)) * (census.VARIANTS_SAMPLED + draws.pool)


F7 = _final(_line((0, H, 76), (H, H, 74)), _line((0, H, 67), (H, H, 65)), _line((0, H, 48), (H, H, 47)),
            tonic=2, bwv="7")
F8 = _final(_line((0, H, 81), (H, H, 79)), _line((0, H, 72), (H, H, 71)), _line((0, H, 57), (H, H, 55)),
            tonic=9, bwv="8")


def _keyed(drawn: dict[int, census.KeyDraws]) -> dict[int, census.KeyDraws | None]:
    return {t: drawn.get(t) for t in census.HOME_TONICS}


def _hand_cell() -> census.CellDraws:
    """R14: key 0 draws 7 (3 starts) and 8 (1), key 4 draws 8 (4); every other key refused. HEAD: key 0 only."""
    r14 = _keyed({0: census.KeyDraws(sampled=(7, 7), starts={7: 3, 8: 1}),
                  4: census.KeyDraws(sampled=(8,), starts={8: 4})})
    head = _keyed({0: census.KeyDraws(sampled=(7,), starts={7: 4})})
    return census.CellDraws(cell=census.Cell(3, "major", (4, 4)), drawable=True, pool=4,
                            keys={census.COMPASS_R14: r14, census.COMPASS_HEAD: head}, finals={7: F7, 8: F8})


TARGETS_3 = {"a": (72, 64, 48), "b": (69, 62, 46)}


def _hand_seatings(draws: census.CellDraws) -> dict[int, list[census.Seating]]:
    reach = census.keyboard_reach()
    return census.seatings_for(draws, targets=TARGETS_3, reach=reach, models=census.hold_models(reach))


def check_a_drawn_final_is_seated_only_at_its_own_key_s_delta_and_model() -> None:
    draws = _hand_cell()
    seatings = _hand_seatings(draws)
    got = [(i, s.compass_model, s.tonic, s.target_set) for i, rows in seatings.items() for s in rows]
    want = {(i, m, t, name) for m, t, i in ((census.COMPASS_R14, 0, 7), (census.COMPASS_R14, 0, 8),
                                            (census.COMPASS_R14, 4, 8), (census.COMPASS_HEAD, 0, 7))
            for name in TARGETS_3}
    assert len(got) == len(want) and set(got) == want
    for i, rows in seatings.items():
        for s in rows:
            assert s.delta == (s.tonic - draws.finals[i].source_tonic_pc) % nc.PITCH_CLASSES


def check_a_cell_s_weights_sum_to_one_per_stratum_over_its_drawable_keys() -> None:
    draws = _hand_cell()
    rows = census.weighted_rows([draws], {draws.cell: _hand_seatings(draws)}, 3)
    totals: dict[tuple[str, str], float] = {}
    for s, w in rows:
        totals[(s.compass_model, s.target_set)] = totals.get((s.compass_model, s.target_set), 0.0) + w
        assert s.tonic not in draws.refused_keys(s.compass_model)          # a refused key takes no weight
    assert set(totals) == {(m, n) for m in census.COMPASS_MODELS for n in TARGETS_3}
    assert all(abs(total - 1.0) < 1e-12 for total in totals.values()), totals
    # keys equal, finals by that key's share: key 0 gives 7 3/4 and 8 1/4, key 4 gives 8 all, each key half
    r14_a = sorted(round(w, 12) for s, w in rows if s.compass_model == census.COMPASS_R14 and s.target_set == "a")
    assert r14_a == [0.125, 0.375, 0.5]
    assert census.refused_key_share([draws], 3, census.COMPASS_R14) == round(10 / 12, census.ROUND_PLACES)
    assert census.refused_key_share([draws], 3, census.COMPASS_HEAD) == round(11 / 12, census.ROUND_PLACES)
    # two cells: cells equal, so the stratum still sums to one and each cell's key-4 final takes half its .5
    other = dataclasses.replace(draws, cell=census.Cell(3, "minor", (4, 4)))
    both = census.weighted_rows([draws, other], {draws.cell: _hand_seatings(draws),
                                                 other.cell: _hand_seatings(other)}, 3)
    stratum = [(s, w) for s, w in both if (s.compass_model, s.target_set) == (census.COMPASS_R14, "a")]
    assert abs(sum(w for _s, w in stratum) - 1.0) < 1e-12
    assert sorted(round(w, 12) for s, w in stratum if s.tonic == 4) == [0.25, 0.25]


def check_prior_agrees_reads_the_union_over_keys_under_the_r14_seats() -> None:
    library = [{"bwv": str(i)} for i in range(9)]
    draws = _hand_cell()
    key = (3, "major", (4, 4))
    both = census.cell_record(draws, library, {key: ("7", "8")})
    assert both["prior_agrees"] is True                       # 7 only at key 0, 8 only at key 4: the union holds both
    assert both["by_compass_model"][census.COMPASS_R14]["distinct_bwv_0_40_any_key"] == ["7", "8"]
    assert both["by_compass_model"][census.COMPASS_R14]["refused_keys"] == [t for t in census.HOME_TONICS
                                                                          if t not in (0, 4)]
    assert census.cell_record(draws, library, {key: ("7",)})["prior_agrees"] is False   # HEAD's {7} is not read
    assert census.cell_record(draws, library, {key: None})["prior_agrees"] is False     # drawable, prior refused
