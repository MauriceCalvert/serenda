"""The event classifier's derivation table (register_authority_specs.md S4.3 / S12.1). Each
fixture exercises one row A1-A6, and the mislabel rejects (a carrier swap is an entry not an
exchange; an exchange carries the permutation not a swap flag).
"""
from fractions import Fraction

from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GestureCell, HarmonicGrid,
                           HarmonicSlot)
from common.domain_plan import PairedSkeleton
from common.testing.dto_builders import a_scoring
from planner.register_events import classify_events

_BL = Fraction(1, 2)
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, -2, -2), durations=(_Q,) * 5)


def _fig(**over):
    base = dict(start_bar=1, bars=4, from_key="C", lead_voice=0, progression=(1, 4, 5, 1),
                spun_cell=_CELL)
    base.update(over)
    return FigurationSpec(**base)


def _classify(**over):
    kwargs = dict(figurations=[], entries=[], episodes=[], grid=HarmonicGrid(slots=()),
                  scoring=a_scoring(), total_bars=8, bar_length=_BL)
    kwargs.update(over)
    return classify_events(**kwargs)


def check_a_rosalia_figuration_is_a_sequence_walk() -> None:
    events = _classify(figurations=[_fig(spun_develop="descend")])
    assert [e.kind for e in events] == ["sequence_walk"]
    assert all(b == a for b, a in events[0].carriage.values())     # non-exchange: before == after


def check_a_carrier_swap_is_an_entry_not_an_exchange() -> None:
    figs = [_fig(start_bar=1, lead_role="soprano"), _fig(start_bar=5, lead_role="bass")]
    events = _classify(figurations=figs, total_bars=8)
    assert "entry" in [e.kind for e in events]
    assert "exchange" not in [e.kind for e in events]


def check_a_carrier_change_into_a_pedal_is_an_entry() -> None:
    """S1.0 C28: a bass-led spun turn handing to a soprano-led pedal (no cell) changes the walk voice -- the
    voice the script now seats enters; the spun->spun seam gesture never saw this boundary."""
    figs = [_fig(start_bar=1, lead_role="bass"), _fig(start_bar=5, lead_role="soprano", spun_cell=None,
                                                       figure_family="pedal")]
    events = _classify(figurations=figs, total_bars=8)
    assert [(e.kind, e.onset) for e in events] == [("entry", 4 * _BL)]


def check_no_entry_without_a_carrier_change_or_across_a_gap() -> None:
    """Must-reject: a same-carrier boundary is no entry, and neither is a carrier change across a gap (a
    cadence between the spans is not an adjacent hand-over)."""
    same = [_fig(start_bar=1, lead_role="soprano"), _fig(start_bar=5, lead_role="soprano", spun_cell=None,
                                                          figure_family="pedal")]
    gapped = [_fig(start_bar=1, bars=3, lead_role="bass"), _fig(start_bar=5, lead_role="soprano")]
    assert [e.kind for e in _classify(figurations=same, total_bars=8)] == []
    assert [e.kind for e in _classify(figurations=gapped, total_bars=8)] == []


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
    figs = [_fig(start_bar=1), _fig(start_bar=5)]                  # same voice, same family
    assert [e.kind for e in _classify(figurations=figs, total_bars=8)] == []


def _entry():
    return EntrySpec(bar=1, local_key="C", lead_voice=0, treatment="statement",
                     register={0: (60, 84)}, delay=None, entry_bars=2, octaves={0: [0, 0]})


def _episode(*, exchange_at):
    skeleton = PairedSkeleton(
        upper_degrees=(1,), upper_durations=(_Q,), upper_pitch_levels=(0,),
        lower_degrees=(1,), lower_durations=(_Q,), lower_pitch_levels=(0,),
        total_duration=_Q, source="kopfmotiv", lower_onset_offset=Fraction(0))
    return EpisodeSpec(start_bar=3, bars=4, from_key="C", to_key="C", lead_voice=0,
                       skeleton=skeleton, transposition_interval=-1, repetition_count=4,
                       fragmentation_schedule=(1, 1, 1, 1), transform_schedule=("id",) * 4,
                       follower_transform_schedule=("id",) * 4, register={0: (60, 84), 1: (40, 64)},
                       opening_octave={0: 5, 1: 3}, exchange_at=exchange_at)
