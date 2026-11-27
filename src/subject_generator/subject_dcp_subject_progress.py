"""Durable per-subject receipts for a resumable Stage 2 sweep."""
import logging
from collections.abc import Callable, Iterator
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from counterpoint.answer import derive_answer_type

from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from midi.subject_sweep_register import subject_solo_events
from midi.subject_writer_midi import write_event_midi
from subject_generator.subject_dcp_accent import pair_accent_cost
from subject_generator.subject_dcp_complex import PairDraw
from subject_generator.subject_dcp_filter_report import PAIR_FILTER_RESULTS, log_rejections
from subject_generator.subject_dcp_report_survivor import emit_survivor
from subject_generator.subject_dcp_search import DcpSubjectResult

_logger: logging.Logger = logging.getLogger("dcp_subject_search")


def candidate_stem(subject: Subject, *, context: str = "") -> str:
    """Identity of the frozen line, independent of seed, worker and rank."""
    frozen = (subject.home_key, subject.degrees, subject.pitch_levels, subject.alteration,
              tuple(str(d) for d in subject.durations), context)
    digest = sha256(repr(frozen).encode("ascii")).hexdigest()
    return f"candidate_{subject.home_key}_d{subject.degrees[0]}_{digest}"


def _combination_stem(stem: str, pair: GeneratedSubjectPair) -> str:
    counters = (pair.cs1_degrees, pair.cs1_pitch_levels, pair.cs1_durations, pair.cs1_alteration,
                pair.cs2_degrees, pair.cs2_pitch_levels, pair.cs2_durations, pair.cs2_alteration)
    digest = sha256(repr(counters).encode("ascii")).hexdigest()
    return f"{stem}_{digest}"


def _solo_row(subject: Subject) -> dict:
    degrees = list(subject.degrees)
    levels = list(subject.pitch_levels)
    return {"home_key": subject.home_key, "degrees": degrees, "pitch_levels": levels,
            "durations": [str(value) for value in subject.durations], "alteration": subject.alteration,
            "answer_type": derive_answer_type(degrees, levels, subject.zones.kopfmotiv_end)}


def _write_receipt(*, subject: Subject, path: Path, picked: list[DcpSubjectResult],
                   pairs: int, tempo: int, context: str, solo: bool = False,
                   diagnostics: list[dict[str, bool]] | None = None) -> None:
    stem = candidate_stem(subject, context=context)
    receipt = path / (f"{stem}.yaml" if picked or solo else f"{stem}.done")
    lines = [f"pairs_collected: {pairs}"]
    lines.append("combinations:" if picked else "combinations: []")
    priced = sorted(((pair_accent_cost(r.pair), r.ordinal, r) for r in picked), key=lambda x: x[:2])
    seen: set[str] = set()
    for (fifths, preferred), _, result in priced:
        combination = _combination_stem(stem, result.pair)
        if combination in seen:
            continue
        seen.add(combination)
        emit_survivor(lines=lines, result=result, stem=combination, include_legacy_score=False)
        lines.append(f"    strong_beat_bare_fifths: {fifths}")
        lines.append(f"    strong_beat_preferred_intervals: {-preferred}")
    if diagnostics is not None:
        lines.extend(yaml.safe_dump({PAIR_FILTER_RESULTS: diagnostics}).splitlines())
    if solo:
        lines.extend(yaml.safe_dump({"subject": _solo_row(subject)}).splitlines())
    with TemporaryDirectory(dir=path) as tmp:
        scratch = Path(tmp)
        if picked or solo:
            midi = scratch / f"{stem}.mid"
            write_event_midi(events=subject_solo_events(subject), home_key=subject.home_key,
                             metre=subject.metre, path=midi, tempo_bpm=tempo)
            midi.replace(path / midi.name)
        staged = scratch / receipt.name
        staged.write_text("\n".join(lines) + "\n", encoding="utf-8")
        staged.replace(receipt)


def _receipt_path(path: Path, stem: str) -> Path:
    success = path / f"{stem}.yaml"
    return success if success.is_file() else path / f"{stem}.done"


def _evaluate_draw(
    pairs: list[GeneratedSubjectPair], *, accept: Callable[..., list[DcpSubjectResult]],
    start: int, stem: str, diagnose: bool,
) -> tuple[list[DcpSubjectResult], list[dict[str, bool]] | None]:
    if not diagnose:
        return accept(pairs, start=start), None
    diagnostics: list[dict[str, bool]] = []
    accepted = accept(pairs, start=start, diagnostics=diagnostics)
    log_rejections(stem, diagnostics)
    return accepted, diagnostics


def run_subject_draws(
    *, draws: Iterator[tuple[Subject, PairDraw]], path: Path, brief: ResolvedBrief,
    seed: int, tempo: int, accept: Callable[..., list[DcpSubjectResult]], context: str = "", solo: bool = False,
    diagnose: bool = False,
) -> tuple[int, int]:
    """A YAML receipt is the commit marker, written after its MIDI when accepted."""
    path.mkdir(parents=True, exist_ok=True)
    pair_count = accepted_count = 0
    failed: list[str] = []
    memory_failures = 0
    for subject, draw in draws:
        stem = candidate_stem(subject, context=context)
        receipt = _receipt_path(path, stem)
        try:  # lawcheck: L001 isolate a failed subject while retaining completed receipts and trying later subjects
            if receipt.is_file():
                data = yaml.safe_load(receipt.read_text(encoding="utf-8"))
                assert not (data["combinations"] or data.get("subject")) or (path / f"{stem}.mid").is_file(), (
                    f"MIDI missing for completed subject {stem}")
                pair_count += data["pairs_collected"]
                accepted_count += len(data["combinations"])
                continue
            pairs: list[GeneratedSubjectPair] = draw()
            accepted, diagnostics = _evaluate_draw(
                pairs, accept=accept, start=pair_count, stem=stem, diagnose=diagnose)
            _write_receipt(subject=subject, path=path, picked=accepted, pairs=len(pairs), tempo=tempo,
                           context=context, solo=solo, diagnostics=diagnostics)
            pair_count += len(pairs)
            accepted_count += len(accepted)
        except Exception as exc:
            memory_failures += int(isinstance(exc, MemoryError))
            _logger.exception("candidate %s failed; continuing within unit", stem)
            failed.append(stem)
    message = f"{brief.home_key} seed {seed}: {len(failed)} incomplete subject(s): {', '.join(failed)}"
    if failed and memory_failures == len(failed):
        raise MemoryError(message)
    assert not failed, message
    return pair_count, accepted_count
