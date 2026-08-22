# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Chord-outlining ARPEGGIO carrier for a static two-voice episode (finding 0314).

A running scale subject moving by seconds cannot state a half-bar-moving triad from one voice,
so a static two-voice episode leaves each slot's third silent (`chord_not_stated`). Bach's device
(BWV 779 b12-14) is DIVISION OF LABOUR: one voice arpeggiates the local chord as a broken triad,
the other keeps the subject present, the roles trading each bar. This module builds the carrier --
a broken-triad figure re-rooted onto every half-bar grid slot, so the carrier states that slot's
root+third+fifth BY CONSTRUCTION -- and the (carrier, support) candidate pairs the episode renderer
seat-certifies. The stepwise-diminution sibling is `counterpoint.diminish`; the two share
`_draw_fill` (rhythm) and `support_line` (the held support) from there.
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from counterpoint.certify_slice import SliceVoice
from counterpoint.diminish import _draw_fill, support_line
from counterpoint.diminish_walk import derived_degrees
from counterpoint.duration_window import DurationWindow

# Broken-triad arpeggio shapes, as diatonic-step offsets ABOVE the slot root (0=root, 2=third,
# 4=fifth). The carrier re-roots one of these onto each half-bar slot so the line spells that
# slot's root+third+fifth. 1-3-1-5-1 is the BWV 779 b12-14 model; the others give the seat/
# objective alternatives to rank. Deterministic per rep.
_ARPEGGIO_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 2, 0, 4, 0),   # 1-3-1-5-1  (BWV 779)
    (0, 2, 4, 2),      # 1-3-5-3
    (0, 4, 2, 0),      # 1-5-3-1
    (0, 2, 4, 2, 0),   # 1-3-5-3-1
)

# Half the diatonic octave: the band [near-3, near+3] holds exactly one pitch level per degree,
# so a re-rooted arpeggio takes the octave of the slot root NEAREST the previous note (compact,
# born-in-compass, no register leap at a half-bar seam).
_HALF_LADDER: int = 3


def _pl_for_degree(target_deg: int, base_degree: int, near: int) -> int:
    """The pitch level whose derived degree is *target_deg* (given *base_degree* sits at pl 0),
    in the octave nearest *near*. +1 pl == +1 diatonic degree, so pl == (target_deg - base_degree)
    mod 7, shifted by whole diatonic octaves (7) into the compact band around *near*."""
    pl: int = (target_deg - base_degree) % 7  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
    while pl < near - _HALF_LADDER:
        pl += 7
    while pl > near + _HALF_LADDER:
        pl -= 7
    return pl


def _arpeggio_line(
    anchor: int, span: Fraction, window: DurationWindow, mix: dict[Fraction, float], token: str,
    *, chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    base_degree: int, pattern: tuple[int, ...],
) -> SliceVoice:
    """A chord-outlining ARPEGGIO carrier filling *span*: rhythm drawn from the corpus mix
    (deterministic), pitch driven by the moving grid rather than the subject. At each onset the
    slot's root degree comes from *chord_at* (abs onset -> (root_degree, slot_start)); a broken
    triad (*pattern*, diatonic offsets above the root) is re-rooted onto every new half-bar slot
    NEAREST the previous note, so each slot the line spans sounds its root+third+fifth. This is
    the division-of-labour carrier that STATES the harmony a scale subject cannot (finding 0314)."""
    durs: list[Fraction] = _draw_fill(span, window, mix, token)
    pls: list[int] = []
    prev_pl: int = 0
    cur_slot: Fraction | None = None
    root_pl: int = 0
    pat_i: int = 0
    rel: Fraction = Fraction(0)
    for d in durs:
        root_deg, slot_start = chord_at(start_onset + rel)
        if slot_start != cur_slot:
            cur_slot = slot_start
            pat_i = 0
            root_pl = _pl_for_degree(root_deg, base_degree, near=prev_pl)
        pl: int = root_pl + pattern[pat_i % len(pattern)]
        pls.append(pl)
        prev_pl = pl
        pat_i += 1
        rel += d
    return (derived_degrees(base_degree, 0, pls), durs, pls, anchor)


def _reanchor(sv: SliceVoice, anchor: int) -> SliceVoice:
    """*sv* with its opening octave replaced by *anchor* -- the same line shifted whole octaves
    into another voice's register (pitch levels are offsets from the anchor, so the shape is
    preserved)."""
    degs, durs, pls, _ = sv
    return (list(degs), list(durs), list(pls), anchor)


def arpeggio_dovetail_candidates(
    subject: SliceVoice, span: Fraction, window: DurationWindow,
    sub_mix: dict[Fraction, float], token: str, count: int, *,
    chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    lead_oct: int, foll_oct: int, arpeggiate_leader: bool, rep_index: int,
) -> list[tuple[SliceVoice, SliceVoice]]:
    """Division-of-labour (carrier, support) pairs for a static two-voice episode (finding 0314,
    BWV 779 model): the CARRIER voice arpeggiates the moving grid chord (states each half-bar's
    root+third+fifth), the SUPPORT voice keeps the SUBJECT present as a HELD line (`support_line`,
    b12): the subject's structural pitches sustained, so the arpeggio sounds over a slow stable
    line -- no chatter (density parity), no looping cell, no two-16th collision, and no natural
    leading-tone passing to suppress the carrier's raise. *arpeggiate_leader* fixes which physical
    voice carries this bar (the per-bar role EXCHANGE, from bar parity, not the objective).
    *rep_index* rotates the arpeggio shape per repetition, so consecutive reps over the SAME held
    chord differ (no carrier `literal_repeat`). The seated pair is (leader_line, follower_line)."""
    base_degree: int = chord_at(start_onset)[0]
    arp_oct: int = lead_oct if arpeggiate_leader else foll_oct
    held_subject: SliceVoice = _reanchor(subject, foll_oct if arpeggiate_leader else lead_oct)
    hold: SliceVoice = support_line(held_subject, span)
    pairs: list[tuple[SliceVoice, SliceVoice]] = []
    for j in range(count):
        # rep_index rotates the arpeggio shape so same-chord consecutive reps take a different
        # broken-triad figure (no carrier literal_repeat); j spreads the variants within a rep.
        pattern: tuple[int, ...] = _ARPEGGIO_PATTERNS[(rep_index + j) % len(_ARPEGGIO_PATTERNS)]  # lawcheck: L028 plain indices selecting a figure shape, not a musical quantity
        arp: SliceVoice = _arpeggio_line(
            arp_oct, span, window, sub_mix, f"{token}|arp{j}",
            chord_at=chord_at, start_onset=start_onset, base_degree=base_degree, pattern=pattern)
        pairs.append((arp, hold) if arpeggiate_leader else (hold, arp))
    return pairs
