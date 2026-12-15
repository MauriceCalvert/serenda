"""Process-pool executor for the DCP subject sweep (tools/dcp/dcp_subject_search.py).

The per-unit tasks and the logging setup. Split out of the CLI facade under
M008; the streaming pool loop that runs them lives in subject_dcp_stream. The
orchestrator (subject_dcp_run) and the thin tool import these. A008/A009: the
imperative shell (process pool, file IO) lives here, in subject_dcp_stream and
in subject_dcp_run, never in the pure search/certify core.
"""
import logging
from pathlib import Path
from collections.abc import Callable

from common.domain import ResolvedBrief, Subject
from subject_generator.subject_dcp_complex import PairDraw

from subject_generator.subject_dcp_search import (
    DcpSubjectResult,
    search_seed,
)

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
_LOG_FORMAT: str = "%(asctime)s %(levelname)s %(name)s: %(message)s"

# Per-candidate pipeline loggers quieted to WARNING during a sweep. Each unit
# gates every pair its composed subjects collect, so it runs hundreds of statement-gate
# check_piece calls; their INFO diagnostics (out-of-compass range notes,
# parallel rejections, per-candidate "passed all gates") would flood the
# watched log thousands of lines deep -- a 3-unit confirm run logged 24,704
# range lines alone. None are sweep progress and all
# are still acted on as return values; the sweep's own INFO lines (DCP survivors,
# the per-unit funnel and overall progress) stay. WARNING/ERROR from these loggers
# still surface.
_QUIET_LOGGERS: tuple[str, ...] = (
    "checker.piece_checker",
)

UnitResult = tuple[int, list[DcpSubjectResult]]


def configure_logging(*, log_file: Path | None) -> None:
    """Console INFO logging, optionally mirrored to *log_file* so a detached
    sweep can be watched live (Get-Content -Wait / tail -f). Quiets the noisy
    per-candidate pipeline loggers to WARNING (runs in every worker via the
    pool initializer, where the noise is generated)."""
    logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
    for name in _QUIET_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
    if log_file is None:
        return
    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler: logging.FileHandler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logging.getLogger().addHandler(handler)


SweepUnit = tuple[str, int, tuple[str, ...] | None]
MappedUnit = tuple[str, int, tuple[str, ...] | None, list[Subject]]


def search_one(
    seed: int, unit: SweepUnit | MappedUnit, *,
    length_bars: int, metre: tuple[int, int], harmonic_rhythm: str, restrike_max: int | None,
    invertible: bool = True, checkpoints: Path | None = None, tempo: int = 110,
    develop_phrasing: bool = True, filters: dict[str, int] | None = None,
) -> UnitResult:
    """Build the genre-free frame for one sweep unit and run its search (process-pool
    task; the brief builds inside the worker). *unit* is
    (mode, opening_degree, skeleton): mode is major|minor, opening_degree is the
    swept opening dimension (1 tonic | 5 dominant), and skeleton pins the harmonic
    skeleton (--skeletons mode) or is None to draw it from the seed. *invertible* False
    sweeps a LINE frame (sg_engaging_subjects_solution.md 4.6). *restrike_max* is the
    countersubjects' re-strike cap the sweep binds (R1). (seed/unit are positional:
    the pool feeds them.)"""
    from subject_generator.subject_dcp_brief import build_search_brief
    mode, opening_degree, skeleton = unit[:3]
    brief = build_search_brief(
        mode=mode, seed=seed, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
        opening_degree=opening_degree, invertible=invertible,
    )
    if filters is not None:
        from subject_generator.subject_dcp_filtered_unit import search_filtered
        assert checkpoints is not None and len(unit) == 4, "filtered sweeps need mapped subjects and receipts"
        return search_filtered(brief=brief, seed=seed, restrike_max=restrike_max,
                               skeleton=list(skeleton) if skeleton is not None else None,
                               subjects=unit[3], path=checkpoints, tempo=tempo,
                               develop_phrasing=develop_phrasing, filters=filters)
    return search_seed(
        brief=brief, seed=seed, restrike_max=restrike_max,
        harmonic_slots=list(skeleton) if skeleton is not None else None,
        subjects=unit[3] if len(unit) == 4 else None, checkpoints=checkpoints, tempo=tempo,
        develop_phrasing=develop_phrasing,
    )


def layer_one(
    seed: int, row: dict, *,
    length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    distances: tuple[int, int], limit: int, restrike_max: int | None, price_shadow: bool,
    checkpoints: Path | None = None, tempo: int = 110, develop_phrasing: bool = False,
) -> UnitResult:
    """Layer CS2 onto one committed S+CS1 survivor and gate the resulting triples (the
    3-voice sinfonia sweep's per-unit task, design S8). *row* is a committed 2-voice
    manifest survivor; the frozen S/CS1 come from its subject_*/cs_* fields and its own
    recorded harmonic_skeleton. Returns (candidate-triple count, admitted survivors) --
    the same _UnitResult shape search_one returns, so run_pool streams it identically.
    *restrike_max* caps the solve and the gate alike (R1: the layered sweep's cap, None for an
    imported pair); *price_shadow* prices CS2 landing on the subject's note (the library sweep's True).
    (seed/row are positional: the pool feeds them.)"""
    from fractions import Fraction
    from functools import partial
    from counterpoint.solve_layered import FrozenVoice
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_bridge import layer_cs2_on_survivor
    from subject_generator.subject_dcp_search import _accepted_batch
    # The layered brief opens on the COMMITTED survivor's own opening degree (its first
    # subject degree), not the sweep default of 1: a V-opening survivor must layer, answer and
    # certify as the dominant-opening subject it is, matching the render path (pair_from_survivor).
    opening_degree: int = int(row["subject_degrees"][0])
    brief = build_search_brief(
        mode=row["home_mode"], seed=seed, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm, voice_count=3,
        opening_degree=opening_degree,
    )
    subject = FrozenVoice(
        degrees=[int(d) for d in row["subject_degrees"]],
        durations=[Fraction(s) for s in row["subject_durations"]],
        pitch_levels=[int(p) for p in row["subject_pitch_levels"]],
        alteration=row.get("subject_alteration"),
    )
    cs1 = FrozenVoice(
        degrees=[int(d) for d in row["cs_degrees"]],
        durations=[Fraction(s) for s in row["cs_durations"]],
        pitch_levels=[int(p) for p in row["cs_pitch_levels"]],
        alteration=row.get("cs_alteration"),
    )
    skeleton: list[str] = [str(x) for x in row["harmonic_skeleton"]]
    draw = partial(layer_cs2_on_survivor, brief=brief, subject=subject, cs1=cs1, skeleton=skeleton,
                   distances=distances, seed=seed, limit=limit, restrike_max=restrike_max, price_shadow=price_shadow,
                   develop_phrasing=develop_phrasing)
    accept = partial(_accepted_batch, brief=brief, seed=seed, skeleton=skeleton, restrike_max=restrike_max)
    if checkpoints is not None:
        return _checkpoint_layer(row=row, brief=brief, paths=checkpoints, tempo=tempo, draw=draw, accept=accept)
    pairs = draw()
    return len(pairs), accept(pairs, start=0)


def row_subject(*, row: dict, brief: ResolvedBrief) -> Subject:
    """A committed manifest row's subject line as the frozen `Subject` the sweep solves against, in *brief*'s key and
    metre: its degrees, contour, rhythm, colour and head length, with no gesture recipe (a layered row carries none)."""
    from fractions import Fraction
    from counterpoint.pair_export import subject_zones
    from counterpoint.subject_search_meterless import UNMETERED_GESTURE

    levels = tuple(row["subject_pitch_levels"])
    return Subject(
        degrees=tuple(row["subject_degrees"]), pitch_levels=levels,
        durations=tuple(Fraction(d) for d in row["subject_durations"]),
        alteration=tuple(row["subject_alteration"]) if row.get("subject_alteration") else None,
        zones=subject_zones(len(levels), head_notes=row["kopfmotiv_notes"]),
        gesture=UNMETERED_GESTURE, home_key=brief.home_key, metre=brief.metre)


def _checkpoint_layer(
    *, row: dict, brief: ResolvedBrief, paths: Path, tempo: int, draw: PairDraw,
    accept: Callable[..., list[DcpSubjectResult]],
) -> UnitResult:
    from subject_generator.subject_dcp_subject_progress import run_subject_draws

    subject = row_subject(row=row, brief=brief)
    context = repr((row["cs_degrees"], row["cs_pitch_levels"], row["cs_durations"], row.get("cs_alteration"),
                    row["harmonic_skeleton"]))
    count, _ = run_subject_draws(draws=iter(((subject, draw),)), path=paths, brief=brief, seed=brief.seed,
                                 tempo=tempo, accept=accept, context=context)
    return count, []


def enumerate_sweep_skeletons(
    *, mode: str, length_bars: int, metre: tuple[int, int],
    harmonic_rhythm: str, draw_final: bool = False, prolong: bool = False,
) -> list[tuple[str, ...]]:
    """Every harmonic skeleton the frame can draw for *mode* -- the --skeletons
    axis. Enumerated per mode: major and minor walk different progression
    graphs, so a "both" sweep enumerates each. *draw_final* lifts the pinned final
    V and *prolong* lets a slot hold the chord before it (subject_dcp_harmony);
    False is the sweep's own space, unchanged."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_harmony import enumerate_harmonic_skeletons
    brief = build_search_brief(
        mode=mode, seed=0, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
    )
    return enumerate_harmonic_skeletons(
        brief=brief, length_bars=brief.subject_length_bars, draw_final=draw_final,
        prolong=prolong,
    )
