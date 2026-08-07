"""The PRESCRIPTION producer: what the realizer was TOLD to emit, as data (T5a stage 2).

LAYER 2's ground truth is the per-(voice,bar) labels the realizer was prescribed, and the
consumer that scores them lives in `analysis/` -- which **may not import the engine** (A009).
`ResolvedPlan` is engine code (`realize_plan.py`), so it cannot cross as a TYPE.

**It crosses as DATA**, exactly as #0292's provenance stamp does: this module serialises the
prescription to a plain dict beside the render, and `analysis/device/prescribe.py` reads that.
`recipe_driven_realizer.md` S10.2 describes the emitter as projecting the `ResolvedPlan`
directly; that description cannot be honoured on the analysis side without breaching the
boundary the whole harness currently keeps, so the projection is split in two and this is the
engine half.

The carrier is the run's existing sidecar mechanism -- `<stem>.humanise.json` is written the
same way, beside the render, opt-in -- rather than a third artefact with its own conventions.

**What is prescribed is not what sounded.** This says the realizer was told to emit
`broken_chord` in bar 12; whether bar 12's notes re-DETECT as `F.arpeggio` is what LAYER 2
measures by comparing the two. A producer that reported the notes would be marking its own
homework.
"""
from __future__ import annotations

from realizer.realize_plan import ResolvedPlan

# Schema version, so a consumer reading an older sidecar refuses rather than mis-scoring it.
PRESCRIPTION_SCHEMA: int = 1


def prescription(*, plan: "ResolvedPlan | None", runner_voice: int,
                 holder_voice: int) -> dict:
    """The prescription as a JSON-safe dict: per-span, per-bar figure labels plus the roles.

    `runner_voice`/`holder_voice` are the PRESCRIBED roles -- the plan's intent. LAYER 1
    deliberately reads roles off register instead (it must run on any `.note`, Bach's
    included), which means it cannot catch a realizer that seated the runner below the holder
    against the plan. Carrying the intended roles here is what lets LAYER 2 catch exactly
    that, and it is the reason this field exists.
    """
    spans: list[dict] = []
    if plan is not None:
        for start_bar in sorted(plan.span_recipes):
            recipe = plan.span_recipes[start_bar]
            spans.append({
                "start_bar": recipe.start_bar,
                "figure_bars": list(recipe.figure_bars),
                "base_subdivision": recipe.base_subdivision,
            })
    return {
        "schema": PRESCRIPTION_SCHEMA,
        "runner_voice": runner_voice,
        "holder_voice": holder_voice,
        "spans": spans,
    }


def figure_by_bar(prescribed: dict) -> dict[int, str]:
    """`{bar: figure name}` flattened from the sidecar's spans.

    Engine-side helper so the shape is defined once; the analysis consumer reimplements
    nothing and reads the same key names (A007).
    """
    assert prescribed.get("schema") == PRESCRIPTION_SCHEMA, (
        f"prescription schema {prescribed.get('schema')!r}, expected {PRESCRIPTION_SCHEMA} "
        f"-- refusing to score a sidecar this reader does not understand")
    out: dict[int, str] = {}
    for span in prescribed["spans"]:
        for offset, figure in enumerate(span["figure_bars"]):
            out[span["start_bar"] + offset] = figure
    return out
