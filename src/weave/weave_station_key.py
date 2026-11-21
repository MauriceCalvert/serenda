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
re-root the material inside a single line.

THE EXPOSITION IS THE ONE BLOCK THAT DOES NOT READ THE GRID, and it must not. An entry
carries its own key on ``EntrySpec.local_key``, and for the exposition's TONAL ANSWER the grid
deliberately disagrees with it: ``entry_planner_answer.exposition_key`` keys the answer to the
dominant and emits ``key_windows`` whose FIRST window, at offset 0, is the HOME key -- the head
notes answered at the fourth -- which ``harmonic_planner_answer`` turns into a grid slot starting at
the entry's own downbeat. Reading the grid there therefore handed the answer the HOME key, and
``weaver_exposition`` mints at level 0, so ``weave_place``'s ``seat_octave * 7 + (degrees[0] - 1) +
level`` left the answer differing from the subject by the seat alone: an EXACT OCTAVE COPY, no
answer at all. Measured over five seeds on two consorts, 4 of 9 runs; the fault tracks the plan
subject's head opening on degree 5 (which is what makes the answer tonal) and NOT the consort.

So the two facts are read from the two authorities that own them: the LINE's key is the entry's
(``station_at_key``), the HARMONY's key is the grid's (``station_complex``). What this does not
address is the tonal answer's head itself -- the weave realises a block at ONE key, so the answer
sounds a REAL answer at the fifth throughout, and the head's fourth is not separately minted. The
grid still carries the tonal head, so the accompanying harmony keeps it. Closing that needs the
weave to split a block at its key windows, which is a change to the block grain and not this one:
it is SHELVED with its reason and its re-entry condition at ``weaver_algorithm.md`` sec 2.5.1.

The other chromatic channel, the pivot slot's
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
from theory.harmony_scale import parse_key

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


def station_at_key(*, cx: WeaveComplex, key: str) -> WeaveComplex:
    """``cx`` transported to the NAMED station ``key`` -- the same lines, the same register plan,
    read against that key's root and scale. This is the transport for a block whose key is stated by
    the PLAN rather than looked up in the grid: the exposition's entries, each of which carries its
    own ``EntrySpec.local_key`` (see the module docstring). The complex is returned UNCHANGED
    when the station is the home key, so a home-key block is byte-identical."""
    assert key, "a station needs a key; the entry names none"
    if key == cx.key:
        return cx
    same_mode: bool = parse_key(key=key)[1] == parse_key(key=cx.key)[1]
    lines = cx.lines if same_mode else tuple(replace(line, alteration=()) for line in cx.lines)
    return replace(cx, key=key, lines=lines)


def station_complex(
    *, cx: WeaveComplex, grid: HarmonicGrid | None, onset: Fraction,
) -> WeaveComplex:
    """``cx`` transported to its station at ``onset``: the same lines, the same register plan, read
    against the station key's root and scale. The complex is returned UNCHANGED when the station is
    the home key, so every certified table memoised on the home material is reused unchanged and a
    home-key block is byte-identical."""
    return station_at_key(cx=cx, key=station_key(grid=grid, onset=onset, home_key=cx.key))
