# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Pure extraction of the BASS under an opening subject (no I/O).

Split from subject_extract (M008) at its natural seam: the bass is the dual of
`subject_extract.top_line`, but read from a single track rather than a cross-texture
envelope, so it is a small module of its own driven by the same build_subjects filesystem
driver.
"""

from fractions import Fraction

from corpus.tools.subject_extract import Note, ParsedNote


def _median_pitch(midis: list[int]) -> int:
    return sorted(midis)[len(midis) // 2]


def bass_track(notes: list[ParsedNote], subject_bars: frozenset[int]) -> list[Note]:
    """The BASS under the subject: the lowest-register track's line over the subject's bars.

    The bass is a distinct low PART, not a cross-texture envelope: a soprano-only attack (the
    bass sustaining, or resting) must not pull a high note into the bass, so -- unlike
    `top_line` -- the bass is read from ONE track, the one whose median pitch is lowest.
    Within it, an onset's lowest note wins (a bass-track chord collapses to its bottom). Empty
    when the source is single-track (no distinct bass part) -- the subject is then soprano-only.
    """
    by_track: dict[str, list[int]] = {}
    for _off, midi, _dur, _bar, track in notes:
        by_track.setdefault(track, []).append(midi)
    if len(by_track) < 2:
        return []
    bass = min(by_track, key=lambda t: _median_pitch(by_track[t]))
    by_onset: dict[Fraction, tuple[int, Fraction, int]] = {}
    for off, midi, dur, bar, track in notes:
        if track != bass or bar not in subject_bars:
            continue
        if off not in by_onset or midi < by_onset[off][0]:
            by_onset[off] = (midi, dur, bar)
    return [(off, by_onset[off][0], by_onset[off][1], by_onset[off][2]) for off in sorted(by_onset)]
