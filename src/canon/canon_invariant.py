"""THE canon invariant: voice 2 IS voice 1 shifted by the lock, everywhere.

The falsifiable statement finding #0136 asks for. It is a BIJECTION, not a
sample: every dux note must have exactly one comes note a `distance` later and an
`interval` away with the same duration, and every comes note must be one of those
-- so a comes that deviates by a single note fails in both directions at once (a
missing derivation and an underived sound). Onsets and durations are exact
Fractions, so the comparison is exact; no tolerance is admitted, because a canon
that is nearly strict is not a canon.

Degree and local_key are deliberately NOT compared: they are frame labels the
speller reads, not the sounded identity of the imitation.
"""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note
from common.domain_canon import CanonLock, CanonSpec
from canon.canon_image import images
from canon.canon_schedule import SpanSlot, key_at as schedule_key_at
from canon.canon_solution import CanonSolution


_DUX_VOICE: int = 0
_COMES_VOICE: int = 1


@dataclass(frozen=True)
class CanonBreach:
    """One place the derived voice is not the model shifted by the lock."""

    onset: Fraction
    detail: str


def _sounds(notes: list[Note], voice: int, *, before: Fraction | None) -> Counter:
    return Counter(
        (n.onset, n.pitch, n.duration) for n in notes
        if n.voice == voice and (before is None or n.onset < before)
    )


def canon_breaches(
    *, notes: list[Note], lock: CanonLock, bar_length: Fraction,
    body_end: Fraction | None = None,
) -> list[CanonBreach]:
    """Every breach of the dux/comes lock in *notes*; empty iff the canon is strict.

    The bijection covers the STRICT BODY only. *body_end* is the onset at which the
    body stops (`(total_bars - CODA_BARS) * bar_length`): notes at or after it -- in
    EITHER voice -- are the free cadential coda (canon_line._build_coda), which is
    deliberately NOT derived, so they are excluded from both sides of the bijection.
    Omit *body_end* (None) to check the whole piece, the right thing for a canon with
    no coda."""
    shift: Fraction = lock.distance_bars * bar_length
    dux: Counter = _sounds(notes, _DUX_VOICE, before=body_end)
    comes: Counter = _sounds(notes, _COMES_VOICE, before=body_end)
    assert dux and comes, (
        f"a canon needs both voices sounding: voice {_DUX_VOICE} has {sum(dux.values())} "
        f"notes, voice {_COMES_VOICE} has {sum(comes.values())}"
    )
    derived: Counter = Counter({
        (onset + shift, pitch + lock.interval_semitones, duration): count
        for (onset, pitch, duration), count in dux.items()
    })
    breaches: list[CanonBreach] = []
    for sound, count in (derived - comes).items():
        breaches.extend([CanonBreach(
            onset=sound[0],
            detail=(
                f"the comes never states pitch {sound[1]} for {sound[2]} at "
                f"{sound[0]}, which the dux sang at {sound[0] - shift} "
                f"(distance {lock.distance_bars} bars, interval "
                f"{lock.interval_semitones} semitones)"
            ),
        )] * count)
    for sound, count in (comes - derived).items():
        breaches.extend([CanonBreach(
            onset=sound[0],
            detail=(
                f"the comes sounds pitch {sound[1]} for {sound[2]} at {sound[0]}, "
                f"which the dux never sang at {sound[0] - shift}"
            ),
        )] * count)
    breaches.sort(key=lambda b: (b.onset, b.detail))
    return breaches


def _diff(*, derived: Counter, actual: Counter, voice: int) -> list[CanonBreach]:
    """The two-sided multiset difference as breaches: a derived sound the voice never
    states, and a stated sound the derivation never produces."""
    out: list[CanonBreach] = []
    for sound, count in (derived - actual).items():
        out.extend([CanonBreach(onset=sound[0], detail=(
            f"voice {voice} never states pitch {sound[1]} for {sound[2]} at {sound[0]}, "
            f"which its map derives from the generator"))] * count)
    for sound, count in (actual - derived).items():
        out.extend([CanonBreach(onset=sound[0], detail=(
            f"voice {voice} sounds pitch {sound[1]} for {sound[2]} at {sound[0]}, which "
            f"its map does not derive"))] * count)
    return out


def derivation_breaches(
    *, notes: list[Note], solution: CanonSolution, spec: CanonSpec, key: str,
    bar_length: Fraction, body_end: Fraction | None,
    spans: tuple[SpanSlot, ...] | None = None,
) -> list[CanonBreach]:
    """The GENERAL derivation invariant (design section 9): for every image voice, the
    multiset of sounds re-derived from the solution's generator line under the voice's map
    (`canon_image.images`, the independent L025 path) equals the multiset of that voice's
    notes over the strict body. A cantus voice is an image of a cantus-material generator
    (identity map), so it re-derives the same way; a free voice is exempt (gate-checked,
    not derived). Exact Fractions, no tolerance. `bar_length` is reserved for the
    periodic/spiral wrap copies built at Stage 6. `spans` re-derives each note in its journey
    station's local key (design section 11.3) -- the LOUD safety net, a mismatched re-key fails on
    every compose so a wrong seam cannot ship; None (or a single span) is the single home key.
    Empty iff the canon is strict."""
    key_at = None if spans is None else (lambda o: schedule_key_at(spans=spans, onset=o))
    breaches: list[CanonBreach] = []
    for v in spec.voices:
        if v.kind == "free":
            continue
        gen = solution.generators[v.source]
        derived = Counter(
            (p.onset, p.pitch, p.duration) for p in images(
                line=gen, key=key, seat_octave=solution.seats[v.voice], m=v.map,
                voice=v.voice, span=gen.total, role=v.source, body_end=body_end, key_at=key_at))
        actual = _sounds(notes, v.voice, before=body_end)
        breaches.extend(_diff(derived=derived, actual=actual, voice=v.voice))
    breaches.sort(key=lambda b: (b.onset, b.detail))
    return breaches
