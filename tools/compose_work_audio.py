"""Render a composed assembly as one performance, preserving each movement's pace."""

import logging
from pathlib import Path

import mido

from assembly.section_join import join_performances
from assembly.suite_composer import SuiteResult
from checker.audition_gate import assert_audition_clean
from publisher.render import render_flac

_MOVEMENT_PAUSE_SECONDS: float = 1.0


def render_assembly(*, suite: SuiteResult, stem: Path, reverb: bool) -> Path:
    """Join the movements' humanised MIDI and render the whole performance in REAPER."""
    bindings: set[tuple[str | None, str | None]] = set()
    movements: list[mido.MidiFile] = []
    for movement in suite.movements:
        result = movement.result
        assert_audition_clean(faults=result.faults, context=f"{suite.occasion} movement {movement.index}")
        assert result.brief and result.human_mid_path, f"movement {movement.index} did not write performance MIDI"
        bindings.add((result.brief.consort, result.brief.consort_layout))
        movements.append(mido.MidiFile(result.human_mid_path))
    assert len(bindings) == 1, "an assembly render requires one shared consort and layout across movements"
    consort, layout = next(iter(bindings))
    assert consort, "an assembly render requires a named consort"
    midi = Path(f"{stem}.human.mid")
    join_performances(movements, gap_seconds=_MOVEMENT_PAUSE_SECONDS).save(midi)
    flac = render_flac(human_mid=midi, out_flac=stem.with_suffix(".flac"), consort=consort,
                       consort_layout=layout, reverb=reverb)
    stem.with_suffix(".rpp").unlink(missing_ok=True)
    logging.getLogger("compose").info("rendered %s", flac)
    return flac
