"""The canon path through the driver's register step (register_authority_specs.md S4.7, #0340).

Canon is register-BY-CONSTRUCTION: `_canon_plan` draws a degenerate one-band frame off the
`canon:` lock, and that frame IS the proof object (the ledger emits zero rows). `run_register_plan`
returns it NON-None, but the canon Form's figuration specs are the ground re-barred -- no
`spun_cell`, no `gait_variant`. The S13.7 walk-stamp is a spun-figure operation with no walk voice
to script here, so `attach_register_plan` must return the plan unchanged, the way the imitative
dark path (a None result) does. Before #0340 the walk-stamp ran regardless and `_stamp_walk`'s
gait_variant assert (L021) fired, killing `compose --genre canon`.
"""
from dataclasses import replace

from canon.canon_spans import canon_cycles
from common.domain_canon import CanonLock
from common.testing.dto_builders import a_brief, a_plan, a_scoring
from planner.register_driver_step import attach_register_plan
from tracer import NULL_TRACER

_GROUND = (1, 4, 5, 1)
_TOTAL_BARS = 6  # one 4-bar ground cycle + 2-bar coda (CODA_BARS)


def check_attach_register_plan_does_not_crash_on_the_canon_degenerate_path() -> None:
    """RED before #0340: attach falls through to the walk-stamp and `_stamp_walk` asserts on the
    canon fig's missing gait_variant. After: attach returns the plan unchanged (no walk to stamp).

    A C-major canon at the octave below, distance = the 4-bar ground (canon.yaml's lock). The
    figuration specs are `canon_cycles`' ground re-barring -- spun_cell and gait_variant both None.
    """
    scoring = a_scoring()
    lock = CanonLock(distance_bars=len(_GROUND), interval_semitones=-12)
    brief = replace(a_brief(genre="canon", home_key="C"), canon=lock)
    figs = canon_cycles(home_key="C", total_bars=_TOTAL_BARS, ground=_GROUND)
    plan = a_plan(genre="canon", total_bars=_TOTAL_BARS, cadences=[], figurations=figs)

    result = attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=NULL_TRACER,
                                  final_request=None)

    # the canon figuration specs are byte-untouched -- none was walk-stamped, gait_variant stays None
    assert result.figurations == figs
    assert all(fg.gait_variant is None for fg in result.figurations)
