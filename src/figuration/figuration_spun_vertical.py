"""What the spun figure and its second voice make VERTICALLY: which figure note is
sounding, how consonant the interval is, and the D013 veto both second voices consult.

Split out of figuration_spun_cell (M008). The held support (figuration_spun_support),
the moving peer (figuration_spun_peer) and the suspension support
(figuration_spun_suspension) each choose their next pitch differently -- that is the
one axis the textures differ on -- but they all judge a candidate the SAME way: read
the figure note sounding under it, rank the interval, then refuse anything that adds a
parallel perfect. That shared judgement is this module, so the three textures cannot
drift into three readings of one law (L017: ONE parallel authority, the checker's own
find_pair_parallels, never a hand-rolled attack-sampled copy -- the leak of #0163).

Determinism (A005): pure functions of the notes handed in; no RNG.
"""

from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from common.domain import Note
from figuration._skeleton import PosMidi
from figuration.figuration_spun_cell import RawNote

# The two-voice pair the peer's parallel veto checks: the figure and the peer. Any distinct pair of
# indices works (find_pair_parallels reads pitches from the two lists, not the Note.voice field);
# these name the pair for the shared D013 authority.
_FIG_V: int = 0
_PEER_V: int = 1

# The imperfect CONSONANCES (a third or sixth, any octave): the consonant intervals that
# are not perfect. The support forms one of these against the figure -- a true third/sixth,
# never merely "not a fifth" (which would admit the dissonant tritone/second/seventh and
# leave a strong-beat clash the grid speller then mis-raises).
_IMPERFECT_CONSONANCES: frozenset[int] = (
    PIECE_CONSONANT_SEMITONE_CLASSES - PIECE_PERFECT_SEMITONE_CLASSES
)


def _fig_sounding(*, fig_notes: list[RawNote], onset: Fraction) -> int:
    """The figure MIDI sounding at *onset* -- the last figure note attacking no later
    (the bar opens on its first note, so a strong beat always has one)."""
    cur: int = fig_notes[0][2]
    for o, _d, m, _g in fig_notes:
        if o > onset:
            break
        cur = m
    return cur


def _consonance_rank(interval: int) -> int:
    """0 for an imperfect consonance (a third/sixth), 1 for a perfect one (octave/fifth),
    2 for a dissonance (tritone/second/seventh) -- the support's preference order."""
    ic: int = abs(interval) % 12
    if ic in _IMPERFECT_CONSONANCES:
        return 0
    return 1 if ic in PIECE_PERFECT_SEMITONE_CLASSES else 2


def _first_parallel_free(
    *, ranked: list[int], onset: Fraction, dur: Fraction, prev_notes: list[RawNote],
    fig_objs: list[Note], pos_midi: PosMidi, seed_objs: tuple[Note, ...] = (),
) -> int:
    """The first ranked peer position whose realised (SUSTAINED) note adds no D013 parallel against
    the figure. The check is the checker's OWN authority (find_pair_parallels), which walks EVERY
    common offset -- including the intervening 16ths where the peer sustains over the moving figure
    -- so no parallel the checker would flag can slip through (the leak the hand-rolled attack-
    sampled veto could not see). Falls back to the best-ranked position if every candidate parallels
    (rare; the checker then logs it and generation continues, D012/D015).

    ``seed_objs`` is the PREVIOUS bar's (or span's) closing second-voice notes, and *fig_objs* is
    seeded with the matching figure tail by the caller, so the detector is shown the vertical pair
    that STRADDLES the boundary (finding 0177). Empty (the default) is the old within-bar reading."""
    prev_objs: list[Note] = list(seed_objs) + [
        Note(pitch=m, onset=o, duration=d, voice=_PEER_V, degree=0) for o, d, m, _g in prev_notes]
    base: int = len(find_pair_parallels(fig_objs, prev_objs, _FIG_V, _PEER_V))
    for pos in ranked:
        cand = Note(pitch=pos_midi(pos), onset=onset, duration=dur, voice=_PEER_V, degree=0)
        if len(find_pair_parallels(fig_objs, prev_objs + [cand], _FIG_V, _PEER_V)) <= base:
            return pos
    return ranked[0]
