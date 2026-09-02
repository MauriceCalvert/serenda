# Duration convention: whole-note units.

"""The notional per-voice compass the canon solver seats and gates in (design section 6, Stage 3).

The draw cannot see the seated scoring, so the draw and the render must derive ONE compass
identically -- from the brief alone. A keyboard (one shared body: `brief.instrumentation is None`)
keeps the shipped two-hand high/low split; the harpsichord's real compass contains it, so the
octave canon is byte-unchanged. A distinct-body consort seats each voice in its OWN instrument's
real sounding compass (`playability.voice_compasses`, which is what `Scoring.voice_compass` gates
the render on), so a solution clean at the draw is clean at the render -- and the consort's offset
instruments give the two canon voices their own registers. That register separation is what a
non-octave interval canon needs: a shared keyboard rounds both voices to one octave and they FUSE
(the seat moves in whole octaves toward each band's centre, and one keyboard's two bands admit the
subject at the same octave), which is Bach's reason for scoring his interval canons on two manuals
or two instruments (design section 6, R-4). Pure and deterministic.
"""

from playability.playability_vertical_veto import voice_compasses
from common.domain import ResolvedBrief
from weave.weave_gate import Band

# The shipped two-hand keyboard split (voice 0 high, voice 1 low): the register the octave canon
# was auditioned and approved in. The harpsichord's real compass contains it, so the draw reasons
# here and the render gate (the wider real compass) accepts the result -- byte-unchanged.
KEYBOARD_NOTIONAL: dict[int, Band] = {0: (48, 84), 1: (36, 72)}


def notional_compass(*, brief: ResolvedBrief) -> dict[int, Band]:
    """The per-voice seating/gating band, identical at the draw and the render (from the brief)."""
    if brief.instrumentation is None:
        return KEYBOARD_NOTIONAL
    return {v: band for v, band in enumerate(voice_compasses(brief.instrumentation))}
