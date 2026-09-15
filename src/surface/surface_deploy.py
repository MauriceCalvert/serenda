"""The deployment family -- the LEAD voice's pitch line (surface_algebra.md S4.3).

`DEPLOY` is the (3) family: a table from a deployment name to the lead line for a span, from a cell +
the frame + the rhythm. `voice_led_cantabile` wraps the arioso's `arioso_fill` verbatim (S7.1): a
subject-derived head sung over the rhythm cells, each bar's pitch count matched to the rhythm's onset
count (the melisma branch adapts), so the SAME deployment served the arioso's 4/4 cantabile and the
siciliano's 6/8 lilt -- the reuse the minutes-proof rested on. S7.3 planned to register the realizer's
run figures (`broken_chord`/`scale`/`osc_axis`) here as runner-side entries when a figuration genre
migrated. None did: T10 excised the figuration Form and the VM's `realize_span` realises those
figures itself, so `voice_led_cantabile` is the only entry. The family is DORMANT -- the arioso and
siciliano genres are gone and no live genre declares a `surface:` block (surface_algebra.md; its
first use asserts, #0372).
"""
from __future__ import annotations

from common.domain import FigurationSpec, HarmonicGrid
from surface.arioso_fill import arioso_fill
from theory.gestures import GestureSeed

from surface.surface_types import Deploy, RawNote, SurfaceFrame


def voice_led_cantabile(
    *, cell: GestureSeed, frame: SurfaceFrame, rhythm: list[list], grid: HarmonicGrid,
    span: FigurationSpec, plan, metre: tuple[int, int],
) -> list[RawNote]:
    """The singing line: the arioso's class-driven pitch fill over the given rhythm, converted to the
    surface tuple form. `cell` is the subject-generator head; `plan` the AriosoPlan (its per-bar class
    drives the pitch shape; the melisma branch matches any rhythm's onset count)."""
    raw = arioso_fill(head=cell, span=span, rhythm=rhythm, frame=frame.melody_frame, plan=plan)
    return [(r.onset, r.duration, r.midi, r.degree) for r in raw]


DEPLOY: dict[str, Deploy] = {
    "voice_led_cantabile": voice_led_cantabile,
}
