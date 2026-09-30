"""Construct-and-select for D3 episode voice-exchange (design S15 step 2).

The compose-hot-path heart of D3. The episode renderer already extracts the
developed material -- a zone slice of the subject (upper) and its concurrent
countersubject (lower), transposed to the sequence rung (render_repetition_frame
sl.*_deg_t / *_pls_t / *_dur). This layer takes those two realised lines and
builds the candidate ARRANGEMENTS -- plain (subject over its CS) and the voice
EXCHANGE at each classical double-counterpoint interval (8/10/12) -- then
re-CERTIFIES each on its realised pitches with certify_slice. Whole-pair
invertibility does NOT entail fragment invertibility (S14), and the pair's cert
is dropped before the renderer anyway, so the slice is re-certified from
scratch, never trusted from the profile.

`certified_exchanges` returns the clean candidates ranked (exchange first --
deploy the intricacy -- then plain); an empty result is the subject-selection
signal that replaces the organum fallback (#0312), never a degraded seat. The
caller (the S15 step-2 wiring in render_repetition_solve) selects and seats.

The exchange derivative is built through certify's own seam (exchange_shift + the
diatonic degree wrap) at certify's canonical anchors, so a whole-statement
exchange here yields the SAME verdict invertibility_profile does -- the class
verdict is register-invariant (S5). Absolute register / range is the renderer's
concern at seat time (S15 step 2), so certify_slice is called class-only here.
The slice's local spelling frame (warrant on a non-tonic rung) stays the S15
deferred item: this realises in one key, as certify does.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import Note
from counterpoint.certify import (
    INTERVAL_NUMBER,
    _CS_ANCHOR_OCT,
    _SUBJECT_ANCHOR_OCT,
    exchange_shift,
)
from counterpoint.certify_slice import SliceVoice, seat_faults, slice_faults

# interval number (8/10/12) -> diatonic step (7/9/11), certify's inverse map.
_STEP: dict[int, int] = {n: d for d, n in INTERVAL_NUMBER.items()}
_DCP_INTERVALS: tuple[int, ...] = tuple(INTERVAL_NUMBER.values())   # (8, 10, 12)


@dataclass(frozen=True)
class Arrangement:
    """One realised candidate for a fragment: plain, or a certified exchange."""
    kind: str                    # "plain" or "exchange@8" / "@10" / "@12"
    distance: int | None         # inversion interval number; None for plain
    voices: list[SliceVoice]     # [upper, lower], ready to realise / seat
    clean: bool                  # certify_slice reports no D3-hard fault


def _exchanged(subject: SliceVoice, cs: SliceVoice, interval: int) -> list[SliceVoice]:
    """The CS lifted a genuine voice exchange above the subject at *interval* --
    certify's derivative construction on the two lines, at certify's canonical
    anchors so the class verdict matches invertibility_profile exactly."""
    s_deg, s_dur, s_pls, _ = subject
    c_deg, c_dur, c_pls, _ = cs
    shift: int = exchange_shift(
        subject_degrees=s_deg, subject_pitch_levels=s_pls,
        cs_degrees=c_deg, cs_pitch_levels=c_pls, distance=_STEP[interval],
    )
    lifted: list[int] = [((d - 1 + shift) % 7) + 1 for d in c_deg]
    base: int = _CS_ANCHOR_OCT * 7 + (c_deg[0] - 1) + shift
    return [(lifted, c_dur, c_pls, base // 7), (s_deg, s_dur, s_pls, _SUBJECT_ANCHOR_OCT)]


def _judge(
    kind: str, distance: int | None, voices: list[SliceVoice],
    key: str, metre: tuple[int, int],
) -> Arrangement:
    clean: bool = not slice_faults(voices=voices, key=key, metre=metre)
    return Arrangement(kind=kind, distance=distance, voices=voices, clean=clean)


def candidate_arrangements(
    subject: SliceVoice, cs: SliceVoice, key: str, metre: tuple[int, int],
    intervals: tuple[int, ...] = _DCP_INTERVALS,
) -> list[Arrangement]:
    """Every candidate for the fragment: plain, then the exchange at each DCP
    interval -- each carrying its own re-certified certify_slice verdict."""
    out: list[Arrangement] = [_judge("plain", None, [subject, cs], key, metre)]
    for interval in intervals:
        out.append(_judge(
            f"exchange@{interval}", interval,
            _exchanged(subject=subject, cs=cs, interval=interval), key, metre,
        ))
    return out


def _score(arrangement: Arrangement, key: str, metre: tuple[int, int]) -> int:
    from theory.harmony import realise_statement_voices
    from counterpoint.objective_realised import objective_score
    notes = realise_statement_voices(voices=arrangement.voices, key=key, metre=metre)
    return objective_score(notes=notes, metre=metre)


def certified_exchanges(
    subject: SliceVoice, cs: SliceVoice, key: str, metre: tuple[int, int],
    intervals: tuple[int, ...] = _DCP_INTERVALS,
) -> list[Arrangement]:
    """The CLEAN candidates ranked by the realised OBJECTIVE (objective_realised,
    the ear-tuned SG scale), best first; ties break exchange-before-plain then
    wider interval, for determinism. Empty = no clean seat (the subject-selection
    signal that replaces organum). The caller filters by device (a trade wants an
    exchange, a plain-transposed sequence wants plain) then takes the best."""
    clean: list[Arrangement] = [
        a for a in candidate_arrangements(subject, cs, key, metre, intervals) if a.clean
    ]
    return sorted(
        clean,
        key=lambda a: (-_score(a, key, metre), a.distance is None, -(a.distance or 0)),
    )


def ranked_over_variants(
    subject_variants: list[SliceVoice], cs_variants: list[SliceVoice],
    key: str, metre: tuple[int, int], intervals: tuple[int, ...] = _DCP_INTERVALS,
) -> list[Arrangement]:
    """`certified_exchanges` over the FULL product of figured (subject, cs) variants (design
    S16): the rhythm/figuration axis is the outer loop, arrangement the inner. Every clean
    arrangement across every variant pairing is ranked ONCE by the realised objective, so the
    best-flowing certified exchange wins regardless of which variant produced it -- the same
    reorder-never-remove selection, just over a larger candidate set. Empty = no clean seat."""
    clean: list[Arrangement] = [
        a
        for subject in subject_variants
        for cs in cs_variants
        for a in candidate_arrangements(subject, cs, key, metre, intervals)
        if a.clean
    ]
    return sorted(
        clean,
        key=lambda a: (-_score(a, key, metre), a.distance is None, -(a.distance or 0)),
    )


@dataclass(frozen=True)
class SeatedExchange:
    """One figured (subject, cs) pairing seated AT ITS REGISTER and certified clean
    there (design S16.1): the subject in the leader voice, the countersubject in the
    follower voice, each at its own opening octave. `score` is the realised objective.
    `lifted` is the countersubject lifted to the scheduled exchange interval and seated clean
    (`seated_at_interval`), or None -- no interval scheduled, or none seats; when present it is
    the countersubject the carrier seats FIRST. `beat_octaves` counts the W4 class
    (`checker.piece_checker_beat_octaves`) on the pair that will be seated -- the subject over
    `lifted` when there is one, else over `cs` -- at the rep's own beat phase."""
    subject: SliceVoice
    cs: SliceVoice
    score: int
    lifted: SliceVoice | None
    beat_octaves: int


# The octave band searched for a clean minimal interval-lift seating -- low enough to bring the
# abstract-anchor lift (~2 octaves too high) down into a real keyboard compass, high enough for a
# soprano follower. certify_slice.seat_faults is the real gate; this only bounds the search.
_LIFT_SEAT_OCTAVES: tuple[int, ...] = (2, 3, 4, 5, 6)


def seated_at_interval(
    subject: SliceVoice, cs: SliceVoice, interval: int,
    key: str, metre: tuple[int, int], voice_ranges: dict[int, tuple[int, int]],
) -> SliceVoice | None:
    """The CS lifted to a genuine voice EXCHANGE at *interval* (8/10/12) and seated in the follower
    compass, or None when the interval does not seat clean on this pairing (bicinium_genre.md Device
    B). Its degrees are shifted by the certified diatonic exchange shift (`exchange_shift`), so the
    verticals become the interval's own invertible classes; the abstract-anchor lift is then dropped
    to the LOWEST octave in the follower compass at which the subject+CS certify clean by the piece's
    own error standard (`seat_faults` on the concrete MIDI). The interval CLASS is octave-invariant
    (certify S5), so dropping octaves preserves the certified consonance while bringing the wide lift
    into range; `seat_faults` self-selects the direction (a lift that lands the CS outside the
    follower compass -- e.g. when the follower is the bass -- faults on `range` and is skipped)."""
    s_deg, s_dur, s_pls, _s_oct = subject
    c_deg, c_dur, c_pls, _c_oct = cs
    step: int = _STEP[interval]
    shift: int = exchange_shift(
        subject_degrees=s_deg, subject_pitch_levels=s_pls,
        cs_degrees=c_deg, cs_pitch_levels=c_pls, distance=step,
    )
    lifted_deg: list[int] = [((d - 1 + shift) % 7) + 1 for d in c_deg]
    for cs_oct in _LIFT_SEAT_OCTAVES:
        lifted: SliceVoice = (lifted_deg, list(c_dur), list(c_pls), cs_oct)
        # seat_faults gates range/parallels/masked etc. but NOT voice_crossing (it is deferred to
        # the episode integration, certify_slice S15). The interval lift must ALSO keep the CS
        # strictly ABOVE the subject everywhere -- else a lift that seats clean by range still dips
        # below the subject at a tail and the by-construction crossing gate throws downstream. So the
        # non-crossing check is explicit here (fix at source, L004/#0318).
        if (
            not seat_faults([subject, lifted], key, metre, voice_ranges)
            and _lifted_stays_above(subject=subject, lifted=lifted, key=key, metre=metre)
        ):
            return lifted
    return None


def _lifted_stays_above(
    *, subject: SliceVoice, lifted: SliceVoice, key: str, metre: tuple[int, int],
) -> bool:
    """True iff the lifted line sounds strictly above the subject at every point they overlap --
    the non-crossing half of a genuine voice exchange (the subject stays the LOWER voice). Realises
    both and reads check_piece's own voice_crossing verdict with the lifted line as the upper voice
    (index 0), so the test matches exactly the fault the downstream by-construction gate raises."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    from common.constants import FULL_MIDI_RANGE
    from theory.harmony import realise_statement_voices
    notes = realise_statement_voices(voices=[lifted, subject], key=key, metre=metre)
    # Register-free: only the crossing verdict is read, so every voice is bounded by the MIDI range (the checker
    # holds no default instrument, nvoice_parts.md S10.6 item 159).
    unbounded: dict[int, tuple[int, int]] = dict.fromkeys({n.voice for n in notes}, FULL_MIDI_RANGE)
    return not any(
        f.kind == "voice_crossing"
        for f in check_piece(notes=notes, metre=metre, voice_ranges=unbounded, pairs=PAIR_DEFAULT)
    )


def rank_seated(
    pairs: list[tuple[SliceVoice, SliceVoice]],
    key: str, metre: tuple[int, int], voice_ranges: dict[int, tuple[int, int]],
    *, interval: int | None, onset: Fraction,
) -> list[SeatedExchange]:
    """Rank the (subject, cs) *pairs* fewest beat octaves first, then by the realised objective,
    keeping only pairings that certify clean at their SEATED register (design S16.1). Unlike
    `ranked_over_variants` (which lifts the CS to certify's abstract anchors and judges
    register-invariant classes), this certifies the lines AS SEATED -- each at its voice's own
    opening octave and compass -- so `range` and the register-dependent exposed second are decided
    on the concrete MIDI (`seat_faults`). The pairs are DOVETAILED (one voice carries, the other
    supports, S16.3), so figuration never collides. The exchange is the SEAT: the subject sounds in
    the leader voice and the CS in the follower voice, and invertibility is what keeps that clean at
    either voice's register. *interval* is the scheduled exchange interval (8/10/12, the duetto's
    Device B) or None; *onset* is where the rep lands in the piece, so the beat-octave count reads
    the piece's beats (W4; see `rank_seated_refusing`). Empty = no deployable seat (fall through to
    the joint solve)."""
    return rank_seated_refusing(pairs, key, metre, voice_ranges, interval=interval, onset=onset)[0]


def rank_seated_refusing(
    pairs: list[tuple[SliceVoice, SliceVoice]],
    key: str, metre: tuple[int, int], voice_ranges: dict[int, tuple[int, int]],
    *, interval: int | None, onset: Fraction,
) -> tuple[list[SeatedExchange], Counter[str]]:
    """`rank_seated`, plus WHY the pairings it drops were dropped: how many pairings each seat-fault
    kind refused (a pairing counts once per distinct kind it carries). The counts are read off the
    verdicts the ranking already computes, so an empty ranking names its reason at no extra cost
    (D003, #0377).

    The ranking is lexicographic, `(beat_octaves, -score)` (W4, the 2026-09-18 ruling: the class is
    a warning that PRICES a seat and never vetoes one): a seat free of octaves on consecutive beats
    outranks any seat that carries one, whatever its objective, and a pairing whose every seat
    carries the class is still returned. The count is taken on the pair that will be SEATED -- the
    subject over the countersubject lifted to *interval* when one seats (`seated_at_interval`, which
    the carrier tries first), else over the plain countersubject -- placed at *onset*, the rep's
    onset in the piece, so it reads the piece's beats and not the fragment's own."""
    from theory.harmony import realise_statement_voices
    from counterpoint.objective_realised import objective_score
    out: list[SeatedExchange] = []
    refused: Counter[str] = Counter()
    for subject, cs in pairs:
        faults = seat_faults([subject, cs], key, metre, voice_ranges)
        if faults:
            refused.update({f.kind for f in faults})
            continue
        notes = realise_statement_voices(voices=[subject, cs], key=key, metre=metre)
        lifted: SliceVoice | None = (
            None if interval is None
            else seated_at_interval(subject, cs, interval, key, metre, voice_ranges))
        seated: list[Note] = (
            notes if lifted is None
            else realise_statement_voices(voices=[subject, lifted], key=key, metre=metre))
        out.append(SeatedExchange(
            subject=subject, cs=cs, score=objective_score(notes=notes, metre=metre),
            lifted=lifted, beat_octaves=_beat_octave_count(notes=seated, onset=onset, metre=metre)))
    return sorted(out, key=lambda e: (e.beat_octaves, -e.score)), refused


def _beat_octave_count(*, notes: list[Note], onset: Fraction, metre: tuple[int, int]) -> int:
    """How many W4 beat octaves the realised pair *notes* (voice 0 over voice 1, onsets from 0)
    carries once placed at *onset* in the piece -- the checker's own detector
    (`find_pair_beat_octaves`, the single authority), read at the piece's beat phase, so a rep that
    opens off a beat is judged on the beats it will actually sound on."""
    from checker.piece_checker_beat_octaves import find_pair_beat_octaves
    placed: list[Note] = [replace(n, onset=onset + n.onset) for n in notes]
    return len(find_pair_beat_octaves(
        [n for n in placed if n.voice == 0], [n for n in placed if n.voice == 1], metre=metre))
