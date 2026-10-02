"""The imitative Forms' OWNER TURNS, emitted from the entry plan (T1a: output/nvoice_parts/t1/design.md S2, S13;
docs/Tier3_Design/nvoice_parts.md S4.1 and S10.6 items 117-118).

Under the `entry_rotation` law the existing `LeadSchedule` (`planner.entry_planner_sequence`) and the episode
planner stay the CHOOSERS; this module only EMITS the owner turns their choices already make, so a plan's lead is
stated once, as an `OwnerSchedule`, beside the entries:
- a body bar's owner is the part leading the latest ENTRY or EPISODE that begins at or before it -- the newest in an
  overlapping exposition or development pile -- with cause `entry` or `episode`;
- an interior cadence bar keeps the owner and cause of the span before it (a cadence plans no lead of its own);
- an exchange episode keeps its `lead_voice` across `exchange_at` (the exchange swaps roles inside the episode; it
  is not an owner turn).

Its post-condition is the plan's voice coverage (S10.6 item 118: hard, folded into the emitter, never a report
check): every voice leads an entry, every lead is a part index, at least as many entries as voices -- asserted as
the check used to state it -- and, beside it, every voice OWNS an `entry` turn. The mix reads the entries first
(`mix.resolve._timeline`), so the emission moves no note and no mix.

Under the `rotation` law (T1b.2, S4.2) the turns are the LAW's: an exposition entry closer than two bars to the one
before it is an answer inside the turn (`rotation_law.exposition_turns`), and an episode keeps the current owner -- a
one-bar exchange of material is an answer inside a turn, never an owner change, and the woven Form's episodes are
labels its weave does not read (T1 design F13). The coverage post-condition is then the hard every-part guarantee
(`lead_guarantee`): every part holds a single-owner turn of two bars or more.
"""
from common.constants_texture import OWNER_CAUSE_ENTRY, OWNER_CAUSE_EPISODE
from common.domain import EntrySpec, EpisodeSpec
from common.domain_owner_schedule import OwnerSchedule, of_bars
from planner.lead_guarantee import assert_every_part_turn
from planner.rotation_law import exposition_turns


def _events(*, entries: list[EntrySpec], episodes: list[EpisodeSpec], rotation: bool) -> list[tuple[int, int, str]]:
    """(bar, owner, cause) of every turn-opening event, in bar order (module docstring)."""
    if not rotation:
        return sorted([(e.bar, e.lead_voice, OWNER_CAUSE_ENTRY) for e in entries]
                      + [(ep.start_bar, ep.lead_voice, OWNER_CAUSE_EPISODE) for ep in episodes],
                      key=lambda event: event[0])
    exposition = [(e.bar, e.lead_voice) for e in entries if e.cause == "exposition"]
    return sorted([(bar, owner, OWNER_CAUSE_ENTRY) for bar, owner in exposition_turns(entries=exposition)]
                  + [(e.bar, e.lead_voice, OWNER_CAUSE_ENTRY) for e in entries if e.cause != "exposition"],
                  key=lambda event: event[0])


def entry_rotation_turns(*, entries: list[EntrySpec], episodes: list[EpisodeSpec], total_bars: int,
                         voice_count: int, rotation: bool) -> OwnerSchedule:
    """The owner schedule of an imitative plan's body bars (module docstring); *rotation* emits the `rotation` law's
    turns and holds them to the hard every-part guarantee."""
    leads: set[int] = {e.lead_voice for e in entries}
    assert all(v in leads for v in range(voice_count)), (
        f"voices {[v for v in range(voice_count) if v not in leads]} never lead an entry "
        f"(invariantAllVoicesCovered): the lead schedule must give every part a statement")
    assert all(0 <= x.lead_voice < voice_count for x in [*entries, *episodes]), (
        f"a lead voice is not a part index 0..{voice_count - 1}: "
        f"{sorted({x.lead_voice for x in [*entries, *episodes]})}")
    assert len(entries) >= voice_count, (
        f"{len(entries)} entries < {voice_count} voices (invariantEntryCountAtLeastVoices)")
    starts: dict[int, tuple[int, str]] = {}
    for bar, owner, cause in _events(entries=entries, episodes=episodes, rotation=rotation):
        starts[bar] = (owner, cause)
    first: int = min(starts)
    assert first <= total_bars, f"the plan's first entry or episode, bar {first}, lies past its {total_bars} bars"
    current: tuple[int, str] = starts[first]
    owners: list[int] = []
    causes: list[str] = []
    for bar in range(first, total_bars + 1):
        current = starts.get(bar, current)
        owners.append(current[0])
        causes.append(current[1])
    schedule: OwnerSchedule = of_bars(first_bar=first, owners=owners, causes=causes)
    if rotation:
        assert_every_part_turn(turns=[(t.start, t.owner) for t in schedule.turns], eligible=range(voice_count),
                               body_end=schedule.end_bar)
        return schedule
    entered: set[int] = {t.owner for t in schedule.turns if t.cause == OWNER_CAUSE_ENTRY}
    assert entered == set(range(voice_count)), (
        f"voices {sorted(set(range(voice_count)) - entered)} lead an entry but own no entry turn: a newer entry "
        f"starting in the same bar supersedes it -- the lead schedule must give every part a turn of its own")
    return schedule
