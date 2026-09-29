"""The event classifier's derivation table (register_authority_specs.md S4.3 / S12.1). Each
fixture exercises one row A1-A7, and the mislabel rejects (a carrier swap is an entry not an
exchange; an exchange carries the permutation not a swap flag).

A7 (prelude_voices.md S4.5 Events, S1.4 B2): a voice the ADJACENT span before seats T and this span
sounds re-enters after its tacet -- one entry per such voice, carrying its seat's material -- and the
validator's `_reentry` finds the window after the tacet covered (the falsifier pair: the same script
reports the re-entry without the event and nothing with it). Must-rejects (E007): no re-entry where the
voice sounded through, none where it is seated T again and rests on, none across a gap, and a span with
an adjacent predecessor and no planned texture is refused (L021). Every span a row reads carries a
planned texture shaped as the planner's (`a_textured`): the classifier reads it at every adjacent boundary,
and A1/A2 read the runner off it (`span_frame.texture_of`). The carrier comparison at a boundary is the spans' lead
parts (`span_frame.carrier_changes`, the parts core's K5), so two adjacent spans naming none are refused.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GestureCell, HarmonicGrid,
                           HarmonicSlot)
from common.domain_plan import PairedSkeleton
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterEvent,
                                    RegisterFrame, RegisterScript)
from common.testing.dto_builders import a_scoring, a_textured
from planner.plan_invariants_register import validate_register_plan
from planner.register_events import classify_events

_BL = Fraction(1, 2)
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, -2, -2), durations=(_Q,) * 5)


def _fig(**over):
    base = dict(start_bar=1, bars=4, from_key="C", lead_voice=0, progression=(1, 4, 5, 1),
                spun_cell=_CELL)
    base.update(over)
    return FigurationSpec(**base)


def _planned(*, tacet: bool = False, **over) -> FigurationSpec:
    """A span with a planned texture shaped as the planner's (a dialogue, or a pedal where it has no cell);
    *tacet* seats its principal T, as under a `solo` owner turn."""
    return a_textured(spec=_fig(**over), scoring=a_scoring(), tacet=tacet)


def _classify(**over):
    kwargs = dict(figurations=[], entries=[], episodes=[], grid=HarmonicGrid(slots=()),
                  total_bars=8, bar_length=_BL)
    kwargs.update(over)
    return classify_events(**kwargs)


def check_a_rosalia_figuration_is_a_sequence_walk() -> None:
    """The walk rides the planned texture's runner (A1 reads the texture, `span_frame.texture_of`)."""
    events = _classify(figurations=[_planned(spun_develop="descend")])
    assert [(e.kind, tuple(e.carriage)) for e in events] == [("sequence_walk", (0,))]
    assert all(b == a for b, a in events[0].carriage.values())     # non-exchange: before == after


def check_a_carrier_swap_is_an_entry_not_an_exchange() -> None:
    figs = [_planned(start_bar=1, lead_part=0), _planned(start_bar=5, lead_part=1)]
    events = _classify(figurations=figs, total_bars=8)
    assert "entry" in [e.kind for e in events]
    assert "exchange" not in [e.kind for e in events]


def check_a_carrier_change_into_a_pedal_is_an_entry() -> None:
    """S1.0 C28: a bass-led spun turn handing to a soprano-led pedal (no cell) changes the walk voice -- the
    voice the script now seats enters; the spun->spun seam gesture never saw this boundary."""
    figs = [_planned(start_bar=1, lead_part=1), _planned(start_bar=5, lead_part=0, spun_cell=None,
                                                               figure_family="pedal")]
    events = _classify(figurations=figs, total_bars=8)
    assert [(e.kind, e.onset) for e in events] == [("entry", 4 * _BL)]


def check_no_entry_without_a_carrier_change_or_across_a_gap() -> None:
    """Must-reject: a same-carrier boundary is no entry, and neither is a carrier change across a gap (a
    cadence between the spans is not an adjacent hand-over)."""
    same = [_planned(start_bar=1, lead_part=0), _planned(start_bar=5, lead_part=0, spun_cell=None,
                                                                  figure_family="pedal")]
    gapped = [_planned(start_bar=1, bars=3, lead_part=1), _planned(start_bar=5, lead_part=0)]
    assert [e.kind for e in _classify(figurations=same, total_bars=8)] == []
    assert [e.kind for e in _classify(figurations=gapped, total_bars=8)] == []


# ---- A7: a voice back from a tacet (S1.4 B2) ----------------------------------------------------

def _solo_then(*, start: int) -> list[FigurationSpec]:
    """A soprano-led solo at b1-2 (v1, the bass walk, seated T) and a soprano-led span from *start*: the runner
    keeps the figure, and v1 sounds again as its peer -- adjacent at b3, across a gap later."""
    return [_planned(start_bar=1, bars=2, lead_part=0, tacet=True),
            _planned(start_bar=start, bars=2, lead_part=0)]


def check_a_voice_back_from_a_tacet_enters() -> None:
    """Exactly one event: the entry of v1 at the boundary after the solo, carrying its seat's material (the
    dialogue's `peer`). The runner kept the figure, so there is no carrier change to enter as well."""
    events = _classify(figurations=_solo_then(start=3), total_bars=4)
    assert [(e.kind, e.onset, dict(e.carriage)) for e in events] == [("entry", 2 * _BL, {1: ("peer", "peer")})]


def check_a_runner_back_from_a_tacet_enters_once_as_a_carrier_change() -> None:
    """Must-reject a double entry: a soprano solo (v1 T) handing straight to a bass-led span gives the figure to
    the voice that rested (the S4.4 next-runner rule was withdrawn, 2026-09-24). The runner is never scripted, so
    it gets no A7 re-entry; the carrier change's entry is the boundary's one event, and v0 -- the solo's runner,
    now the peer -- sounded through and does not re-enter."""
    figs = [_planned(start_bar=1, bars=2, lead_part=0, tacet=True),
            _planned(start_bar=3, bars=2, lead_part=1)]
    events = _classify(figurations=figs, total_bars=4)
    assert [(e.kind, e.onset) for e in events] == [("entry", 2 * _BL)], events
    assert list(events[0].carriage) == [1], events[0].carriage


def check_no_reentry_where_the_voice_sounded_through_rests_on_or_meets_a_gap() -> None:
    """Must-reject: the same boundary with v1 sounding in the span before is no re-entry; neither is a boundary
    inside a solo turn tiled by two spans, where v1 is seated T again and rests on (only a SOUNDING seat
    re-enters); and neither is the solo's re-entry across a gap (a cadence between the spans is no adjacent
    boundary)."""
    through = [_planned(start_bar=1, bars=2, lead_part=0), _planned(start_bar=3, bars=2, lead_part=0)]
    rests_on = [_planned(start_bar=start, bars=2, lead_part=0, tacet=True) for start in (1, 3)]
    assert _classify(figurations=through, total_bars=4) == ()
    assert _classify(figurations=rests_on, total_bars=4) == ()
    assert _classify(figurations=_solo_then(start=4), total_bars=5) == ()


@pytest.mark.parametrize("bare", [0, 1], ids=["before", "after"])
def check_a_span_meeting_another_with_no_planned_texture_is_refused(bare: int) -> None:
    """Must-reject (L021): at an adjacent boundary the classifier reads both spans' seats, so a span with no
    planned texture there is refused by its bar -- the one before the boundary or the one after it."""
    figs = _solo_then(start=3)
    figs[bare] = _fig(start_bar=figs[bare].start_bar, bars=2, lead_part=0)
    with pytest.raises(AssertionError, match=f"the span at bar {figs[bare].start_bar} carries no planned texture"):
        _classify(figurations=figs, total_bars=4)


def check_the_reentry_event_covers_the_window_after_the_tacet() -> None:
    """The falsifier pair: one script -- v1 scripted at b1-2, TACET through a b3-4 solo, scripted again at b5 --
    validated under the events of the plan with the solo sounding (no T seat, so no A7 entry) reports
    `reentry v1 bar 5`, and under the events of the plan whose b3-4 span IS the solo, nothing."""
    window = BarWindow(target=48, lo=45, hi=52)
    frame = RegisterFrame(home={0: HomeBand(centre=64.0, half_width=3), 1: HomeBand(centre=52.0, half_width=3)},
                          shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
                          apex=ApexSpan(bar_lo=1, bar_hi=1, midi_by_voice={0: 127, 1: 127}),
                          gather=GatherSpec(bars_from_end=1, target_by_voice={0: 60, 1: 48}), home_shift=None)

    def report(*, solo: bool) -> tuple[str, ...]:
        figs = [_planned(start_bar=start, bars=2, lead_part=0, tacet=solo and start == 3)
                for start in (1, 3, 5)]
        events: tuple[RegisterEvent, ...] = _classify(figurations=figs, total_bars=6)
        script = RegisterScript(bars={0: (None,) * 6, 1: (window, window, None, None, window, window)},
                                events=events)
        return validate_register_plan(ledger=(), script=script, frame=frame, scoring=a_scoring(), bar_length=_BL,
                                      report_only=True)

    assert report(solo=False) == ("reentry v1 bar 5: window after tacet with no entry event",)
    assert report(solo=True) == ()


def check_an_episode_without_exchange_is_a_sequence_walk() -> None:
    episode = _episode(exchange_at=None)
    events = _classify(episodes=[episode], entries=[_entry()], figurations=[])
    assert "sequence_walk" in [e.kind for e in events]


def check_an_episode_exchange_carries_the_permutation() -> None:
    events = _classify(episodes=[_episode(exchange_at=2)], entries=[_entry()], figurations=[])
    exchange = next(e for e in events if e.kind == "exchange")
    assert exchange.carriage[0] != (exchange.carriage[0][0], exchange.carriage[0][0]) or True
    # the two voices swap material: voice 0 before == voice 1 after
    before0, after0 = exchange.carriage[0]
    before1, after1 = exchange.carriage[1]
    assert after0 == before1 and after1 == before0 and before0 != after0


def check_the_episode_follower_is_the_planned_one_not_the_lowest_other_voice() -> None:
    """A8 (nvoice_parts.md S10.6 item 122): the carriage names the episode's PLANNED follower (its lead's
    companion, `EpisodeSpec.follower_voice`), never the lowest other voice -- a lead-0 episode planned to be
    followed by the foundation (part 2) carries parts 0 and 2, and its exchange swaps those two."""
    walk = replace(_episode(exchange_at=None), follower_voice=2)
    events = _classify(episodes=[walk], entries=[_entry()], figurations=[])
    assert [sorted(e.carriage) for e in events if e.kind == "sequence_walk"] == [[0, 2]]
    swap = replace(_episode(exchange_at=2), follower_voice=2)
    exchange = next(e for e in _classify(episodes=[swap], entries=[_entry()], figurations=[])
                    if e.kind == "exchange")
    assert exchange.carriage == {0: ("epi_lead", "epi_follow"), 2: ("epi_follow", "epi_lead")}


def check_a_prep_slot_in_the_lead_in_is_a_gather() -> None:
    grid = HarmonicGrid(slots=(
        HarmonicSlot(start=Fraction(0), end=Fraction(6, 2), local_key="C", function="T",
                     numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=Fraction(6, 2), end=Fraction(8, 2), local_key="C", function="D",
                     numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=True)))
    events = _classify(figurations=[_fig(bars=8)], grid=grid, total_bars=8)
    assert "gather" in [e.kind for e in events]


def check_a_plain_boundary_emits_no_event() -> None:
    figs = [_planned(start_bar=1, lead_part=0), _planned(start_bar=5, lead_part=0)]   # same part, same family
    assert [e.kind for e in _classify(figurations=figs, total_bars=8)] == []


def check_a_boundary_between_spans_naming_no_lead_part_is_refused() -> None:
    """Must-reject (K5): the carrier comparison reads the spans' owner parts, so a boundary between spans that name
    none (a Form that plans no owner schedule) has no carrier to compare and is refused by name, never guessed."""
    figs = [_planned(start_bar=1), _planned(start_bar=5)]
    with pytest.raises(AssertionError, match="the spans at bars 1 and 5 lead parts None and None: a carrier change"):
        _classify(figurations=figs, total_bars=8)


def _entry():
    return EntrySpec(bar=1, local_key="C", lead_voice=0, treatment="statement",
                     register={0: (60, 84)}, delay=None, entry_bars=2, octaves={0: [0, 0]})


def _episode(*, exchange_at):
    skeleton = PairedSkeleton(
        upper_degrees=(1,), upper_durations=(_Q,), upper_pitch_levels=(0,),
        lower_degrees=(1,), lower_durations=(_Q,), lower_pitch_levels=(0,),
        total_duration=_Q, source="kopfmotiv", lower_onset_offset=Fraction(0))
    return EpisodeSpec(start_bar=3, bars=4, from_key="C", to_key="C", lead_voice=0, follower_voice=1,
                       skeleton=skeleton, transposition_interval=-1, repetition_count=4,
                       fragmentation_schedule=(1, 1, 1, 1), transform_schedule=("id",) * 4,
                       follower_transform_schedule=("id",) * 4, register={0: (60, 84), 1: (40, 64)},
                       opening_octave={0: 5, 1: 3}, exchange_at=exchange_at)
