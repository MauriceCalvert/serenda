# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The CS rhythmic-life metrics and the CS2 TRIPLE gate (design S8, nvoice_cs2_source.md).

Split from subject_dcp_search under M008. Two cohesive concerns:

  * the (dovetail, rhythm_changes) rhythmic-life measure of a countersubject against its
    subject -- reported and ranked so the liveliest CS surfaces (CS1 AND, for a triple, CS2);
  * the CS2 gate: a cs2-bearing pair must be statement-clean on its two NEW sounding pairs,
    its third line must MOVE, and the whole triple must be ADMITTED (every pair
    octave-invertible AND the home tessitura full-texture clean -- counterpoint.certify). In the
    layered library sweep CS2 also re-strikes at most LIBRARY_LINE_RESTRIKE_MAX notes (R1, operator
    ruling 2026-09-29; the one counter, counterpoint.line_restrikes): *restrike_max* is REQUIRED,
    None for an imported pair's layering.

evaluate_pair (subject_dcp_search) calls `triple_admitted` and the rhythm-life measures; a
2-voice pair never reaches the CS2 gate, so this module is inert on the 2-voice path.
"""
import logging
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.certify import certify_triple
from counterpoint.line_restrikes import restrikes
from subject_generator.subject_dcp_fixedvoice import FixedVoice
from subject_generator.subject_dcp_rhythm_life import (
    count_rhythm_changes,
    dovetail_score,
)
from counterpoint.span_windows import windowed_ceiling
from subject_generator.subject_dcp_statement_gate import (
    cs_meets_onsets_per_bar,
    statement_pair_faults,
)
from theory.metre import build_onset_list

_logger: logging.Logger = logging.getLogger(__name__)


def _rhythm_life_metrics(
    *, pair: GeneratedSubjectPair, cs_durations: list,
) -> tuple[int, int]:
    """(dovetail, rhythm_changes) of a countersubject rhythm against the pair's subject.
    Pure and read-only (countersubject_rhythm_life); shared by the CS1 and CS2 measures so
    the third line is scored by the identical authority."""
    subject: FixedVoice = FixedVoice(
        degrees=list(pair.subject_degrees),
        durations=list(pair.subject_durations),
        onsets=build_onset_list(durations=list(pair.subject_durations)),
        distance=7,
        pitch_levels=list(pair.subject_pitch_levels),
    )
    cs_onsets: list = build_onset_list(durations=list(cs_durations))
    dovetail: int = dovetail_score(
        cs_onsets=cs_onsets, cs_durations=list(cs_durations),
        fixed_voices=[subject],
    )
    changes: int = count_rhythm_changes(cs_durations=list(cs_durations))
    return dovetail, changes


def cs_rhythm_life_metrics(pair: GeneratedSubjectPair) -> tuple[int, int]:
    """(dovetail, rhythm_changes) of the pair's CS1 against its subject -- reported and
    ranked so the liveliest-CS survivors surface."""
    return _rhythm_life_metrics(pair=pair, cs_durations=list(pair.cs1_durations))


def cs2_rhythm_life_metrics(pair: GeneratedSubjectPair) -> tuple[int, int]:
    """(dovetail, rhythm_changes) of a triple's CS2 against its subject (design S8) --
    the same measure, on the third line."""
    assert pair.cs2_durations is not None, "cs2_rhythm_life_metrics needs a triple"
    return _rhythm_life_metrics(pair=pair, cs_durations=list(pair.cs2_durations))


def _cs2_statement_clean(*, pair: GeneratedSubjectPair, brief: ResolvedBrief, restrike_max: int | None) -> bool:
    """The triple's two NEW sounding pairs pass the same statement gate CS1 does (design
    S8 sec 3): the countersubject span law's ceiling on CS2 (counterpoint.span_draw) and, in the
    library sweep, its re-strike cap (R1; None reads no cap), then the
    D013/R015 statement walk + the #0067 crossed-minor-2nd on (subject, CS2) AND (CS1, CS2).
    statement_pair_faults is cs-role-agnostic (upper role vs lower role), so CS1 takes the upper
    role against CS2 below it."""
    assert pair.cs2_pitch_levels is not None and pair.cs2_durations is not None
    cs2_span: int = max(pair.cs2_pitch_levels) - min(pair.cs2_pitch_levels)
    if cs2_span > windowed_ceiling(brief.subject_length_bars):
        return False
    if restrike_max is not None and restrikes(pair.cs2_pitch_levels, pair.cs2_alteration) > restrike_max:
        return False
    if statement_pair_faults(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs2_degrees, cs_durations=pair.cs2_durations,
        cs_pitch_levels=pair.cs2_pitch_levels, brief=brief, metre=pair.metre,
        subject_alteration=pair.subject_alteration, cs_alteration=pair.cs2_alteration,
    ):
        return False
    return not statement_pair_faults(
        subject_degrees=pair.cs1_degrees, subject_durations=pair.cs1_durations,
        subject_pitch_levels=pair.cs1_pitch_levels,
        cs_degrees=pair.cs2_degrees, cs_durations=pair.cs2_durations,
        cs_pitch_levels=pair.cs2_pitch_levels, brief=brief, metre=pair.metre,
        subject_alteration=pair.cs1_alteration, cs_alteration=pair.cs2_alteration,
    )


def _cs2_has_rhythmic_motion(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> bool:
    """CS2 must MOVE like CS1 -- at least MIN_CS_ONSETS_PER_BAR attacks in EVERY bar
    (cs_meets_onsets_per_bar, the same per-bar floor CS1 clears). The third voice is a
    subject-bearing imitative line (R1.3), never a bass drone or a per-bar drone."""
    assert pair.cs2_durations is not None
    return cs_meets_onsets_per_bar(
        durations=list(pair.cs2_durations), metre=pair.metre,
        bars=brief.subject_length_bars,
        close_onset=sum(pair.subject_durations[:-1], Fraction(0)),
    )


def triple_admitted(*, pair: GeneratedSubjectPair, brief: ResolvedBrief, restrike_max: int | None,
                    require_octave: bool = True) -> bool:
    """Does a cs2-bearing pair pass the whole triple gate (design S8 sec 3/6)? Clean on
    both new sounding pairs (CS2 within *restrike_max* re-strikes when capped), a moving third
    line, AND admitted by certify_triple (every
    pair octave-invertible + the home tessitura full-texture clean -- the reject-on-faulty
    of #0076). certify_triple runs the real check_piece, so the solve's per-pair
    approximation (Gate 0: it may leave masked_resolution etc.) is completed here."""
    if not _cs2_statement_clean(pair=pair, brief=brief, restrike_max=restrike_max):
        return False
    if not _cs2_has_rhythmic_motion(pair=pair, brief=brief):
        return False
    if not certify_triple(pair, pair.home_key, pair.metre, require_octave=require_octave).admitted:
        _logger.debug(
            "subject %s: triple NOT admitted (a pair non-octave-invertible or the home "
            "tessitura full-texture faulty)", pair.subject_degrees,
        )
        return False
    return True
