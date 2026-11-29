"""tools/research/mine_register_frame_ranks: the rank register frame's statistics, emission and band reads.

Falsifiers first (E007): the state/phi/dock statistics, the clearance geometry and the frame emission are
exercised on hand-built voices whose answers are known, and every assertion the tool guards with is shown
FIRING on the fault it names. No corpus.
"""
from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_register_frame_ranks as mr  # noqa: E402
import mine_register_m1 as M1  # noqa: E402
import mine_register_m4 as M4  # noqa: E402
import nvoice_corpus as nc  # noqa: E402
import register_frame_ranks_load  # noqa: E402
from planner import register_frame_load  # noqa: E402
from planner.register_frame_load import REGISTER_FRAME_FILE, parse_register_frame  # noqa: E402
from register_frame_ranks_load import (FLOOR_BAR_SETS, STATE_MULTI, STATE_NONE, parse_frame_ranks,  # noqa: E402
                                       require_joined)

NAMES = ("top", "mid", "bass")
ROWS = ("upper", "middle", "lower")      # the rows the promoted artefact writes each rank under (K7, ROW_OF_RANK)
SIXTEENTH = 1 / 16


def _stream(source: int, notes: list[tuple[float, float, int]]) -> nc.Stream:
    ns = tuple(nc.Note(off, end, pitch) for off, end, pitch in sorted(notes, key=lambda n: (n[0], -n[2])))
    return nc.Stream(source=source, notes=ns, onsets=tuple(sorted({n.off for n in ns})), chord_share=0.0, overlap_share=0.0)


def _run(bar: int, pitch: int) -> list[tuple[float, float, int]]:
    """Sixteen sixteenths in 4/4 bar `bar` (0-based): an R1 runner."""
    return [(bar + i * SIXTEENTH, bar + (i + 1) * SIXTEENTH, pitch + (i % 3)) for i in range(16)]


def _held(bar: int, pitch: int) -> list[tuple[float, float, int]]:
    return [(bar, bar + 1.0, pitch)]


def _piece(bars: list[tuple[str, int | None, int | None, int | None]]) -> nc.NVoicePiece:
    """Bars of (runner rank name or 'none', top, mid, bass pitch); a runner rank runs, the others hold, and a
    None pitch leaves that rank TACET in the bar (so a bar can be lone-runner without being all-sounding)."""
    voices: dict[str, list[tuple[float, float, int]]] = {n: [] for n in NAMES}
    for b, (runner, *pitches) in enumerate(bars):
        for name, pitch in zip(NAMES, pitches):
            if pitch is None:
                continue
            voices[name] += _run(b, pitch) if name == runner else _held(b, pitch)
    streams = [_stream(i + 1, voices[n]) for i, n in enumerate(NAMES)]
    piece, _, _ = nc._assemble(nc.MovementKey("BWV", "999", 1), 1, nc.FAMILY_STREAMS, (4, 4), streams)
    return piece


def check_runner_state_names_lone_none_and_multi() -> None:
    assert mr.runner_state((), NAMES) == STATE_NONE
    assert mr.runner_state((1,), NAMES) == "mid"
    assert mr.runner_state((0, 2), NAMES) == STATE_MULTI


def check_state_homes_need_the_paired_floor_of_bars() -> None:
    piece = _piece([("top", 72, 60, 48)] * mr.PAIRED_MIN_BARS + [("bass", 72, 66, 48)] * (mr.PAIRED_MIN_BARS - 1))
    counts, homes = mr.state_homes(mr.sounding_bars(piece, NAMES), NAMES)
    assert counts["top"] == mr.PAIRED_MIN_BARS and counts["bass"] == mr.PAIRED_MIN_BARS - 1
    assert homes["mid"]["top"] == 60 and homes["mid"]["bass"] is None


def check_phi_is_the_inner_share_of_the_outer_span() -> None:
    assert mr.phi_of(72.0, 60.0, 48.0, where="fixture") == pytest.approx(0.5)
    assert mr.phi_of(72.0, None, 48.0, where="fixture") is None


def check_phi_refuses_crossed_outer_homes() -> None:
    with pytest.raises(AssertionError, match="crossed"):
        mr.phi_of(48.0, 60.0, 72.0, where="fixture")


def check_the_middle_docks_lower_under_a_top_runner() -> None:
    bars = [("top", 76, 60, 48)] * 3 + [("bass", 76, 67, 48)] * 3
    frame = mr.PieceFrame(piece=_piece(bars), context=None, ranks=(), bars=(), state_bars={}, state_homes={}, phi={},  # type: ignore[arg-type]
                          gap_q={})
    counts, homes = mr.state_homes(mr.sounding_bars(frame.piece, NAMES), NAMES)
    frame = mr.PieceFrame(piece=frame.piece, context=None, ranks=(), bars=(), state_bars=counts, state_homes=homes,  # type: ignore[arg-type]
                          phi={}, gap_q={})
    dock = mr.docks([frame], NAMES)["mid under top runner minus under bass runner (corpus3 dock)"]
    assert dock["median"] == -7 and dock["negative"] == 1 and dock["n"] == 1  # type: ignore[index]


def check_clearance_measures_from_the_runner_extreme_on_the_companion_side() -> None:
    piece = _piece([("top", 72, 62, 48)])
    obs = {(o.runner, o.companion): o for o in mr.clearance_obs(piece, NAMES)}
    top = obs[("top", "mid")]                      # runner 72..74 over a held 62: G1 = 72 - 62
    assert top.g1 == 10 and top.klass == nc.ROLE_HELD and top.notes_clear == 1 and top.lane == 10
    assert ("top", "bass") not in obs              # only runner-ADJACENT companions


def check_clearance_counts_a_companion_inside_the_runner_as_not_clear() -> None:
    piece = _piece([("bass", 72, 52, 48)])
    o = {(x.runner, x.companion): x for x in mr.clearance_obs(piece, NAMES)}[("bass", "mid")]
    assert o.g1 == 52 - 50 and o.notes_clear == 0 and o.notes_own_side == 1   # bass runner 48..50


def check_companion_classes_split_on_attack_count() -> None:
    base = dict(onsets=(), pitches=(), coverage=1.0, median=60.0, lo=60, hi=60, unit_share=0.0, onset_role="C", runner=False)
    assert mr.companion_class(nc.VoiceBar(role=nc.ROLE_COMPANION, **{**base, "onsets": (0.0, 0.25, 0.5, 0.75)})) == mr.CLASS_SPARSE
    assert mr.companion_class(nc.VoiceBar(role=nc.ROLE_COMPANION, **{**base, "onsets": tuple(i / 8 for i in range(5))})) == mr.CLASS_DENSE
    assert mr.companion_class(nc.VoiceBar(role=nc.ROLE_ONSET_RUNNER, **base)) == nc.ROLE_ONSET_RUNNER


def check_the_runner_floor_refuses_a_state_with_no_bars() -> None:
    with pytest.raises(AssertionError, match="R7"):
        mr.companion_runner_floors([], NAMES, all_sounding_only=False)
    with pytest.raises(AssertionError, match=mr.FLOOR_BAR_SET_ALL_SOUNDING):
        mr.companion_runner_floors([], NAMES, all_sounding_only=True)


def check_a_bar_with_a_tacet_rank_is_not_all_sounding() -> None:
    piece = _piece([("top", 72, 60, 48), ("top", 72, 60, None)])
    assert mr.bar_all_sounding(piece.bars[0]) and not mr.bar_all_sounding(piece.bars[1])
    assert [o.all_sounding for o in mr.clearance_obs(piece, NAMES) if o.companion == "mid"] == [True, False]


def _every_lone_state() -> nc.NVoicePiece:
    """Three top-runner bars all-sounding, three more with the bass TACET, then mid- and bass-runner bars."""
    return _piece([("top", 72, 60, 48)] * 3 + [("top", 72, 66, None)] * 3
                  + [("mid", 72, 60, 48)] * 3 + [("bass", 72, 60, 48)] * 3)


def check_the_two_floor_bar_sets_read_different_bars() -> None:
    """The verifier's defect: R7(b)'s bars included lone-runner bars whose third rank is tacet."""
    obs = mr.clearance_obs(_every_lone_state(), NAMES)
    own, own_bars = mr.companion_runner_floors(obs, NAMES, all_sounding_only=False)
    shared, shared_bars = mr.companion_runner_floors(obs, NAMES, all_sounding_only=True)
    label = "companion_runner top runner / mid companion"
    assert own_bars[label] == 6 and shared_bars[label] == 3
    assert own["top"]["mid"] == 6.0 and shared["top"]["mid"] == 12.0   # runner extreme 72; mid 66 vs 60
    assert own["bass"] == shared["bass"]                              # no tacet bar under a bass runner


def check_both_readings_are_staged_and_share_one_a2_floor() -> None:
    """The A2 floor has ONE reading by construction, and this is the construction, measured: the fixture's
    three bass-tacet bars never reach the frame, so there is no second bar set for A2 to be read on. The note
    says so in those words; it used to state the comparison `own == shared`, which compared one measurement
    with itself and could not fail."""
    piece = _every_lone_state()
    frames = [_frame_of(piece, "861")]
    assert len(piece.bars) == 12 and len(frames[0].bars) == 9, "the three bass-tacet bars must be absent"
    obs = [o for f in frames for o in mr.clearance_obs(f.piece, NAMES)]
    readings = mr.floor_readings(frames, obs, NAMES)
    assert [r.bar_set for r in readings] == list(FLOOR_BAR_SETS)
    assert readings[0].companion_companion == readings[1].companion_companion
    note = mr.floor_bar_sets(readings)
    assert "companion_companion_identical_in_both_readings" not in note, "the tautology must be gone"
    assert "BY CONSTRUCTION" in str(note["companion_companion_has_one_reading"])
    assert mr.FLOOR_BAR_SET_ALL_SOUNDING in str(note["which_bar_set_each_design_row_should_use"])
    assert list(note["moved_between_readings"]) == ["companion_runner top runner / mid companion"]  # type: ignore[arg-type]


def check_the_dock_fragility_is_measured_at_every_paired_floor() -> None:
    rows = mr.dock_sign_fragility(_frames(), NAMES, mr.registration(3))
    assert [r["paired_min_bars"] for r in rows] == list(mr.PAIRED_MIN_BARS_SENSITIVITY)
    assert [r["is_the_mined_floor"] for r in rows] == [f == mr.PAIRED_MIN_BARS for f in mr.PAIRED_MIN_BARS_SENSITIVITY]
    # each fixture piece holds 3 top-runner and 3 bass-runner bars: paired at floors 1 and 3, unpaired at 5
    assert [r["n"] for r in rows] == [3, 3, 0] and [r["median"] for r in rows] == [-6.0, -6.0, None]
    assert [r["in_band"] for r in rows] == ["yes", "yes", "no"]


def check_gap_quantiles_read_common_bars_only() -> None:
    gaps = mr.gap_quantiles([{1: 72.0, 2: 70.0}, {1: 60.0, 3: 61.0}, {1: 50.0, 2: 49.0}], NAMES)
    assert gaps["top_mid"] == (12.0, 12.0, 12.0) and gaps["mid_bass"] == (10.0, 10.0, 10.0)
    assert gaps["outer"][0] == pytest.approx(21.1)


def _voice(home: float, i: int) -> M1.VoiceM1:
    """Every blended field varies across rows: a constant column has no dispersion and emits null."""
    return M1.VoiceM1(home=home + i, home_sd=3.0, home_whole=home, shape="mid_crest", apex_h=10.0 + i, apex_frac=0.4,
                      first_attain=0.4, last_attain=0.5, attain_count=2, diameter=3, crest_delta=0.0, opening=-1.0 + i,
                      half_delta=0.5, n_body_bars=20)


def _frame_of(piece: nc.NVoicePiece, number: str, i: int = 0) -> mr.PieceFrame:
    piece = nc.NVoicePiece(**{**piece.__dict__, "key": nc.MovementKey("BWV", number, 1)})
    counts, homes = mr.state_homes(mr.sounding_bars(piece, NAMES), NAMES)
    ranks = tuple(mr.RankRow(voice=_voice(h, i), gather=-3.0, bar_median_home=h, reach=(-5.0, 6.0), apex_first=0.2,
                             apex_last=0.7) for h in (72.0, 63.0, 49.0))
    return mr.PieceFrame(piece=piece, context=None, ranks=ranks, bars=tuple(mr.sounding_bars(piece, NAMES)),  # type: ignore[arg-type]
                         state_bars=counts, state_homes=homes, phi=mr.phi_table(homes, NAMES, where=number),
                         gap_q={"top_mid": (3.0, 8.0, 16.0), "mid_bass": (4.0, 10.0, 20.0), "outer": (12.0, 19.0, 28.0)})


def _frames() -> list[mr.PieceFrame]:
    # three: the hull dispersion blends k=3 rows
    return [_frame_of(_piece([("top", 72, 60, 48)] * 3 + [("bass", 74, 66, 50)] * 3), number, i)
            for i, number in enumerate(("861", "863", "864"))]


def _reading(bar_set: str, runner_top_mid: float) -> mr.FloorReading:
    return mr.FloorReading(bar_set=bar_set, companion_companion={"top": 3.0, "bass": 3.0},
                           companion_runner={"top": {"mid": runner_top_mid}, "mid": {"top": 2.0, "bass": 1.4},
                                             "bass": {"mid": 2.0}}, bars={})


_STAMP = {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@x"]}


def _text(frames: list[mr.PieceFrame]) -> str:
    """The PROMOTED artefact's emission (the row schema)."""
    tallies = {n: M4.SeamTally() for n in NAMES}
    for n in NAMES:
        tallies[n].moves["continuation"] += [1.0, 2.0, 3.0]
    return mr.artefact_text(frames=frames, names=NAMES, stamp=_STAMP, db_label="canonical.db", tallies=tallies,
                            floors=_reading(FLOOR_BAR_SETS[1], 0.0))


def _ranks_text(frames: list[mr.PieceFrame]) -> str:
    """The STAGED rank fields' emission (the parts core's K8)."""
    readings = (_reading(FLOOR_BAR_SETS[0], -1.0), _reading(FLOOR_BAR_SETS[1], 0.0))
    return mr.ranks_text(frames=frames, names=NAMES, stamp=_STAMP, db_label="canonical.db", readings=readings)


def check_the_emitted_frame_reads_back_through_the_loader() -> None:
    """The emission reads back through PRODUCTION's loader (planner.register_frame_load), the one reader of the
    promoted artefact since the S0 reader retired into it (S2.2). It is written by ROW (K7): each rank and seam-bound
    table under its row, the first row (upper, the top rank) carrying the apex -- and since K8 the row schema, an
    adjacent gap per row pair and no other rank field save the two KB3.8a.1 returned (S10.6 item 224): each row's
    member band, its bar-median p05/p95 re-expressed about its M1 home (the sign is pinned by value), and the RULED
    companion floors."""
    frame = parse_register_frame(raw=yaml.safe_load(_text(_frames())), source="emitted")
    assert frame.population == 3 and frame.floor_exception == mr.FLOOR_EXCEPTION_3V
    assert frame.slice_name == mr.SLICE_3V and frame.rows == ROWS and frame.apex_row == "upper"
    assert frame.movements[1].movement == ("BWV", "863", 1) and frame.movements[1].movement_id is None
    assert set(frame.movements[0].gap_q) == {"upper_middle", "middle_lower"}
    assert frame.movements[1].params["upper"].member_band == (-6.0, 5.0)
    assert frame.movements[2].params["upper"].member_band == (-7.0, 4.0)
    assert frame.companion_floors is not None and frame.companion_floors.runner["upper"] == {"middle": 0.0}
    assert frame.companion_floors.companion == {"upper": 3.0, "lower": 3.0}
    assert frame.row_seam_bounds["lower"]["entry"].n == 0


def check_the_promoted_floors_are_the_ruled_reading_only() -> None:
    """MUST REJECT: the promoted file carries the `all_sounding_bars` reading (S9 ruling 1), never the first one."""
    tallies = {n: M4.SeamTally() for n in NAMES}
    for n in NAMES:
        tallies[n].moves["continuation"] += [1.0, 2.0, 3.0]
    with pytest.raises(AssertionError, match="ruled reading"):
        mr.artefact_text(frames=_frames(), names=NAMES, stamp=_STAMP, db_label="canonical.db", tallies=tallies,
                         floors=_reading(FLOOR_BAR_SETS[0], -1.0))


def check_the_emitted_rank_fields_read_back_joined_to_the_emitted_frame() -> None:
    """The staged emission (K8) reads back through its tools-side reader, JOINED to the promoted emission of the same
    run (one stamp, slice, rows and movement list), each rank field under its row, the floors by bar set."""
    frame = parse_register_frame(raw=yaml.safe_load(_text(_frames())), source="emitted")
    ranks = parse_frame_ranks(raw=yaml.safe_load(_ranks_text(_frames())), source="emitted ranks")
    require_joined(ranks=ranks, frame=frame, source="emitted ranks")
    assert ranks.movements[0].phi["middle"]["upper"] == pytest.approx(12 / 25)   # runner bar median 73 (72/73/74 by 6/5/5), mid 60, bass 48
    assert set(ranks.movements[0].state_bars) == set(ROWS) | {STATE_NONE, STATE_MULTI}
    assert ranks.movements[0].outer_gap_q == (12.0, 19.0, 28.0) and ranks.movements[0].metre == "4/4"
    assert ranks.movements[0].rows["middle"].reach == (-5.0, 6.0)
    assert ranks.floors[FLOOR_BAR_SETS[0]].companion_runner["upper"]["middle"] == -1.0
    assert ranks.floors[FLOOR_BAR_SETS[1]].companion_runner["upper"]["middle"] == 0.0
    assert set(ranks.floors[FLOOR_BAR_SETS[0]].companion_companion) == {"upper", "lower"}


def check_the_emission_refuses_a_non_finite_value() -> None:
    frames = _frames()
    bad = frames[0].ranks[0]
    frames[0] = mr.PieceFrame(**{**frames[0].__dict__, "ranks": (mr.RankRow(**{**bad.__dict__, "bar_median_home": math.inf}),)
                                 + frames[0].ranks[1:]})
    with pytest.raises(AssertionError, match="finite"):
        _ranks_text(frames)
    frames = _frames()
    bad = frames[0].ranks[0]
    frames[0] = mr.PieceFrame(**{**frames[0].__dict__, "ranks": (mr.RankRow(**{**bad.__dict__, "gather": math.nan}),)
                                 + frames[0].ranks[1:]})
    with pytest.raises(AssertionError, match="finite"):
        _text(frames)


def check_the_register_frame_rows_are_keyed_by_a_work_named_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path / mr.PRELUDES_SLICE
    folder.mkdir()
    rows = [{"id": 1, "work": "BWV 847"}, {"id": 2, "work": "BWV 848"}]
    (folder / REGISTER_FRAME_FILE).write_text(yaml.safe_dump({"movements": rows}), encoding="utf-8")
    monkeypatch.setattr(mr, "mined_dir", lambda name: tmp_path / name)
    assert set(mr.preludes_frame_by_work()) == {"BWV 847", "BWV 848"}
    (folder / REGISTER_FRAME_FILE).write_text(yaml.safe_dump({"movements": rows + [{"id": 3, "work": "BWV 847"}]}), encoding="utf-8")
    with pytest.raises(AssertionError, match="several rows"):
        mr.preludes_frame_by_work()


def check_the_dock_band_reads_its_share_at_the_measured_count() -> None:
    frames = _frames()

    def summary(negative: int, n: int) -> dict[str, object]:
        return {"docks": {mr.DOCK_KEY:
                          {"median": -6.5, "n": n, "negative": negative, "positive": n - negative, "zero": 0}}}
    reg = mr.registration(3)
    assert mr.bands_3v(summary(5, 6), frames, NAMES, reg)[0]["in_band"] == "yes"
    assert mr.bands_3v(summary(4, 6), frames, NAMES, reg)[0]["in_band"] == "no"
    assert mr.bands_3v(summary(6, 7), frames, NAMES, reg)[0]["in_band"] == "yes"
    assert mr.bands_3v({"docks": {}}, frames, NAMES, reg)[0]["in_band"] == "no"
    # THE BAND IS DATA (#0524): a registration stating a stricter rule moves the verdict and nothing else does.
    strict = replace(reg, dock_negative_of=7, dock_pieces=7)
    assert mr.bands_3v(summary(5, 6), frames, NAMES, strict)[0]["in_band"] == "no"
    assert strict.dock_band == "negative on >= 7 of 7 pieces"


def check_the_dock_band_carries_its_paired_floor_fragility() -> None:
    row = mr.bands_3v({"docks": {}}, _frames(), NAMES, mr.registration(3))[0]
    assert [r["paired_min_bars"] for r in row["fragility"]] == list(mr.PAIRED_MIN_BARS_SENSITIVITY)  # type: ignore[union-attr]
    assert str(mr.PAIRED_MIN_BARS) in str(row["fragility_note"])


def check_the_two_voice_bands_fail_outside_their_ranges() -> None:
    def summary(top: float, g3: float) -> dict[str, object]:
        row = {"G3_share_clear": g3}
        return {"ranks": {"top": {"bar_median_home_q": [0, top, 0]}, "bass": {"bar_median_home_q": [0, 54.0, 0]}},
                "clearance": {"top runner / bass companion / ALL": row, "bass runner / top companion / ALL": row}}
    reg = mr.registration(2)
    assert [b["in_band"] for b in mr.bands_2v(summary(71.0, 0.95), reg)] == ["yes"] * 4
    assert [b["in_band"] for b in mr.bands_2v(summary(73.0, 0.89), reg)] == ["no", "yes", "no", "no"]
    # THE BANDS ARE DATA (#0524): a registration stating a wider home band admits the value it refused.
    wide = replace(reg, home_band=(("top", 70.0, 74.0), ("bass", 53.0, 55.0)))
    assert [b["in_band"] for b in mr.bands_2v(summary(73.0, 0.89), wide)] == ["yes", "yes", "no", "no"]
    with pytest.raises(AssertionError, match="states no middle dock band"):
        mr.bands_3v({"docks": {}}, _frames(), NAMES, reg)


def check_the_emitted_frame_under_three_rows_is_refused_by_its_own_reader() -> None:
    with pytest.raises(AssertionError, match="dispersion"):
        parse_register_frame(raw=yaml.safe_load(_text(_frames()[:2])), source="emitted")


def check_the_emitted_header_names_the_production_reader_and_the_r7_ruling() -> None:
    """The promoted artefact's header is GENERATED (never hand-edited): it names the loader that reads it and the
    R7 ruling its promotion stood under, the K8 split and where the rank fields went -- and no tools-side reader,
    since production reads it alone."""
    header = [line for line in _text(_frames()).splitlines() if line.startswith("#")]
    assert any("planner/register_frame_load" in line and "R7 ruled (b)" in line for line in header)
    assert any("K8" in line and "frame_ranks_3v/register_frame_ranks.yaml" in line for line in header)
    assert not any("register_frame_ranks_load" in line for line in header)


def check_the_emitted_rank_fields_header_names_its_reader_the_split_and_the_r7_ruling() -> None:
    """The staged file's header is GENERATED too: the K8 split it came from, the tools-side reader that is its only
    reader (production never reads it), and the R7 ruling its floors are read under."""
    header = [line for line in _ranks_text(_frames()).splitlines() if line.startswith("#")]
    assert any("K8" in line and "tools/research/register_frame_ranks_load.py" in line and "R7 ruled (b)" in line
               for line in header)
    assert any("Production never reads this file" in line for line in header)


def check_the_promoted_artefact_is_where_production_reads_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The miner writes the 3-rank artefact where `load_register_frame(slice_name=SLICE_3V)` reads it, and its staged
    rank fields where `load_frame_ranks` reads them, in the 3-voice run's own topic beside its report (K8). The
    anchors are moved to one tmp tree, so a path that is not its reader's own fails to load."""
    assert mr.ranks_artefact().parent == nc.staged_dir(mr.TOPIC_BY_VOICES[3])
    monkeypatch.setattr(mr, "mined_dir", lambda name: tmp_path / name)
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)
    monkeypatch.setattr(register_frame_ranks_load, "staged_dir", lambda topic: tmp_path / "nvoice" / topic)
    path = mr.promoted_artefact()
    path.parent.mkdir(parents=True)
    path.write_text(_text(_frames()), encoding="utf-8")
    ranks = mr.ranks_artefact()
    ranks.parent.mkdir(parents=True)
    ranks.write_text(_ranks_text(_frames()), encoding="utf-8")
    frame = register_frame_load.load_register_frame(slice_name=mr.SLICE_3V)
    assert frame.population == 3 and len(register_frame_ranks_load.load_frame_ranks(frame=frame).movements) == 3
