"""Low-level voice-leading predicates shared by the episode renderer and solver.

This is the single source of truth for two judgements that were previously
open-coded independently in the renderer (`render_knots`, `render_repetition`)
and the solver (`solver_costs`), so a change to one no longer needs hand-syncing
to the other (#0090):

* **the voice-crossing / side-of predicate** -- `is_crossed`, the one test for
  "is the voice that should sit above actually below its partner";
* **the diatonic dissonance interval-class classifier** -- `dissonance_class`,
  which buckets a vertical into one of `DissonanceClass`'s four categories.

The classifier captures ONLY the classification (which interval class a vertical
is). The strong/weak-beat policy -- when a class is treated as unsafe, what it
costs -- stays in each caller, which is why they consume the class and branch on
it themselves.

This module is a LEAF: it imports only the standard library and the shared
tritone data it owns. It must never import from any `solver_*` or `render_*`
module; those import FROM it. The tritone pair sets live here as their canonical
home and are re-exported by `solver_types` (hence `episode_solver`) so every
existing importer resolves unchanged.
"""
from __future__ import annotations

from enum import Enum

# ---------------------------------------------------------------------------
# Shared tritone data (canonical home; re-exported by solver_types)
# ---------------------------------------------------------------------------

# The diatonic degree pairs that sound a tritone in each mode: the 4th and 7th
# of a major key, the 2nd (raised, the dominant's leading-tone region) and 6th
# of a minor key. Keyed on 1-based diatonic degrees. A vertical whose two
# degrees form one of these pairs is a tritone regardless of inversion, so the
# pair is a frozenset.
TRITONE_PAIRS_MAJOR: frozenset[frozenset[int]] = frozenset({
    frozenset({4, 7}),
})
TRITONE_PAIRS_MINOR: frozenset[frozenset[int]] = frozenset({
    frozenset({2, 6}),
})

# ---------------------------------------------------------------------------
# Voice-crossing / side-of predicate
# ---------------------------------------------------------------------------


def is_crossed(pos: int, other_pos: int, pos_is_above: bool) -> bool:
    """True when the voice at `pos` -- which is supposed to sit above its
    partner when `pos_is_above`, below it otherwise -- is on the WRONG side of
    the partner at `other_pos`. Positions are realised diatonic positions
    (`base_pos + pitch_level`), so a larger value is higher.

    Equality is NOT a crossing: two voices on the same position have not
    crossed (`>` / `<`, never `>=` / `<=`). This is the exact boundary the
    renderer's `_uncrossed_span_knots` (whose `crossed` test is this predicate
    per knot), the renderer's `was_crossed`, and the solver's
    `voice_crossing_cost` all encode -- now in one place."""
    if pos_is_above:
        return pos < other_pos
    return pos > other_pos


def line_clears_constant(
    *,
    leader_midis: list[int],
    pedal_midi: int,
    leader_above: bool,
) -> bool:
    """True iff a VARYING line and a CONSTANT one never cross, in the crossing check's
    sense (`piece_checker_crossing`: the UPPER voice of the pair sounding below the
    lower is the fault; `<` fires it, so `>=` everywhere clears). *leader_above* says
    which of the two is the upper: the caller orients the pair (the episode reads its
    formation, `Formation.partner_side`), so this leaf stays standard-library only.

    The sibling of `is_crossed` for the case where one voice does not move -- a held
    pedal -- so the whole line can be judged against one pitch instead of vertical by
    vertical. When the line is the upper voice it must stay at or above the constant
    (min >= it); when the constant is the upper voice the line must stay at or below it
    (max <= it). A unison (`==`) is not a crossing, so the bound is inclusive, exactly
    as in `is_crossed`."""
    if leader_above:
        return min(leader_midis) >= pedal_midi
    return max(leader_midis) <= pedal_midi


# ---------------------------------------------------------------------------
# Diatonic dissonance interval-class classifier
# ---------------------------------------------------------------------------


class DissonanceClass(Enum):
    """The dissonance category of a diatonic vertical (#0090).

    Captures classification only. The fourth is held a distinct class because
    the renderer treats it as register-dependent (left to its crossing/spacing
    guards) while the solver prices it as a dissonance: each caller applies its
    own policy on top of the shared class. A tritone takes precedence over the
    bare interval class because an augmented-fourth / diminished-fifth pair is a
    tritone whichever way it inverts (e.g. the minor {2, 6} pair has interval
    class 4, a fifth, yet is dissonant)."""
    CONSONANCE = "consonance"
    SECOND_SEVENTH = "second_seventh"
    FOURTH = "fourth"
    TRITONE = "tritone"


# Diatonic interval classes (the vertical's `(upper_degree - lower_degree) % 7`)
# that are NOT consonant. Class 1 is a second, class 6 a seventh (both treated
# as the SECOND_SEVENTH category, dissonant under inversion either way); class 3
# is a fourth. The remaining classes -- 0 (unison/octave), 2 (third), 4 (fifth),
# 5 (sixth) -- are consonant. This is the degree-class taxonomy
# `CONSONANT_INTERVAL_CLASSES` encodes; kept module-private here because only
# `dissonance_class` reads it.
_SECOND_SEVENTH_CLASSES: frozenset[int] = frozenset({1, 6})
_FOURTH_CLASS: int = 3


def dissonance_class(
    upper_degree: int,
    lower_degree: int,
    mode: str,
) -> DissonanceClass:
    """Classify the vertical formed by two 1-based diatonic degrees.

    `mode` selects the tritone pair set ("major" -> `TRITONE_PAIRS_MAJOR`, else
    minor). The tritone test runs first and wins (see `DissonanceClass`); the
    remaining buckets read the diatonic interval class `(upper - lower) % 7`.
    The result is anchor-independent: it depends only on the degrees, not on
    which voice is realised higher."""
    assert mode in ("major", "minor"), (
        f"dissonance_class: mode must be 'major' or 'minor', got {mode!r}"
    )
    tritone_pairs: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    if frozenset({upper_degree, lower_degree}) in tritone_pairs:
        return DissonanceClass.TRITONE
    interval_class: int = (upper_degree - lower_degree) % 7
    if interval_class in _SECOND_SEVENTH_CLASSES:
        return DissonanceClass.SECOND_SEVENTH
    if interval_class == _FOURTH_CLASS:
        return DissonanceClass.FOURTH
    return DissonanceClass.CONSONANCE
