"""Checks for the M3 lead-timeline resolver (render_mix spec section 4 / test
matrix rows 6-9): the timeline foregrounds the most-recent subject entry per
phrase (total + gapless, #0108), the subject-statement exemption holds a non-lead
subject voice un-ducked, the ramp clamp keeps every span a plateau with no
overlap, and the ownership rule keeps the duck on level + a small bite (never
the dynamic CC). A plan that publishes no subject entries leads from its owner
schedule (nvoice_parts.md S80), never from a voice-0 default (A26). A stretto's
recorded sounding parts lead and are exempt in place of the planned lead, whichever
writer recorded them -- ``driver_weave.sounded_strettos`` for a deployed woven stretto
(nvoice_parts.md S10.6 item 150), ``entry_renderer.rendered_strettos`` for a block-path
stretto or mirror stretto (item 164) -- and the exemption spans each entry's SOUNDING
window (``common.entry_window``: entered late by ``start_offset``, reaching ``overhang``
past its claimed bars), so a stretto's answer stays un-ducked to its last note (item 165)."""
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from mix.consort import load_consort
from mix.mix_resolve_timeline import _subject_parts
from mix.resolve import (
    _build_ride,
    _ramp_whole,
    entry_lead_intervals,
    lead_timeline,
    owner_timeline,
    resolve_mix_plan,
)

_BINDING, _EM = load_consort("recorder_duo", voice_count=2)


def _grid(n: int) -> list[tuple[Fraction, Fraction, bool]]:
    return [(Fraction(i), Fraction(i + 1), False) for i in range(n)]


def _turns(*turns: tuple[int, int, int]) -> OwnerSchedule:
    """An owner schedule of (start, bars, owner part) swap turns."""
    return OwnerSchedule(turns=tuple(OwnerTurn(start=s, bars=b, owner=o, cause="swap_turn")
                                     for s, b, o in turns))


def _entry(bar: int, lead_voice: int, entry_bars: int,
           sounding_parts: tuple[int, ...] | None = None, *,
           overhang: Fraction = Fraction(0), start_offset: Fraction = Fraction(0)) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead_voice,
                     treatment="exposition", register={}, delay=None,
                     entry_bars=entry_bars, octaves={}, sounding_parts=sounding_parts,
                     overhang=overhang, start_offset=start_offset)


# --- row 6: the lead timeline ----------------------------------------------


def check_lead_timeline_follows_the_most_recent_entry() -> None:
    # The foreground follows whoever last took the subject (#0108): voice 0 enters
    # at bar 1, voice 1 at bar 3, so phrases 0-1 lead voice 0 and phrase 2 leads
    # voice 1. Total and gapless over the grid.
    grid = _grid(3)
    entries = [_entry(bar=1, lead_voice=0, entry_bars=1),
               _entry(bar=3, lead_voice=1, entry_bars=1)]
    tl = lead_timeline(entries, grid, bar_length=Fraction(1))
    assert tl == [(Fraction(0), Fraction(1), 0),
                  (Fraction(1), Fraction(2), 0),
                  (Fraction(2), Fraction(3), 1)]
    spans = [(lo, hi) for lo, hi, _v in tl]
    for (lo0, hi0), (lo1, _hi1) in zip(spans, spans[1:]):
        assert hi0 == lo1, "phrase spans must be contiguous (no gap/overlap)"
    assert spans[0][0] == Fraction(0) and spans[-1][1] == Fraction(3)


def check_a_plan_with_no_entries_and_no_other_record_is_refused() -> None:
    # MUST-REJECT (A26): the voice-0 default is gone. A plan naming no entries leads from its owner
    # schedule or its spans' carriers; one publishing neither has no leader to read, and says so --
    # at the entry reader and through the resolver alike.
    with pytest.raises(AssertionError, match="reads subject ENTRIES and this plan publishes none"):
        lead_timeline([], _grid(3), bar_length=Fraction(1))
    with pytest.raises(AssertionError, match="reads subject ENTRIES and this plan publishes none"):
        resolve_mix_plan(_EM, phrase_grid=_grid(3), entries=[], figurations=[], owners=None,
                         bar_length=Fraction(1), tempo_bpm=100, total=Fraction(3),
                         first_part=_BINDING.formation.first_in_order())


def check_the_owner_timeline_follows_the_owner_turns_and_holds_the_tail() -> None:
    # S80: part 0 owns bars 1-2 and part 1 bars 3-4; bar 5 (the appended cadence) no turn covers, so
    # it holds the owner before it. Total and gapless over [0, 5).
    tl = owner_timeline(_turns((1, 2, 0), (3, 2, 1)), bar_length=Fraction(1), total=Fraction(5))
    assert tl == [(Fraction(0), Fraction(2), 0),
                  (Fraction(2), Fraction(4), 1),
                  (Fraction(4), Fraction(5), 1)]


def check_a_gap_before_the_first_owner_turn_takes_the_first_owner() -> None:
    # An anacrusis bar no turn covers takes the FIRST turn's owner (part 1 here), never voice 0.
    tl = owner_timeline(_turns((2, 2, 1), (4, 1, 0)), bar_length=Fraction(1), total=Fraction(5))
    assert tl == [(Fraction(0), Fraction(1), 1),
                  (Fraction(1), Fraction(3), 1),
                  (Fraction(3), Fraction(4), 0),
                  (Fraction(4), Fraction(5), 0)]


def check_an_owner_schedule_wholly_outside_the_piece_is_refused() -> None:
    # MUST-REJECT: turns past the piece's end leave no part leading it.
    with pytest.raises(AssertionError, match="every owner turn falls outside"):
        owner_timeline(_turns((9, 2, 1)), bar_length=Fraction(1), total=Fraction(4))


def check_a_plan_publishing_entries_and_an_owner_schedule_reads_the_entries() -> None:
    # T1a (nvoice_parts.md S10.6 item 39): the imitative model emits its owner schedule FROM its entries, so the
    # entries lead the timeline and the schedule is not read -- the mix is the one the entries alone give. REJECT
    # the other reading: an owner schedule naming another part must not move the lead.
    def mix(owners):
        return resolve_mix_plan(_EM, phrase_grid=_grid(3), entries=[_entry(bar=1, lead_voice=0, entry_bars=1)],
                                figurations=[], owners=owners, bar_length=Fraction(1), tempo_bpm=100,
                                total=Fraction(3), first_part=_BINDING.formation.first_in_order())
    assert mix(_turns((1, 3, 1))) == mix(None), "an owner schedule beside the entries moved the mix"


# --- row 7: the stretto subject-statement exemption ------------------------


def check_stretto_subject_voice_is_not_ducked() -> None:
    # The timeline foregrounds voice 0 (its bar-1 entry). But an ENTRY also states
    # the subject in voice 1 over bars 1-2 (a stretto). Voice 1 must read LEAD
    # there, not DUCK -- falsifiable against a resolver that consults only the
    # timeline lead.
    grid = _grid(3)
    entries = [_entry(bar=1, lead_voice=0, entry_bars=2),
               _entry(bar=1, lead_voice=1, entry_bars=2)]   # the stretto pair
    plan = resolve_mix_plan(
        _EM, phrase_grid=grid, entries=entries, figurations=[], owners=None,
        bar_length=Fraction(1), tempo_bpm=100, total=Fraction(3),
        first_part=_BINDING.formation.first_in_order())
    # inside the entry span [0, 2): BOTH subject voices are LEAD
    assert plan.is_lead(0, Fraction(1, 2)), "the timeline lead stays lead"
    assert plan.is_lead(1, Fraction(1, 2)), (
        "the stretto subject voice is exempt (un-ducked), not DUCK"
    )


def check_subject_statement_leads_outright_and_ducks_the_other_voice() -> None:
    # #0105 (Bob's audition): voice 0 enters at bar 1 (timeline lead through the
    # opening); voice 1 states the subject at bars 7-9 (= onset [6, 9)). There the
    # subject wins the foreground OUTRIGHT -- voice 1 leads and voice 0 ducks --
    # while voice 0 leads the opening. Falsifiable against a resolver that keeps
    # the prior lead up under a later subject statement.
    grid = _grid(9)
    entries = [_entry(bar=1, lead_voice=0, entry_bars=1),
               _entry(bar=7, lead_voice=1, entry_bars=3)]
    plan = resolve_mix_plan(
        _EM, phrase_grid=grid, entries=entries, figurations=[], owners=None,
        bar_length=Fraction(1), tempo_bpm=100, total=Fraction(9),
        first_part=_BINDING.formation.first_in_order())
    assert plan.is_lead(1, Fraction(13, 2)), "the subject voice leads during 7-9"
    assert not plan.is_lead(0, Fraction(13, 2)), (
        "the non-subject voice is suppressed under the subject (#0105)"
    )
    # outside the later statement the opening lead (voice 0) leads as normal
    assert plan.is_lead(0, Fraction(1, 2))
    assert not plan.is_lead(1, Fraction(1, 2))


def check_entry_lead_intervals_merge_per_voice() -> None:
    # two entries for voice 1: bars 1-2 and bar 4 (a one-bar gap at bar 3). They
    # stay separate; touching spans would coalesce, a gap keeps them apart.
    entries = [_entry(bar=1, lead_voice=1, entry_bars=2),
               _entry(bar=4, lead_voice=1, entry_bars=1)]
    intervals = entry_lead_intervals(entries, bar_length=Fraction(1))
    assert intervals[1] == ((Fraction(0), Fraction(2)), (Fraction(3), Fraction(4)))


# --- row 7b: a deployed woven stretto's sounding parts (nvoice_parts.md S10.6 item 150) ----------


def check_a_deployed_woven_stretto_leads_with_its_lead_and_exempts_both_parts() -> None:
    # The plan named part 1; the weave's stretto SOUNDED part 2, then part 0. The foreground follows
    # part 2 from the stretto's bar, and both subject parts -- not the planned one -- are exempt over
    # the entry. Falsifiable against a reader of lead_voice (leader 1, only part 1 exempt).
    entries = [_entry(bar=1, lead_voice=0, entry_bars=1),
               _entry(bar=2, lead_voice=1, entry_bars=2, sounding_parts=(2, 0))]
    tl = lead_timeline(entries, _grid(3), bar_length=Fraction(1))
    assert [leader for _lo, _hi, leader in tl] == [0, 2, 2], tl
    intervals = entry_lead_intervals(entries, bar_length=Fraction(1))
    assert intervals == {0: ((Fraction(0), Fraction(3)),), 2: ((Fraction(1), Fraction(3)),)}, intervals


def check_an_entry_without_sounding_parts_is_its_lead_voice_alone() -> None:
    entries = [_entry(bar=1, lead_voice=1, entry_bars=2)]
    assert _subject_parts(entries[0]) == (1,)
    assert [leader for _lo, _hi, leader in lead_timeline(entries, _grid(2), bar_length=Fraction(1))] == [1, 1]
    assert entry_lead_intervals(entries, bar_length=Fraction(1)) == {1: ((Fraction(0), Fraction(2)),)}


@pytest.mark.parametrize("parts", [(1,), (1, 1)])
def check_a_recorded_subject_part_set_must_name_two_distinct_parts(parts: tuple[int, ...]) -> None:
    # MUST-REJECT: a recorded set is a stretto's lead then its follower; one part is lead_voice's job
    # (None), and a part twice is no stretto.
    with pytest.raises(AssertionError, match="the entry at bar 4 records sounding parts"):
        _subject_parts(_entry(bar=4, lead_voice=1, entry_bars=1, sounding_parts=parts))


# --- row 7c: the exemption spans the entry's sounding window (nvoice_parts.md S10.6 items 164-165) -----


def check_an_overhanging_entry_is_exempt_past_its_claimed_bars() -> None:
    # A delayed entry's material sounds 1/2 past its two claimed bars (#0500): the stating part stays exempt
    # to [2, 9/2), not only over the claimed [2, 4). Falsifiable against the claimed-bar window.
    entries = [_entry(bar=3, lead_voice=1, entry_bars=2, overhang=Fraction(1, 2))]
    assert entry_lead_intervals(entries, bar_length=Fraction(1)) == {1: ((Fraction(2), Fraction(9, 2)),)}


def check_a_slid_entry_is_exempt_from_where_it_enters() -> None:
    # An entry the one before it overhangs is entered 1/4 late (#0526), its own overhang grown by the slide:
    # the exemption opens where its notes do, [9/4, 13/4), not at the claimed bar's start.
    entries = [_entry(bar=3, lead_voice=0, entry_bars=1,
                      start_offset=Fraction(1, 4), overhang=Fraction(1, 4))]
    assert entry_lead_intervals(entries, bar_length=Fraction(1)) == {0: ((Fraction(9, 4), Fraction(13, 4)),)}


def check_a_block_stretto_exempts_both_parts_over_its_whole_window() -> None:
    # A block-path stretto led by part 0 and answered by part 1 (``rendered_strettos``' record), sounding 1/2
    # past its claimed bar: BOTH parts are exempt over the whole window [1, 5/2). The phrase leader is still the
    # recorded lead, part 0, from the stretto's bar -- after part 1's own entry at bar 1.
    stretto = _entry(bar=2, lead_voice=0, entry_bars=1, sounding_parts=(0, 1), overhang=Fraction(1, 2))
    window = ((Fraction(1), Fraction(5, 2)),)
    assert entry_lead_intervals([stretto], bar_length=Fraction(1)) == {0: window, 1: window}
    entries = [_entry(bar=1, lead_voice=1, entry_bars=1), stretto]
    tl = lead_timeline(entries, _grid(3), bar_length=Fraction(1))
    assert [leader for _lo, _hi, leader in tl] == [1, 0, 0], tl


def check_the_answering_part_rides_at_the_lead_level_over_the_overhang() -> None:
    # On the consort: part 0 states the subject at bar 1; at bar 2 a stretto led by part 1 is answered by part 0
    # and sounds 1/2 past its claimed bar. Over the overhang [2, 5/2) part 1 leads by function, yet the
    # answering part 0 is still stating the subject, so it rides at the lead level beside its leader; past the
    # window it follows, ducked under part 1. Falsifiable against the claimed-bar window (part 0 ducked at 9/4).
    entries = [_entry(bar=1, lead_voice=0, entry_bars=1),
               _entry(bar=2, lead_voice=1, entry_bars=1, sounding_parts=(1, 0), overhang=Fraction(1, 2))]
    plan = resolve_mix_plan(
        _EM, phrase_grid=_grid(4), entries=entries, figurations=[], owners=None,
        bar_length=Fraction(1), tempo_bpm=100, total=Fraction(4),
        first_part=_BINDING.formation.first_in_order())
    lead_level: float = _EM.balance.lead.level_db
    in_overhang: Fraction = Fraction(9, 4)
    assert plan.is_lead(0, in_overhang) and plan.is_lead(1, in_overhang)
    assert plan.level_rides[0].sample_db(in_overhang) == lead_level, plan.level_rides[0]
    assert plan.level_rides[1].sample_db(in_overhang) == lead_level, plan.level_rides[1]
    past_window: Fraction = Fraction(13, 4)
    assert not plan.is_lead(0, past_window)
    assert plan.level_rides[0].sample_db(past_window) < lead_level, plan.level_rides[0]


# --- row 8: the ramp clamp -------------------------------------------------


def check_ramp_clamps_to_half_the_shorter_span() -> None:
    # LEAD [0,1] -> DUCK [1, 1.5]: a big ramp_whole clamps to min(dA,dB)/2 = 0.25
    runs = [(Fraction(0), Fraction(1), 0.0), (Fraction(1), Fraction(3, 2), -5.0)]
    ride = _build_ride(runs, ramp_whole=Fraction(2))
    onsets = [o for o, _db in ride.points]
    assert Fraction(3, 4) in onsets and Fraction(5, 4) in onsets, (
        "h_eff must clamp to min(dA,dB)/2 = 1/4 (the boundary at 1 +/- 1/4)"
    )
    # plateau at lead level over [0, 0.75]
    assert ride.sample_db(Fraction(1, 2)) == 0.0
    assert ride.sample_db(Fraction(7, 5)) == -5.0   # plateau at duck level


def check_adjacent_handoffs_do_not_overlap() -> None:
    # LEAD[0,1] DUCK[1,2] LEAD[2,3] with a SMALL ramp -> each span keeps a plateau
    runs = [(Fraction(0), Fraction(1), 0.0),
            (Fraction(1), Fraction(2), -5.0),
            (Fraction(2), Fraction(3), 0.0)]
    ride = _build_ride(runs, ramp_whole=Fraction(1, 5))
    onsets = [o for o, _db in ride.points]
    assert onsets == sorted(set(onsets)), "breakpoints strictly increasing, no overlap"
    # the duck span [1,2] has a flat plateau at its centre (ramps are 1/20 wide)
    assert ride.sample_db(Fraction(3, 2)) == -5.0
    assert ride.sample_db(Fraction(1, 2)) == 0.0


def check_ramp_whole_conversion() -> None:
    # 120 ms at 100 bpm: 0.12 * (100/60) / 4 = 0.05 whole-notes
    assert _ramp_whole(120.0, 100) == Fraction(1, 20)


# --- row 9: the ownership rule (level ride per voice) ----------------------


def check_duck_voice_sounds_lower_than_lead_voice() -> None:
    # No entries (a subject-free render): its owner schedule gives part 0 the bar, so voice 0 sounds at
    # its seat and voice 1 sounds at least its duck depth under it. This consort seats voice 1 at
    # -7.0 by ear -- already past the 3 dB house depth -- so the ride adds nothing and the
    # SOUNDING levels, seat plus ride, are what the invariant is stated in (section 5.3).
    grid = _grid(1)
    plan = resolve_mix_plan(
        _EM, phrase_grid=grid, entries=[], figurations=[], owners=_turns((1, 1, 0)),
        bar_length=Fraction(1), tempo_bpm=100, total=Fraction(1),
        first_part=_BINDING.formation.first_in_order())
    at: Fraction = Fraction(1, 2)
    lead: float = _EM.levels[0] + plan.level_rides[0].sample_db(at)
    follow: float = _EM.levels[1] + plan.level_rides[1].sample_db(at)
    assert lead == 0.0
    assert follow <= lead - _EM.duck_depths[1], (lead, follow, _EM.duck_depths)
    assert follow == min(_EM.levels[1], lead - _EM.duck_depths[1])


def check_level_ride_realises_to_cc7_only() -> None:
    # the level ride is CC7 (channel volume), never the dynamic CC -- the ownership
    # rule keeps the balance out of the player's shaping (spec section 4.4 / 5.2).
    from mix.resolve import LevelRide
    from exordium.exordium_writer import _append_level_cc, _level_cc_points
    ride = LevelRide(points=((Fraction(0), 0.0), (Fraction(1), -5.0)))
    pts = _level_cc_points(ride, total=Fraction(1), resolution=4)
    values = [v for _t, v in pts]
    assert values[0] == 127, "0 dB -> CC7 127 (unity)"
    assert 71 in values, "-5 dB -> CC7 71 (127 * 10**(-5/20))"
    raw: list = []
    _append_level_cc(raw=raw, ch=2, ride=ride, total=Fraction(1), resolution=4)
    assert raw and all(m.control == 7 for _t, _k, m in raw), (
        "the ride emits CC7 only, never the dynamic CC"
    )
