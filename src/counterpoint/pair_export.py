# Degree convention: 1-based (tonic=1, leading tone=7)

"""Convert a solved pair to the engine's GeneratedSubjectPair (design S5/S8).

The library the compose path draws from is GeneratedSubjectPairs; this maps the solver's
realised two-voice material onto that contract, and is where the pair's INVERTIBILITY
PROFILE is measured and STAMPED (counterpoint.certify) -- the single source of truth
(settled 2026-08-19). The DCP layer downstream READS `invertible_at` / `inversion_shifts`
off the pair rather than re-certifying it; the profile is a property of the concrete
pitches, so it is computed once, here, when the pair is finalised.

The answer is computed by the copied transform for the pair's own output -- the answer
CO-LEGALITY constraint (CS1 clean vs the answer as well as the subject) is a separate,
still-unbuilt layer (design S5); until it lands the answer here is a derived line, not a
co-constrained one.
"""
import dataclasses

from common.domain import GeneratedSubjectPair, Subject, SubjectZones
from counterpoint.answer import derive_answer_type, generate_answer
from counterpoint.answer_transposition import answer_alterations
from counterpoint.certify import answer_profile, invertibility_profile
from counterpoint.extract import SolvedPair, VoiceLine


def subject_zones(n: int, head_notes: int | None,
                  spin_notes: int | None = None) -> SubjectZones:
    """Head/spin/cadence boundaries for an n-note subject. A manifest row records its head's
    note count (`kopfmotiv_notes`), which the render path (subject_dcp_render) passes as
    *head_notes*; with None an n-proportional heuristic stands (head ~1/4, spin ~3/4) -- a
    line that no composer zoned, such as a bare legal-set solve.

    *spin_notes* is the composer's own FORTSPINNUNG boundary, recorded by a manifest row as
    `fortspinnung_notes` (#0496). Before it existed the row stored the head alone and this
    function re-guessed the spin boundary at `round(n * 0.7)` -- so the split the episode planner
    spun was a proportion, not the split the composer built, and the two disagree systematically:
    the composer closes on a one-note kadenz while the heuristic hands it `0.3n`, moving notes out
    of the spin zone and leaving `fortspinnung` viable in only 7 of 33 prize rows. None keeps the
    heuristic exactly, so a manifest written before the field existed renders byte-for-byte as it
    did."""
    kopf: int = min(head_notes, n) if head_notes is not None else max(2, round(n * 0.25))
    if spin_notes is not None:
        fort: int = min(max(spin_notes, kopf), n)
    else:
        fort = max(kopf, min(n - 1, max(kopf + 1, round(n * 0.7))))
    return SubjectZones(kopfmotiv_end=kopf, fortspinnung_end=fort, kadenz_end=n, codetta_end=None)


def _alteration(line: VoiceLine) -> list[int] | None:
    """The per-note alteration list, or None when the line is wholly diatonic (matching
    GeneratedSubjectPair's convention that None means no chromatic colour)."""
    return list(line.alterations) if any(line.alterations) else None


def _assert_frozen_subject(line: VoiceLine, subject: Subject) -> None:
    """The product-B invariant (sg_engaging_subjects_solution.md 6, session 2): the CS solve PINS the
    composed subject, so voice 0 comes back as exactly that subject -- degrees, contour, rhythm and
    spelling. A subject bent for its countersubject is the rut's second cause: refused, never exported."""
    composed: tuple = (list(subject.degrees), list(subject.pitch_levels), list(subject.durations),
                       list(subject.alteration) if subject.alteration is not None else None)
    solved: tuple = (line.degrees, line.pitch_levels, line.durations, _alteration(line))
    assert solved == composed, (
        f"the frozen-subject solve ALTERED the composed subject {subject.gesture!r}: solved {solved} "
        f"!= composed {composed}; law_freeze must pin voice 0 cell by cell")


def to_generated_pair(solved: SolvedPair, subject: Subject | None = None,
                      cs1_transform: str = "counterpoint_solver") -> GeneratedSubjectPair:
    """*subject* is the composed product-A subject a frozen-subject (complex) solve pinned to voice 0:
    its TRUTHFUL zones replace the head-length heuristic -- so the answer and the answer-clean verdict
    are derived from the real head, the head the manifest row's `kopfmotiv_notes` records -- and its
    gesture and sounding travel onto the pair. None for a layered (CS2) solve, whose frozen subject is a
    manifest row, or a bare legal-set solve. *cs1_transform* names
    what made the countersubject: the solver, or a line frame's constructed countersubject
    (`counterpoint.cs_build_pairs`, sg_engaging_subjects_solution.md 4.7)."""
    subj: VoiceLine = solved.voices[0]
    cs: VoiceLine = solved.voices[1]
    # The third line of a layered triple (design S8); None on a 2-voice solve, leaving
    # every cs2 field None exactly as before (byte-identical for the 2-voice library).
    cs2: VoiceLine | None = solved.voices[2] if len(solved.voices) >= 3 else None
    if subject is not None:
        _assert_frozen_subject(subj, subject)
    zones: SubjectZones = subject.zones if subject is not None else subject_zones(
        len(subj.degrees), head_notes=None)
    # The answer type is DERIVED from the subject (tonal when the head emphasises the
    # dominant -- a structural degree 5 in the head, counterpoint.answer.tonal_notes -- else real), never a caller default.
    # The HEAD length is the pair's kopfmotiv, so the tonal mutation is bounded to the real head.
    answer_type: str = derive_answer_type(
        subject_degrees=subj.degrees, subject_pitch_levels=subj.pitch_levels,
        head_len=zones.kopfmotiv_end,
    )
    answer_degrees, answer_durations = generate_answer(
        subject_degrees=subj.degrees, subject_pitch_levels=subj.pitch_levels, subject_durations=subj.durations,
        answer_type=answer_type, head_len=zones.kopfmotiv_end,
    )
    pair: GeneratedSubjectPair = GeneratedSubjectPair(
        subject_degrees=subj.degrees, subject_durations=subj.durations,
        answer_degrees=answer_degrees, answer_durations=answer_durations, answer_type=answer_type,
        cs1_degrees=cs.degrees, cs1_durations=cs.durations,
        cs2_degrees=cs2.degrees if cs2 is not None else None,
        cs2_durations=cs2.durations if cs2 is not None else None,
        subject_pitch_levels=subj.pitch_levels, cs1_pitch_levels=cs.pitch_levels,
        cs2_pitch_levels=cs2.pitch_levels if cs2 is not None else None,
        zones=zones,
        home_key=solved.frame.key, metre=solved.frame.metre,
        gesture=subject.gesture if subject is not None else None,
        subject_sounding=(list(subject.sounding)
                          if subject is not None and subject.sounding is not None else None),
        cs1_transform=cs1_transform,
        cs2_transform="counterpoint_solver" if cs2 is not None else None,
        subject_alteration=_alteration(subj), cs1_alteration=_alteration(cs),
        # The answer sounds an EXACT transposition of the subject (#0436), its accidentals included.
        answer_alteration=answer_alterations(
            subject_degrees=subj.degrees, subject_pitch_levels=subj.pitch_levels,
            subject_alteration=_alteration(subj), answer_type=answer_type,
            head_len=zones.kopfmotiv_end, key=solved.frame.key),
        cs2_alteration=_alteration(cs2) if cs2 is not None else None,
    )
    # Measure the (0,1) S x CS1 invertibility profile ONCE, on the finalised concrete pitches,
    # and stamp it (settled 2026-08-19): downstream reads it off the pair, never re-certifies.
    # A triple's two CS2-pair profiles are NOT stamped -- they are recomputed at emit by
    # counterpoint.certify.triple_profiles (design S8 sec 4.3, the recompute option). The
    # answer_clean verdict (the transported CS1 vs the answer, stage D) is stamped here too.
    profile = invertibility_profile(pair)
    return dataclasses.replace(
        pair,
        invertible_at=profile.distances,
        inversion_shifts=tuple((d, profile.shift_by_distance[d]) for d in profile.distances),
        answer_clean=answer_profile(pair),
    )
