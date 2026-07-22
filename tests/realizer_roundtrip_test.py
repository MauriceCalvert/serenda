"""The unit round-trip: realizer output re-DETECTs as the figure it emitted (recipe_driven_realizer.md S10).

The construction contract is the INVERSE of figure_shapes.classify, so this closes the loop directly:
a bar the realizer lays for F.arpeggio, fed to the REAL analyser classifier, must come back
F.arpeggio (and an osc_axis bar must come back F.osc_axis). This is the objective acceptance floor
(the operator ear is the quality oracle); the harmony here is the honest render grid (S10.4).
"""
from fractions import Fraction

from analysis.device.decorated_read import Tok
from analysis.device.figure_shapes import classify
from common.domain import HarmonicSlot
from figuration._skeleton import key_pos_midi
from realizer.realize_broken_chord import realize_broken_chord
from realizer.realize_context import Locus, RealizeCtx, RealizeRoles
from realizer.realize_contract import assert_run_realizes
from realizer.realize_dist import make_dist
from realizer.realize_osc_axis import realize_osc_axis
from realizer.realize_pack import pack_runs
from realizer.realize_recipe import MinedFigureRecipe, RecipeEvidence

_METRE = (4, 4)
_C_TONIC = HarmonicSlot(
    start=Fraction(0), end=Fraction(1), local_key="C", function="T", numeral="I",
    root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
)
_ZERO_EV = RecipeEvidence(cells=0, pieces=0, runs=0, notes=0, maj=0, min=0, chordtone_pct=100)
_C4_POS = next(p for p in range(60) if key_pos_midi("C")(p) == 60)   # the diatonic position of C4


def _ctx(recipe: MinedFigureRecipe) -> RealizeCtx:
    roles = RealizeRoles(
        pos_midi=key_pos_midi("C"), inst_low=40, inst_high=90,
        runner_voice=0, holder_voice=1, lead_is_upper=True,
    )
    locus = Locus(phrase_index=0, segment=0, span_start_bar=1, base_subdivision=16, is_minor=False)
    return RealizeCtx(
        recipe=recipe, slot=_C_TONIC, bar_start=Fraction(0), bar_end=Fraction(1), metre=_METRE,
        frame_key="C", locus=locus, roles=roles, fig_base_pos=_C4_POS, run_ordinal0=0, bar_ordinal0=0,
    )


def _toks(notes):
    return tuple(
        Tok(midi=m, deg=str(g), rhy_denom=d.denominator, dotted=False,
            chordtone=(m % 12 in _C_TONIC.chord_pcs), susp=False, flags="")
        for _o, d, m, g in notes
    )


def _dominant_figure(toks):
    partition = classify(toks)
    return max(partition, key=lambda v: sum(len(run) for run in partition[v]))


def check_broken_chord_bar_redetects_as_arpeggio():
    recipe = MinedFigureRecipe(
        name="F.arpeggio", realize="broken_chord", notes_per_run=(4, 4),
        currency=make_dist(weights={16: 100}), currency_censored=None,
        contour=make_dist(weights={"up": 100}), direction=None, axis_interval=None, evidence=_ZERO_EV,
    )
    notes, _n = pack_runs(ctx=_ctx(recipe), make_run=realize_broken_chord)
    assert_run_realizes(figure="broken_chord", bar_notes=notes, slot=_C_TONIC, metre=_METRE)
    assert _dominant_figure(_toks(notes)) == "F.arpeggio"


def check_osc_axis_bar_redetects_as_oscillate():
    recipe = MinedFigureRecipe(
        name="F.osc_axis", realize="oscillate", notes_per_run=(6, 6),
        currency=make_dist(weights={16: 100}), currency_censored=None, contour=None, direction=None,
        axis_interval=make_dist(weights={7: 100}), evidence=_ZERO_EV,   # a fifth = broken-third bariolage
    )
    notes, _n = pack_runs(ctx=_ctx(recipe), make_run=realize_osc_axis)
    assert_run_realizes(figure="oscillate", bar_notes=notes, slot=_C_TONIC, metre=_METRE)
    assert _dominant_figure(_toks(notes)) == "F.osc_axis"
