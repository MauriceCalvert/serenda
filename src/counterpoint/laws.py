"""Assemble the subject-legal CP-SAT model (design S2/S4).

Every hard constraint admits exactly the clean-subject set -- no stricter, no looser --
for the frame and its invertibility mode. The subject standard is deliberately STRICTER
than check_piece's whole-piece tiers on the contrapuntal warnings (crossing, unprepared
dissonance, exposed 2nd): those tiers were calibrated on full textures, and a subject is
not a full texture. `range` is enforced by construction (the midi variable domain);
`chord_not_stated` / `unrooted_arrival` are out of scope (a two-voice subject implies its
harmony); `literal_repeat` / `bar_shape_repeat` are near-vacuous at <=3-bar scope.

Taste is NOT here: figure, contour, complementarity, tonic economy all move to a separate
selection layer that ranks the legal library (design S2 commitment 3).
"""

from counterpoint.frame import SolveFrame
from counterpoint.invertibility import add_invertibility
from counterpoint.law_crossing import add_voice_crossing
from counterpoint.law_dissonance import add_unprepared_dissonance
from counterpoint.law_exposed import add_exposed_second
from counterpoint.law_head import add_head
from counterpoint.law_leading_tone import add_leading_tone
from counterpoint.law_opening import add_opening_degree
from counterpoint.law_parallels import add_parallel_perfect
from theory.harmony_scale import parse_key
from counterpoint.melodic import Melodic, build_melodic
from counterpoint.model_grid import GridModel, build_grid
from counterpoint.vertical import Verticals, build_verticals


def build_legal_model(
    frame: SolveFrame, leading_tone_voices: tuple[int, ...] | None = None,
) -> tuple[GridModel, Verticals, Melodic]:
    """The grid + the subject-hard laws + the invertibility mode. The returned model is
    feasible exactly on the subject-legal set for the frame (further narrowed by the
    opening-degree and head-first contracts when the frame sets them).

    *leading_tone_voices* names which voices the minor leading-tone raise constrains; None
    (the default) constrains every voice, so an ordinary joint solve is byte-identical. The
    FROZEN-subject complex solve (solve_complex) passes the FREE voice only -- the pinned
    subject already carries its own composed spelling, and re-raising a pinned midi could
    conflict where the melodic-direction raise (gesture_compose) and the slot-context raise
    (add_leading_tone) disagree, so the frozen voice is left to its own warrant."""
    gm: GridModel = build_grid(frame=frame)
    vt: Verticals = build_verticals(gm=gm)
    md: Melodic = build_melodic(gm=gm)
    add_parallel_perfect(gm=gm, vt=vt, md=md)
    add_unprepared_dissonance(gm=gm, vt=vt, md=md)
    add_exposed_second(gm=gm, vt=vt, md=md)
    add_voice_crossing(gm=gm, vt=vt)
    add_invertibility(gm=gm, vt=vt, md=md)
    if parse_key(frame.key)[1] == "minor":
        voices: tuple[int, ...] = (
            tuple(range(frame.n_voices)) if leading_tone_voices is None else leading_tone_voices)
        add_leading_tone(gm=gm, solved_voices=voices)
    if frame.opening_degree is not None:
        add_opening_degree(gm=gm, degree=frame.opening_degree)
    if frame.head is not None:
        add_head(gm=gm, head=frame.head)
    return gm, vt, md
