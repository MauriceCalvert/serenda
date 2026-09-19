"""WHERE the promoted device grammars live, and how to load one by slice name.

Its own module, and in `device_schedule/` rather than in a `composition_model` one, because three
packages now address the directory: the device-schedule model's geometry and its cell draw, and
the imitative development's walk (fingerprints W1). `planner` may not import `composition_model`
-- the models import the planner, so that dependency runs one way only -- so the directory belongs
to the lower layer both can see (L002: one home, not a copy per reader). It is not part of
`device_schedule_grammar_load` because that module is at its M008 cap.
"""
from __future__ import annotations

from pathlib import Path

from device_schedule.device_schedule_grammar_load import ScheduleGrammar, load_schedule_grammar

GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"


def grammar_for(*, schedule_type: str) -> ScheduleGrammar:
    """The promoted grammar a slice names, refused when the caller names none (L021)."""
    assert schedule_type, (
        "no grammar slice named (one of "
        f"{sorted(path.stem for path in GRAMMARS_DIR.glob('*.yaml'))}); set it in the genre YAML")
    return load_schedule_grammar(GRAMMARS_DIR / f"{schedule_type}.yaml")
