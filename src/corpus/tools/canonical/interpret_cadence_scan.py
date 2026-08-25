"""Flicker-immune arrival scan for cadence detection (Tier 2, T4). Pure + deterministic.

Ported from the retired `analysis/interpret/cadence_scan.py`, re-keyed voice -> STREAM and
reading `DecoNote` plus the T3 local degree, so it no longer needs a row type of its own: the
old `Note` dataclass existed to carry the join of tNote + tNoteDeco + tNoteRole, and
`decorate_read.DecoNote` already carries all of it but the local degree, which arrives as a
side map.

Works from scale degrees computed upstream: the HOME-key degree (Tier-1 `tNoteDeco.degree`) for
the final cadence, the LOCAL-key degree (T3 `tNoteRole.local_degree`) for interior ones. The
final arrival anchors on the last tonic bass note in the closing region (an ornamented or elided
final still cadences home).

INTERIOR ARRIVALS ARE THE UNION OF TWO SIGNALS (#0326):

  * the ARREST arm -- a strong-beat bass note that lengthens past a rhythmic repose. This is
    where a sectional or homophonic texture reposes, and it catches the arrest-marked interior
    cadences richly (the 96-prelude slice states 338 of them).
  * the ELIDED arm -- an authentic cadence with NO repose, recognised by voice-leading instead:
    the soprano resolves to the local tonic by step over a strong beat while the bass moves
    local 5 -> 1 across it, the bass tonic allowed to fall a beat late (the elision itself).
    In a two-part invention the running sixteenths spin straight through the midpoint cadence --
    the subject re-enters ON the cadential downbeat -- so no note lengthens and the arrest arm
    is structurally blind to it. The arrest is one SUFFICIENT signal, not the NECESSARY gate.

The elided arm emits the PAC inputs (bass 5 -> 1, soprano on 1); `interpret_cadence.classify`
names it. It is deliberately PAC-only: the cadential soprano step (2->1 / 7->1) that discriminates
a real elided close from a passing tonic arrival lands the soprano ON degree 1, so an imperfect
close (soprano on 3/5) is left to the arrest arm rather than admitted here, where without a repose
it would flood a figuration texture. The signal is mode-agnostic: in a major key the leading tone
is diatonic and adds nothing (#0326), so the discriminator leans on the stepwise soprano close and
the bass 5 -> 1, not on a raised leading tone.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_read import DecoNote

_STRONG = 0.75
# arrival note >= 5x the median duration = a genuine agogic repose. Calibrated on the corpus:
# at 1.5x a running 16th texture floods ~14 false "cadences"/movement; 5x isolates the real
# reposes (~1.1 interior cadences/movement, D017's "interior cadences are rare"), and >=8x adds
# nothing -- the true reposes are already caught.
_ARREST = 5.0
# the closing tonic sits within the last N bass notes. Anchoring on OFFSET order rather than on
# the bar makes the final cadence robust for a movement whose bars are absent.
_FINAL_REGION = 8
# a quarter-note (offsets are whole-note fractions, so a quarter is 0.25 in any metre) -- the
# ELISION tolerance for the elided arm: how late the bass tonic may lag the soprano's downbeat,
# and how far back the cadential soprano step (2->1 / 7->1) is read into that downbeat.
_ELIDE_WINDOW = 0.25
_EPS = 1e-9


@dataclass(frozen=True)
class Arrival:
    approach_deg: int | None
    arrival_deg: int | None
    soprano_deg: int | None
    bar: int | None
    onset: float


def median_duration(notes: list[DecoNote]) -> float:
    """Median sounding length, over the notes whose length the corpus does not doubt.

    The arrest test compares one note's length against this median, so a median computed from
    inter-onset truncations would be pulled short and would let ordinary notes read as reposes.
    Falls back to every note only when the movement has no undoubted length at all.
    """
    trusted = sorted(n.duration for n in notes if n.duration_doubt == 0)
    durs = trusted or sorted(n.duration for n in notes)
    return durs[len(durs) // 2] if durs else 0.0


def final_arrival(notes: list[DecoNote], bass: str | None) -> Arrival | None:
    """The home-key final cadence arrival: the last tonic bass note within the closing region,
    else the last bass note. Degrees vs the HOME key; anchored on offset order."""
    bnotes = [n for n in notes if n.actuator == bass]
    if not bnotes:
        return None
    tonic = [n for n in bnotes[-_FINAL_REGION:] if n.degree == 1]
    arrival = tonic[-1] if tonic else bnotes[-1]
    i = bnotes.index(arrival)
    approach = bnotes[i - 1] if i >= 1 else None
    return Arrival(approach.degree if approach else None, arrival.degree,
                   _top_degree(notes, arrival.offset, None), arrival.bar, arrival.offset)


def interior_arrivals(notes: list[DecoNote], bass: str | None, med: float,
                      final_onset: float,
                      local: dict[int, int | None]) -> list[Arrival]:
    """Interior cadence arrivals before the final cadence, in onset order. Degrees vs the LOCAL
    key -- an interior cadence confirms the key area it lands in. The union of the arrest arm and
    the elided arm (module docstring); an elided arrival is dropped where an arrest already sits
    at the same onset, so an arrest-marked cadence is never double-counted.
    """
    arrests = _arrest_arrivals(notes, bass, med, final_onset, local)
    seen = {round(a.onset, 6) for a in arrests}
    elided = [a for a in _elided_arrivals(notes, bass, final_onset, local)
              if round(a.onset, 6) not in seen]
    return sorted(arrests + elided, key=lambda a: a.onset)


def _arrest_arrivals(notes: list[DecoNote], bass: str | None, med: float,
                     final_onset: float, local: dict[int, int | None]) -> list[Arrival]:
    """Strong-beat bass arrests before the final cadence -- where alone a running texture reposes.

    A note with no `beat_strength` (its movement's metre refused) can never be a strong-beat
    arrival, so a metre-less movement yields no interior cadences rather than arbitrary ones.
    """
    bnotes = [n for n in notes if n.actuator == bass]
    out: list[Arrival] = []
    for i, n in enumerate(bnotes):
        if n.offset >= final_onset - _EPS:
            break
        if n.beat_strength is None or n.beat_strength < _STRONG:
            continue
        if n.duration_doubt == 1 or n.duration < _ARREST * med:
            continue
        approach = bnotes[i - 1] if i >= 1 else None
        out.append(Arrival(local.get(approach.note_id) if approach else None,
                           local.get(n.note_id),
                           _top_degree(notes, n.offset, local), n.bar, n.offset))
    return out


def _elided_arrivals(notes: list[DecoNote], bass: str | None, final_onset: float,
                     local: dict[int, int | None]) -> list[Arrival]:
    """Elided authentic cadences: a strong metric beat where the soprano resolves to the local
    tonic BY STEP while the bass moves local 5 -> 1 across it, with no rhythmic arrest. Anchored on
    the metric beat (where the soprano arrives), degrees vs the LOCAL key. Emits the PAC inputs.

    A movement whose metre the corpus refused has no `beat_strength`, hence no strong beat to
    anchor on, hence no elided arrivals -- the same withholding the arrest arm makes.
    """
    bnotes = [n for n in notes if n.actuator == bass]
    anchors: dict[float, int | None] = {}
    for n in notes:
        if (n.beat_strength is not None and n.beat_strength >= _STRONG
                and n.offset < final_onset - _EPS):
            anchors.setdefault(n.offset, n.bar)
    out: list[Arrival] = []
    for onset in sorted(anchors):
        if _top_degree(notes, onset, local) != 1:
            continue
        if not _soprano_steps_to_tonic(notes, onset, local):
            continue
        tonic = _bass_tonic_across(bnotes, onset, local)
        if tonic is None:
            continue
        i, _ = tonic
        approach = bnotes[i - 1] if i >= 1 else None
        if (local.get(approach.note_id) if approach else None) != 5:
            continue
        out.append(Arrival(5, 1, 1, anchors[onset], onset))
    return out


def _soprano_steps_to_tonic(notes: list[DecoNote], onset: float,
                            local: dict[int, int | None]) -> bool:
    """Does the top line reach the local tonic by a cadential step (2 -> 1 or 7 -> 1) landing on
    ``onset``? Read over the top-of-texture degree at each distinct onset in the window before the
    beat -- a passing tonic the soprano merely sits on is not a cadential close."""
    offs = sorted({n.offset for n in notes
                   if onset - _ELIDE_WINDOW - _EPS <= n.offset <= onset + _EPS})
    degs = [_top_degree(notes, o, local) for o in offs]
    return any(degs[k] in (2, 7) and degs[k + 1] == 1 for k in range(len(degs) - 1))


def _bass_tonic_across(bnotes: list[DecoNote], onset: float,
                       local: dict[int, int | None]) -> tuple[int, DecoNote] | None:
    """The first bass note on the local tonic at or just after the beat (within the elision
    window) -- the bass resolution of an elided close, which may lag the soprano's downbeat."""
    for i, n in enumerate(bnotes):
        if onset - _EPS <= n.offset <= onset + _ELIDE_WINDOW + _EPS and local.get(n.note_id) == 1:
            return i, n
    return None


def _top_degree(notes: list[DecoNote], offset: float,
                local: dict[int, int | None] | None) -> int | None:
    """The scale degree of the highest note sounding at ``offset`` -- home-key when ``local``
    is None, otherwise the local-key degree from the T3 map."""
    at = [n for n in notes if abs(n.offset - offset) < _EPS]
    if not at:
        return None
    top = max(at, key=lambda n: n.midi)
    return top.degree if local is None else local.get(top.note_id)
