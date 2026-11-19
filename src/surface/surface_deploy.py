"""The deployment family -- the LEAD voice's pitch line (surface_algebra.md S4.3).

`DEPLOY` is the (3) family: a table from a deployment name to the lead line for a span, from a cell +
the frame + the rhythm. `voice_led_cantabile` wraps the arioso's `arioso_fill` verbatim (S7.1): a
subject-derived head sung over the rhythm cells, each bar's pitch count matched to the rhythm's onset
count (the melisma branch adapts), so the SAME deployment served the arioso's 4/4 cantabile and the
siciliano's 6/8 lilt -- the reuse the minutes-proof rested on. S7.3 planned to register the realizer's
run figures (`broken_chord`/`scale`/`osc_axis`) here as runner-side entries when a figuration genre
migrated. None did: T10 excised the figuration Form and the VM's `realize_span` realises those
figures itself. The family is the ONLY one that reads the head, so each entry carries its own
preconditions (#0372).

`sequence_head` (registered 2026-10-09, the essercizio genre's G3, the family's live user) is the
designed head-derived deployment, `melody_fill.fill_line` rebuilt around the piece's figure plan
(`surface_figure`). Every deployment takes `departure`, the first lead pitch of the cadence stamp that
follows the span (None where none follows), which `sequence_head` walks its last bar to.
"""
from __future__ import annotations

from common.domain import AriosoPlan, FigurationSpec, HarmonicGrid
from surface.arioso_fill import arioso_fill
from common.domain_figure_plan import INTERRUPTED_HEAD, METRIC_FEINT_HEAD, ORNAMENTED_HEAD, THINNED_HEAD
from surface.surface_figure import sequence_head
from theory.gestures import GestureSeed

from surface.surface_types import Deploy, RawNote, SurfaceFrame


def voice_led_cantabile(
    *, cell: GestureSeed | None, frame: SurfaceFrame, rhythm: list[list], grid: HarmonicGrid,
    span: FigurationSpec, plan: AriosoPlan | None, metre: tuple[int, int], departure: int | None = None,
) -> list[RawNote]:
    """The singing line: the arioso's class-driven pitch fill over the given rhythm, converted to the
    surface tuple form. `cell` is the subject-generator head; `plan` the AriosoPlan (its per-bar class
    drives the pitch shape; the melisma branch matches any rhythm's onset count). This entry REQUIRES
    both and asserts them HERE, not at the dispatch (#0372). `departure` (the next cadence's first lead
    pitch) is not read: the arioso's last bar lands on its own class."""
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
    INTERRUPTED_HEAD: sequence_head,
    METRIC_FEINT_HEAD: sequence_head,
    ORNAMENTED_HEAD: sequence_head,
    THINNED_HEAD: sequence_head,
    "sequence_head": sequence_head,      # the head-derived right hand (surface_figure; scarlatti_genre.md S4 G3)
}

# The deployments that SING a planner-drawn head: a periodic genre naming one draws its head from the subject
# generator (PeriodicModel.generate_pair, D020); every other periodic genre draws none.
HEAD_DEPLOYMENTS: frozenset[str] = frozenset({"voice_led_cantabile", "sequence_head", INTERRUPTED_HEAD, METRIC_FEINT_HEAD, ORNAMENTED_HEAD, THINNED_HEAD})
