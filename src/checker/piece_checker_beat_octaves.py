"""W4: octaves on consecutive BEATS -- the metric arm D013's note-to-note walk cannot see.

D013 (`piece_checker_parallels`) judges two consecutive COMMON OFFSETS, so one passing note between
two octaves breaks the pair, and it exempts contrary motion by design. An octave on one beat followed
by an octave on the next, with a voice moving between them, is therefore invisible to it at every
seat. This rule samples each voice pair on the metre's BEATS (`theory.metre_beats`, the one beat
model: every quarter of 4/4, every eighth of 3/8, every dotted quarter of 12/8) and reports two
successive beat verticals that are both a perfect octave/unison class while at least one voice
changed pitch -- similar, contrary or oblique, with any notes between. A HELD octave (neither voice
changed pitch, whatever figure it made between the beats) is one sonority and is not a fault. An OPEN
beat (either voice silent) yields no vertical, so it breaks the chain.

ONE predicate, three consumers (L017): the checker walk (`_check_beat_octaves`, a WARNING kind by the
2026-09-18 ruling -- it informs and steers, never gates), the seats that PRICE the class
(`find_pair_beat_octaves`, the sibling of `find_pair_parallels`; its faults keep the default severity
and a seat counts them, never filters them), and T3's census (`analysis.harmony.beat_verticals`),
which reads its motion rule here so the ceiling and the rule cannot drift. Motion is read on PITCH
levels, never degrees: an octave leap is motion.

Spec: docs/Tier4_Specs/fingerprints_w4_octaves.md.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_CLASS, PIECE_OCTAVE_SEMITONES
from common.domain import Note
from theory.metre import beat_length
from theory.metre_beats import beat_onsets_in_range

from checker.piece_checker_applicator import _all_voice_pairs
from checker.piece_checker_faults import PieceFault, VerticalPair
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import _sounding_walk

KIND: str = "beat_octaves"
# How two voices got from one beat vertical to the next (T3's four names).
MOTIONS: tuple[str, ...] = ("held", "oblique", "similar", "contrary")


def motion_name(*, a1: int, b1: int, a2: int, b2: int) -> str:
    """How voice a (a1 -> a2) and voice b (b1 -> b2) moved, in MIDI pitches: `held` when neither
    changed pitch, `oblique` when exactly one did, else `similar` or `contrary` by direction."""
    da: int = a2 - a1
    db: int = b2 - b1
    if da == 0 and db == 0:
        return "held"
    if da == 0 or db == 0:
        return "oblique"
    return "similar" if (da > 0) == (db > 0) else "contrary"


def is_beat_octave_pair(*, a1: int, b1: int, a2: int, b2: int) -> bool:
    """Two beat verticals (a1, b1) -> (a2, b2) are the W4 class: BOTH a perfect octave/unison class
    and at least one voice changed pitch. Direction is not tested -- similar, contrary and oblique
    all count; a held octave does not."""
    return ((a1 - b1) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
            and (a2 - b2) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
            and motion_name(a1=a1, b1=b1, a2=a2, b2=b2) != "held")


def _beat_verticals_for_pair(*, va: int, vb: int, a_notes: list[Note], b_notes: list[Note],
                             metre: tuple[int, int]) -> list[VerticalPair]:
    """The beat-sampled sibling of the applicator's common-offset walk (`_verticals_for_pair`): every
    beat from the earlier first onset to the latest note end -- phased on the piece's bar lines, so a
    fragment starting off the beat is read on the piece's beats, not its own -- one `_sounding_walk`
    per voice over them, and a VerticalPair only where BOTH voices sound. Each list non-empty and
    sorted by onset (the walk's precondition)."""
    start: Fraction = min(a_notes[0].onset, b_notes[0].onset)
    end: Fraction = max(n.onset + n.duration for n in a_notes + b_notes)
    beats: list[Fraction] = beat_onsets_in_range(start=start, end=end, metre=metre)
    a_sound: list[Note | None] = _sounding_walk(vnotes=a_notes, positions=beats)
    b_sound: list[Note | None] = _sounding_walk(vnotes=b_notes, positions=beats)
    return [VerticalPair(va=va, vb=vb, t=t, na=na, nb=nb)
            for t, na, nb in zip(beats, a_sound, b_sound) if na is not None and nb is not None]


def _pair_beat_octaves(verticals: list[VerticalPair], *, beat: Fraction) -> list[PieceFault]:
    """The W4 class over one pair's beat verticals: two verticals exactly ONE beat apart (an open
    beat between them leaves a gap, and breaks the chain) that satisfy `is_beat_octave_pair`."""
    faults: list[PieceFault] = []
    for prev, cur in zip(verticals, verticals[1:]):
        pitches: dict[str, int] = {"a1": prev.na.pitch, "b1": prev.nb.pitch,
                                   "a2": cur.na.pitch, "b2": cur.nb.pitch}
        if cur.t - prev.t != beat or not is_beat_octave_pair(**pitches):
            continue
        faults.append(PieceFault(
            kind=KIND, onset=cur.t, voices=(cur.va, cur.vb),
            detail=(f"beat octaves ({motion_name(**pitches)}): "
                    f"{midi(prev.na.pitch, prev.nb.pitch)} -> {midi(cur.na.pitch, cur.nb.pitch)}")))
    return faults


def find_pair_beat_octaves(a_notes: list[Note], b_notes: list[Note], *, metre: tuple[int, int],
                           va: int = 0, vb: int = 1) -> list[PieceFault]:
    """The realised-pitch beat-octave detector over two monophonic voices (any onset order, onsets
    absolute from the piece's bar-1 downbeat) -- the SINGLE authority the checker walk and the seats
    share, as `find_pair_parallels` is D013's. Needs the metre: there is no default (L021). A voice
    with no notes has no beat to sound on, so the pair has no beat octave -- the truth, not a
    fallback. Faults keep the default severity; a seat counts them."""
    if not a_notes or not b_notes:
        return []
    assert all(n.duration > 0 for n in a_notes + b_notes), (
        "find_pair_beat_octaves: a note with no duration sounds on no beat -- fix the producer "
        "(D008), the detector does not repair it")
    verticals: list[VerticalPair] = _beat_verticals_for_pair(
        va=va, vb=vb, a_notes=sorted(a_notes, key=lambda n: n.onset),
        b_notes=sorted(b_notes, key=lambda n: n.onset), metre=metre)
    return _pair_beat_octaves(verticals, beat=beat_length(metre=metre))


def _check_beat_octaves(by_voice: dict[int, list[Note]], *, metre: tuple[int, int]) -> list[PieceFault]:
    """Every unordered voice pair once, higher voice first (the applicator's `_all_voice_pairs`),
    through `find_pair_beat_octaves` -- so the checker and the seats read one authority."""
    faults: list[PieceFault] = []
    for va, vb in _all_voice_pairs(sorted(by_voice)):
        faults.extend(find_pair_beat_octaves(by_voice[va], by_voice[vb], metre=metre, va=va, vb=vb))
    return faults
