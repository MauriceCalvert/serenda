"""LAYER-2 ground truth: the prescription, read as DATA (T5a stage 2, S10.2).

`device_grammar.json` gives a schedule and figures-per-device, **not** per-(voice,bar) labels.
The labels the realizer was told to emit are what LAYER 2 scores against, and they come from
the engine's `ResolvedPlan`.

**This module does not import that plan, and must not.** `src/analysis/` imports no engine
package (A009, enforced by `tests/roundtrip_vm_test.py`'s boundary fixture), so the engine
serialises the prescription to a sidecar (`realizer/realize_prescribe.py`) and this reads it.
S10.2 describes one emitter projecting `ResolvedPlan` directly; that cannot be done on this
side of the boundary, so the projection is split and this is the analysis half.

**Exclusions, per S10.2:** `F.subject` has no detector class in `figure_shapes`, and any
residue name absent from the detector's label set cannot be scored either. Both are excluded
from figure P/R rather than counted as misses -- a body the detector has no class for would
otherwise drag micro-recall to zero and report a defect that is really a vocabulary gap.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

# Kept in step with `realizer.realize_prescribe.PRESCRIPTION_SCHEMA` by the round-trip
# fixtures, not by an import: the two sides agree on a NUMBER, which is what a data boundary
# is. A mismatch refuses rather than mis-scoring.
PRESCRIPTION_SCHEMA: int = 1

# Names the DETECT layer has no class for, so they cannot be recovered and must not be
# scored as misses (S10.2). `F.subject` is confirmed absent from `figure_shapes`.
UNSCORABLE: frozenset[str] = frozenset({"F.subject"})


@dataclass(frozen=True)
class Prescription:
    """What the realizer was told to emit, per bar, plus the roles it was told to seat."""
    figure_by_bar: dict[int, str]
    runner_voice: int
    holder_voice: int

    @property
    def scorable(self) -> dict[int, str]:
        """The bars whose prescribed figure the detector has a class for."""
        return {b: f for b, f in self.figure_by_bar.items() if f not in UNSCORABLE}

    @property
    def excluded(self) -> dict[int, str]:
        """The bars excluded from P/R, reported so the exclusion is visible not silent."""
        return {b: f for b, f in self.figure_by_bar.items() if f in UNSCORABLE}


def read_prescription(path: str | Path) -> Prescription:
    """Read a `<stem>.prescribe.json` sidecar. Refuses an unknown schema."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return from_dict(data)


def from_dict(data: dict) -> Prescription:
    """The parsed prescription. Separate from the file read so a fixture can build one."""
    schema = data.get("schema")
    assert schema == PRESCRIPTION_SCHEMA, (
        f"prescription schema {schema!r}, expected {PRESCRIPTION_SCHEMA}. Refusing to score "
        f"a sidecar this reader does not understand -- a silently mis-read prescription "
        f"would produce precision and recall figures for the wrong labels.")
    by_bar: dict[int, str] = {}
    for span in data["spans"]:
        for offset, figure in enumerate(span["figure_bars"]):
            by_bar[int(span["start_bar"]) + offset] = str(figure)
    return Prescription(
        figure_by_bar=by_bar,
        runner_voice=int(data["runner_voice"]),
        holder_voice=int(data["holder_voice"]),
    )
