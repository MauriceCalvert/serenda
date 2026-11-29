"""tools/research/mine_companion_profile: the slot grid, the clustered intervals, the 2-voice comparison, the verdict.

Falsifiers first (E007): every validator is shown REJECTING a malformed input (a metre off the 16th grid, an empty or
impossible proportion, a comparison across metres or slot counts, inconsistent verdict counts); every reader is shown
producing the value it names on a hand-built piece. No corpus.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_companion_profile as cp  # noqa: E402
import nvoice_corpus as nc  # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
KEY = nc.MovementKey("BWV", "9999", 1)
OTHER = nc.MovementKey("BWV", "9998", 1)
SIXTEENTH = 1 / 16


def _stream(source: int, notes: list[tuple[float, float, int]]) -> nc.Stream:
    rows = [nc.TickNote(off, round(off * _WHOLE), round((off + dur) * _WHOLE), pitch, None) for off, dur, pitch in notes]
    return nc.stream_of(source, rows, _PPQ)


def _trio(key: nc.MovementKey = KEY) -> nc.NVoicePiece:
    """3 bars of 4/4: top runs 16ths; the middle strikes 0, 1/8, 1/4, 3/8 (C, 4 onsets); the bass holds (H)."""
    runner = [(b + i * SIXTEENTH, SIXTEENTH, 72 + i % 5) for b in range(3) for i in range(16)]
    middle = [(b + o, 0.125, 60 + int(o * 8)) for b in range(3) for o in (0.0, 0.125, 0.25, 0.375)] + \
             [(b + 0.5, 0.5, 64) for b in range(3)]
    bass = [(float(b), 1.0, 48) for b in range(3)]
    piece, _, _ = nc._assemble(key, 1, nc.FAMILY_STREAMS, (4, 4), [_stream(1, runner), _stream(2, middle), _stream(3, bass)])
    return piece


def _profile(rates: tuple[float, ...], jack: tuple[float | None, ...], metre: str = "3/4", weak: tuple[int, ...] = (1, 2)) -> cp.Profile:
    return cp.Profile(metre=metre, klass=cp.CLASS_SECONDARY, voice_bars=100, bars=100, movements=4, rates=rates,
                      wilson=tuple((r, r) for r in rates), jackknife=jack, weak=weak, off_grid_share=0.0)


# ---- validators refuse -------------------------------------------------------------------------------------------

def check_slot_grid_refuses_a_metre_off_the_sixteenth_grid() -> None:
    with pytest.raises(AssertionError):
        cp.slot_grid(5, 32)


def check_wilson_refuses_an_empty_or_impossible_proportion() -> None:
    for hits, n in ((0, 0), (3, 2), (-1, 4)):
        with pytest.raises(AssertionError):
            cp.wilson(hits, n)


def check_compare_refuses_a_reference_of_another_metre_or_grid() -> None:
    comp = _profile((0.9, 0.1, 0.4), (0.01, 0.01, 0.01))
    with pytest.raises(AssertionError):
        cp.compare(comp, cp.Reference(metre="4/4", bars=100, rates=(0.9, 0.1, 0.4)))
    with pytest.raises(AssertionError):
        cp.compare(comp, cp.Reference(metre="3/4", bars=100, rates=(0.9, 0.1)))
    with pytest.raises(AssertionError):
        cp.compare(comp, cp.Reference(metre="3/4", bars=100, rates=(0.9, 1.2, 0.4)))
    with pytest.raises(AssertionError):
        cp.compare(comp, cp.Reference(metre="3/4", bars=0, rates=(0.9, 0.1, 0.4)))


def check_verdict_refuses_inconsistent_counts() -> None:
    for n3, n_pool, floor in ((50, 40, 100), (-1, 10, 100), (10, 20, 0)):
        with pytest.raises(AssertionError):
            cp.verdict(n3=n3, n_pool=n_pool, inside=None, floor=floor)


def check_agreement_refuses_profiles_of_two_metres() -> None:
    with pytest.raises(AssertionError):
        cp.agreement(_profile((0.9, 0.1, 0.4), (0.01,) * 3), _profile((0.9, 0.1, 0.4), (0.01,) * 3, metre="4/4"))


# ---- readers and rules produce what they name -----------------------------------------------------------------------

def check_weak_slots_leave_out_strong_beats_and_window_starts() -> None:
    assert cp.slot_grid(4, 4).weak == tuple(i for i in range(16) if i not in (0, 8))
    # 3/4 and 3/8 are accented on the downbeat alone (#0476, 086ab6a00: one beat authority,
    # theory.metre), and neither has a half-bar window, so only slot 0 is not weak.
    assert cp.slot_grid(3, 4).weak == tuple(range(1, 12))
    assert cp.slot_grid(3, 8).weak == tuple(range(1, 6))
    assert cp.slot_grid(9, 8).weak == tuple(i for i in range(18) if i not in (0, 6, 12))
    assert cp.slot_grid(6, 8).weak == tuple(i for i in range(12) if i not in (0, 6))
    assert cp.slot_grid(2, 2).weak == tuple(i for i in range(16) if i not in (0, 8))


def check_slot_set_counts_off_grid_onsets_apart() -> None:
    slots, off = cp.slot_set((1.0, 1.125, 1.0 + 1 / 24, 2.0), 1.0, 16)
    assert slots == frozenset({0, 2}) and off == 2


def check_read_piece_classes_voices_and_reads_density() -> None:
    reads = cp.read_piece(_trio())
    assert len(reads) == 4   # 2 measured bars (the last is the close) x 2 non-runner voices
    middle = [r for r in reads if r.rank_name == "inner1"]
    assert all(r.klass == cp.CLASS_SECONDARY and r.role == nc.ROLE_COMPANION for r in middle)
    assert middle[0].slots == frozenset({0, 2, 4, 6, 8}) and middle[0].density == 5.0
    bass = [r for r in reads if r.rank_name == "bass"]
    assert all(r.klass == cp.CLASS_PRINCIPAL and r.role == nc.ROLE_HELD for r in bass)


def check_profile_rates_and_jackknife_over_movements() -> None:
    reads = cp.read_piece(_trio()) + cp.read_piece(_trio(OTHER))
    prof = cp.profile(reads, cp.slot_grid(4, 4), cp.CLASS_SECONDARY)
    assert prof is not None and prof.voice_bars == 4 and prof.bars == 4 and prof.movements == 2
    assert prof.rates[2] == 1.0 and prof.rates[1] == 0.0 and prof.jackknife[2] == 0.0
    assert cp.profile(reads, cp.slot_grid(4, 4), cp.CLASS_PRINCIPAL) is None   # the bass is H, never C
    assert cp.jackknife_se({KEY: (3, 4)}) is None
    assert cp.jackknife_se({KEY: (4, 4), OTHER: (0, 4)}) == pytest.approx(0.5)


def check_compare_flags_only_weak_slots_outside_the_reference() -> None:
    ref = cp.Reference(metre="3/4", bars=1000, rates=(0.9, 0.1, 0.4))
    same = cp.compare(_profile((0.2, 0.1, 0.4), (0.01, 0.02, 0.02)), ref)
    assert same.outside_2v_wilson == () and same.distinguishable == ()   # slot 0 differs but is not weak
    far = cp.compare(_profile((0.9, 0.5, 0.4), (0.01, 0.02, None)), ref)
    assert far.outside_2v_wilson == (1,) and far.distinguishable is None   # slot 2 has no cluster interval


def check_verdict_follows_the_preregistered_rule() -> None:
    assert cp.verdict(n3=120, n_pool=150, inside=True, floor=100)[0] == cp.VERDICT_2V
    assert cp.verdict(n3=120, n_pool=150, inside=False, floor=100)[0] == cp.VERDICT_POOLED
    assert cp.verdict(n3=49, n_pool=132, inside=True, floor=100)[0] == cp.VERDICT_POOLED
    assert cp.verdict(n3=35, n_pool=47, inside=None, floor=100)[0] == cp.VERDICT_NEITHER


def check_agreement_reads_the_combined_cluster_interval() -> None:
    a = _profile((0.9, 0.1, 0.4), (0.01, 0.02, 0.02))
    assert cp.agreement(a, _profile((0.9, 0.12, 0.8), (0.01, 0.02, 0.02))) == [2]
    assert cp.agreement(a, _profile((0.9, 0.12, 0.8), (0.01, None, 0.02))) is None
    assert cp.agreement(a, None) is None


# ---- the floor's UNIT --------------------------------------------------------------------------------------------

def check_verdict_names_the_unit_it_counted_without_changing_the_rule() -> None:
    for unit in cp.FLOOR_UNITS:
        name, reason = cp.verdict(n3=35, n_pool=47, inside=None, floor=100, unit=unit)
        assert name == cp.VERDICT_NEITHER and unit in reason
    # the same counts give the same verdict whatever the unit is called: only the counts can move it
    assert {cp.verdict(n3=120, n_pool=150, inside=True, floor=100, unit=u)[0] for u in cp.FLOOR_UNITS} == {
        cp.VERDICT_2V}
    with pytest.raises(AssertionError):
        cp.verdict(n3=1, n_pool=1, inside=None, floor=100, unit="bars")


def check_movement_bars_counts_every_bar_of_the_metre_s_pieces() -> None:
    pieces = [_trio(), _trio(OTHER)]
    assert all(p.n_bars == 3 for p in pieces)
    assert cp.movement_bars(pieces, "4/4") == 6           # 3 bars each, the close included
    assert cp.movement_bars(pieces, "3/4") == 0
    # the profile's units are strictly smaller: the close bar is never read
    prof = cp.profile(cp.read_piece(pieces[0]) + cp.read_piece(pieces[1]), cp.slot_grid(4, 4), cp.CLASS_SECONDARY)
    assert prof is not None and prof.bars == 4 and prof.voice_bars == 4


def check_counts_in_units_states_all_three_and_a_missing_profile_as_zero() -> None:
    pieces = [_trio()]
    prof = cp.profile(cp.read_piece(pieces[0]), cp.slot_grid(4, 4), cp.CLASS_SECONDARY)
    assert cp.counts_in_units(prof, pieces, "4/4") == {
        cp.UNIT_VOICE_BARS: 2, cp.UNIT_BARS: 2, cp.UNIT_MOVEMENT_BARS: 3}
    assert cp.counts_in_units(None, pieces, "4/4") == {
        cp.UNIT_VOICE_BARS: 0, cp.UNIT_BARS: 0, cp.UNIT_MOVEMENT_BARS: 3}
    assert cp.counts_in_units(None, [], "4/4")[cp.UNIT_MOVEMENT_BARS] == 0


def check_candidate_block_states_every_unit_and_the_agreement_against_fig13() -> None:
    grid = cp.slot_grid(4, 4)
    reads = {"fig13": cp.read_piece(_trio()), "fig4_solo_clean": cp.read_piece(_trio(OTHER)), "trusted4": []}
    pieces = {"fig13": [_trio()], "fig4_solo_clean": [_trio(OTHER)], "trusted4": []}
    fig13 = cp.profile(reads["fig13"], grid, cp.CLASS_SECONDARY)
    alone = cp.candidate_block(grid=grid, pool_names=("fig13",), fig13=fig13, reads=reads, pieces=pieces,
                              inside=None, drawn=False)
    assert set(alone["counts"]) == set(cp.FLOOR_UNITS) and alone["counts"] == alone["fig13_counts"]
    assert alone["weak_slots_disagreeing_added_vs_fig13"] is None      # nothing is added to fig13
    assert set(alone["verdict_by_unit"]) == set(cp.FLOOR_UNITS)
    assert all(v["verdict"] == cp.VERDICT_NEITHER for v in alone["verdict_by_unit"].values())
    pooled = cp.candidate_block(grid=grid, pool_names=("fig13", "fig4_solo_clean"), fig13=fig13, reads=reads,
                                pieces=pieces, inside=None, drawn=False)
    assert "profile" not in pooled and "per_piece_density" not in pooled     # an undrawn pool records no profile
    assert pooled["counts"][cp.UNIT_BARS] == 2 * alone["counts"][cp.UNIT_BARS]
    assert pooled["counts"][cp.UNIT_MOVEMENT_BARS] == 2 * alone["counts"][cp.UNIT_MOVEMENT_BARS]
    assert pooled["movements"] == {"fig13": 1, "fig4_solo_clean": 1}
    assert pooled["clears_floor"] == {u: False for u in cp.FLOOR_UNITS}


def check_candidate_pools_all_start_from_fig13() -> None:
    assert all(names[0] == cp.FIG13 for names in cp.CANDIDATE_POOLS.values())
    assert cp.CANDIDATE_POOLS[cp.FIG13] == (cp.FIG13,)


def check_preregistered_outcomes_read_the_record_and_refuse_a_missing_field() -> None:
    record = {
        "verdicts": {
            "4/4": {"in_prelude_palette": True, "floor_units": {"candidates": {
                "fig13": {"counts": {cp.UNIT_BARS: 35, cp.UNIT_MOVEMENT_BARS: 97, cp.UNIT_VOICE_BARS: 35}},
                "fig13_plus_fig4_solo_clean": {"counts": {cp.UNIT_BARS: 47, cp.UNIT_MOVEMENT_BARS: 185,
                                                          cp.UNIT_VOICE_BARS: 52}}}}},
            "3/4": {"in_prelude_palette": True, "floor_units": {"candidates": {
                "fig13": {"counts": {cp.UNIT_BARS: 49, cp.UNIT_MOVEMENT_BARS: 97, cp.UNIT_VOICE_BARS: 49}},
                "fig13_plus_fig4_solo_clean": {"counts": {cp.UNIT_BARS: 132, cp.UNIT_MOVEMENT_BARS: 317,
                                                          cp.UNIT_VOICE_BARS: 174}}}}},
            "2/2": {"in_prelude_palette": True, "floor_units": {"candidates": {
                "fig13": {"counts": {cp.UNIT_BARS: 0, cp.UNIT_MOVEMENT_BARS: 0, cp.UNIT_VOICE_BARS: 0}},
                "fig13_plus_fig4_solo_clean": {"counts": {cp.UNIT_BARS: 0, cp.UNIT_MOVEMENT_BARS: 0,
                                                          cp.UNIT_VOICE_BARS: 0}}}}},
            "3/8": {"in_prelude_palette": True, "floor_units": {"candidates": {
                "fig13": {"counts": {cp.UNIT_BARS: 0, cp.UNIT_MOVEMENT_BARS: 0, cp.UNIT_VOICE_BARS: 0}},
                "fig13_plus_fig4_solo_clean": {"counts": {cp.UNIT_BARS: 0, cp.UNIT_MOVEMENT_BARS: 0,
                                                          cp.UNIT_VOICE_BARS: 0}}}}}},
        "populations": {
            "prel2fig": {"density_attacks_per_whole_note_pooled_c": {"n": 358, "q10_50_90": [5.33, 8.0, 8.0]},
                         "density_attacks_per_whole_note": {},
                         "4/4": {"vs_2v_peer": {cp.CLASS_PRINCIPAL: {"inside_2v_on_every_weak_slot": False,
                                                                     "outside_2v_wilson95": [1], "weak_slots": 14}}}},
            "fig13": {"density_attacks_per_whole_note": {
                cp.density_cell(cp.RANK_TOP, "inner1", nc.ROLE_COMPANION): {"n": 88, "q10_50_90": [4.0, 5.33, 8.0]},
                cp.density_cell(cp.RANK_TOP, cp.RANK_BASS, nc.ROLE_COMPANION): {"n": 103,
                                                                                "q10_50_90": [4.0, 6.67, 8.0]}},
                "density_attacks_per_whole_note_pooled_c": {"n": 191, "q10_50_90": [4.0, 6.0, 8.0]}}}}
    out = cp.preregistered_outcomes(record)
    assert out["F1"]["outcome"] == cp.OUTCOME_HOLDS                     # every fig13 bar count under 100
    assert out["F1"]["evidence"]["movement_bar_metres_at_or_above_floor"] == []
    assert out["F2"]["outcome"] == cp.OUTCOME_REFUTED                   # it clears 3/4, not the predicted 4/4
    assert out["F2"]["evidence"]["palette_metres_clearing_floor"] == ["3/4"]
    assert out["F3"]["outcome"] == cp.OUTCOME_HOLDS
    assert out["F4"]["outcome"] == cp.OUTCOME_HOLDS and out["F4"]["evidence"]["prel2fig_pooled_c_density_p50"] == 8.0
    assert out["F5"]["outcome"] == cp.OUTCOME_HOLDS
    assert out["F6"]["outcome"] == cp.OUTCOME_HOLDS
    record["populations"]["fig13"]["density_attacks_per_whole_note"] = {}
    assert cp.preregistered_outcomes(record)["F5"]["outcome"] == cp.OUTCOME_REFUTED   # unmeasured is never in band
    with pytest.raises(KeyError):
        cp.preregistered_outcomes({"verdicts": {}, "populations": {}})


def check_unit_disagreements_name_every_metre_the_unit_moves() -> None:
    def candidate(counts: dict[str, int], verdicts: dict[str, str]) -> dict:
        return {"counts": counts, "verdict_by_unit": {u: {"verdict": v} for u, v in verdicts.items()}}

    agreeing = {u: cp.VERDICT_NEITHER for u in cp.FLOOR_UNITS}
    split = dict(agreeing, movement_bars=cp.VERDICT_POOLED)
    counts = {cp.UNIT_VOICE_BARS: 35, cp.UNIT_BARS: 35, cp.UNIT_MOVEMENT_BARS: 185}
    record = {"verdicts": {
        "4/4": {"in_prelude_palette": True, "floor_units": {"candidates": {
            "fig13": candidate(counts, agreeing), "fig13_plus_trusted4": candidate(counts, split)}}},
        "9/8": {"in_prelude_palette": False, "floor_units": {"candidates": {
            "fig13": candidate(counts, split)}}}}}
    lines = cp.unit_disagreements(record)
    assert len(lines) == 1 and lines[0].startswith("4/4 fig13_plus_trusted4:")
    assert "movement_bars 185" in lines[0]


# ---- the RULED reading (R10: fig13 + trusted4, movement bars) ------------------------------------------------------

def check_the_ruled_pool_is_one_of_the_candidates_counted_in_the_ruled_unit() -> None:
    assert cp.RULED_POOL in cp.CANDIDATE_POOLS and cp.RULED_UNIT in cp.FLOOR_UNITS
    assert cp.CANDIDATE_POOLS[cp.RULED_POOL] == (cp.FIG13, "trusted4")


def check_piece_densities_are_one_median_per_movement_over_its_secondary_c_voice_bars() -> None:
    """Each trio's middle strikes five times in each of its two measured bars (5 per whole note): one row per
    movement, catalogue order, the principal's H bars never read."""
    reads = cp.read_piece(_trio()) + cp.read_piece(_trio(OTHER))
    rows = cp.piece_densities(reads, "4/4")
    assert rows == [{"movement": OTHER.as_triple(), "voice_bars": 2, "density": 5.0},
                    {"movement": KEY.as_triple(), "voice_bars": 2, "density": 5.0}]
    assert cp.piece_densities(reads, "3/4") == []


def _ruled_inputs() -> tuple[dict[str, list], dict[str, list]]:
    """fig13 is one trio, trusted4 another, fig4_solo_clean empty."""
    reads = {"fig13": cp.read_piece(_trio()), "fig4_solo_clean": [], "trusted4": cp.read_piece(_trio(OTHER))}
    pieces = {"fig13": [_trio()], "fig4_solo_clean": [], "trusted4": [_trio(OTHER)]}
    return reads, pieces


def check_the_drawn_pool_records_its_profile_and_densities_in_its_own_candidate_block() -> None:
    """The ruled pool's candidate block carries what a plan draws from: its pooled secondary-C profile (two
    movements, two voice-bars each) and one density median per movement."""
    grid = cp.slot_grid(4, 4)
    reads, pieces = _ruled_inputs()
    fig13 = cp.profile(reads["fig13"], grid, cp.CLASS_SECONDARY)
    block = cp.candidate_block(grid=grid, pool_names=cp.CANDIDATE_POOLS[cp.RULED_POOL], fig13=fig13, reads=reads,
                               pieces=pieces, inside=None, drawn=True)
    assert block["profile"]["voice_bars"] == 4 and block["profile"]["movements"] == 2
    assert block["per_piece_density"]["pieces"] == 2 and block["per_piece_density"]["q10_50_90"] == [5.0, 5.0, 5.0]


def check_ruled_is_a_pointer_staged_only_at_the_metre_r10_ruled() -> None:
    """4/4 is R10(a)'s metre: its `ruled` names the pool and unit and reads the verdict off that candidate block
    (6 movement bars, under the floor: `neither`), holding no copy of the counts or the profile. 3/4 was not
    ruled, so it stages no `ruled` at all."""
    reads, pieces = _ruled_inputs()
    record = cp.metre_verdicts([cp.slot_grid(4, 4), cp.slot_grid(3, 4)], {"4/4", "3/4"}, reads, pieces, {})
    assert "ruled" not in record["3/4"] and cp.RULED_METRES == ("4/4",)
    ruled = record["4/4"]["ruled"]
    candidate = record["4/4"]["floor_units"]["candidates"][cp.RULED_POOL]
    assert ruled == {"pool": cp.RULED_POOL, "unit": cp.UNIT_MOVEMENT_BARS, "ruling": cp.RULING,
                     "verdict": cp.VERDICT_NEITHER, "reads": f"floor_units.candidates.{cp.RULED_POOL}"}
    assert candidate["counts"][cp.UNIT_MOVEMENT_BARS] == 6
    assert ruled["verdict"] == candidate["verdict_by_unit"][cp.UNIT_MOVEMENT_BARS]["verdict"]
    assert "profile" in candidate and all("profile" not in c for label, c in
                                         record["4/4"]["floor_units"]["candidates"].items() if label != cp.RULED_POOL)
