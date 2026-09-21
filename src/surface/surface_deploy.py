"""The deployment family -- the LEAD voice's pitch line (surface_algebra.md S4.3).

`DEPLOY` is the (3) family: a table from a deployment name to the lead line for a span, from a cell +
the frame + the rhythm. `voice_led_cantabile` wraps the arioso's `arioso_fill` verbatim (S7.1): a
subject-derived head sung over the rhythm cells, each bar's pitch count matched to the rhythm's onset
count (the melisma branch adapts), so the SAME deployment served the arioso's 4/4 cantabile and the
siciliano's 6/8 lilt -- the reuse the minutes-proof rested on. S7.3 planned to register the realizer's
run figures (`broken_chord`/`scale`/`osc_axis`) here as runner-side entries when a figuration genre
migrated. None did: T10 excised the figuration Form and the VM's `realize_span` realises those
figures itself, so `voice_led_cantabile` is the only entry. The family is DORMANT -- the arioso and
siciliano genres are gone and no live genre declares a `surface:` block (surface_algebra.md). It is
also the ONLY family that reads the head or the AriosoPlan, so it carries their preconditions itself
(#0372): a genre opting in with this deployment still needs a planner that draws both, and the dance's
own designed deployment (`sequence_head`, wrapping `melody_fill.fill_line`) was never registered.
"""
from __future__ import annotations

from common.domain import AriosoPlan, FigurationSpec, HarmonicGrid
from surface.arioso_fill import arioso_fill
from theory.gestures import GestureSeed

from surface.surface_types import Deploy, RawNote, SurfaceFrame


def voice_led_cantabile(
    *, cell: GestureSeed | None, frame: SurfaceFrame, rhythm: list[list], grid: HarmonicGrid,
    span: FigurationSpec, plan: AriosoPlan | None, metre: tuple[int, int],
) -> list[RawNote]:
    """The singing line: the arioso's class-driven pitch fill over the given rhythm, converted to the
    surface tuple form. `cell` is the subject-generator head; `plan` the AriosoPlan (its per-bar class
    drives the pitch shape; the melisma branch matches any rhythm's onset count). This entry REQUIRES
    both and asserts them HERE, not at the dispatch (#0372) -- no other family reads either."""
    assert cell is not None, (
        "voice_led_cantabile SINGS a head -- arioso_fill sprays the head's signed intervals -- and the "
        "span's GaitVariant names none, so the planner drew no head. Draw one from the subject generator "
        "(D020: thematic material has exactly one source), or register a deployment primitive whose line "
        "is not head-derived; never a default head, which is a fallback (#0372)"
    )
    assert plan is not None, (
        "voice_led_cantabile reads the AriosoPlan's per-bar class (sustain/melisma/sigh) off "
        "spec.arioso_plan, and the planner drew none. Only this deployment needs it: a surface whose bars "
        "are not arioso classes needs its own deployment primitive (surface_algebra.md S4.3, #0372)"
    )
    raw = arioso_fill(head=cell, span=span, rhythm=rhythm, frame=frame.melody_frame, plan=plan)
    return [(r.onset, r.duration, r.midi, r.degree) for r in raw]


DEPLOY: dict[str, Deploy] = {
    "voice_led_cantabile": voice_led_cantabile,
}
