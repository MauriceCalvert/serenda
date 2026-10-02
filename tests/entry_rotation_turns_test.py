"""The imitative Forms' owner turns, emitted from the entry plan (T1a, nvoice_parts.md S10.6 items 117-118).

Falsifiers: a bar's owner is the latest entry or episode at or before it (newest in an overlap), an interior cadence
keeps the span before it, causes `entry` / `episode`; and the post-condition REJECTS a part that never leads an
entry, a lead that is not a part index, fewer entries than parts, and a part whose every entry is superseded in its
own bar (it leads an entry but owns no turn).
"""
import pytest

from common.testing.dto_builders import a_entry_spec, a_episode_spec
from planner.entry_rotation_turns import entry_rotation_turns


def _turns(schedule):
    return [(t.start, t.bars, t.owner, t.cause) for t in schedule.turns]


def check_entries_and_episodes_become_turns_and_a_cadence_keeps_the_span_before() -> None:
    """Exposition 1 (v0), 2 (v1); episode 3-4 (v1 leads); bar 5 is a cadence; entry 6 (v0) to the body's end, 7."""
    entries = [a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=1), a_entry_spec(bar=6, lead_voice=0)]
    schedule = entry_rotation_turns(entries=entries, episodes=[a_episode_spec(start_bar=3, bars=2, lead_voice=1)],
                                    total_bars=7, voice_count=2, rotation=False)
    assert _turns(schedule) == [(1, 1, 0, "entry"), (2, 1, 1, "entry"), (3, 3, 1, "episode"), (6, 2, 0, "entry")]


def check_the_newest_entry_in_an_overlap_owns_its_bar() -> None:
    """Two entries in one bar (a pile): the later one in plan order owns it."""
    entries = [a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=0), a_entry_spec(bar=2, lead_voice=1),
               a_entry_spec(bar=3, lead_voice=0)]
    schedule = entry_rotation_turns(entries=entries, episodes=[], total_bars=3, voice_count=2, rotation=False)
    assert _turns(schedule) == [(1, 1, 0, "entry"), (2, 1, 1, "entry"), (3, 1, 0, "entry")]


def check_rotation_answers_inside_a_turn_and_an_episode_keeps_the_owner() -> None:
    """Under `rotation`: exposition 1 (v0), 2 (v1) is an answer inside part 0's turn, 4 (v2) opens a turn (two bars on);
    the episode at 6-7 (v0 leads its sequence) keeps part 2's turn; the development entry 8 (v1) opens the last."""
    entries = [a_entry_spec(bar=1, lead_voice=0, cause="exposition"),
               a_entry_spec(bar=2, lead_voice=1, cause="exposition"),
               a_entry_spec(bar=4, lead_voice=2, cause="exposition"), a_entry_spec(bar=8, lead_voice=1)]
    schedule = entry_rotation_turns(entries=entries, episodes=[a_episode_spec(start_bar=6, bars=2, lead_voice=0)],
                                    total_bars=10, voice_count=3, rotation=True)
    assert _turns(schedule) == [(1, 3, 0, "entry"), (4, 4, 2, "entry"), (8, 3, 1, "entry")]


@pytest.mark.parametrize("entries, voices, why", [
    ([a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=0)], 2, "never lead an entry"),
    ([a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=2)], 2, "never lead an entry"),
    ([a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=1)], 3, "never lead an entry"),
    ([a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=1), a_entry_spec(bar=2, lead_voice=0)], 2,
     "own no entry turn"),
], ids=["a part never leads", "a lead outside the parts", "fewer entries than parts", "superseded in its bar"])
def check_the_voice_coverage_post_condition_refuses(entries, voices, why) -> None:
    """REJECT each coverage failure by name (item 118: hard, the emitter's own post-condition)."""
    with pytest.raises(AssertionError, match=why):
        entry_rotation_turns(entries=entries, episodes=[], total_bars=4, voice_count=voices, rotation=False)


def check_an_episode_lead_outside_the_parts_is_refused() -> None:
    """REJECT: an episode's sequence leader must be a part index too."""
    entries = [a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=1)]
    with pytest.raises(AssertionError, match="not a part index"):
        entry_rotation_turns(entries=entries, episodes=[a_episode_spec(start_bar=3, lead_voice=4)], total_bars=4,
                             voice_count=2, rotation=False)
