# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Chord-outlining ARPEGGIO carrier + sequenced subject-fragment support for a static two-voice
episode (finding 0314).

A running scale subject moving by seconds cannot state a half-bar-moving triad from one voice, so a
static two-voice episode leaves each slot's third silent (`chord_not_stated`). Bach's device (BWV
779 b12-14) is DIVISION OF LABOUR: one voice arpeggiates the local chord as a broken triad while
the other develops a line, the roles trading each bar. This module builds both:
  * the CARRIER -- a broken-triad figure re-rooted (NEAREST) onto every half-bar grid slot, so it
    states that slot's root+third+fifth BY CONSTRUCTION; and
  * the SUPPORT -- the subject's head contour re-rooted DESCENDING onto each slot at a SPARSE
    rhythm, so the lower voice sequences a fragment of the subject down the chain (a fonte) and
    breathes under the carrier instead of holding or looping a cell (Bob's two-read prescription).
`arpeggio_dovetail_candidates` pairs them and the episode renderer seat-certifies the pairs. The
stepwise-diminution sibling is `counterpoint.diminish`; the two share `_draw_fill` (rhythm).
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from counterpoint.certify_slice import SliceVoice
from counterpoint.diminish import _draw_fill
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

# Two-band COMPOUND-MELODY shapes (Device E, bicinium_genre.md S3.3b): a LOW chord-tone axis
# alternating with a chord tone a FIFTH-or-more away (offsets 4=fifth, 7=octave above the root), so
# the single line splits into two register bands the ear separates into an implied voice -- Bach's
# "one line implies several" (D5), the running/bariolage flavor A (leaps >= a 5th). Both bands are
# chord tones, so the carrier still STATES each slot's chord by construction (finding 0314 stays
# closed). Wider leaps than the compact arpeggio above -- that width is the compound signature.
_COMPOUND_PATTERNS: tuple[tuple[int, ...], ...] = (
    (0, 4, 2, 4),      # root, 5th, 3rd, 5th
    (2, 4, 0, 4),      # 3rd, 5th, root, 5th
    (0, 4, 2, 0),      # root, 5th, 3rd, root
    (4, 0, 4, 2),      # 5th, root, 5th, 3rd
)  # each visits root(0)+third(2)+fifth(4) so the slot's chord is STATED; the root<->fifth swing (a
# 5th, ~7 st) is the two-band compound signature, and the span stays within a fifth so the wide
# figure seats in a hand's compass (the octave band overflowed `range` -- operator-canonical width
# without an out-of-compass leap)

# The SEQUENCED support states a fragment of the SUBJECT itself (Bob's twice-stated prescription,
# finding 0314: "sequence a fragment of the subject", "thin the texture so it can breathe") rather
# than a generic cell or a held note. Two constants shape it:
#   * how many of the subject's head pitch-levels form the sequenced motif (a recognizable fragment,
#     not the whole subject); and
#   * a SPARSE rhythm mix -- quavers and crotchets, NOT the carrier's sixteenths -- so the lower
#     voice breathes under the running carrier instead of adding to the perpetual-sixteenth chatter.
_HEAD_NOTES: int = 4
_SUPPORT_SPARSE_MIX: dict[Fraction, float] = {Fraction(1, 8): 0.6, Fraction(1, 4): 0.4}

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


def _pl_for_degree_descending(target_deg: int, base_degree: int, ceil: int) -> int:
    """The pitch level of *target_deg* in the octave at or just BELOW *ceil* -- so a re-rooted cell
    STEPS DOWN at each slot boundary (a descending fonte). The lower voice thus TRAVELS down the
    chain across the episode's slots instead of holding or looping (finding 0314, Bob's prescription).
    Result lies in (ceil - 7, ceil]; the seat's range check bounds a too-deep descent (falls back)."""
    pl: int = (target_deg - base_degree) % 7  # lawcheck: L028 diatonic-degree wrap, an identity not a clock
    while pl > ceil:
        pl -= 7
    while pl <= ceil - 7:
        pl += 7
    return pl


def _arpeggio_line(
    anchor: int, span: Fraction, window: DurationWindow, mix: dict[Fraction, float], token: str,
    *, chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    base_degree: int, pattern: tuple[int, ...], descend: bool = False,
) -> SliceVoice:
    """A grid-driven line filling *span*: rhythm drawn from the corpus mix (deterministic), pitch
    driven by the moving grid rather than the subject. At each onset the slot's root degree comes
    from *chord_at* (abs onset -> (root_degree, slot_start)); the *pattern* (diatonic offsets above
    the root) is re-rooted onto every new half-bar slot. Two re-root modes: NEAREST the previous
    note (*descend* False, the compact chord-outlining CARRIER that states each slot's
    root+third+fifth, finding 0314) or at-or-just-BELOW it (*descend* True, the SEQUENCED support
    that walks a melodic cell DOWN the chain -- a fonte, a developing lower voice)."""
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
            root_pl = (
                _pl_for_degree_descending(root_deg, base_degree, ceil=prev_pl)
                if descend else _pl_for_degree(root_deg, base_degree, near=prev_pl)
            )
        pl: int = root_pl + pattern[pat_i % len(pattern)]
        pls.append(pl)
        prev_pl = pl
        pat_i += 1
        rel += d
    return (derived_degrees(base_degree, 0, pls), durs, pls, anchor)


def arpeggio_dovetail_candidates(
    subject: SliceVoice, span: Fraction, window: DurationWindow,
    sub_mix: dict[Fraction, float], token: str, count: int, *,
    chord_at: Callable[[Fraction], tuple[int, Fraction]], start_onset: Fraction,
    lead_oct: int, foll_oct: int, arpeggiate_leader: bool, rep_index: int,
    carrier_patterns: tuple[tuple[int, ...], ...] = _ARPEGGIO_PATTERNS,
) -> tuple[list[tuple[SliceVoice, SliceVoice]], list[tuple[SliceVoice, SliceVoice]]]:
    """Division-of-labour (carrier, support) pairs for a static two-voice episode (finding 0314,
    BWV 779 model): the CARRIER voice arpeggiates the moving grid chord (states each half-bar's
    root+third+fifth) while the SUPPORT voice fills the other seat. *arpeggiate_leader* fixes which
    physical voice carries this bar (the per-bar role EXCHANGE, from bar parity, not the objective);
    *rep_index* rotates the arpeggio shape per repetition, so consecutive reps over the SAME chord
    differ (no carrier `literal_repeat`). The seated pair is (leader_line, follower_line).

    Returns TWO TIERS the caller seats in order (`(primary, fallback)`), because the shared seat
    objective is not development-aware -- offering both supports in one pool lets it pick the wrong one:
      * PRIMARY -- a SEQUENCED SUBJECT-FRAGMENT support (Bob's two-read prescription): the subject's
        head contour re-rooted DESCENDING onto each slot at a SPARSE (quaver/crotchet) rhythm, so the
        lower voice DEVELOPS -- it sequences a fragment of the subject down the chain and breathes
        under the carrier instead of looping a cell. Preferred wherever it seats clean (Bob blind,
        seq-preferred: 8/10 formerly-inert episodes become developing/functional).
      * FALLBACK -- a bare-ROOT support (one re-rooted root per slot, sparse). Where the leaping
        sequence would cross/clash/parallel the carrier, this consonant root still lets the ARPEGGIO
        seat, so the CARRIER states the chord by construction -- instead of the rep dropping to the
        joint path, which does not guarantee chord statement (the family-2 `chord_not_stated`).
    A rep where NEITHER tier seats falls through to the joint path (the additive net), never a degrade
    (L030)."""
    base_degree: int = chord_at(start_onset)[0]
    arp_oct: int = lead_oct if arpeggiate_leader else foll_oct
    supp_oct: int = foll_oct if arpeggiate_leader else lead_oct
    # The sequenced motif is the SUBJECT's head contour (its first pitch-levels, as offsets from the
    # head's opening), re-rooted onto each slot -- a recognizable fragment of the subject, sequenced,
    # not a generic cell. Falls back to a bare root when the subject is too short to have a head.
    subject_pls: list[int] = subject[2]
    head_contour: tuple[int, ...] = tuple(
        p - subject_pls[0] for p in subject_pls[:_HEAD_NOTES]
    ) or (0,)
    primary: list[tuple[SliceVoice, SliceVoice]] = []
    fallback: list[tuple[SliceVoice, SliceVoice]] = []
    for j in range(count):
        # rep_index rotates the arpeggio shape so same-chord consecutive reps take a different
        # broken-triad figure (no carrier literal_repeat); j spreads the variants within a rep.
        pattern: tuple[int, ...] = carrier_patterns[(rep_index + j) % len(carrier_patterns)]  # lawcheck: L028 plain indices selecting a figure shape, not a musical quantity
        arp: SliceVoice = _arpeggio_line(
            arp_oct, span, window, sub_mix, f"{token}|arp{j}",
            chord_at=chord_at, start_onset=start_onset, base_degree=base_degree, pattern=pattern)
        seq: SliceVoice = _arpeggio_line(
            supp_oct, span, window, _SUPPORT_SPARSE_MIX, f"{token}|seq{j}",
            chord_at=chord_at, start_onset=start_onset, base_degree=base_degree,
            pattern=head_contour, descend=True)
        root: SliceVoice = _arpeggio_line(
            supp_oct, span, window, _SUPPORT_SPARSE_MIX, f"{token}|root{j}",
            chord_at=chord_at, start_onset=start_onset, base_degree=base_degree, pattern=(0,))
        primary.append((arp, seq) if arpeggiate_leader else (seq, arp))
        fallback.append((arp, root) if arpeggiate_leader else (root, arp))
    return primary, fallback
