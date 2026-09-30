"""Entry renderer checks -- fragmentation repetition windows (#0010).

The parts an entry sounds on and the block path's stretto record (nvoice_parts.md S10.6 item 164, the parts
core's WS2): ``entry_parts`` (common.imitative_parts) is the lead then the one companion the plan seats, and
``rendered_strettos`` writes each ``stretto`` / ``mirror_stretto`` entry's (lead, companion) as its
``sounding_parts``, which a rendered stretto must agree with. REJECT halves (E007): two companions, a stretto
seating no companion, and a second write.
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import (
    EntrySpec, FormalPlan, GeneratedSubjectPair, Note, SubjectZones,
)
from common.imitative_parts import entry_parts
from common.testing.dto_builders import a_plan
from counterpoint.stretto_tail import cs1_tail
from entry.entry_renderer import render_entry, rendered_strettos


def _plan(entries: list[EntrySpec]) -> FormalPlan:
    """A 3-part plan holding *entries* and no cadence (`dto_builders.a_plan`)."""
    return a_plan(cadences=[], total_bars=12, voice_count=3, entries=entries)


def _pair_with_long_cs_head() -> GeneratedSubjectPair:
    """Lead head spans 3/4; CS first three durations also sum to 3/4,
    so the delayed fourth CS note lands exactly on the next
    repetition's first CS onset -- the #0010 overlap shape."""
    subject_degrees: list[int] = [1, 2, 7, 3, 5, 4, 6, 3]
    subject_durations: list[Fraction] = [
        Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4),
        Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 2),
    ]
    cs_degrees: list[int] = [3, 4, 2, 1, 7, 6, 5, 1]
    cs_durations: list[Fraction] = [
        Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 8),
        Fraction(1, 8), Fraction(1, 4), Fraction(1, 4), Fraction(1, 2),
    ]
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=list(subject_degrees),
        answer_durations=list(subject_durations),
        answer_type="octave",
        cs1_degrees=cs_degrees,
        cs1_durations=cs_durations,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 1, -1, 2, 4, 3, 5, 2],
        cs1_pitch_levels=[0, 1, -1, -2, -3, -4, -5, -2],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8,
            codetta_end=None,
        ),
        home_key="Am",
        metre=(4, 4),
    )


def check_inversion_octaves_survive_register_without_tonic() -> None:
    """#0011: a register narrower than an octave that contains no
    octave of the opening degree (no D inside (76, 84) for Dm) must
    not crash the mirror's forward line."""
    from planner.entry_planner import _inversion_octaves

    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    inv_degrees, octaves = _inversion_octaves(
        pair=pair, key="Dm", register=(76, 84), instrument_range=(29, 89),
    )
    assert len(inv_degrees) == len(pair.subject_degrees)
    assert len(octaves) == len(pair.subject_degrees)


def check_fragmentation_cs_stays_inside_its_repetition() -> None:
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    spec: EntrySpec = EntrySpec(
        bar=17, local_key="Am", lead_voice=1, treatment="fragmentation",
        register={0: (40, 70), 1: (55, 85)}, delay=None, entry_bars=2,
        octaves={1: [5] * len(pair.subject_degrees),
                 0: [4] * len(pair.cs1_degrees)},
    )
    notes = render_entry(spec=spec, pair=pair, bar_length=Fraction(1))
    by_voice: dict[int, list] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice, vnotes in by_voice.items():
        vnotes.sort(key=lambda n: n.onset)
        for a, b in zip(vnotes, vnotes[1:]):
            assert a.onset + a.duration <= b.onset, (
                f"voice {voice}: note at {a.onset} (+{a.duration}) "
                f"overlaps note at {b.onset} (#0010)"
            )


def check_stretto_lead_strikes_the_downbeat() -> None:
    """A stretto states the subject in BOTH voices: the lead strikes beat 1 at
    full first-note duration and the imitating voice enters at spec.delay. Beat 1
    of an off-beat entry must carry a fresh onset (0/22 bare in Bach's inventions)."""
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    delay: Fraction = Fraction(1, 4)
    spec: EntrySpec = EntrySpec(
        bar=5, local_key="Am", lead_voice=0, treatment="stretto",
        register={0: (55, 85), 1: (40, 70)}, delay=delay, entry_bars=2,
        # The LEAD of a delayed entry plays its subject AND cs1's tail under the
        # follower's overhang (#0500), so its octave list covers both -- the length
        # is taken from `cs1_tail` rather than written out, so this test breaks if
        # the two ever disagree instead of silently seating the wrong note.
        octaves={0: [5] * (len(pair.subject_degrees)
                           + len(cs1_tail(pair=pair, delay=delay)[0])),
                 1: [4] * len(pair.subject_degrees)},
    )
    start: Fraction = Fraction(4)  # (bar - 1) * bar_length, bar_length = 1
    rendered = render_entry(spec=spec, pair=pair, bar_length=Fraction(1))
    lead = sorted([n for n in rendered if n.voice == 0], key=lambda n: n.onset)
    follower = sorted(
        [n for n in rendered if n.voice == 1], key=lambda n: n.onset,
    )
    # The lead strikes beat 1 at full first-note duration.
    assert lead[0].onset == start, (
        f"stretto lead did not strike beat 1: onset {lead[0].onset}"
    )
    assert lead[0].duration == pair.subject_durations[0], (
        f"stretto lead first note was shortened: "
        f"{lead[0].duration} != {pair.subject_durations[0]}"
    )
    # The imitating voice enters at the stretto delay.
    assert follower[0].onset == start + delay, (
        f"stretto follower did not enter at the delay: onset {follower[0].onset}"
    )
    # The entry-bar downbeat carries a fresh onset.
    assert any(n.onset == start for n in rendered), (
        "no fresh onset on the stretto entry-bar downbeat"
    )


# --- the parts an entry sounds on and the block path's stretto record (design item 164) -------------


def _seated(bar: int, treatment: str, lead: int, companion: int | None,
            sounding_parts: tuple[int, ...] | None = None) -> EntrySpec:
    """An entry whose plan seats *lead* then *companion* (``octaves``' keys in insertion order)."""
    octaves: dict[int, list[int]] = {lead: [5]} if companion is None else {lead: [5], companion: [4]}
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead, treatment=treatment, register={},
                     delay=Fraction(1, 4) if treatment in ("stretto", "mirror_stretto") else None,
                     entry_bars=1, octaves=octaves, sounding_parts=sounding_parts)



def check_entry_parts_are_the_lead_then_its_companion() -> None:
    # The lead is the planned lead_voice wherever its key sits; the companion is the one other key.
    assert entry_parts(_seated(5, "stretto", lead=2, companion=0)) == (2, 0)
    spec: EntrySpec = replace(_seated(5, "stretto", lead=2, companion=0), octaves={0: [4], 2: [5]})
    assert entry_parts(spec) == (2, 0)


def check_entry_parts_of_a_lead_alone_name_no_companion() -> None:
    assert entry_parts(_seated(1, "statement", lead=1, companion=None)) == (1, None)


def check_an_entry_seating_two_companions_is_refused() -> None:
    # MUST-REJECT: the entry plan seats at most one companion beside the lead.
    spec: EntrySpec = replace(_seated(7, "statement", lead=0, companion=1), octaves={0: [5], 1: [4], 2: [3]})
    with pytest.raises(AssertionError, match="entry at bar 7 seats \\[1, 2\\] beside lead 0"):
        entry_parts(spec)


def check_rendered_strettos_record_each_stretto_lead_and_companion() -> None:
    # A stretto led by part 1 answered by part 0, and a mirror stretto led by part 0 answered by part 2: each
    # records (lead, companion) and keeps its planned lead_voice; every other treatment is the plan's own object.
    plan: FormalPlan = _plan([
        _seated(1, "statement", lead=0, companion=1),
        _seated(5, "stretto", lead=1, companion=0),
        _seated(9, "inversion", lead=2, companion=1),
        _seated(13, "mirror_stretto", lead=0, companion=2),
        _seated(17, "fragmentation", lead=1, companion=2),
    ])
    before: list[EntrySpec] = list(plan.entries)
    out: FormalPlan = rendered_strettos(plan)
    assert out.entries[1] == replace(plan.entries[1], sounding_parts=(1, 0)), out.entries[1]
    assert out.entries[3] == replace(plan.entries[3], sounding_parts=(0, 2)), out.entries[3]
    assert (out.entries[1].lead_voice, out.entries[3].lead_voice) == (1, 0)
    assert all(out.entries[i] is plan.entries[i] for i in (0, 2, 4))
    # The plan handed in is not mutated: the same entry objects, none carrying sounding parts.
    assert len(plan.entries) == len(before) and all(a is b for a, b in zip(plan.entries, before))
    assert all(e.sounding_parts is None for e in plan.entries)


def check_rendered_strettos_of_a_plan_with_no_stretto_is_the_plan_itself() -> None:
    plan: FormalPlan = _plan([_seated(1, "statement", lead=0, companion=1),
                              _seated(5, "inversion", lead=1, companion=0)])
    assert rendered_strettos(plan) is plan


@pytest.mark.parametrize("treatment", ["stretto", "mirror_stretto"])
def check_a_stretto_seating_no_companion_is_refused(treatment: str) -> None:
    # MUST-REJECT: a stretto states its subject in two parts; one seating only its lead is a planner fault.
    with pytest.raises(AssertionError, match=f"the {treatment} entry at bar 5 seats only its lead 1"):
        rendered_strettos(_plan([_seated(5, treatment, lead=1, companion=None)]))


def check_a_stretto_already_carrying_sounding_parts_is_refused() -> None:
    # MUST-REJECT: a stretto's parts are written once, where the body is realised.
    entry: EntrySpec = _seated(5, "stretto", lead=1, companion=0, sounding_parts=(1, 0))
    with pytest.raises(AssertionError, match="the stretto entry at bar 5 already records sounding parts"):
        rendered_strettos(_plan([entry]))


@pytest.mark.parametrize(("lead", "companion"), [(0, 1), (1, 0)])
def check_a_rendered_stretto_sounds_exactly_its_recorded_parts(lead: int, companion: int) -> None:
    """AGREEMENT: the renderer sounds a stretto on exactly the parts ``rendered_strettos`` records, the recorded
    lead first and the companion answering ``delay`` after it -- the record and the sound cannot disagree."""
    pair: GeneratedSubjectPair = _pair_with_long_cs_head()
    delay: Fraction = Fraction(1, 4)
    spec: EntrySpec = EntrySpec(
        bar=5, local_key="Am", lead_voice=lead, treatment="stretto",
        register={lead: (55, 85), companion: (40, 70)}, delay=delay, entry_bars=2,
        # As check_stretto_lead_strikes_the_downbeat: the lead's octaves cover its subject and cs1's tail.
        octaves={lead: [5] * (len(pair.subject_degrees) + len(cs1_tail(pair=pair, delay=delay)[0])),
                 companion: [4] * len(pair.subject_degrees)},
        # The follower owes its whole subject past the claimed bars (#0500).
        overhang=delay,
    )
    recorded: tuple[int, ...] | None = rendered_strettos(_plan([spec])).entries[0].sounding_parts
    assert recorded == (lead, companion), recorded
    rendered: list[Note] = render_entry(spec=spec, pair=pair, bar_length=Fraction(1))
    assert {n.voice for n in rendered} == set(recorded), sorted({n.voice for n in rendered})
    first: dict[int, Fraction] = {v: min(n.onset for n in rendered if n.voice == v) for v in recorded}
    assert first[recorded[0]] == Fraction(4), first            # the lead strikes the entry's (bar - 1) * bl
    assert first[recorded[1]] == first[recorded[0]] + spec.delay, first
