# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The N-voice (three-or-more) retrieved-final draw (split from cadence_retrieval for M008).

A three-or-more-voice close takes the true per-actuator VOICES of a final with at least that many
MONOPHONIC voices and reduces Bach's richer four- and five-part closes to the essential N by
register -- soprano, bass, and the inner voice(s) nearest the middle -- coherent lines that fit a
consort, where a strata reduction jumps between voices. It requires a FULL, rooted close: the bass
resolves to the tonic, every voice is still sounding there, and together they root a tonic triad.

The shared low-level filters (`vocabulary`, `_voices_frac`, `_composable_on_grid`, `_lines_fit`,
`_lands`) live in `cadence_retrieval`, and the tonic triad in `finals_clausula`; `draw_retrieved_final`
reaches this walk through the close's line-source row (`cadence_line_sources`, S1.0 C15: the actuator
voices, at three and four lines), imported at function level so this module can read those helpers
without a cycle. The landing frame's AUTHENTIC FRAME gate is not asked here: these lines keep Bach's
inner voices, whose loss is what that gate guards against.
"""
from collections.abc import Iterator
from fractions import Fraction
from functools import lru_cache

from common.constants import (
    CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES,
    CADENCE_RETRIEVAL_MIN_DISTINCTNESS,
)
from common.domain import RetrievedFinal
from playability.playability_reach_model import InstrumentReach

from cadence.finals_clausula import tonic_triad_pcs
from cadence.finals_surface import closes_a_matching_body, keeps_running
from cadence.cadence_retrieval import (
    _no_unwarranted_chromatic,
    _composable_on_grid,
    _lands,
    _sounds_through,
    vocabulary,
    _lines_fit,
    _voices_frac,
    seatable_in,
)


def _line_median(line: tuple) -> int:
    """The median pitch of a voice line -- its register position."""
    pitches: list[int] = sorted(m for _o, _d, m in line)
    return pitches[len(pitches) // 2]


def _strictly_monophonic(lines: tuple) -> bool:
    """True iff every voice line is one note at a time -- no overlap and no co-onset. An actuator is
    ONE producer of sound, but a keyboard/organ actuator (a hand, a manual) plays several notes at
    once, so its 'voice' is polyphonic and cannot ride a single monophonic consort instrument (the
    .note writer's D008 rule). This keeps only finals whose voices are truly monophonic -- the
    sinfonias and trio textures -- and passes over the keyboard reductions."""
    for line in lines:
        ordered = sorted(line, key=lambda n: n[0])
        for (o0, d0, _m0), (o1, _d1, _m1) in zip(ordered, ordered[1:]):
            if o1 < o0 + d0:   # overlap (a co-onset has o1 == o0 < o0 + d0)
                return False
    return True


def _monophonic_voices(entry: dict) -> list:
    """The entry's per-actuator voices that are strictly monophonic (one note at a time), top ->
    bottom. A keyboard/organ actuator plays several notes at once, so its 'voice' is dropped -- only
    real single-line parts (a trio, a four-part vocal texture) can ride a monophonic consort."""
    return [v for v in _voices_frac(entry) if _strictly_monophonic((v,))]


def _reduce_to_n_voices(mono: list, n: int) -> tuple:
    """Keep the essential ``n`` voices of a richer close, by register role: the SOPRANO (top) and
    the BASS (bottom) always, and the inner voice(s) NEAREST the evenly-spaced middle band(s). The
    kept voices are real Bach lines (coherent, monophonic), so this admits Bach's four- and
    five-part cadences reduced to three, where the strata reduction jumped between voices."""
    assert len(mono) >= n, f"cannot keep {n} voices of a {len(mono)}-voice close"
    if len(mono) == n:
        return tuple(mono)
    top: tuple = mono[0]
    bass: tuple = mono[-1]
    inners: list = list(mono[1:-1])
    top_med: int = _line_median(top)
    bass_med: int = _line_median(bass)
    chosen: list = []
    for k in range(1, n - 1):
        target: float = top_med + k * (bass_med - top_med) / (n - 1)
        best: tuple = min(inners, key=lambda v: abs(_line_median(v) - target))
        chosen.append(best)
        inners.remove(best)
    middle: list = sorted(chosen, key=lambda v: -_line_median(v))  # top -> bottom
    return (top, *middle, bass)


def _closes_rooted_triad(lines: tuple, *, mode: str, tonic_pc: int) -> bool:
    """A real, FULL authentic resolution: the bass lands on the tonic, EVERY voice is still sounding
    at that resolution, and together they root a tonic triad.

    Anchored on the BASS voice's own last note (not the globally-latest onset): a movement whose bass
    has already dropped out is not a usable close -- the 'bass fell silent, no V->i' junk the raw
    closing-window harvest lets through. Requiring every voice to be sounding there keeps only the
    FULL closes (all parts holding the final chord) and rejects the ones where an upper voice
    resolved early and rests -- a thin close that reads as the melody vanishing (operator ruling)."""
    bass: tuple = lines[-1]
    bass_onset, _bass_dur, bass_midi = bass[-1]
    if bass_midi % 12 != tonic_pc % 12:                # lawcheck: L028 the bass resolves to the tonic
        return False
    sounding: list[int] = []
    for line in lines:
        note: int | None = next(
            (m for onset, dur, m in line if onset <= bass_onset < onset + dur), None)
        if note is None:
            return False                               # a voice is silent at the close -- not full
        sounding.append(note)
    if min(sounding) % 12 != tonic_pc % 12:            # lawcheck: L028 the bass is the lowest, rooted
        return False
    triad: frozenset[int] = tonic_triad_pcs(mode)
    return all((m - tonic_pc) % 12 in triad for m in sounding)  # lawcheck: L028 pc relative to tonic


def _sounds_a_third(lines: tuple, *, mode: str, tonic_pc: int) -> bool:
    """True when the resolution actually SOUNDS the triad's third -- not three doublings of the root.

    `_closes_rooted_triad` admits a close where every voice's final pitch class is *a* triad member,
    so an all-root `[0, 0, 0]` passes as a "full rooted triad" and a three-voice piece ends on bare
    octaves. An isolated perceptual read caught exactly that on both C-major sinfonia anchors:
    "bare octaves (C-C-C) with no fifth ... missing the third" (#0347 addendum). This is the RANKING
    that separates them; it admits nothing new, so the drawn set is unchanged.
    """
    bass: tuple = lines[-1]
    bass_onset, _bass_dur, _bass_midi = bass[-1]
    sounding: list[int] = [
        m for line in lines
        for onset, dur, m in line if onset <= bass_onset < onset + dur]
    third: int = 3 if mode == "minor" else 4
    return any((m - tonic_pc) % 12 in (third, 4) for m in sounding)  # lawcheck: L028 pc relative to tonic


def _n_voice_appropriate(
    entry: dict, *, mode: str, metre: tuple[int, int], subdivision: Fraction,
) -> bool:
    """Appropriateness for an N-voice draw: mode, metre, running surface and a distinct, sane-ambit
    soprano (the stored outer-frame descriptors). The rooted full-triad landing is checked on the
    real voices in the walk (`_closes_rooted_triad`), not from the stored strata frame."""
    return (
        entry["mode"] == mode
        and tuple(entry["metre"]) == metre
        and closes_a_matching_body(entry, subdivision=subdivision)
        and entry["distinctness"] >= CADENCE_RETRIEVAL_MIN_DISTINCTNESS
        and entry["hi_range"] <= CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES
    )


def draw_voices(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int, voice_count: int,
    tonic_pc: int, compasses: tuple[tuple[int, int], ...], widened: bool, row: str,
    reach: InstrumentReach | None = None,
) -> RetrievedFinal:
    """The N-voice draw (over the *widened* vocabulary or the natives): the true per-actuator voices of a final with AT LEAST ``voice_count``
    monophonic voices, reduced to the essential ``voice_count`` by register (`_reduce_to_n_voices`),
    rooted on a full tonic triad. Taking the richer four- and five-part closes and keeping soprano,
    bass and the middle voice(s) widens the pool far past the exactly-N-part movements.

    Two tiers, not two filters (#0347 addendum): prefer a final whose resolution SOUNDS the third --
    a full triad -- over one that closes on bare octaves, and fall to the full set when none does.
    The admitted set is identical either way, so this cannot empty a pool; the seeded index stays the
    tiebreak WITHIN each tier, the same discipline cadence_retrieval uses.

    Every tier is filtered for a legal SEAT in ``compasses`` first (#0481). An N-voice draw seats
    each voice into its OWN compass independently (`cadence_gesture_render._seat_to_compass`), so
    here it is enough that no single line is stuck -- unlike the two-voice frame, which moves as one
    body and can be stuck with every line individually fine."""
    request: dict = dict(mode=mode, metre=metre, subdivision=subdivision, variant=variant,
                         voice_count=voice_count, widened=widened, row=row)

    def _seatable(final: RetrievedFinal) -> bool:
        return seatable_in(final=final, tonic_pc=tonic_pc, compasses=compasses, reach=reach)

    drawn: RetrievedFinal | None = (
        next(filter(_seatable, voice_finals(**request, require_third=True)), None)
        or next(filter(_seatable, voice_finals(**request, require_third=False)), None))
    assert drawn is not None, (
        f"no appropriate, STAMPABLE, FIT, LANDING {voice_count}-voice Bach final for mode={mode} "
        f"metre={metre[0]}/{metre[1]} at a running {subdivision} surface: none with >= {voice_count} "
        f"monophonic voices closes a body in that currency with the motion reaching its close, or "
        f"none reduces to voices that are stampable on the grid, root a full tonic triad, stay "
        f"singable and broaden the close. The brief resolver offers only metres "
        f"final_coverage.final_drawable admits, so a caller bypassed it -- widen the vocabulary or "
        f"the brief (no fallback, L030). It may also be that every fit final is UNSEATABLE in compasses "
        f"{compasses} for tonic pc {tonic_pc} (#0481) -- widen the compass or the vocabulary"
    )
    return drawn


@lru_cache(maxsize=None)
def _voice_pool(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, voice_count: int, widened: bool,
) -> tuple[dict, ...]:
    """The appropriate finals with enough monophonic voices, in walk order (movement id)."""
    return tuple(sorted(
        (e for e in vocabulary(widened=widened)
         if len(_monophonic_voices(e)) >= voice_count
         and _n_voice_appropriate(e, mode=mode, metre=metre, subdivision=subdivision)),
        key=lambda e: e["movement_id"]))


def voice_finals(
    *, mode: str, metre: tuple[int, int], subdivision: Fraction, variant: int, voice_count: int,
    require_third: bool, widened: bool, row: str,
) -> Iterator[RetrievedFinal]:
    """Every STAMPABLE, FIT, LANDING ``voice_count``-voice final (a full rooted triad, sounding its
    third when ``require_third``) in the seeded walk order: from the pool index ``variant`` selects,
    round the whole pool once. Whether it is empty does not depend on ``variant``. Each is stamped with
    *row*, the actuator voices or the keyboard voices (toccata.md S6g): one walk, two seats."""
    pool: tuple[dict, ...] = _voice_pool(
        mode=mode, metre=metre, subdivision=subdivision, voice_count=voice_count, widened=widened)
    count: int = len(pool)
    for step in range(count):
        cand: dict = pool[(variant + step) % count]  # lawcheck: L028 pool index, not a musical quantity
        lines: tuple = _reduce_to_n_voices(_monophonic_voices(cand), voice_count)
        if (_composable_on_grid(lines)
                and _no_unwarranted_chromatic(lines, mode=cand["mode"], tonic_pc=cand["tonic_pc"])
                and _closes_rooted_triad(lines, mode=cand["mode"], tonic_pc=cand["tonic_pc"])
                and _lines_fit(lines)
                and _lands(lines, metre=metre, subdivision=subdivision, bars=cand["bars"])
                and _sounds_through(lines, metre=metre, bars=cand["bars"])
                and keeps_running(lines, subdivision=subdivision)
                and (not require_third
                     or _sounds_a_third(lines, mode=cand["mode"], tonic_pc=cand["tonic_pc"]))):
            yield RetrievedFinal(bwv=cand["bwv"], source_tonic_pc=cand["tonic_pc"], bars=cand["bars"], lines=lines,
                                 rebarred_from=tuple(cand["rebarred_from"]) if "rebarred_from" in cand else None,
                                 line_source=row)
