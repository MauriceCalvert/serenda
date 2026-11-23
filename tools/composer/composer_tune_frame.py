"""Derive a given-tune brief's frame from its MIDI source."""

from math import ceil

from subject_generator.subject_import_read import read_line
from subject_generator.subject_import_tune import read_tune, tune_path, tune_sources
from subject_generator.subject_tune_metadata import tune_key, tune_metre
from theory.metre import bar_length


def tune_frame(name: object, default_metre: tuple[int, int]) -> dict:
    assert isinstance(name, str) and name in tune_sources(), "Choose a tune from the MIDI source library."
    path = tune_path(name)
    source = read_line(path)
    metre = tune_metre(path, source.metre) or default_metre
    bars = ceil((source.releases[-1] - source.onsets[0]) / bar_length(metre=metre))
    read_tune(name=name, metre=metre, bars=bars)
    return {"metre": list(metre), "subject_length_bars": bars, "home_key": tune_key(path)}
