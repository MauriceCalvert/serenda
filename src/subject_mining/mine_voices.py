"""Isolate the exposition voices from a 2-voice imitative .note (subject_mining).

The leader states the subject alone until the follower enters at *entry*; the
invertible pair is the follower's ANSWER against the leader's counter-material
(the COUNTERSUBJECT) over the window [entry, 2*entry). Onsets/durations are in
whole-note units.
"""

from fractions import Fraction

# (onset, duration, midi)
MinedNote = tuple[Fraction, Fraction, int]


def _track_notes(rows: list[dict[str, str]], track: str) -> list[MinedNote]:
    """One voice's notes, onset-sorted, in whole-note units."""
    out: list[MinedNote] = []
    for r in rows:
        if r["track"] != track:
            continue
        out.append((
            Fraction(r["offset"]).limit_denominator(192),
            max(Fraction(1, 192), Fraction(r["duration"]).limit_denominator(192)),
            int(r["midi"]),
        ))
    return sorted(out)


def exposition_voices(
    rows: list[dict[str, str]],
) -> tuple[list[MinedNote], list[MinedNote], list[MinedNote], Fraction] | None:
    """Return (subject, answer, countersubject, entry), or None when *rows* is
    not a clean 2-voice exposition. subject = the leader before *entry*;
    answer/countersubject = the follower/leader over [entry, 2*entry)."""
    tracks: list[str] = sorted({r["track"] for r in rows})
    if len(tracks) != 2:
        return None
    first: dict[str, float] = {
        t: min(float(r["offset"]) for r in rows if r["track"] == t) for t in tracks
    }
    lead: str = min(tracks, key=lambda t: first[t])
    foll: str = next(t for t in tracks if t != lead)
    entry: Fraction = Fraction(first[foll]).limit_denominator(192)
    if entry <= 0:
        return None  # both voices start together: not a fugal exposition
    leader: list[MinedNote] = _track_notes(rows, lead)
    follower: list[MinedNote] = _track_notes(rows, foll)
    subject: list[MinedNote] = [n for n in leader if n[0] < entry]
    counter: list[MinedNote] = [n for n in leader if entry <= n[0] < entry + entry]
    answer: list[MinedNote] = [n for n in follower if entry <= n[0] < entry + entry]
    return subject, answer, counter, entry
