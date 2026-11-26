"""Write the shared audition artifacts for a composed assembly."""

import json
import logging
from pathlib import Path

import mido
import yaml

from assembly.section_join import join_performances
from assembly.suite_composer import SuiteResult
from checker.audition_gate import assert_audition_clean, error_faults
from publisher.render import render_flac

_MOVEMENT_PAUSE_SECONDS: float = 1.0
_LOGGER = logging.getLogger("compose")


def _write_work(*, suite: SuiteResult, stem: Path, seed: int) -> tuple[Path, dict]:
    bindings = set()
    performances = []
    sections = []
    errors = 0
    start = 0.0
    humanised = suite.movements[0].result.human_mid_path is not None
    for movement in suite.movements:
        result = movement.result
        assert result.brief and result.mid_path and result.note_path, "The movement did not write its score and MIDI."
        midi = result.human_mid_path if humanised else result.mid_path
        assert midi, "Every movement must use the same preview mode."
        performance = mido.MidiFile(midi)
        bindings.add((result.brief.consort, result.brief.consort_layout))
        performances.append(performance)
        errors += len(error_faults(faults=result.faults))
        sections.append({"genre": movement.occasion, "start": start, "score": result.note_path.with_suffix(".pdf").is_file(),
                         "folder": result.note_path.parent.name})
        start += performance.length + _MOVEMENT_PAUSE_SECONDS
    assert len(bindings) == 1, "An assembly preview needs one shared consort and layout."
    consort, layout = next(iter(bindings))
    midi = Path(f"{stem}.human.mid") if humanised else stem.with_suffix(".mid")
    join_performances(performances, gap_seconds=_MOVEMENT_PAUSE_SECONDS).save(midi)
    brief = {"genre": suite.occasion, "seed": seed, "home_key": suite.home_key,
             "consort": consort, "consort_layout": layout, "voice_count": suite.movements[0].result.brief.voice_count}
    stem.with_suffix(".brief").write_text(yaml.safe_dump(brief), encoding="utf-8")
    data = {**brief, "midi": midi.name, "humanised": humanised, "errors": errors, "movements": sections}
    stem.with_suffix(".assembly").write_text(json.dumps(data), encoding="utf-8")
    return midi, data


def finish_assembly(*, suite: SuiteResult, out: Path | None, seed: int, render: bool, reverb: bool) -> None:
    for movement in suite.movements:
        _LOGGER.info("suite seed %d movement %d/%s: %d bars, %d notes, %d error(s)",
                     seed, movement.index, movement.occasion, movement.result.plan.total_bars,
                     len(movement.result.notes), len(error_faults(faults=movement.result.faults)))
    if out is None:
        return
    stem = out / f"{suite.occasion}_{suite.home_key}_{seed}"
    midi, data = _write_work(suite=suite, stem=stem, seed=seed)
    if render:
        for movement in suite.movements:
            assert_audition_clean(faults=movement.result.faults, context=f"{suite.occasion} movement {movement.index}")
        assert data["humanised"] and data["consort"], "An assembly render needs humanised MIDI and a named consort."
        flac = render_flac(human_mid=midi, out_flac=stem.with_suffix(".flac"), consort=data["consort"],
                           consort_layout=data["consort_layout"], reverb=reverb)
        stem.with_suffix(".rpp").unlink(missing_ok=True)
        _LOGGER.info("rendered %s", flac)
