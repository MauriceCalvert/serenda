"""Emit each harmonic slot's ROOT-STATEMENT commitment -- the per-slot ``RootPin`` and the
per-span ``RootPinRule`` the spun families read.

The canonical route to making ``chord_not_stated`` impossible by construction
(docs/Tier3_Design/root_pin.md): the plan commits to a pitch AT AN ONSET, not merely to a
``root_pc`` pitch class the realizer may or may not sound. This module owns the COMMITMENT
step -- one pin per slot, naming the voice that states the root, the onset it anchors on, and
the root pitch class -- and the per-span RULE that says which of a span's chord windows are
pinned at all.

Policy (corpus + the bare-octave law):
  * The root is stated by the register-LOW voice (``VoiceLayout.bass``). Over 504 strict-2-voice
    movements / 23,470 windows Bach omits the root 0.00%, and the low voice is the bare-octave-safe
    carrier -- a bass root never doubles an upper chord tone at the octave, so pinning it there is
    always consonant. A bass-led figure already opens on the root; an upper-led figure leaves the
    root to the low companion, which this pin makes an obligation rather than a hope.
  * The anchor onset is the slot's own start -- the point a figuration restarts each chord on.

Build state, stated plainly (#0381, WIRED 2026-09-21 under the operator's ruling). Stage 1 --
``plan_root_pins`` -- landed additive and remains so: it pins EVERY slot start, which is a
different onset rule from the one the families realise, so it still has no production caller and
wiring it as built is a separate, later decision that MOVES notes. Stage 2 had landed the EFFECT
WITHOUT THE OBJECT: the spun families re-derived the same commitment inline as a positional
``state_root`` sort key, so the decision had FIVE homes (L017) -- four in the executor and a dead
one here. ``stamp_root_pins`` below is the wire the operator ruled for: it carries the PER-FAMILY
onset rule as planner data, so the four families read one stamped fact and re-derive nothing. It
is note-identical by construction -- the rule it carries is HEAD's own rule, family by family.
Stage 5 (``check_chord_stated`` flipping to a throw) is ABANDONED and ``chord_not_stated`` stays a
warning.

The wire runs PLANNER -> plan object -> realizer: A009 forbids the executor importing the planner,
so the realizer can never call into this module, and consolidating the other way is illegal rather
than merely undone. The rule therefore travels on the ``FigurationSpec`` as plain domain data (the
``peer_grammar`` precedent) and the span renderer resolves it per window.
"""
from __future__ import annotations

from dataclasses import replace

from common import voice_layout
from common.constants import (
    ROOT_PIN_WINDOW_BAR_START,
    ROOT_PIN_WINDOW_EVERY,
    ROOT_PIN_WINDOW_NONE,
    ROOT_PIN_WINDOW_TONIC,
)
from common.constants import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
)
from common.domain import EpisodeSpec, FigurationSpec, HarmonicGrid, RootPin, RootPinRule, Scoring

# The PER-FAMILY onset rule, as data (#0381). Each spun family's second voice owes the slot root
# at its OWN first onset inside a pinned window; what differs family to family is which windows are
# pinned, and this table is that difference's one home. The values are HEAD's own rules, read off
# the four inline spellings this wire retired, so the stamp is note-identical:
#   * held support / suspension support -- every window's first strike (`window_strikes`);
#   * leaping bass -- every window's first beat;
#   * moving peer -- only a window that STARTS its bar, because a mid-bar window's first onset is a
#     LINE onset onto the new chord (prelude_break_plan.md S5.3, the B3 refit (f));
#   * parallel 6ths -- none: the shadow is locked to the figure and has no root term to key.
# A spun family absent from this table gets no stamp, and `render_spun_span` then REFUSES the span
# by name -- which is the coupling that keeps this table and `realize_spun_delegate._SPUN_FAMILIES`
# honest without a second copy of the family names.
_FAMILY_WINDOW_RULE: dict[str, str] = {
    FIGURE_FAMILY_GESTURE:    ROOT_PIN_WINDOW_EVERY,
    FIGURE_FAMILY_SUSPENSION: ROOT_PIN_WINDOW_EVERY,
    FIGURE_FAMILY_LEAPBASS:   ROOT_PIN_WINDOW_EVERY,
    FIGURE_FAMILY_DIALOGUE:   ROOT_PIN_WINDOW_BAR_START,
    FIGURE_FAMILY_PARALLEL:   ROOT_PIN_WINDOW_NONE,
}


def stamp_root_pins(
    *, figurations: list[FigurationSpec], scoring: Scoring,
) -> list[FigurationSpec]:
    """Stamp every SPUN span with its family's root-pin rule; leave every other span untouched.

    Deterministic and pure (A005): the pinned voice is the seated layout's register bass, fixed
    once for the piece, and the window rule is the family's own constant. A non-spun span keeps
    ``root_pin=None`` and is byte-identical, since nothing outside the spun engine reads it."""
    bass: int = voice_layout.from_scoring(scoring=scoring).bass
    return [
        spec if spec.figure_family not in _FAMILY_WINDOW_RULE else replace(
            spec,
            root_pin=RootPinRule(
                voice=bass, windows=_FAMILY_WINDOW_RULE[spec.figure_family]))
        for spec in figurations
    ]


def stamp_episode_root_pins(
    *, episodes: list[EpisodeSpec], scoring: Scoring,
) -> list[EpisodeSpec]:
    """Stamp every imitative EPISODE with the home-chord root rule (operator ruling 2026-09-28).

    The register bass owes the ROOT of every chord that is its local key's tonic and starts on a
    strong beat (`ROOT_PIN_WINDOW_TONIC`). Measured, the rule answers a named fault: across an
    E-minor area of the duetto Am/2468 (bars 10-16) the bass stood on the local tonic on no strong
    beat and put degree 3 under every tonic chord, so i was heard as the relative major; over
    Bach's two-part inventions the lower voice reaches the tonic on a strong beat within 4 bars of
    a minor arrival in 11 of 11 areas, and the carrier that arpeggiated the bass opened its tonic
    chords on the 3rd and 5th because nothing planned otherwise (planner_authority S6: which chord
    tone is taken is the planner's). Deterministic and pure (A005): the bass is the seated layout's,
    fixed once for the piece, like `stamp_root_pins`."""
    bass: int = voice_layout.from_scoring(scoring=scoring).bass
    rule: RootPinRule = RootPinRule(voice=bass, windows=ROOT_PIN_WINDOW_TONIC)
    return [replace(ep, root_pin=rule) for ep in episodes]


def plan_root_pins(*, grid: HarmonicGrid, scoring: Scoring) -> tuple[RootPin, ...]:
    """One ``RootPin`` per slot: the register-low voice states the slot root at the slot onset.

    Deterministic and pure -- integer/Fraction arithmetic over the grid and the scoring, no draw
    (A005). The low voice is fixed once for the piece from the seated layout; the per-slot pin then
    carries that voice, the slot's own onset, and its root pitch class.

    This is the EVERY-SLOT policy, which is NOT the rule the families realise (see the module
    docstring): it still has no production caller, and adopting it is the separate, note-moving
    decision #0381 leaves open."""
    assert grid.slots, (
        "a HarmonicGrid covers the whole piece, so it seats at least one slot; got none -- the "
        "caller handed an empty grid, which is a planner bug upstream"
    )
    bass: int = voice_layout.from_scoring(scoring=scoring).bass
    pins: list[RootPin] = []
    for slot in grid.slots:
        assert slot.root_pc in slot.chord_pcs, (
            f"slot at {slot.start} names root_pc {slot.root_pc} not among its own chord_pcs "
            f"{sorted(slot.chord_pcs)} -- the root must be a chord tone. Fix the planner that "
            f"built the slot (harmonic_planner_resolve); never pin a root the chord does not sound"
        )
        pins.append(RootPin(voice=bass, onset=slot.start, root_pc=slot.root_pc))
    return tuple(pins)
