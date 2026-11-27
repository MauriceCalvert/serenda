"""Sweep for subjects that work in invertible double counterpoint at the octave,
tenth and twelfth, ideally with viable stretto.

Per sweep unit the bridge composes a batch of subjects and collects EVERY pair
their countersubject fills yield (subject_dcp_bridge.collect_pairs_via_solver, the
complex product -- no first-passer stop). Each collected pair then
passes the D013/R015 statement walk and the countersubject span law's ceiling
(`_statement_clean`, counterpoint.span_draw); its invertibility profile is
MEASURED once at pair export (counterpoint.certify, at 7/9/11 on the realised
derivative combinations) and READ here via DcpCertification.from_pair, and each is
scored for stretto: viable_stretto_offsets already restricts delays to the
first half of the subject, so every reported offset overlaps >= 50%.

Generation runs at the pipeline's tuned octave discipline (the brief's
inversion_distances stay [7]); pushing [7,9,11] into the brief would demand
strong-beat subject degrees inversion-safe against the TONIC ({1,3}), which
is empty on every dominant slot -- the space collapses -- and invertibility
is a property of the PAIR interval anyway, so it is certified post-hoc.

A survivor's countersubject must also MOVE: a CS that is a single note held
across the bar (a drone) certifies (a held consonance is invertible) and even
scores WELL on dovetailing (its one note sustains across every subject attack),
so neither the invertibility gate nor the rhythm-life SCORE removes it -- yet it
is not a countersubject, and downstream it cannot voice a skeleton (episode
planner needs >= 2 concurrent CS notes per zone). evaluate_pair therefore gates
on a hard rhythmic-motion floor (MIN_CS_ONSETS_PER_BAR) so a drone never enters
the ranked survivors or the committed library.

The library sweep's countersubjects re-strike at most LIBRARY_LINE_RESTRIKE_MAX notes each
(R1, operator ruling 2026-09-29). Their makers are capped by construction (counterpoint.law_restrike,
cs_build_state); `_statement_clean` re-reads CS1 (and the triple gate CS2) with the one counter
(counterpoint.line_restrikes), the falsifier. The cap is REQUIRED on every entry here (L031):
search_seed passes it through, and an imported subject (subject_dcp_import) passes None -- the
ruling caps the library sweep only. The subject line is its composer's to cap, never read here.
"""
import dataclasses
import logging
from pathlib import Path
from dataclasses import dataclass
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from counterpoint.certify import InvertibilityProfile, triple_profiles
from counterpoint.line_restrikes import restrikes
from subject_generator.subject_dcp_rhythm_life import (
    DOVETAIL_WEIGHT,
    RHYTHM_VARIETY_WEIGHT,
)
from counterpoint.span_windows import windowed_ceiling
from counterpoint.stretto_tail import companion_line
from theory.harmony_degrees import answer_pitch_levels
from subject_generator.subject_dcp_statement_gate import (
    cs_meets_onsets_per_bar,
    statement_beat_octaves,
    statement_pair_faults,
)
from subject_generator.subject_dcp_stretto_rank import (
    inversion_stretto_offsets,
    subject_inversion_stretto_richness,
    subject_stretto_richness,
)
from subject_generator.subject_dcp_triple_gate import (
    cs2_rhythm_life_metrics,
    cs_rhythm_life_metrics,
    triple_admitted,
)
from subject_generator.subject_dcp_bridge import collect_pairs_via_solver, sweep_pair_draws
from subject_generator.subject_dcp_certify import DcpCertification
from counterpoint.law_shadow import pair_shadows
from subject_generator.subject_dcp_class import pair_class_count
from subject_generator.subject_dcp_stretto import OffsetResult
from subject_generator.subject_dcp_stretto_offsets import viable_stretto_offsets

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DcpSubjectResult:
    """One certified survivor: the pair, its certification, its stretto, and the
    rhythmic life the countersubject achieved against the subject (cs_dovetail +
    cs_rhythm_changes -- reported and ranked on so the liveliest-CS survivors
    surface). The CS metrics default to 0 so test fixtures need not set them."""
    pair: GeneratedSubjectPair
    brief: ResolvedBrief
    seed: int
    certification: DcpCertification
    stretto_offsets: tuple[OffsetResult, ...]
    richness: float
    # The mirror stretto: the delays at which the subject strettos against its own
    # melodic inversion, and the same 50/30/20 richness over them. Default empty/0 so
    # test fixtures need not set them; a grail subject needs BOTH strettos.
    inversion_stretto_offsets: tuple[OffsetResult, ...] = ()
    inversion_richness: float = 0.0
    cs_dovetail: int = 0
    cs_rhythm_changes: int = 0
    # The third line's rhythmic life against the subject (design S8): a triple carries CS2
    # too, reported like CS1's. Default 0 so a 2-voice survivor is byte-identical.
    cs2_dovetail: int = 0
    cs2_rhythm_changes: int = 0
    # The harmonic skeleton the unit actually solved over (Roman numerals). Recorded on
    # the result so the catalogue writes the REAL skeleton, never the per-bar heuristic
    # annotation that used to stand in for it. Empty only in test fixtures.
    skeleton: tuple[str, ...] = ()
    # The three sounding pairs' invertibility profiles of a TRIPLE (design S8), computed ONCE
    # at evaluate time and carried so the manifest emitter (subject_dcp_report_survivor._emit_cs2)
    # reads them instead of recomputing counterpoint.certify.triple_profiles on every rewrite.
    # None for a 2-voice survivor (no CS2); test fixtures of 2-voice results need not set it.
    triple_profiles: dict[tuple[int, int], InvertibilityProfile] | None = None
    # The sweep UNIT this survivor came from -- (mode, opening_degree, seed) -- and its ORDINAL,
    # the position in that unit's own collection order. Stamped by search_seed/layer_one; the
    # rank uses them as the final, order-INDEPENDENT tiebreak so a --workers > 1 sweep ranks
    # identically however the pool completes its units. Defaults so fixtures need not set them.
    unit: tuple[str, int, int] = ("", 0, 0)
    ordinal: int = 0
    # M3c.1: the metric-class arrivals the pair sounds in its own lines (`subject_dcp_class.pair_class_count`), the
    # countersubject choice's price (`subject_dcp_result_rank`). Default 0 so fixtures need not set it.
    class_count: int = 0
    # The shadows the pair sounds against its subject (counterpoint.law_shadow.line_shadows: S x CS1, plus S x CS2 in a
    # triple) -- the minor countersubject choice's second price (subject_dcp_result_rank). Default 0 for fixtures.
    shadow_count: int = 0

    @property
    def cs_rhythm_life(self) -> int:
        """The composite CS rhythmic-life value ranked on: dovetailing plus
        rhythm variety, weighted exactly as the CS selection score weights them
        (countersubject_rhythm_life), so the tool ranks CS by the same measure
        the generator selected it under."""
        return (
            self.cs_dovetail * DOVETAIL_WEIGHT
            + self.cs_rhythm_changes * RHYTHM_VARIETY_WEIGHT
        )

    @property
    def is_prize(self) -> bool:
        """THE GRAIL: invertible at the TENTH AND TWELFTH (the valuable, voice-
        generating invertibilities) AND strettable against BOTH itself AND its
        melodic inversion -- the four properties at once (the holy grail of
        double counterpoint; grail gate added 2026-08-21). The OCTAVE stays dropped
        from the requirement (settled 2026-08-19): ANDing it in clamps the two-voice
        span to an octave and bans the strong-beat perfect 5th for nothing a fugal
        composer uses; a pair that also happens to be octave-invertible is not
        disqualified, merely not required. Surfaced in its own manifest span and
        always rendered as a demo regardless of rank, so it can never be buried."""
        certified: tuple[int, ...] = self.certification.certified_distances
        return (
            9 in certified and 11 in certified
            and bool(self.stretto_offsets)
            and bool(self.inversion_stretto_offsets)
        )

    @property
    def grail_quality(self) -> float:
        """Joint quality of the two strettos for a grail subject, in [0, 1]: the
        WEAKER of the self- and inversion-stretto richness (a grail is only as good
        as its weaker mirror), the value the prize stratum ranks on. 0.0 when either
        stretto is absent -- the grail is only reached with both."""
        if not (self.stretto_offsets and self.inversion_stretto_offsets):
            return 0.0
        return min(self.richness, self.inversion_richness)


def _statement_clean(*, pair: GeneratedSubjectPair, brief: ResolvedBrief, restrike_max: int | None) -> bool:
    """The production pair gate: the countersubject span law's ceiling -- the widest span Bach wrote over
    a subject this long, or over his longest for an import past it (counterpoint.span_windows,
    counterpoint_solver_legal_set.md sec 20) -- and, in the
    library sweep, CS1's re-strike cap (R1; None reads no cap), plus the D013/R015 statement walk in every
    journey mode. The subject's own compass is its composer's law (counterpoint.gesture_legal), and its re-strikes
    its library composer's refusal: the subject line is not read here."""
    cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
    if cs_span > windowed_ceiling(brief.subject_length_bars):
        return False
    if restrike_max is not None and restrikes(pair.cs1_pitch_levels, pair.cs1_alteration) > restrike_max:
        return False
    faults: list = statement_pair_faults(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        brief=brief,
        metre=pair.metre,
        subject_alteration=pair.subject_alteration,
        cs_alteration=pair.cs1_alteration,
    )
    # W4's law reaches the CP-SAT legal set only; a LINE frame's countersubject is constructed, so the
    # beat-octave refusal is taken here for it (statement_beat_octaves). An invertible frame's solve
    # already excludes the class.
    return not faults and (brief.invertible or statement_beat_octaves(pair=pair, brief=brief) == 0)


def collect_pairs(
    *, brief: ResolvedBrief, seed: int, restrike_max: int | None,
    harmonic_slots: list[str] | None = None, subjects: list[Subject] | None = None,
) -> tuple[list[GeneratedSubjectPair], list[str]]:
    """Every clean pair this unit's frame yields: composed subjects, each frozen against its
    countersubjects (design S8 and the complex product, sg_engaging_subjects_solution.md 4.3), each
    countersubject re-striking at most *restrike_max* notes.
    *harmonic_slots* pins the skeleton (the exhaustive skeleton sweep); None draws it from the
    seed. The pairs flow unchanged into evaluate_pair, which certifies + strettos each. Returns
    (pairs, the skeleton the unit solved over)."""
    return collect_pairs_via_solver(
        brief=brief, seed=seed, harmonic_slots=harmonic_slots, restrike_max=restrike_max, subjects=subjects,
    )


def _cs_has_rhythmic_motion(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief,
) -> bool:
    """Does the countersubject actually MOVE -- at least MIN_CS_ONSETS_PER_BAR
    attacks per bar? A single note held across the bar (the drone) scores 1/bar
    and is refused. This respects the prized dovetail texture (one voice sustains
    while the other moves, ruling 2026-07-20): a CS that holds under the subject's
    motion then moves still attacks >= 2/bar, so it clears the floor -- only the
    wholly inert line is removed. The floor is PER BAR (cs_meets_onsets_per_bar): a
    CS silent through bar 1 then busy in bar 2 is a per-bar drone the total count missed."""
    return cs_meets_onsets_per_bar(
        durations=list(pair.cs1_durations), metre=pair.metre,
        bars=brief.subject_length_bars,
        close_onset=sum(pair.subject_durations[:-1], Fraction(0)),
    )


def evaluate_pair(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, seed: int, restrike_max: int | None,
    fresh: bool = False,
) -> DcpSubjectResult | None:
    """Gate one collected pair: statement walk, countersubject motion, the second entry, then DCP
    certification for its frame (DcpCertification.admits). The certified distance set is what the output
    reports, ranked on an invertible frame so the tenth/twelfth-capable rise. A statement-clean pair does
    NOT certify at the octave by construction: a strong-beat fifth is clean upright and a struck fourth
    inverted, which is why a line frame, whose exposition sounds that inversion, requires the octave.
    *restrike_max* caps each countersubject's re-strikes (R1): the library sweep's LIBRARY_LINE_RESTRIKE_MAX,
    None for an imported subject's pairs."""
    if not _statement_clean(pair=pair, brief=brief, restrike_max=restrike_max):
        return None
    # Two cheap refusals before the certification cost. A countersubject that does not MOVE is
    # not a countersubject (the drone), and the SECOND entry must be clean too (stage D, operator
    # ruling 2026-09-02: REFUSE): the transported CS1 sounds against the answer in every
    # exposition, so a struck strong-beat dissonance there disqualifies the pair -- the
    # exposition is the one place every subject sounds. answer_clean is stamped by pair_export
    # (True by default, so a pair built without the stamp is not spuriously refused).
    if not _cs_has_rhythmic_motion(pair=pair, brief=brief) or not pair.answer_clean:
        return None
    certification: DcpCertification = DcpCertification.from_pair(pair)
    if not fresh and not certification.admits(invertible=brief.invertible):
        _logger.debug(
            "seed %d subject %s: not invertible where its %s frame needs (faults %s)",
            seed, pair.subject_degrees, "invertible" if brief.invertible else "line",
            certification.faults_by_distance,
        )
        return None
    # The triple gate (design S8 sec 3/6, subject_dcp_triple_gate): a cs2-bearing pair must
    # ALSO be statement-clean on its two new sounding pairs, its third line must MOVE, and
    # the whole triple must be ADMITTED (every pair octave-invertible AND the home tessitura
    # full-texture clean -- the reject-on-faulty of #0076). A 2-voice pair skips it entirely,
    # byte-identical.
    if pair.cs2_degrees is not None and not triple_admitted(pair=pair, brief=brief, restrike_max=restrike_max, require_octave=not fresh):
        return None
    offsets: list[OffsetResult] = viable_stretto_offsets(
        subject_degrees=pair.subject_degrees,
        subject_pitch_levels=list(pair.subject_pitch_levels),
        subject_durations=list(pair.subject_durations),
        answer_degrees=pair.answer_degrees,
        answer_pitch_levels=answer_pitch_levels(
            subject_degrees=pair.subject_degrees,
            answer_degrees=pair.answer_degrees,
            subject_pitch_levels=pair.subject_pitch_levels,
        ),
        answer_durations=list(pair.answer_durations),
        metre=pair.metre,
        key=pair.home_key,
        companion=companion_line(pair),
        subject_alteration=pair.subject_alteration,
        answer_alteration=pair.answer_alteration,
    )
    # The mirror stretto (subject vs its own melodic inversion): a grail subject
    # strettos against BOTH. Measured here so the prize gate and the joint-quality
    # rank see it, not just the demo writer.
    inv_offsets: list[OffsetResult] = inversion_stretto_offsets(pair=pair)
    # Only announce the noteworthy survivors (invertible beyond the octave) at
    # INFO -- octave-only double counterpoint is the baseline and would flood
    # the console; it is still kept and counted, logged at DEBUG.
    beyond_octave: tuple[int, ...] = tuple(
        d for d in certification.certified_distances if d != 7
    )
    level: int = logging.INFO if beyond_octave else logging.DEBUG
    _logger.log(
        level, "seed %d: DCP survivor %s invertible@%s%s",
        seed, pair.subject_degrees, list(certification.certified_distances),
        f" ({len(offsets)} stretto)" if offsets else "",
    )
    # Stamp the viable direct-stretto delays onto the PAIR as (offset, overlap, quality)
    # triples -- the same shape pair_from_survivor rebuilds from the manifest -- so a LIVE
    # sweep pair carries them too. Without this the demo of a streamed/top-N (live) pair
    # silently drops its Direct-stretto section (build_demo reads pair.stretto_offsets),
    # while a render-from-manifest pair shows it. The DcpSubjectResult keeps the richer
    # OffsetResult tuple the manifest/rank read.
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    pair = dataclasses.replace(
        pair,
        stretto_offsets=tuple(
            (o.offset, float(1 - o.offset / span), float(o.quality))
            for o in sorted(offsets, key=lambda r: r.offset)
        ),
        # The MIRROR stretto delays, stamped the same way so a LIVE (streamed/top-N) grail
        # pair carries them too -- without this the mirror-stretto treatment (duetto_genre.md
        # Device A/C) would silently vanish on a pair that never round-trips through the manifest.
        inversion_stretto_offsets=tuple(
            (o.offset, float(1 - o.offset / span), float(o.quality))
            for o in sorted(inv_offsets, key=lambda r: r.offset)
        ),
    )
    dovetail, changes = cs_rhythm_life_metrics(pair=pair)
    cs2_dovetail, cs2_changes = (
        cs2_rhythm_life_metrics(pair=pair) if pair.cs2_degrees is not None else (0, 0))
    # The triple's three-pair invertibility profiles, measured once here on the final pair so
    # the manifest emitter reads them off the result rather than recomputing per rewrite. None
    # for a 2-voice pair (no CS2), keeping a 2-voice survivor byte-identical.
    triple_profs = triple_profiles(pair) if pair.cs2_degrees is not None else None
    return DcpSubjectResult(
        pair=pair, brief=brief, seed=seed, certification=certification,
        stretto_offsets=tuple(sorted(offsets, key=lambda r: r.offset)),
        richness=subject_stretto_richness(pair=pair),
        inversion_stretto_offsets=tuple(sorted(inv_offsets, key=lambda r: r.offset)),
        inversion_richness=subject_inversion_stretto_richness(pair=pair),
        cs_dovetail=dovetail, cs_rhythm_changes=changes,
        cs2_dovetail=cs2_dovetail, cs2_rhythm_changes=cs2_changes,
        triple_profiles=triple_profs,
        # M3c.1: the metric class the pair sounds in its own lines -- the countersubject choice prices it
        # (subject_dcp_result_rank). A 3-voice survivor is not re-chosen (one CS1 per subject), so it carries 0.
        class_count=pair_class_count(pair=pair, brief=brief) if pair.cs2_degrees is None else 0,
        shadow_count=pair_shadows(pair),
    )


def search_seed(
    *, brief: ResolvedBrief, seed: int, restrike_max: int | None,
    harmonic_slots: list[str] | None = None, subjects: list[Subject] | None = None,
    checkpoints: Path | None = None, tempo: int = 110, develop_phrasing: bool = True,
) -> tuple[int, list[DcpSubjectResult]]:
    """One sweep unit (a seed, or a pinned skeleton with a deterministic
    seed): collect everything, gate everything, under one re-strike cap *restrike_max* for the
    countersubjects' makers and the gate alike. Returns the collected-pair count (for the
    manifest tally) and the survivors, each stamped with the skeleton the unit solved over."""
    if checkpoints is None:
        collected, skeleton = collect_pairs(
            brief=brief, seed=seed, harmonic_slots=harmonic_slots, restrike_max=restrike_max, subjects=subjects)
        return len(collected), _accepted_batch(collected, brief=brief, seed=seed, skeleton=skeleton,
                                               restrike_max=restrike_max, start=0)
    from subject_generator.subject_dcp_subject_progress import run_subject_draws
    from functools import partial
    draws, skeleton = sweep_pair_draws(
        brief=brief, seed=seed, harmonic_slots=harmonic_slots, restrike_max=restrike_max, subjects=subjects,
        develop_phrasing=develop_phrasing)
    pair_count, accepted_count = run_subject_draws(
        draws=draws, path=checkpoints, brief=brief, seed=seed, tempo=tempo,
        accept=partial(_accepted_batch, brief=brief, seed=seed, skeleton=skeleton, restrike_max=restrike_max))
    _logger.info("seed %d: %d pairs checked, %d certified combinations", seed, pair_count, accepted_count)
    return pair_count, []


def _accepted_batch(
    pairs: list[GeneratedSubjectPair], *, brief: ResolvedBrief, seed: int,
    skeleton: list[str], restrike_max: int | None, start: int,
) -> list[DcpSubjectResult]:
    unit = (brief.mode, brief.opening_degree, seed)
    accepted: list[DcpSubjectResult] = []
    for ordinal, pair in enumerate(pairs, start=start):
        result = evaluate_pair(pair=pair, brief=brief, seed=seed, restrike_max=restrike_max)
        if result is not None:
            accepted.append(dataclasses.replace(result, skeleton=tuple(skeleton), unit=unit, ordinal=ordinal))
    return accepted


# The dedup + ranking (rank_results / _capability_key / _dedup_key) live in
# subject_dcp_result_rank, and the quality-first library order in subject_dcp_quality_order --
# split out under M008; the pool imports rank_results from there.
