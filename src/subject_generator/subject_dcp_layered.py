"""Layer CS2 onto the frozen two-voice frame, with per-combination checkpoints."""
import logging
from functools import partial
from itertools import zip_longest
from pathlib import Path

import yaml

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST, frame_dirname
from subject_generator.subject_dcp_mapping import MAX_SUBJECT_BARS
from subject_generator.subject_dcp_pool import configure_logging, layer_one
from subject_generator.subject_dcp_provenance import assert_swept_at, read_subject_source
from subject_generator.subject_dcp_stream import run_pool, settle_failed_units
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD, record_progress

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
_LAYERED_SEED_BASE: int = 1000
LAYERED_DRAW_LIMIT: int = 8
LAYERED_DISTANCES: tuple[int, int] = (7, 7)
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



def _layer_manifest(*, source: Path, snapshot: Path) -> dict:
    """Freeze the source manifest on first use so resume works from identical input."""
    original = snapshot if snapshot.is_file() else source
    assert original.is_file(), f"no two-voice source at {source}; sweep and promote this frame first"
    text = original.read_text(encoding="utf-8")
    if original != snapshot:
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        pending = snapshot.with_suffix(".pending")
        pending.write_text(text, encoding="utf-8")
        pending.replace(snapshot)
    return yaml.load(text, Loader=yaml.CSafeLoader)


def run_layered_sweep(
    *, mode: str, length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    tempo: int, out: Path, workers: int, log_file: Path | None,
    max_units: int, setup_logging: bool = True, develop_phrasing: bool = True,
) -> None:
    """Try CS2 against each eligible frozen pair and save each result immediately."""
    assert 1 <= length_bars <= MAX_SUBJECT_BARS, f"layered frame has {length_bars} bars; expected one or two"
    if setup_logging:
        configure_logging(log_file=log_file)
    src_frame = frame_dirname(metre=metre, bars=length_bars, harmonic_rhythm=harmonic_rhythm)
    frame_out = out / frame_dirname(metre=metre, bars=length_bars, harmonic_rhythm=harmonic_rhythm, voice_count=3)
    manifest = _layer_manifest(source=LIBRARY_ROOT / src_frame / PRIZES_MANIFEST,
                               snapshot=frame_out / "layer_source.yaml")
    source = read_subject_source(manifest)
    cap: int = LIBRARY_LINE_RESTRIKE_MAX
    assert_swept_at(source=source, restrike_max=cap, frame=src_frame)
    rows = _select_layer_survivors(manifest=manifest, mode=mode, max_units=max_units)
    frame = {"metre": list(metre), "bars": length_bars, "harmonic_rhythm": harmonic_rhythm, "voice_count": 3}
    record = frame_out / SWEEP_RECORD

    def rewrite(pairs: int,
                complete: list[tuple[str, int, int]], failed: list[tuple[str, int, int]]) -> None:
        record_progress(path=record, frame=frame, source=source, count=pairs, complete=complete, failed=failed)

    task = partial(layer_one, length_bars=length_bars, metre=metre, harmonic_rhythm=harmonic_rhythm,
                   distances=LAYERED_DISTANCES, limit=LAYERED_DRAW_LIMIT, restrike_max=cap, price_shadow=True,
                   checkpoints=frame_out / CANDIDATE_DIR, tempo=tempo, develop_phrasing=develop_phrasing)
    if not record.exists():
        rewrite(0, [], [])
    count, _, failed, starved = run_pool(
        seeds=list(range(_LAYERED_SEED_BASE, _LAYERED_SEED_BASE + len(rows))), unit_args=rows,
        unit_id=lambda s, row: (row["home_mode"], int(row["subject_degrees"][0]), s),
        task=task, workers=workers, log_file=log_file, on_progress=rewrite)
    _logger.info("Stage 2: %d triples checked in %s", count, frame_out)
    settle_failed_units(failed_units=failed, starved_units=starved, what="layered")
