"""Piece-level hard-fault checker (acceptance criterion 2, v1_plan ruling 6).

Checks a complete rendered piece — a flat list of Notes across all
voices — for the four hard-fault classes:

- parallel perfect intervals at common offsets (D013)
- unprepared strong-beat dissonance (R015)
- range and spacing violations
- section-boundary violations (R016)

Faults are reported, never raised (D015): the full list comes back so
the whole piece can be diagnosed in one pass. The checker is a gate,
not a fixer (D008): it changes nothing.

Spec: docs/Tier4_Specs/piece_checker.md.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    FIGURAL_CHROMATIC_MAX_DURATION,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_DEFAULT_RANGE,
    PIECE_ERROR_KINDS,
    PIECE_MAX_SPACING_SEMITONES,
    PIECE_PERFECT_SEMITONE_CLASSES,
    PIECE_STEP_MAX_SEMITONES,
    PIECE_VALID_METRE_DENOMINATORS,
    PIECE_VERTICAL_MIN_DURATION,
    PIECE_WARNING_KINDS,
)
from common.domain import HarmonicGrid, HarmonicSlot, Note
from planner.harmonic_planner import natural_scale_pcs, slot_at
from subject_generator.metre import bar_length, is_strong_beat_onset

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PieceSection:
    """A contiguous span of the piece with an exclusive end boundary.

    crossing_exempt marks intentional inverted-register spans (L004:
    invertible counterpoint — entries whose lead is the lower voice),
    where the voice_crossing check stays silent."""
    name:  str
    start: Fraction
    end:   Fraction
    crossing_exempt: bool = False


@dataclass(frozen=True)
class PieceFault:
    kind:     str                # one of PIECE_FAULT_KINDS
    onset:    Fraction           # where the fault is reported
    voices:   tuple[int, ...]    # 0-based voice indices involved
    detail:   str                # human-readable diagnosis
    severity: str = "error"      # D012 tier; assigned by check_piece


@dataclass(frozen=True)
class VerticalPair:
    """One common offset of a voice pair where both voices sound (D013).

    The realised vertical the simultaneous-pair applicator
    (`for_simultaneous_pairs`) hands to a rule: the two sounding notes at
    offset `t`, the higher voice (`va`, lower index = upper staff)
    canonical-first. A rule that needs the previous vertical (parallels)
    walks consecutive items; a rule with run state (crossing) folds over
    the sequence. The context selection that produces these — which voice
    pairs, which offsets, what is sounding — lives in the applicator and
    nowhere else (docs/Tier3_Design/strasheela.md §2.3)."""
    va: int
    vb: int
    t:  Fraction
    na: Note
    nb: Note


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def check_piece(
    notes: list[Note],
    metre: tuple[int, int],
    sections: list[PieceSection] | None = None,
    voice_ranges: dict[int, tuple[int, int]] | None = None,
    max_spacing_semitones: int = PIECE_MAX_SPACING_SEMITONES,
    harmonic_grid: HarmonicGrid | None = None,
    simultaneity: str = "independent",
    voice_count: int | None = None,
    voice_bodies: dict[int, str] | None = None,
) -> list[PieceFault]:
    """Check a complete piece. Returns every hard fault found.

    notes: all voices, any order; voice index identifies the line.
    sections: R016 boundaries; when None the section check is skipped
    (the driver always passes them; None is for partial fixtures).
    voice_ranges: per-voice (low, high) concert MIDI; voices without an
    entry use PIECE_DEFAULT_RANGE.
    harmonic_grid: chromatic warrant (amended L007/L010, OD-1/B2).
    When given, every sounded pitch outside its slot's natural scale
    must be licensed by the slot; when None the check is skipped
    (pre-grid fixtures and the entry planner's pre-grid gate).
    voice_bodies: per-voice physical-body id (Scoring.voice_bodies); scopes
    the voice-crossing check to shared-body voice pairs only (#0103). When
    None (partial fixtures / no scoring) every pair is treated as shared, the
    historic keyboard behaviour — so the keyboard corpus is unchanged.
    """
    assert len(notes) > 0, "check_piece: empty note list"
    assert metre[1] in PIECE_VALID_METRE_DENOMINATORS, (
        f"check_piece: metre denominator {metre[1]} not in "
        f"{sorted(PIECE_VALID_METRE_DENOMINATORS)}"
    )
    for n in notes:
        assert n.duration > Fraction(0), (
            f"check_piece: non-positive duration {n.duration} at onset {n.onset} "
            f"voice {n.voice} — fix the renderer, not the checker (D008)"
        )

    by_voice: dict[int, list[Note]] = _split_by_voice(notes=notes)

    faults: list[PieceFault] = []
    faults.extend(_check_ranges(
        by_voice=by_voice,
        voice_ranges=voice_ranges,
    ))
    faults.extend(_check_spacing(
        by_voice=by_voice,
        max_spacing_semitones=max_spacing_semitones,
    ))
    faults.extend(_check_parallel_perfects(by_voice=by_voice))
    faults.extend(_check_strong_beat_dissonance(
        by_voice=by_voice,
        metre=metre,
    ))
    faults.extend(_check_exposed_seconds(
        by_voice=by_voice,
        metre=metre,
    ))
    if sections is not None:
        faults.extend(_check_section_boundaries(
            notes=notes,
            sections=sections,
        ))
    if harmonic_grid is not None:
        faults.extend(_check_chromatic_warrant(
            by_voice=by_voice,
            harmonic_grid=harmonic_grid,
        ))
        faults.extend(_check_cross_relations(
            by_voice=by_voice,
            harmonic_grid=harmonic_grid,
        ))
    faults.extend(_check_voice_crossing(
        by_voice=by_voice,
        metre=metre,
        sections=sections,
        voice_bodies=voice_bodies,
    ))
    if simultaneity != "independent":
        faults.extend(_check_max_coincident_attacks(
            by_voice=by_voice,
            voice_count=voice_count if voice_count is not None else len(by_voice),
            sections=sections,
        ))

    faults = _assign_severities(faults=faults, sections=sections)
    faults.sort(key=lambda f: (f.onset, f.kind, f.voices))
    for f in faults:
        _logger.info(
            "piece fault %s at %s voices=%s: %s",
            f.kind, f.onset, f.voices, f.detail,
        )
    return faults


# ---------------------------------------------------------------------------
# Voice timeline helpers
# ---------------------------------------------------------------------------


def _check_cross_relations(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
) -> list[PieceFault]:
    """R014 class 4 (v1_3_plan item 6): a raised diatonic in one voice
    against its natural form in another voice inside the same slot
    window — the false-relation class the third listening flagged.
    Generation prevents these (spell_lines coordination); this guard
    proves it (a validator that has never failed proves nothing)."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            for na in by_voice[va]:
                slot = slot_at(grid=harmonic_grid, onset=na.onset)
                scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
                pc: int = na.pitch % 12
                if pc in scale:
                    continue
                natural: int = (pc - 1) % 12
                if natural not in scale:
                    continue  # not a raised diatonic; unwarranted_chromatic's case
                for nb in by_voice[vb]:
                    if not (slot.start <= nb.onset < slot.end):
                        continue
                    if nb.pitch % 12 == natural:
                        faults.append(PieceFault(
                            kind="cross_relation",
                            onset=max(na.onset, nb.onset),
                            voices=(va, vb),
                            detail=(
                                f"raised pitch {na.pitch} (voice {va}) against "
                                f"its natural {nb.pitch} (voice {vb}) inside "
                                f"the {slot.numeral} slot at {slot.start} "
                                f"(R014 class 4 false relation)"
                            ),
                        ))
                        break
    return faults


def _check_voice_crossing(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    sections: list[PieceSection] | None,
    voice_bodies: dict[int, str] | None = None,
) -> list[PieceFault]:
    """L004 (v1_3_plan item 7): persistent crossing — the lower-index
    voice sounding BELOW the higher-index voice for at least half a
    bar — outside crossing_exempt sections (intentional invertible
    counterpoint). The #0015 interlocked-register class.

    Topology-scoped (#0103, FD-12): crossing is a fault only between two
    voices that ride the SAME physical body (a keyboard's two hands lose
    their hand identity, #0015). Voices on distinct bodies (a consort) each
    ride an independent instrument, where register inversion is idiomatic
    counterpoint, not a fault — so the rule visits shared-body pairs only.
    `voice_bodies` None keeps the historic all-pairs (keyboard) behaviour."""
    from common.constants import VOICE_CROSSING_MIN_BAR_FRACTION

    bl: Fraction = bar_length(metre=metre)
    min_span: Fraction = bl * VOICE_CROSSING_MIN_BAR_FRACTION
    exempt_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end) for s in (sections or []) if s.crossing_exempt
    ]

    def exempt(t: Fraction) -> bool:
        return any(start <= t < end for start, end in exempt_windows)

    def rule(verticals: list[VerticalPair]) -> list[PieceFault]:
        faults: list[PieceFault] = []
        run_start: Fraction | None = None
        run_end: Fraction | None = None

        def flush() -> None:
            if (
                run_start is not None
                and run_end is not None
                and run_end - run_start >= min_span
            ):
                faults.append(_crossing_fault(
                    va=verticals[-1].va, vb=verticals[-1].vb,
                    start=run_start, end=run_end,
                ))

        for vp in verticals:
            crossed: bool = vp.na.pitch < vp.nb.pitch and not exempt(vp.t)
            if crossed:
                if run_start is None:
                    run_start = vp.t
                run_end = min(
                    vp.na.onset + vp.na.duration,
                    vp.nb.onset + vp.nb.duration,
                )
                continue
            flush()
            run_start = None
            run_end = None
        flush()
        return faults

    return for_simultaneous_pairs(
        by_voice=by_voice, rule=rule,
        pair_selector=_shared_body_pair_selector(voice_bodies=voice_bodies),
    )


def _shared_body_pair_selector(
    voice_bodies: dict[int, str] | None,
) -> Callable[[list[int]], list[tuple[int, int]]]:
    """The pair_selector the crossing check applies its rule over: shared-body
    voice pairs only (#0103). Two voices share a body iff `voice_bodies` maps
    them to the same id (`Scoring.voice_bodies`). When `voice_bodies` is None
    (partial fixtures / no scoring) every pair is shared — the historic
    all-pairs keyboard behaviour, so the keyboard corpus is byte-identical."""
    if voice_bodies is None:
        return _all_voice_pairs

    def selector(voices: list[int]) -> list[tuple[int, int]]:
        missing: list[int] = [v for v in voices if v not in voice_bodies]
        assert not missing, (
            f"_check_voice_crossing: voice_bodies has no body for voices "
            f"{missing}; the driver must map every voice to its instrument "
            f"body (Scoring.voice_bodies) before scoping the crossing check"
        )
        return [
            (va, vb) for va, vb in _all_voice_pairs(voices)
            if voice_bodies[va] == voice_bodies[vb]
        ]

    return selector


def _crossing_fault(
    va: int,
    vb: int,
    start: Fraction,
    end: Fraction,
) -> PieceFault:
    return PieceFault(
        kind="voice_crossing",
        onset=start,
        voices=(va, vb),
        detail=(
            f"voice {va} sounds below voice {vb} from {start} to {end} "
            f"(persistent crossing, L004; hand identity lost, #0015)"
        ),
    )


def _assign_severities(
    faults: list[PieceFault],
    sections: list[PieceSection] | None,
) -> list[PieceFault]:
    """D012 tiers (v1_3_plan item 10): errors gate, warnings inform.

    unprepared_dissonance is contextual: an error inside a cadence
    section (dissonance preparation is REQUIRED at authentic
    cadences), a warning elsewhere. Without section context (partial
    fixtures, the entry gate) there are no cadence bars, so all
    dissonance flags are warnings."""
    cadence_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end)
        for s in (sections or [])
        if s.name.startswith("cadence")
    ]

    def severity_for(f: PieceFault) -> str:
        if f.kind in PIECE_ERROR_KINDS:
            return "error"
        if f.kind in PIECE_WARNING_KINDS:
            return "warning"
        assert f.kind == "unprepared_dissonance", (
            f"no severity rule for fault kind {f.kind!r}"
        )
        for start, end in cadence_windows:
            if start <= f.onset < end:
                return "error"
        return "warning"

    return [
        PieceFault(
            kind=f.kind, onset=f.onset, voices=f.voices,
            detail=f.detail, severity=severity_for(f),
        )
        for f in faults
    ]


def _pitch_is_licit(pitch: int, slot: HarmonicSlot) -> bool:
    """A pitch licensed by its slot's HARMONIC warrant (amended L007/L010):
    diatonic to the slot's natural scale, a raised diatonic the slot
    requires (raised_natural_pcs), or the melodic-minor 6th in a slot that
    raises the 7th."""
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    pc: int = pitch % 12
    if pc in scale:
        return True
    natural: int = (pc - 1) % 12
    return (
        natural in slot.raised_natural_pcs
        or (natural == scale[5] and scale[6] in slot.raised_natural_pcs)
    )


def _check_chromatic_warrant(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
) -> list[PieceFault]:
    """Amended L007/L010 (OD-1/B2; figural amendment 2026-06-22): a sounded
    pitch outside its slot's natural scale is licensed as a raised diatonic
    the slot requires (raised_natural_pcs — leading tones under functioning
    dominants) or the melodic-minor 6th (the HARMONIC warrant), OR as a brief
    FIGURAL chromatic tone — a passing/neighbour note that steps by a semitone
    to a harmonically licit pitch in the adjacent same-voice note (the
    chromatic passing tone / chromatic neighbour the prelude figure idiom
    needs, prelude_probe.md §5.2). A sustained chromatic note
    (> FIGURAL_CHROMATIC_MAX_DURATION) is a harmonic member, not figuration,
    and still requires the harmonic warrant. Anything else is unwarranted
    chromaticism."""
    faults: list[PieceFault] = []
    for voice in sorted(by_voice):
        vnotes: list[Note] = by_voice[voice]
        for i, n in enumerate(vnotes):
            slot = slot_at(grid=harmonic_grid, onset=n.onset)
            if _pitch_is_licit(pitch=n.pitch, slot=slot):
                continue
            # Figural warrant: a brief chromatic note stepping by a semitone
            # to a licit neighbour (its resolution) is a passing/neighbour
            # tone, licensed without a grid warrant.
            if n.duration <= FIGURAL_CHROMATIC_MAX_DURATION and (
                _steps_to_licit(vnotes, i + 1, n, harmonic_grid)
                or _steps_to_licit(vnotes, i - 1, n, harmonic_grid)
            ):
                continue
            scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
            pc: int = n.pitch % 12
            natural: int = (pc - 1) % 12
            if natural in scale:
                detail: str = (
                    f"raised pitch {n.pitch} (pc {pc}) lacks dominant-function "
                    f"warrant in slot {slot.numeral} {slot.function} "
                    f"of {slot.local_key}"
                )
            else:
                detail = (
                    f"pitch {n.pitch} (pc {pc}) is neither diatonic to "
                    f"{slot.local_key} nor a raised diatonic, and is not a "
                    f"figural chromatic (no semitone resolution to a licit tone)"
                )
            faults.append(PieceFault(
                kind="unwarranted_chromatic",
                onset=n.onset,
                voices=(n.voice,),
                detail=detail,
            ))
    return faults


def _steps_to_licit(
    vnotes: list[Note],
    j: int,
    n: Note,
    harmonic_grid: HarmonicGrid,
) -> bool:
    """True iff vnotes[j] exists, sits a semitone from *n*, and is itself a
    harmonically licit pitch at its own slot — i.e. *n* resolves (or is
    approached) by a semitone to a licit tone (the figural-chromatic warrant)."""
    if not 0 <= j < len(vnotes):
        return False
    nbr: Note = vnotes[j]
    if abs(n.pitch - nbr.pitch) != 1:
        return False
    nbr_slot = slot_at(grid=harmonic_grid, onset=nbr.onset)
    return _pitch_is_licit(pitch=nbr.pitch, slot=nbr_slot)


def _split_by_voice(notes: list[Note]) -> dict[int, list[Note]]:
    """Group notes by voice, sorted by onset; reject overlapping notes."""
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for voice, vnotes in by_voice.items():
        vnotes.sort(key=lambda n: n.onset)
        for i in range(len(vnotes) - 1):
            assert vnotes[i].onset + vnotes[i].duration <= vnotes[i + 1].onset, (
                f"check_piece: overlapping notes in voice {voice} at onsets "
                f"{vnotes[i].onset} and {vnotes[i + 1].onset} — a voice is "
                f"monophonic; fix the renderer (D008)"
            )
    return by_voice


def _note_sounding_at(
    vnotes: list[Note],
    position: Fraction,
) -> Note | None:
    """The note of one voice sounding at *position*, or None (rest)."""
    for n in vnotes:
        if n.onset <= position < n.onset + n.duration:
            return n
        if n.onset > position:
            return None
    return None


def _note_index_at(
    vnotes: list[Note],
    position: Fraction,
) -> int | None:
    """Index of the note sounding at *position*, or None."""
    for i, n in enumerate(vnotes):
        if n.onset <= position < n.onset + n.duration:
            return i
        if n.onset > position:
            return None
    return None


# ---------------------------------------------------------------------------
# Range and spacing
# ---------------------------------------------------------------------------


def _is_pedal_at(
    vnotes: list[Note],
    position: Fraction,
    bl: Fraction,
) -> bool:
    """True if the note sounding at *position* belongs to a pedal
    point: one pitch sounding continuously (held or re-struck without
    interruption) for at least one full bar (R015 as amended,
    v1_3_plan item 10)."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    pitch: int = vnotes[idx].pitch
    start: int = idx
    while (
        start > 0
        and vnotes[start - 1].pitch == pitch
        and vnotes[start - 1].onset + vnotes[start - 1].duration
        == vnotes[start].onset
    ):
        start -= 1
    end: int = idx
    while (
        end + 1 < len(vnotes)
        and vnotes[end + 1].pitch == pitch
        and vnotes[end].onset + vnotes[end].duration == vnotes[end + 1].onset
    ):
        end += 1
    span: Fraction = (
        vnotes[end].onset + vnotes[end].duration - vnotes[start].onset
    )
    return span >= bl


def _check_max_coincident_attacks(
    by_voice: dict[int, list[Note]],
    voice_count: int,
    sections: list[PieceSection] | None,
) -> list[PieceFault]:
    """Texture rule (Phase 3b, D013 common-offset detector): at most
    `voice_count - 1` voices may share an attack offset — never a full-tutti
    attack. Chordal homophony must keep one voice off each shared attack so
    it does not read as a wooden block; the chordal generator prevents this
    at source (D010), this guard detects it.

    Cadence sections are the sanctioned exception (D012-style scoping): a
    cadential arrival SHOULD sound its chord together. Only meaningful when
    every voice is present (a piece, not a partial fixture), so it returns
    nothing if fewer than `voice_count` voices have sounded."""
    if len(by_voice) < voice_count:
        return []
    cadence_windows: list[tuple[Fraction, Fraction]] = [
        (s.start, s.end)
        for s in (sections or [])
        if s.name.startswith("cadence")
    ]
    onset_sets: list[set[Fraction]] = [
        {n.onset for n in notes} for notes in by_voice.values()
    ]
    all_attack: set[Fraction] = set.intersection(*onset_sets)
    faults: list[PieceFault] = []
    for t in sorted(all_attack):
        if any(start <= t < end for start, end in cadence_windows):
            continue
        faults.append(PieceFault(
            kind="coincident_attack",
            onset=t,
            voices=tuple(sorted(by_voice.keys())),
            detail=(
                f"all {voice_count} voices attack together at {t} — chordal "
                f"texture must leave one voice off the attack (at most "
                f"{voice_count - 1} may share an offset), outside cadences"
            ),
        ))
    return faults


def _check_ranges(
    by_voice: dict[int, list[Note]],
    voice_ranges: dict[int, tuple[int, int]] | None,
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    for voice, vnotes in sorted(by_voice.items()):
        low, high = (
            voice_ranges.get(voice, PIECE_DEFAULT_RANGE)
            if voice_ranges is not None
            else PIECE_DEFAULT_RANGE
        )
        assert low < high, f"check_piece: invalid range ({low}, {high}) for voice {voice}"
        for n in vnotes:
            if low <= n.pitch <= high:
                continue
            faults.append(PieceFault(
                kind="range",
                onset=n.onset,
                voices=(voice,),
                detail=f"pitch {n.pitch} outside [{low}, {high}]",
            ))
    return faults


def _check_spacing(
    by_voice: dict[int, list[Note]],
    max_spacing_semitones: int,
) -> list[PieceFault]:
    """Adjacent voices (by index) must stay within the spacing ceiling
    at every common offset."""
    def rule(verticals: list[VerticalPair]) -> list[PieceFault]:
        faults: list[PieceFault] = []
        for vp in verticals:
            gap: int = abs(vp.na.pitch - vp.nb.pitch)
            if gap <= max_spacing_semitones:
                continue
            faults.append(PieceFault(
                kind="spacing",
                onset=vp.t,
                voices=(vp.va, vp.vb),
                detail=(
                    f"voices {vp.va}/{vp.vb} are {gap} semitones apart "
                    f"(ceiling {max_spacing_semitones})"
                ),
            ))
        return faults

    return for_simultaneous_pairs(
        by_voice=by_voice, rule=rule, pair_selector=_adjacent_voice_pairs,
    )


# ---------------------------------------------------------------------------
# D013: parallel perfects at common offsets
# ---------------------------------------------------------------------------


def _sounding_walk(
    vnotes: list[Note],
    positions: list[Fraction],
) -> list[Note | None]:
    """The note of *vnotes* sounding at each of *positions*, or None per rest.

    *positions* MUST be sorted ascending and *vnotes* sorted by onset and
    non-overlapping (the monophonic-voice invariant `_split_by_voice`
    asserts). One monotonic pointer then replaces `_note_sounding_at`'s
    per-position linear scan, so a common-offset walk over n attacks is O(n),
    not O(n²). Byte-identical: at each position it yields exactly the note (or
    None) `_note_sounding_at` would — a note sounds at *t* iff
    `onset <= t < onset + duration`, so a note ending exactly at *t* is past."""
    out: list[Note | None] = []
    i: int = 0
    n: int = len(vnotes)
    for t in positions:
        while i < n and vnotes[i].onset + vnotes[i].duration <= t:
            i += 1
        out.append(vnotes[i] if i < n and vnotes[i].onset <= t else None)
    return out


def _pair_common_offsets(
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[Fraction]:
    """All attack onsets of either voice where both voices are sounding.

    D013: parallels are checked at common offsets — when one voice
    sustains while the other attacks, they share an offset that is not
    an attack of the sustaining voice. Checking attacks alone misses
    these cases.
    """
    attacks: list[Fraction] = sorted(
        {n.onset for n in a_notes} | {n.onset for n in b_notes}
    )
    a_sound: list[Note | None] = _sounding_walk(vnotes=a_notes, positions=attacks)
    b_sound: list[Note | None] = _sounding_walk(vnotes=b_notes, positions=attacks)
    return [
        t for t, na, nb in zip(attacks, a_sound, b_sound)
        if na is not None and nb is not None
    ]


def is_parallel_perfect_pair(
    a1: int,
    b1: int,
    a2: int,
    b2: int,
) -> bool:
    """D013 pair predicate on two consecutive verticals: (a1, b1) ->
    (a2, b2) is parallel perfect motion iff both verticals share one
    perfect class (unison/octave or fifth) and both voices move in the
    same direction. Oblique motion (a repeated/sustained pitch) and
    contrary motion into a perfect (the hidden-motion class) are not
    D013 parallels. Single source of truth (L017) for the checker walk
    below and the render-time seam contract (#0008)."""
    iv1: int = abs(a1 - b1) % 12
    iv2: int = abs(a2 - b2) % 12
    if iv1 not in PIECE_PERFECT_SEMITONE_CLASSES or iv2 != iv1:
        return False
    da: int = a2 - a1
    db: int = b2 - b1
    if da == 0 or db == 0:
        return False
    return (da > 0) == (db > 0)


# ---------------------------------------------------------------------------
# The simultaneous-pair applicator (Strasheela ForSimultaneousPairs,
# docs/Tier3_Design/strasheela.md §2.3): one place that selects which
# voice pairs and which common offsets a vertical rule sees.
# ---------------------------------------------------------------------------


def _all_voice_pairs(voices: list[int]) -> list[tuple[int, int]]:
    """Every unordered voice pair once, higher voice canonical-first
    (Strasheela PosX>PosY de-dup, ScoreMapping.oz:997)."""
    return [
        (voices[i], vb)
        for i in range(len(voices))
        for vb in voices[i + 1:]
    ]


def _adjacent_voice_pairs(voices: list[int]) -> list[tuple[int, int]]:
    """Index-adjacent voice pairs only — the spacing ceiling is a
    neighbouring-voice contract, not an all-pairs one."""
    return list(zip(voices, voices[1:]))


def _verticals_for_pair(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[VerticalPair]:
    """The common-offset walk for one voice pair (D013): every offset
    where both voices sound, in time order. The single locus of the
    sustain-aware sampling — `find_pair_parallels` (the at-source
    generator authority) and `for_simultaneous_pairs` (the checker
    applicator) both consume it, so neither can drift back to attack-only
    sampling independently."""
    # One merged walk yields the common offsets AND the sounding notes
    # together (the old form recomputed `_note_sounding_at` here for offsets
    # `_pair_common_offsets` had already probed): O(n), not O(n²), and
    # byte-identical — same offsets, same notes, same order.
    attacks: list[Fraction] = sorted(
        {n.onset for n in a_notes} | {n.onset for n in b_notes}
    )
    a_sound: list[Note | None] = _sounding_walk(vnotes=a_notes, positions=attacks)
    b_sound: list[Note | None] = _sounding_walk(vnotes=b_notes, positions=attacks)
    verticals: list[VerticalPair] = []
    for t, na, nb in zip(attacks, a_sound, b_sound):
        if na is None or nb is None:
            continue
        verticals.append(VerticalPair(va=va, vb=vb, t=t, na=na, nb=nb))
    return verticals


def for_simultaneous_pairs(
    by_voice: dict[int, list[Note]],
    rule: Callable[[list[VerticalPair]], list[PieceFault]],
    pair_selector: Callable[[list[int]], list[tuple[int, int]]] = _all_voice_pairs,
) -> list[PieceFault]:
    """Apply `rule` once per voice pair, handing it that pair's sequence
    of common-offset verticals (docs/Tier3_Design/strasheela.md §2.3).

    The Strasheela `ForSimultaneousPairs` interface (context-selector,
    rule): the context selection — which voice pairs (`pair_selector`),
    which common offsets, what is sounding there, higher-voice-canonical-
    first — lives HERE, in exactly one place (A007, D013). Each vertical
    rule shrinks to its body: a per-offset test (spacing), a consecutive-
    vertical test (parallels), or a fold with run state (crossing).
    `_pair_common_offsets` / `_note_sounding_at` are the internals of this
    primitive and are not called from rule bodies."""
    voices: list[int] = sorted(by_voice.keys())
    faults: list[PieceFault] = []
    for va, vb in pair_selector(voices):
        verticals: list[VerticalPair] = _verticals_for_pair(
            va=va, vb=vb, a_notes=by_voice[va], b_notes=by_voice[vb],
        )
        faults.extend(rule(verticals))
    return faults


def _pair_parallels_from_verticals(
    verticals: list[VerticalPair],
) -> list[PieceFault]:
    """D013 parallel-perfect rule over one pair's common-offset verticals:
    consecutive verticals in similar motion into the same perfect class.
    Shared by the checker applicator (`_check_parallel_perfects`) and the
    at-source authority (`find_pair_parallels`)."""
    faults: list[PieceFault] = []
    for prev, cur in zip(verticals, verticals[1:]):
        if not is_parallel_perfect_pair(
            a1=prev.na.pitch, b1=prev.nb.pitch,
            a2=cur.na.pitch, b2=cur.nb.pitch,
        ):
            continue
        name: str = (
            "octave/unison" if abs(prev.na.pitch - prev.nb.pitch) % 12 == 0
            else "fifth"
        )
        faults.append(PieceFault(
            kind="parallel_perfect",
            onset=cur.t,
            voices=(cur.va, cur.vb),
            detail=(
                f"parallel {name}s {prev.t}->{cur.t}: "
                f"{prev.na.pitch}/{prev.nb.pitch} -> "
                f"{cur.na.pitch}/{cur.nb.pitch}"
            ),
        ))
    return faults


def find_pair_parallels(
    a_notes: list[Note],
    b_notes: list[Note],
    va: int = 0,
    vb: int = 1,
) -> list[PieceFault]:
    """Realised-pitch D013 detector over a two-voice note list — the
    SINGLE authority shared with check_piece (D010 "guards detect,
    generators prevent"; D008 "no downstream fixes"). The generators
    call this AT SOURCE to reject a pitch choice that parallels in the
    realised surface before it reaches the piece checker, instead of
    relying on their internal attack-sampled, degree-collapsed (%7)
    approximation, which misses common offsets where one voice attacks
    while the other sustains (the #0023/#0028 leak class).

    Each list is one monophonic voice (any onset order); returns the
    parallel-perfect faults between them, identical to what check_piece
    reports for the same pair. Chromatic spelling is the checker's final
    authority: callers that pass natural-scale MIDI accept the #0008 seam
    convention that the checker remains the last word on the spelled
    surface."""
    a_sorted: list[Note] = sorted(a_notes, key=lambda n: n.onset)
    b_sorted: list[Note] = sorted(b_notes, key=lambda n: n.onset)
    return _check_pair_parallels(va=va, vb=vb, a_notes=a_sorted, b_notes=b_sorted)


def _check_parallel_perfects(
    by_voice: dict[int, list[Note]],
) -> list[PieceFault]:
    return for_simultaneous_pairs(
        by_voice=by_voice, rule=_pair_parallels_from_verticals,
    )


def _check_pair_parallels(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
) -> list[PieceFault]:
    return _pair_parallels_from_verticals(_verticals_for_pair(
        va=va, vb=vb, a_notes=a_notes, b_notes=b_notes,
    ))


# ---------------------------------------------------------------------------
# R015: unprepared strong-beat dissonance
# ---------------------------------------------------------------------------


def _check_strong_beat_dissonance(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_check_pair_dissonance(
                va=va,
                vb=vb,
                a_notes=by_voice[va],
                b_notes=by_voice[vb],
                metre=metre,
            ))
    return faults


def _check_pair_dissonance(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    bl: Fraction = bar_length(metre=metre)
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a_notes, b_notes=b_notes)
    for t in offsets:
        if not is_strong_beat_onset(onset=t, metre=metre):
            continue
        na: Note | None = _note_sounding_at(vnotes=a_notes, position=t)
        nb: Note | None = _note_sounding_at(vnotes=b_notes, position=t)
        assert na is not None and nb is not None, "common offset lost a note"
        iv: int = abs(na.pitch - nb.pitch) % 12
        if iv in PIECE_CONSONANT_SEMITONE_CLASSES:
            continue
        # Figuration gate: a dissonance is a structural vertical only when
        # both sounding notes carry harmonic weight. If either member is
        # briefer than an eighth (a passing/turn semiquaver merely coinciding
        # with the beat), the clash is melodic figuration the ear does not
        # hear as harmony, not an unprepared dissonance.
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        # Pedal exemption (R015 as amended, v1_3_plan item 10):
        # dissonance over a pedal point is assessed among the voices
        # ABOVE the pedal; in two-voice texture the interval against
        # the pedal itself is exempt.
        lower_notes: list[Note] = a_notes if na.pitch <= nb.pitch else b_notes
        if _is_pedal_at(vnotes=lower_notes, position=t, bl=bl):
            continue
        ok: bool = (
            _dissonance_justified(vnotes=a_notes, position=t)
            or _dissonance_justified(vnotes=b_notes, position=t)
        )
        if ok:
            continue
        faults.append(PieceFault(
            kind="unprepared_dissonance",
            onset=t,
            voices=(va, vb),
            detail=(
                f"interval class {iv} ({na.pitch} vs {nb.pitch}) on a strong "
                f"beat with neither voice prepared (R015: step-approach and "
                f"step-leave, or suspension resolving down by step)"
            ),
        ))
    return faults


def _voice_leap_isolated(
    vnotes: list[Note],
    position: Fraction,
) -> bool:
    """True when the note sounding at *position* ATTACKS there and is both
    approached and left by leap (or has no contiguous step neighbour on
    either side) — a melodically isolated note, neither a passing/neighbour
    tone nor a suspension.

    R015 forgives a vertical dissonance when EITHER voice treats it (one
    voice steps through as a passing/neighbour tone). That lenience is right
    on a strong beat, but it lets an exposed clang pass on a weak beat: when
    the OTHER voice is a clean neighbour yet THIS voice is plonked in by leap
    and leaps straight back out, the second is still audible as a wrong note.
    A sustained note (a held consonance or a suspension) is never isolated."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    cur: Note = vnotes[idx]
    if cur.onset < position:
        return False
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    approached_by_step: bool = (
        prv is not None
        and prv.onset + prv.duration == cur.onset
        and 0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    left_by_step: bool = (
        nxt is not None
        and nxt.onset == cur.onset + cur.duration
        and 0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    return not approached_by_step and not left_by_step


def _check_exposed_seconds(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    """#0062: a literal vertical 2nd on a WEAK beat where at least one voice
    is leap-isolated — an exposed clang the strong-beat-scoped R015 check
    (`_check_strong_beat_dissonance`) never sees and whose either-voice
    lenience would wrongly forgive. A warning (D012): passing/neighbour 2nds
    stay free; this fires only on the isolated-leap sub-class."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_check_exposed_pair(
                va=va,
                vb=vb,
                a_notes=by_voice[va],
                b_notes=by_voice[vb],
                metre=metre,
            ))
    return faults


def _check_exposed_pair(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    bl: Fraction = bar_length(metre=metre)
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a_notes, b_notes=b_notes)
    for t in offsets:
        # Strong beats are the existing guard's job; a strong-beat exposed
        # second is already an unprepared_dissonance. This is the weak-beat
        # complement, so they never double-flag.
        if is_strong_beat_onset(onset=t, metre=metre):
            continue
        na: Note | None = _note_sounding_at(vnotes=a_notes, position=t)
        nb: Note | None = _note_sounding_at(vnotes=b_notes, position=t)
        assert na is not None and nb is not None, "common offset lost a note"
        # A LITERAL adjacent second only — the muddy close clash the ear
        # catches, not a compound 9th and not the wider dissonances (4ths,
        # 7ths) that are idiomatic in passing on a weak beat.
        if not (0 < abs(na.pitch - nb.pitch) <= PIECE_STEP_MAX_SEMITONES):
            continue
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        lower_notes: list[Note] = a_notes if na.pitch <= nb.pitch else b_notes
        if _is_pedal_at(vnotes=lower_notes, position=t, bl=bl):
            continue
        if not (
            _voice_leap_isolated(vnotes=a_notes, position=t)
            or _voice_leap_isolated(vnotes=b_notes, position=t)
        ):
            continue
        faults.append(PieceFault(
            kind="exposed_second",
            onset=t,
            voices=(va, vb),
            detail=(
                f"exposed vertical 2nd ({na.pitch} vs {nb.pitch}) on a weak "
                f"beat: a voice is leap-isolated (leapt in and out), so the "
                f"clash is unprepared and unresolved (#0062)"
            ),
        ))
    return faults


def _dissonance_justified(
    vnotes: list[Note],
    position: Fraction,
) -> bool:
    """True if this voice's note at *position* legitimises the dissonance.

    Two legitimate shapes (R015):
    - accented passing/neighbour: the note ATTACKS at *position*,
      approached by step from a contiguous predecessor, and leaves by
      step to a contiguous successor;
    - suspension: the note SUSTAINS into *position* (attacked earlier)
      and resolves DOWNWARD by step to a contiguous successor.
    """
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    cur: Note = vnotes[idx]
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    contiguous_next: bool = (
        nxt is not None and nxt.onset == cur.onset + cur.duration
    )

    if cur.onset < position:
        # Suspension: must resolve down by step, no exception.
        if not contiguous_next:
            return False
        drop: int = cur.pitch - nxt.pitch
        return 0 < drop <= PIECE_STEP_MAX_SEMITONES

    # Attacked here: accented passing tone / appoggiatura by step.
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    contiguous_prev: bool = (
        prv is not None and prv.onset + prv.duration == cur.onset
    )
    if not contiguous_prev or not contiguous_next:
        return False
    approached_by_step: bool = (
        0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    left_by_step: bool = (
        0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    return approached_by_step and left_by_step


# ---------------------------------------------------------------------------
# R016: section boundaries
# ---------------------------------------------------------------------------


def _check_section_boundaries(
    notes: list[Note],
    sections: list[PieceSection],
) -> list[PieceFault]:
    assert len(sections) > 0, "check_piece: empty section list"
    ordered: list[PieceSection] = sorted(sections, key=lambda s: s.start)
    for s in ordered:
        assert s.start < s.end, (
            f"check_piece: section {s.name!r} has start {s.start} >= end {s.end}"
        )
    for s1, s2 in zip(ordered, ordered[1:]):
        assert s1.end <= s2.start, (
            f"check_piece: sections {s1.name!r} and {s2.name!r} overlap"
        )

    faults: list[PieceFault] = []
    for n in notes:
        section: PieceSection | None = None
        for s in ordered:
            if s.start <= n.onset < s.end:
                section = s
                break
        if section is None:
            faults.append(PieceFault(
                kind="section_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"onset {n.onset} falls outside every section "
                    f"(R016: a note on or after its section's end is dropped)"
                ),
            ))
            continue
        if n.onset + n.duration > section.end:
            faults.append(PieceFault(
                kind="section_boundary",
                onset=n.onset,
                voices=(n.voice,),
                detail=(
                    f"note {n.onset}+{n.duration} crosses end {section.end} of "
                    f"section {section.name!r} (R016: truncate to the boundary)"
                ),
            ))
    return faults
