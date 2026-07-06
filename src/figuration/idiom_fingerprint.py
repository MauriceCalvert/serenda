"""Idiom-fingerprint checkers for the figuration Form (genre_taxonomy.md Phase 2).

A falsifiable acceptance check that a rendered figuration span actually bears the
surface signature of the Idiom it was composed for -- so a wiring slip that
rendered one idiom where another was asked is caught, not silently shipped. The
signature lives in a voice's adjacent melodic intervals:

  * broken_chord (arpeggio): the FIGURE (voice 0) traces chord tones -- almost no
    semitone steps, a large majority of chord-tone LEAPS (>= a third).
  * chromatic: the figure is full of chromatic lower neighbours -- a high
    proportion of exact-semitone steps.
  * scalar (passaggi): the figure is a diatonic scale run -- overwhelmingly
    stepwise (1-2 semitone intervals), few leaps.
  * walking_bass: the featured line is the BASS (voice 1) -- a stepwise walk, few
    leaps; the upper voice merely holds chord tones.

Falsifiability (CLAUDE.md): idiom_fingerprint_test feeds each render to the OTHER
idioms' checkers and asserts rejection. A checker that passed everything would be
inert. This is a diagnostic/acceptance validator, not a hard pipeline gate -- the
idiom is chosen up front; the fingerprint confirms the renderer honoured it.
"""

from collections import defaultdict

from common.domain import Note

# A span needs at least this many intervals in the read voice for the fraction to
# be stable (a two-note span is not a fingerprint). Below it, the checker abstains.
_MIN_INTERVALS: int = 8

# broken_chord: chord-tone arpeggiation -- semitone steps rare, leaps dominate.
_ARPEGGIO_MAX_SEMITONE_FRAC: float = 0.15
_ARPEGGIO_MIN_LEAP_FRAC: float = 0.50
# chromatic: chromatic lower neighbours -- many exact-semitone steps.
_CHROMATIC_MIN_SEMITONE_FRAC: float = 0.20
# scalar / walking_bass: stepwise motion -- a majority of 1-2 semitone steps, few
# leaps. (Read on voice 0 for scalar's figure, voice 1 for the walking bass.)
_STEP_MIN_FRAC: float = 0.55
_STEP_MAX_LEAP_FRAC: float = 0.30


def _voice_interval_fractions(
    notes: list[Note], voice: int,
) -> tuple[float, float, float, int]:
    """(semitone_frac, step_frac, leap_frac, count) of a voice's adjacent melodic
    intervals. semitone = exactly 1 st; step = 1-2 st (a diatonic step); leap =
    >= 3 st (a third or wider)."""
    by_voice: dict[int, list[Note]] = defaultdict(list)
    for n in notes:
        by_voice[n.voice].append(n)
    line: list[Note] = sorted(by_voice.get(voice, []), key=lambda n: n.onset)
    pitches: list[int] = [int(n.pitch) for n in line]
    intervals: list[int] = [
        abs(pitches[i + 1] - pitches[i]) for i in range(len(pitches) - 1)
    ]
    if not intervals:
        return 0.0, 0.0, 0.0, 0
    n: int = len(intervals)
    semitone: float = sum(1 for x in intervals if x == 1) / n
    step: float = sum(1 for x in intervals if 1 <= x <= 2) / n
    leap: float = sum(1 for x in intervals if x >= 3) / n
    return semitone, step, leap, n


def idiom_fingerprint_faults(*, notes: list[Note], idiom: str) -> list[str]:
    """Faults if ``notes`` do not bear ``idiom``'s surface signature. Empty means
    it matches (or the idiom carries no fingerprint, or the span is too short).
    Only the four built figure idioms are fingerprinted; others abstain."""
    if idiom == "broken_chord":
        return _bounded(notes, 0, "broken_chord", _arpeggio_faults)
    if idiom == "chromatic":
        return _bounded(notes, 0, "chromatic", _chromatic_faults)
    if idiom == "scalar":
        return _bounded(notes, 0, "scalar", _step_faults)
    if idiom == "walking_bass":
        return _bounded(notes, 1, "walking_bass", _step_faults)
    return []


def _bounded(notes: list[Note], voice: int, label: str, check) -> list[str]:
    semitone, step, leap, count = _voice_interval_fractions(notes, voice)
    if count < _MIN_INTERVALS:
        return []
    return check(label=label, semitone=semitone, step=step, leap=leap)


def _arpeggio_faults(*, label: str, semitone: float, step: float, leap: float) -> list[str]:
    faults: list[str] = []
    if semitone > _ARPEGGIO_MAX_SEMITONE_FRAC:
        faults.append(
            f"{label} fingerprint: semitone-step fraction {semitone:.3f} exceeds "
            f"{_ARPEGGIO_MAX_SEMITONE_FRAC} -- reads as chromatic, not arpeggiated")
    if leap < _ARPEGGIO_MIN_LEAP_FRAC:
        faults.append(
            f"{label} fingerprint: chord-tone-leap fraction {leap:.3f} is below "
            f"{_ARPEGGIO_MIN_LEAP_FRAC} -- the figure does not arpeggiate")
    return faults


def _chromatic_faults(*, label: str, semitone: float, step: float, leap: float) -> list[str]:
    if semitone < _CHROMATIC_MIN_SEMITONE_FRAC:
        return [
            f"{label} fingerprint: semitone-step fraction {semitone:.3f} is below "
            f"{_CHROMATIC_MIN_SEMITONE_FRAC} -- no chromatic neighbours, reads as a "
            f"plain arpeggio"]
    return []


def _step_faults(*, label: str, semitone: float, step: float, leap: float) -> list[str]:
    faults: list[str] = []
    if step < _STEP_MIN_FRAC:
        faults.append(
            f"{label} fingerprint: diatonic-step fraction {step:.3f} is below "
            f"{_STEP_MIN_FRAC} -- the line is not a stepwise run/walk")
    if leap > _STEP_MAX_LEAP_FRAC:
        faults.append(
            f"{label} fingerprint: leap fraction {leap:.3f} exceeds "
            f"{_STEP_MAX_LEAP_FRAC} -- too many leaps for a stepwise run/walk")
    return faults
