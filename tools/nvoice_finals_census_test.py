"""tools/nvoice_finals_census: the S0 finals census's port, readers and validators.

Falsifiers first (E007): every reader and validator is shown REJECTING a malformed input. The one ported
computation -- sec 4.9's gathered N-line shift -- is held to production's two-line `_octave_shift` over a sweep
of transpositions and gather targets. No corpus: fixtures are hand-built finals; the instrument file is the
repo's own data.
"""
from __future__ import annotations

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
from common.constants import INSTRUMENTS_DIR  # noqa: E402
from common.domain import RetrievedFinal  # noqa: E402

Q = Fraction(1, 4)
H = Fraction(1, 2)
RH = (53, 89)
LH = (29, 65)
PORT_TOP_AMBIT_MAX = 24   # the module docstring's boundary: the RH compass (36) less an octave


def _line(*notes: tuple[Fraction, Fraction, int]) -> tuple[tuple[Fraction, Fraction, int], ...]:
    return tuple(notes)


def _final(*lines: tuple[tuple[Fraction, Fraction, int], ...], tonic: int = 0, bwv: str = "1") -> RetrievedFinal:
    return RetrievedFinal(bwv=bwv, source_tonic_pc=tonic, bars=2, lines=tuple(lines))


TWO_LINE_FIXTURES = (
    _final(_line((0, Q, 71), (Q, Q, 74), (H, H, 72)), _line((0, H, 55), (H, H, 48))),          # mid register
    _final(_line((0, Q, 91), (Q, Q, 96), (H, H, 93)), _line((0, H, 50), (H, H, 45))),          # top over ceiling
    _final(_line((0, Q, 40), (Q, Q, 43), (H, H, 36)), _line((0, H, 20), (H, H, 24))),          # under both floors
    _final(_line((0, Q, 79), (Q, Q, 83), (H, H, 84)), _line((0, H, 60), (H, H, 60))),          # high bass
)


def check_gathered_shift_is_production_octave_shift_at_two_lines() -> None:
    for final in TWO_LINE_FIXTURES:
        assert max(m for _o, _d, m in final.hi) - min(m for _o, _d, m in final.hi) <= PORT_TOP_AMBIT_MAX
        for delta in census.TRANSPOSITIONS:
            for top in range(58, 90, 5):
                for bass in range(36, 66, 4):
                    port = census.gathered_shift(final.lines, delta=delta, targets=(top, bass), compasses=(RH, LH))
                    head = _octave_shift(retrieved=final, delta_pc=delta, bass_floor=LH[0], top_floor=RH[0],
                                         top_target=top, bass_target=bass, top_ceiling=RH[1])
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
                         top_target=66, bass_target=48, top_ceiling=RH[1]) == -12
    # ambit 28: lowering would put the top line's own lowest note at 50, under RH 53. The port REFUSES to lower
    # (every line keeps its floor); production lowers, because it asks only whether the bass keeps its own.
    beyond = _final(_line((0, H, 90), (H, H, 62)), _line((0, H, 48), (H, H, 48)))
    assert max(m for _o, _d, m in beyond.hi) - min(m for _o, _d, m in beyond.hi) > PORT_TOP_AMBIT_MAX
    assert census.gathered_shift(beyond.lines, delta=0, targets=(62, 48), compasses=(RH, LH)) == 0
    assert _octave_shift(retrieved=beyond, delta_pc=0, bass_floor=LH[0], top_floor=RH[0],
                         top_target=62, bass_target=48, top_ceiling=RH[1]) == -12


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
    models = census.hold_models(census.keyboard_reach())
    wide = (48, 60, 64, 67, 72)          # LH 48..60 is an octave stretch: 12 st, over the file's 10
    assert census.body_can_hold(wide, models[census.HOLD_R8])
    assert not census.body_can_hold(wide, models[census.HOLD_FILE])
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
    movements = [SimpleNamespace(upper=SimpleNamespace(gather=g_up), lower=SimpleNamespace(gather=g_lo))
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


def _rank_params(home: float, gather: float | None) -> SimpleNamespace:
    return SimpleNamespace(bar_median_home=home, gather=gather)


def _rank_frame(gathers: tuple[tuple[float | None, float | None, float | None], ...]) -> SimpleNamespace:
    homes = ((74.0, 66.0, 54.0), (73.0, 66.0, 54.0), (70.0, 62.0, 50.0))
    ranks = ("top", "mid", "bass")
    movements = [SimpleNamespace(ranks={r: _rank_params(h, g) for r, h, g in zip(ranks, row_h, row_g)})
                 for row_h, row_g in zip(homes, gathers)]
    return SimpleNamespace(ranks=ranks, movements=movements, slice_name="preludes_3v", population=3,
                           floor_exception="ruling", corpus={"schema": "canonical", "db_label": "canonical.db",
                                                             "derivations": ["select@1@t"]})


def check_rank_frame_target_sets_read_each_rank_s_own_gather() -> None:
    sets, record = census.rank_frame_target_sets(
        _rank_frame(((-4.0, -6.0, -8.0), (-2.0, -4.0, -6.0), (0.0, -2.0, -4.0))))
    three = sets[census.PRELUDE3_VOICES]
    assert three[census.TARGET_HOME] == (73, 66, 54)          # bar_median_home p50, nearest rank
    assert three["gather_p50"] == (71, 62, 48)                 # each rank's OWN p50 offset, not the upper's
    assert record["gather"]["movements_stating_gather"] == {"top": 3, "mid": 3, "bass": 3}
    # a rank whose gather is unstated on some movement is read on the movements that state it, and counted
    thin, thin_record = census.rank_frame_target_sets(
        _rank_frame(((-4.0, None, -8.0), (-2.0, -4.0, -6.0), (0.0, -2.0, -4.0))))
    assert thin_record["gather"]["movements_stating_gather"] == {"top": 3, "mid": 2, "bass": 3}
    assert thin[census.PRELUDE3_VOICES]["gather_p50"] == (71, 62, 48)


def check_rank_frame_target_sets_refuse_a_rank_that_states_no_gather() -> None:
    with pytest.raises(AssertionError):
        census.rank_frame_target_sets(_rank_frame(((None, -6.0, -8.0), (None, -4.0, -6.0), (None, -2.0, -4.0))))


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


def check_stamp_record_reads_both_loaders_spellings_and_refuses_an_undated_stamp() -> None:
    mapping = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["select@1@t"]}
    assert census.stamp_record(mapping, source="fixture") == mapping
    fields = SimpleNamespace(schema="canonical", db_label="canonical.db", derivations=("select@1@t",))
    assert census.stamp_record(fields, source="fixture")["derivations"] == ["select@1@t"]
    for bad in ({"schema": "canonical", "db_label": "canonical.db", "derivations": []},
                {"schema": "canonical", "db_label": "", "derivations": ["x"]},
                SimpleNamespace(db_label="canonical.db", derivations=("x",))):
        with pytest.raises(AssertionError):
            census.stamp_record(bad, source="fixture")


def check_porcelain_paths_reads_renames_and_quoted_paths() -> None:
    assert census.porcelain_paths([" M src/a.py", "?? tools/b.py", "R  src/old.py -> src/new.py",
                                   ' M "src/a b.py"']) == ["src/a.py", "tools/b.py", "src/new.py", "src/a b.py"]
    with pytest.raises(AssertionError):
        census.porcelain_paths([" M "])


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
    return {"n_seatings": 12, "by_rank": [dict(rank) for _ in range(ranks)],
            "fully_holdable_share": _held(), "instant_holdable_share": _held()}


def _valid_census() -> dict:
    three = {SET_3V: _dist(3)}
    four = {SET_4V: _dist(4)}
    empty = {SET_4V: {"n_seatings": 0}}
    rows = {name: {"voices": voices, "metres": [f"{m[0]}/{m[1]}" for m in metres], "cells": ["x"],
                   "refused_cells": [], "primary_target_set": SET_3V if voices == 3 else SET_4V,
                   "by_compass_model_and_target_set": {model: (three if voices == 3 else four)
                                                       for model in census.COMPASS_MODELS}}
            for name, voices, metres, _cite in census.RULED_ROWS}
    return {"schema": census.SCHEMA,
            "cells": [{"voices": 3, "mode": "major", "metre": "4/4", "drawable": True}],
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
