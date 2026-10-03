"""The 3-voice layered sinfonia sweep (design S8, nvoice_cs2_source.md sec 5).

Split from subject_dcp_run under M008. Layer a third invertible line onto the committed
2-voice frame: read the 2-voice frame's committed manifest, layer CS2 on each
octave-invertible survivor (solve_layered, streamed on the pool via layer_one), gate the
triples (evaluate_pair -> certify_triple admission), and write the same manifest/demo family
into the 3-voice (`_3v`) frame folder -- NEVER overwriting the 2-voice library.

The 2-voice sweep orchestration (run_search, fresh generation over composed subjects) stays in
subject_dcp_run; this module is the additive sinfonia path it dispatches to for voice_count 3.
"""
import logging
from functools import partial
from itertools import zip_longest
from pathlib import Path

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_frame import (
    LIBRARY_ROOT,
    PRIZES_MANIFEST,
    frame_dirname,
)
from subject_generator.subject_dcp_output import clean_output_dir, rank_stems, write_top_n
from subject_generator.subject_dcp_pool import configure_logging, layer_one, run_pool
from subject_generator.subject_dcp_provenance import assert_swept_at, read_subject_source
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

# The rng seed base for the per-survivor CS2 draw (only affects which bass-mix rhythm
# templates solve_layered draws; deterministic per unit). Starts at the audition-seed
# convention's 1000 so a layered unit's seed never collides with a 2-voice sweep seed.
_LAYERED_SEED_BASE: int = 1000
# CS2 rhythm-template draws per survivor. Gate 0 measured >= 4/6 first-solutions clean, so a
# handful of draws reliably yields >= 1 admitted triple per octave-invertible survivor; the
# per-subject dedup (subject_dcp_result_rank) keeps one, so more draws only raise the odds.
LAYERED_DRAW_LIMIT: int = 8
# Triple counterpoint at the octave: both new pairs (S x CS2, CS1 x CS2) octave-invertible,
# the freedom the rotating-subject exposition needs (design S8 sec 2.1).
LAYERED_DISTANCES: tuple[int, int] = (7, 7)
# The octave interval number a committed S x CS1 must certify for the triple to be admissible
# (a non-octave S x CS1 can never yield an admitted triple, so it is not worth layering onto).
_OCTAVE_INTERVAL: int = 8


def _select_layer_survivors(*, manifest: dict, mode: str, max_units: int) -> list[dict]:
    """The committed 2-voice survivors to layer CS2 onto: every octave-invertible row across
    BOTH spans of the CURATED manifest -- the `subjects:` span (the --manifest-limit ranked
    top) UNIONED with the `prizes:` span (the full grail stratum), deduped by SUBJECT identity
    (a prize appears in both spans). The octave (0,1) invertibility is what the triple's
    admission requires. Reading `subjects:` alone would starve the sweep -- the joint 1-bar frame
    listed the top 500 of its 2,216 prizes, so 1,716 grail subjects would never have been layered; the
    union recovers them (operator ruling 2026-09-01: the CS2 layering input is the curated set,
    the retired complete `subject_all.yaml` is gone). The *mode* filter (major|minor|both) is
    applied BEFORE the max_units cap, so `--mode major --max-units 20` layers 20 MAJOR survivors,
    not 20 interleaved of which ~10 are major. When both modes survive, the cap INTERLEAVES them
    so a partial covering sweep reaches both (the ranked list front-loads grail-first, which
    skews to one mode)."""
    seen: set[tuple] = set()
    rows: list[dict] = []
    for r in (manifest.get("subjects") or []) + (manifest.get("prizes") or []):
        if _OCTAVE_INTERVAL not in {int(x) for x in (r.get("invertible_at") or [])}:
            continue
        # Dedup by the SUBJECT (mode + degree-contour + rhythm), the same identity
        # subject_dcp_result_rank._dedup_key ranks on -- NOT by `stem`, which is a rank-bound
        # NAME, not the subject (and null on every row of an un-finalized manifest, which a
        # stem-keyed dedup would collapse into one).
        identity: tuple = (
            r["home_mode"], tuple(r["subject_degrees"]), tuple(r["subject_durations"]))
        if identity in seen:
            continue
        seen.add(identity)
        rows.append(r)
    assert rows, (
        "the committed 2-voice frame has no octave-invertible survivor to layer CS2 onto -- "
        "the triple's admission needs S x CS1 octave-invertible; re-check the 2-voice library"
    )
    for r in rows:
        assert "harmonic_skeleton" in r, (
            f"2-voice survivor (seed {r.get('seed')}) predates the harmonic_skeleton field; "
            f"re-sweep the 2-voice frame so CS2 layers over its real skeleton"
        )
    if mode != "both":
        rows = [r for r in rows if r["home_mode"] == mode]
        assert rows, (
            f"no {mode} octave-invertible survivor in the committed 2-voice frame to layer onto"
        )
    if max_units <= 0:
        return rows
    if mode == "both":
        majors: list[dict] = [r for r in rows if r["home_mode"] == "major"]
        minors: list[dict] = [r for r in rows if r["home_mode"] == "minor"]
        rows = [r for pair in zip_longest(majors, minors) for r in pair if r is not None]
    return rows[:max_units]


def run_layered_sweep(
    *, mode: str, length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    n: int, tempo: int, out: Path, workers: int, log_file: Path | None,
    max_units: int, manifest_limit: int, setup_logging: bool = True,
) -> None:
    """The 3-voice sinfonia sweep (design S8): layer a third invertible line onto the
    committed 2-voice frame. *mode* filters which committed survivors are layered."""
    if setup_logging:
        configure_logging(log_file=log_file)
    import yaml
    # The triples layer onto the INVERTIBLE 2-voice frame, never a line frame: triple counterpoint
    # needs every pair octave-invertible (sg_engaging_subjects_solution.md 4.6).
    src_frame: str = frame_dirname(
        metre=metre, bars=length_bars, harmonic_rhythm=harmonic_rhythm, voice_count=2,
        invertible=True)
    # CS2 lays over the CURATED set (operator ruling 2026-09-01): _select_layer_survivors
    # unions the manifest's `prizes:` and `subjects:` spans, so the curated file carries the
    # whole layerable population -- the retired `subject_all.yaml` is gone.
    src_manifest: Path = LIBRARY_ROOT / src_frame / PRIZES_MANIFEST
    assert src_manifest.is_file(), (
        f"no committed 2-voice survivor set {src_frame!r}/{PRIZES_MANIFEST} to layer CS2 onto "
        f"(expected {src_manifest}); sweep + promote the 2-voice invention frame first "
        f"(tools/dcp_subject_search.py then tools/dcp_promote_subjects.py)"
    )
    manifest: dict = yaml.load(
        src_manifest.read_text(encoding="ascii"), Loader=yaml.CSafeLoader)
    # The LIBRARY sweep: CS2 re-strikes at most LIBRARY_LINE_RESTRIKE_MAX notes (R1, operator ruling
    # 2026-09-29), in the solve and the gate alike -- bound ONCE, for the check below and the gates.
    restrike_max: int = LIBRARY_LINE_RESTRIKE_MAX
    # The triples inherit their subjects and CS1 lines from the committed 2-voice frame, so they inherit its
    # stamp -- and that frame must have been swept under this same cap (addendum A10, D003), else it is re-swept.
    subject_source: dict[str, str | int] = read_subject_source(manifest)
    assert_swept_at(source=subject_source, restrike_max=restrike_max, frame=src_frame)
    rows: list[dict] = _select_layer_survivors(
        manifest=manifest, mode=mode, max_units=max_units)
    # The layered sweep KNOWS its frame (this metre/bars/hr at 3 voices), so it names its own
    # `_3v` subfolder under *out* -- like the campaign path -- rather than trusting --out to be
    # the correctly-named frame dir. So --out is the PARENT (output/subjects_dcp), matching the
    # promote/campaign layout, and a 3-voice run can never land in a 2-voice-named folder.
    frame_out: Path = out / frame_dirname(
        metre=metre, bars=length_bars, harmonic_rhythm=harmonic_rhythm, voice_count=3)
    _logger.info("=== SINFONIA layered sweep: %d survivor(s) from %s -> %s ===",
                 len(rows), src_frame, frame_out)
    frame_out.mkdir(parents=True, exist_ok=True)
    clean_output_dir(frame_out)
    manifest_path: Path = frame_out / PRIZES_MANIFEST
    frame: dict = {"metre": list(metre), "bars": length_bars,
                   "harmonic_rhythm": harmonic_rhythm, "voice_count": 3}
    unit_seeds: list[int] = [_LAYERED_SEED_BASE + i for i in range(len(rows))]

    def _rewrite(ranked: list[DcpSubjectResult], pairs: int,
                 completed_units: list[tuple[str, int, int]],
                 failed_units: list[tuple[str, int, int]]) -> None:
        # The curated manifest is the killed-run durable record (small); it is the only
        # manifest the sweep writes (the complete subject_all.yaml is retired). Every row is
        # NAMED by its rank at this rewrite (rank_stems), so a killed run's unlisted grails
        # keep their ranks and the record is finalizable (subject_dcp_finalize).
        write_dcp_manifest(
            results=ranked, stems=rank_stems(ranked),
            completed_units=completed_units, failed_units=failed_units,
            pairs_collected=pairs, path=manifest_path, subject_source=subject_source,
            skeletons_enumerated=None, list_limit=manifest_limit, frame=frame,
        )

    task = partial(layer_one, length_bars=length_bars, metre=metre,
                   harmonic_rhythm=harmonic_rhythm,
                   distances=LAYERED_DISTANCES, limit=LAYERED_DRAW_LIMIT,
                   restrike_max=restrike_max, price_shadow=True)
    pairs_collected, ranked, completed_units, failed_units = run_pool(
        seeds=unit_seeds, unit_args=rows,
        unit_id=lambda s, ua: (ua["home_mode"], int(ua["subject_degrees"][0]), s),
        task=task, workers=workers, log_file=log_file, rewrite_manifest=_rewrite,
    )
    stems: list[str] = write_top_n(ranked=ranked, n=n, out=frame_out, tempo=tempo)
    write_dcp_manifest(  # curated: the --manifest-limit best triples + prize span
        results=ranked, stems=stems,
        completed_units=completed_units, failed_units=failed_units,
        pairs_collected=pairs_collected, path=manifest_path, subject_source=subject_source,
        skeletons_enumerated=None, list_limit=manifest_limit, frame=frame,
    )
    write_frame_readme(frame_dir=frame_out)
    _logger.info(
        "SINFONIA DONE: %d survivor(s) layered, %d candidate triple(s), %d ADMITTED, "
        "demos written to %s", len(rows), pairs_collected, len(ranked), frame_out,
    )
    # A crashed layered unit is recorded (failed_units) with the partial results written, but
    # the run is not complete -- fail non-zero (never swallowed), like the 2-voice sweep.
    assert not failed_units, (
        f"{len(failed_units)} layered unit(s) crashed: {sorted(failed_units)} -- see the "
        f"manifest's failed_units. Re-run the sweep; the exit is non-zero."
    )
