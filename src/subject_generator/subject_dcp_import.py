"""Run the DCP pipeline over ONE imported subject (operator request 2026-09-19).

The sweep composes a subject, freezes it, and solves its countersubject. An IMPORT replaces only
the first of those: `subject_import_build` reads the operator's `.mid` into the same frozen
`Subject`, and everything downstream is the sweep's own code, unchanged -- the countersubject
solve (`subject_dcp_bridge.frozen_subject_pairs`), the derived answer, the statement gate, the
invertibility certification and the stretto measurement (`subject_dcp_search.evaluate_pair`), and
the ranking (`subject_dcp_result_rank.rank_countersubjects`, the sweep's own capability order kept
per COUNTERSUBJECT because every row here shares one subject). CS2 is the existing layered sweep,
run afterwards over the imported frame.

An import writes BOTH frame kinds by default, because a GENRE chooses which it draws: the
invention draws the LINE frame (its countersubject constructed for its line), every other shipped
genre the INVERTIBLE one. A subject imported into only one of them would be unreachable from half
the roster, which is not what "a custom subject for a piece later" means.

The SKELETON is chosen by the SUBJECT. Every skeleton the frame admits is tried, and one is kept
only if the subject's last note lands on its final slot's triad (`gesture_legal.arrives`) -- the
subject chooses its own harmony rather than being told what it implies. The final slot is DRAWN
here rather than pinned to V (`draw_final`, operator ruling 2026-09-19): a sweep composes a subject
to fit its harmony, so the pin costs it nothing, but an import must fit the harmony to a GIVEN
line, and a given line may cadence onto its own tonic -- which the engine already accepts on a
1-bar frame, whose single slot IS the tonic.

A prize is not the point and not expected: the 1-bar sweep found 33 in 75,896 pairs, so an
imported subject will almost always list as `ordinary`. What it gets is a certified countersubject
and answer, which is what a piece needs to play it.
"""
import dataclasses
import functools
import logging
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate

from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from counterpoint.span_windows import window_bars
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_bridge import (
    arrival_degrees_for, frozen_subject_pairs, resolve_slots)
from subject_generator.subject_dcp_in_order import in_order
from subject_generator.subject_dcp_pool import enumerate_sweep_skeletons
from subject_generator.subject_dcp_result_rank import rank_countersubjects
from subject_generator.subject_dcp_search import DcpSubjectResult, evaluate_pair
from counterpoint.gesture_legal import arrives
from subject_generator.subject_dcp_tune_raises import keeps_tune_raises
from subject_generator.subject_import_spelling import SpellingFault, spelling_faults

_logger: logging.Logger = logging.getLogger("dcp_subject_import")

# Countersubject rhythm draws solved per invertibility mode, for the WHOLE import. The sweep spends
# 4 on each of its twelve composed subjects per unit; an import has ONE subject and all the budget,
# so it draws deeper -- the one subject is the operator's and deserves the best countersubject the
# solver finds. The budget is per IMPORT, not per skeleton: with the final slot drawn a long frame
# admits dozens of skeletons, and 24 draws on each would cost hours. Spread, with a floor so a
# many-skeleton frame still solves each one properly.
IMPORT_CS_DRAWS_PER_MODE: int = 24
_MIN_CS_DRAWS_PER_MODE: int = 4


def draws_per_skeleton(*, skeletons: int) -> int:
    """The per-mode countersubject draws each skeleton gets: the import's budget spread across
    them, never below the floor. One skeleton takes the whole budget, so every single-skeleton
    import solves exactly what it always did."""
    assert skeletons > 0, "a skeleton count is positive"
    return max(_MIN_CS_DRAWS_PER_MODE, IMPORT_CS_DRAWS_PER_MODE // skeletons)


def import_brief(*, subject: Subject, bars: int, harmonic_rhythm: str,
                 invertible: bool, opening_degree: int | None = None) -> ResolvedBrief:
    """The genre-free brief for an imported subject: its own mode, frame, opening degree, and the
    frame KIND its countersubject is built for -- the invertible frame (solved countersubjects) or
    its LINE frame (constructed ones), which is the one the invention draws. *opening_degree*
    overrides the subject's own first degree for a caller that reads no seat (the cantus
    variation's skeleton enumeration of a tune opening on any degree, partite_genre.md S13)."""
    return build_search_brief(
        mode="minor" if subject.home_key.endswith("m") else "major", seed=0, length_bars=bars,
        metre=subject.metre, harmonic_rhythm=harmonic_rhythm,
        opening_degree=subject.degrees[0] if opening_degree is None else opening_degree,
        invertible=invertible)


def _skeletons(*, brief: ResolvedBrief, harmonic_rhythm: str, prolong: bool = False) -> list[tuple[str, ...]]:
    """Every skeleton this frame can walk, the final slot drawn."""
    return enumerate_sweep_skeletons(
        mode=brief.mode, length_bars=brief.subject_length_bars, metre=brief.metre,
        harmonic_rhythm=harmonic_rhythm, draw_final=True, prolong=prolong)


def _faults(*, subject: Subject, brief: ResolvedBrief,
            skeleton: tuple[str, ...]) -> tuple[SpellingFault, ...]:
    """The notes this skeleton's slots cannot spell."""
    return spelling_faults(
        subject=subject, key=brief.home_key,
        slots=resolve_slots(home_key=brief.home_key, skeleton=list(skeleton),
                            n_bars=brief.subject_length_bars, metre=brief.metre))


def slot_onset_degrees(*, subject: Subject, slots: int) -> list[int]:
    """The subject's degree sounding as each of *slots* equal skeleton slots begins (a bar slot: its downbeat)."""
    length: Fraction = sum(subject.durations, Fraction(0)) / slots
    onsets: list[Fraction] = [Fraction(0)] + list(accumulate(subject.durations))[:-1]
    return [subject.degrees[bisect_right(onsets, length * k) - 1] for k in range(slots)]


def holds_its_onsets(*, subject: Subject, skeleton: tuple[str, ...]) -> bool:
    """Every slot's chord holds the subject note sounding as the slot begins."""
    return all(degree in arrival_degrees_for(numeral) for numeral, degree in zip(
        skeleton, slot_onset_degrees(subject=subject, slots=len(skeleton))))


def admitting_skeletons(*, subject: Subject, brief: ResolvedBrief,
                        harmonic_rhythm: str, tune_raises: bool = False,
                        pickup: int = 0, prolong: bool = False) -> list[tuple[str, ...]]:
    """Every skeleton this subject can actually be solved over: its last note is a chord tone of
    the final slot (`arrives`) AND every note it carries is one that skeleton's slots can SPELL
    (`subject_import_spelling`). The second is checked HERE, before any solving: a note the
    spelling table cannot offer makes every solve over that skeleton infeasible, so running them
    costs minutes and reports an empty result that looks like a counterpoint verdict and is not.

    A subject LONGER than Bach's longest mined class (a song tune, `span_windows.window_bars`) is
    harmonised by its own notes too: every slot's chord holds the note sounding as it begins
    (`holds_its_onsets`, operator ruling 2026-10-05). An 8-bar frame enumerates over a thousand
    skeletons and almost none of them fit the tune; a subject no longer than the mined classes keeps
    the 2026-09-19 rule unchanged, so a downbeat appoggiatura still imports there.

    *tune_raises* (the cantus variation Form's harmonisations of a given tune, partite_genre.md S3.4) also refuses a
    skeleton that does not license a tune-raised note in its slot by the checker's own warrant, or sounds that
    degree's natural form beside it (`subject_dcp_tune_raises.keeps_tune_raises`). False admits exactly as
    before.

    *pickup* (a tune carrying its pick-up at the end of its frame, `subject_import_tune`) is how many of the
    subject's last notes are the next statement's pick-up: the tune ARRIVES on the note before them. 0 reads the
    last note, exactly as before. *prolong* lets a slot hold the chord before it (a song tune's harmony standing
    across a bar line, `subject_dcp_harmony._slot_candidates`); False enumerates exactly as before."""
    assert 0 <= pickup < len(subject.degrees), f"a pick-up of {pickup} notes in a {len(subject.degrees)}-note line"
    long_subject: bool = window_bars(brief.subject_length_bars) < brief.subject_length_bars
    arriving: tuple[int, ...] = subject.degrees[:len(subject.degrees) - pickup]
    return [skeleton for skeleton in _skeletons(brief=brief, harmonic_rhythm=harmonic_rhythm, prolong=prolong)
            if arrives(arriving, arrival_degrees_for(skeleton[-1]))
            and (not long_subject or holds_its_onsets(subject=subject, skeleton=skeleton))
            and not _faults(subject=subject, brief=brief, skeleton=skeleton)
            and (not tune_raises or keeps_tune_raises(subject=subject, slots=resolve_slots(
                home_key=brief.home_key, skeleton=list(skeleton), n_bars=brief.subject_length_bars,
                metre=brief.metre)))]


def skeleton_refusal(*, subject: Subject, brief: ResolvedBrief, harmonic_rhythm: str) -> str:
    """WHY no skeleton admits this subject -- the two reasons are different faults with different
    fixes, so the caller must not report one as the other."""
    arriving: list[tuple[str, ...]] = [
        s for s in _skeletons(brief=brief, harmonic_rhythm=harmonic_rhythm)
        if arrives(subject.degrees, arrival_degrees_for(s[-1]))]
    if not arriving:
        return (f"the subject closes on degree {subject.degrees[-1]}, which is a chord tone of no "
                f"final slot this {brief.subject_length_bars}-bar {harmonic_rhythm}-rate frame can "
                f"end on. A subject must arrive on its closing harmony -- end the line on a chord "
                f"tone of one of the skeleton's reachable final chords")
    seen: dict[tuple, SpellingFault] = {
        (f.note, f.degree, f.alteration): f
        for s in arriving for f in _faults(subject=subject, brief=brief, skeleton=s)}
    if not seen:
        return (f"every one of the {len(arriving)} skeleton(s) this subject could close on spells it, but none "
                f"holds the note sounding as each of its {harmonic_rhythm} slots begins (`holds_its_onsets`, the "
                f"long-subject rule): some slot must hold two notes no one triad holds -- a tune closing 2-1 "
                f"inside its last bar, say. Import it at a faster harmonic rhythm (--harmonic-rhythm half_bar)")
    notes: str = "; ".join(
        f"note {f.note} (degree {f.degree} altered {f.alteration:+d})" for f in seen.values())
    return (f"every one of the {len(arriving)} skeleton(s) this subject could close on carries a "
            f"note it cannot SPELL: {notes}. The solver binds each attacked note to its slot's "
            f"WARRANTED spelling (counterpoint.counterpoint_spelling.cell_pos_midi_table) -- in a "
            f"minor key degrees 6 and 7 offer both forms, elsewhere only what the slot's chord "
            f"warrants, and nothing is ever LOWERED (sharp-only internal, #0360). This is a "
            f"chromaticism the diatonic legal set cannot carry, NOT a counterpoint verdict: "
            f"respell or remove those notes, or import in a key whose scale contains them")


def solve_skeleton(
    index: int, *, subject: Subject, brief: ResolvedBrief, skeletons: list[tuple[str, ...]],
    seed: int, draws: int,
) -> tuple[int, list[DcpSubjectResult]]:
    """The certified survivors of skeleton *index* (a process-pool task: module-level, so it
    pickles). Returns its collected-pair count beside them."""
    skeleton: tuple[str, ...] = skeletons[index]
    pairs: list[GeneratedSubjectPair] = frozen_subject_pairs(
        brief=brief, subject=subject, skeleton=list(skeleton), seed=seed + index,
        per_mode_limit=draws)
    unit: tuple[str, int, int] = (brief.mode, brief.opening_degree, seed + index)
    survivors: list[DcpSubjectResult] = []
    for ordinal, pair in enumerate(pairs):
        # restrike_max None: R1 caps the library sweep only; an imported subject's countersubjects are exempt.
        result: DcpSubjectResult | None = evaluate_pair(
            pair=pair, brief=brief, seed=seed + index, restrike_max=None)
        if result is not None:
            survivors.append(dataclasses.replace(
                result, skeleton=tuple(skeleton), unit=unit, ordinal=ordinal))
    return len(pairs), survivors


def solve_imported(
    *, subject: Subject, brief: ResolvedBrief, skeletons: list[tuple[str, ...]], seed: int,
    workers: int = 1,
) -> tuple[int, list[DcpSubjectResult]]:
    """Every certified survivor of the imported subject over *skeletons*, ranked. Returns the
    collected-pair tally (for the manifest header) beside them. The skeletons are independent, so
    they solve on *workers* processes; each keeps its own seed and the results are gathered in
    skeleton order, so the ranking is the serial run's whatever the worker count."""
    draws: int = draws_per_skeleton(skeletons=len(skeletons))
    task = functools.partial(solve_skeleton, subject=subject, brief=brief, skeletons=skeletons,
                             seed=seed, draws=draws)
    collected: int = 0
    survivors: list[DcpSubjectResult] = []
    for skeleton, (n_pairs, found) in zip(skeletons, in_order(
            task=task, count=len(skeletons), workers=workers)):
        collected += n_pairs
        survivors.extend(found)
        _logger.info("skeleton %s: %d pairs, %d certified so far",
                     list(skeleton), n_pairs, len(survivors))
    return collected, rank_countersubjects(results=survivors)
