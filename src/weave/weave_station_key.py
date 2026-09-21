# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The STATION KEY: the key a woven block sounds in (finding #0411, weaver_algorithm.md sec 1).

The weave's transposition axis moves the complex by a DIATONIC level -- ``level_for_key`` folds the
two key roots' letters to a step count and ``weave_place.realize_line`` mints every note through the
HOME key's scale. A diatonic rotation of one fixed scale is a MODE, not a key: it cannot produce a
pitch class the home scale does not hold, so a plan that travels C -> Dm -> F -> C sounds as four
rotations of C major and the journey the plan states is never heard (#0411, measured: 0 accidentals
in the 30-bar body of sinfonia C/1002, against 39-100% of bars per piece in Bach's 15 Sinfonias).

A station is instead a REAL transposition: the block keeps its diatonic positions and is realised
against the STATION's own root and scale. Two consequences, and they are why this is the transport
and not a colour knob:

- Between two keys of the SAME mode a real transposition is an isometry of pitch space -- every
  interval inside the block is preserved, so the complex's counterpoint certificate transports
  VERBATIM (strictly stronger than the diatonic level, which re-metrizes the complex onto another
  mode and survives only because the gate re-certifies it).
- Across a mode change (a major home, a minor station) it is not an isometry; the gate re-certifies,
  exactly as it already does for every image.

Either way the station sounds its OWN scale, so the pitch classes that are not in the home key are
minted by the transport itself -- never sprinkled on afterwards. Measured in Bach's 15 keyboard
Sinfonias (``vKeyArea`` over ``corpus/canonical.db``, 2026-09-21): a key area of >= 3 bars sounds its
own leading tone in 37 of 42 cases (88%) and sounds a pitch class of its scale that the home scale
does not hold in 27 of 42 (64%).

The key itself comes from the plan's ``HarmonicGrid`` -- the one carrier of the journey at every
onset -- read at the BLOCK's onset, never per note: a subject entry is one statement in one key, and
the grid holds sub-beat slots whose local key differs from the bar's (a pivot), which per note would
re-root the material inside a single line. The other chromatic channel, the pivot slot's
``raised_natural_pcs`` (the applied dominant's third), is not minted here either, and for the
opposite reason: an alteration IS per note, so it is applied to a drawn block in
``weave_alteration.sounded`` (#0411, 2026-09-22), which ``weaver_search`` calls on every candidate
before the gate sees it. The two channels are read from the same grid at the two granularities they
belong to -- the transport per block, the colour per note.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid
from theory.grid_harmony import slot_at

from weave.weave_complex import WeaveComplex


def station_key(*, grid: HarmonicGrid | None, onset: Fraction, home_key: str) -> str:
    """The key the plan sounds at ``onset`` -- the local key of the grid slot covering it. ``None``
    grid (the frame/prototype path, which carries no plan) is the home key, so that path is
    byte-identical to before the station key existed."""
    if grid is None:
        return home_key
    key: str = slot_at(grid, onset).local_key
    assert key, f"the grid slot covering onset {onset} names no local key"
    return key


def station_complex(
    *, cx: WeaveComplex, grid: HarmonicGrid | None, onset: Fraction,
) -> WeaveComplex:
    """``cx`` transported to its station at ``onset``: the same lines, the same register plan, read
    against the station key's root and scale. The complex is returned UNCHANGED when the station is
    the home key, so every certified table memoised on the home material is reused unchanged and a
    home-key block is byte-identical."""
    key: str = station_key(grid=grid, onset=onset, home_key=cx.key)
    return cx if key == cx.key else replace(cx, key=key)
