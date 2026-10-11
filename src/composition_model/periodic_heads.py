"""Several heads per piece, H1 (scarlatti_phrase_design.md S11): each phrase sings its OWNER's head.

`planner.phrase_head_owners.draw_heads` names, per phrase, the phrase whose subject its head comes from. Here each owner's
subject is composed from the subject source (D020) -- the first phrase's is the piece's own subject, already drawn in
`generate_pair`; every other owner's is composed on demand on the brief's seed mixed with the owner's index -- and
each figuration span takes its phrase's head on its own `GaitVariant` (the surface reads the head per span). The head
is the subject's Kopfmotiv: its signed diatonic intervals and their durations.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, GaitVariant, GeneratedSubjectPair, ResolvedBrief
from planner.binary_phrases import PhrasePlan
from register.melody_skeleton import head_reach, unison_share

# Mixes an owner's index into the brief's seed for its subject: the subject source indexes its class schedule at
# (seed + attempt), so a plain seed + owner would hand piece s's third head to piece s + 1's second.
_HEAD_SEED_MIX: int = 1009
# An owner's sequence of subjects: attempt k of owner o is composed on (seed * MIX + o) * ATTEMPT_MIX + k. Of the
# subject source's heads about one in six reaches beyond the experts' (the H1 screen), so a few attempts suffice.
_HEAD_ATTEMPT_MIX: int = 64
_HEAD_ATTEMPTS: int = 24

Head = tuple[tuple[int, ...], tuple[Fraction, ...]]


def kopfmotiv(pair: GeneratedSubjectPair) -> Head:
    """The subject's Kopfmotiv as a head: its signed diatonic intervals and their durations (D020)."""
    end: int = pair.zones.kopfmotiv_end
    levels: list[int] = pair.subject_pitch_levels[:end]
    assert len(levels) >= 2, (
        f"the subject's Kopfmotiv holds {len(levels)} note(s); a head is a shape of two or more (zones {pair.zones})")
    return tuple(b - a for a, b in zip(levels, levels[1:])), tuple(pair.subject_durations[:end])


def owner_heads(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, owners: tuple[int, ...], reach_up: int, reach_down: int,
    unison: float,
) -> dict[int, Head]:
    """owner -> its head: the piece's subject's for the first phrase, a subject of its own for every other owner.

    A head must keep within the experts' bounds (the phrase table's `heads`, S11): its reach (*reach_up* / *reach_down*
    steps above / below its first note) and the share of its intervals that repeat a note (*unison*). An owner whose
    subject's head falls outside sings the next subject of its own sequence (the first phrase too -- its subject's head
    is only the first of its sequence)."""
    from subject_source_dcp import DcpSubjectSource, pair_from_subject
    source = DcpSubjectSource()
    heads: dict[int, Head] = {}
    for owner in sorted(set(owners)):
        for attempt in range(_HEAD_ATTEMPTS):
            drawn: GeneratedSubjectPair = pair if owner == 0 and attempt == 0 else pair_from_subject(
                source.generate_subject(brief=replace(
                    brief, seed=(brief.seed * _HEAD_SEED_MIX + owner) * _HEAD_ATTEMPT_MIX + attempt)))
            head: Head = kopfmotiv(drawn)
            up, down = head_reach(intervals=head[0])
            if up <= reach_up and down <= reach_down and unison_share(head[0]) <= unison:
                heads[owner] = head
                break
        assert owner in heads, (
            f"no subject of {_HEAD_ATTEMPTS} drawn for phrase {owner} (seed {brief.seed}) has a head within the "
            f"experts' bounds (+{reach_up} / -{reach_down} steps, {unison:.0%} repeated notes); the subject source's heads have outgrown the "
            f"phrase table's -- widen the attempts or re-mine the reach, never drop the bound")
    return heads


def headed_arches(
    *, figurations: list[FigurationSpec], arches: dict[int, GaitVariant], plan: PhrasePlan,
    owners: tuple[int, ...], heads: dict[int, Head],
) -> dict[int, GaitVariant]:
    """Each span's arch carrying its phrase's head (the phrase whose music holds the whole span)."""
    assert len(owners) == len(plan.phrases), "one owner per phrase (planner.phrase_head_owners)"
    out: dict[int, GaitVariant] = {}
    for fg in figurations:
        last: int = fg.start_bar + fg.bars - 1
        held = [i for i, p in enumerate(plan.phrases) if p.first <= fg.start_bar and last <= p.last]
        assert len(held) == 1, (
            f"the span at bars {fg.start_bar}-{last} lies in {len(held)} phrases' music "
            f"({[(p.first, p.last) for p in plan.phrases]}); a span is one phrase's music (periodic.plan_spine)")
        intervals, durations = heads[owners[held[0]]]
        out[fg.start_bar] = replace(arches[fg.start_bar], head_intervals=intervals, head_durations=durations)
    return out
