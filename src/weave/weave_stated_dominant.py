# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The stated-dominant gate: a march that lays a PLANNED dominant sounds its leading tone (#0411).

``weave_alteration`` raises what a slot warrants; it cannot make the material TOUCH the warranted
degree, and when two voices cross the 6th and 7th in opposite directions the augmented-second
cascade withdraws the raise it minted. Either way the plan's dominant is laid as a thirdless or
natural-seventh shell: sinfonia C/1002's D minor station planned ``Dm V`` at bars 15+1/2 and 16+1/2
and sounded ONE C-sharp, an eighth long, in five bars. Blind Bob: *"Drifting. Modal, unled."* Over
five sinfonias, 21 of 34 warranted body slots sounded their raise.

**Measured, 2026-09-23 (``tools/probe_station_dominant.py``).** The PLAN is not the cause: a minor
station of Bach's 15 Sinfonias is dominant in 14.5% of its half-bars (23/159 pooled; median 12.5%,
p90 28.6%), ours 16.7-20%. The SURFACE is: his minor stations attack their leading tone in 33% of
their half-bars (72/218; median 30%), 0.98 times a bar, and C/1002's in 10%, 0.2 times a bar.

So this is ``fingerprints_w8_weave.md`` sec 4's "certify what you deploy" (L030), in the shape
the measurement gives it, and three choices make it that shape:

- **The LEADING TONE, not every raised pc.** A dominant is heard as one by the tone that leads
  (``theory.grid_harmony.leading_tone_pc``); an applied V/V in minor also raises its fifth, which
  leads nowhere. Only a CHROMATIC leading tone is owed: a major key's V is diatonic, carries no
  warrant, and is never gated here.
- **Per RUN, not per slot.** The grid cuts a dominant prolonged over a bar (the ``dominant_prep``
  V/V V/V) into half-bar slots; one planned dominant owes one leading tone somewhere in its span.
  A run is the adjacent slots whose chromatic leading tone is the same.
- **MARCHES only.** An episode's harmony is AUTHORED (``plan_episode_progression`` and the seam
  pivot); an entry bar's is READ from the entry's own lead line (``harmonic_planner_lines.
  _entry_bar_proto``), so obliging an entry to sound it would ask the material to agree with a
  description of itself. The obligation falls to the march that COMPLETES the run, reading the
  surface before it too, so a run a chunk boundary cuts is still gated, once.

A gate and not a repair: it never alters a note. A march that states no leading tone is a
candidate the search does not take, exactly as a march that faults is; the search walks on through
the certified table, then backtracks, then substitutes the subject (the weave's honest refuse).
"""
from collections.abc import Iterator
from fractions import Fraction

from common.domain import HarmonicGrid
from theory.grid_harmony import leading_tone_pc
from weave.weave_alteration import sounded
from weave.weave_note import Placed

_PCS: int = 12

Stream = Iterator[tuple[list[Placed], tuple]]
Run = tuple[Fraction, Fraction, int]   # (start, end, the leading tone's pitch class)


def dominant_runs(grid: HarmonicGrid) -> list[Run]:
    """Every maximal run of adjacent slots whose chord's leading tone is CHROMATIC in the slot's
    ``local_key`` -- a natural the slot's warrant raises -- and is the same pitch class throughout."""
    runs: list[Run] = []
    for slot in grid.slots:
        lead: int | None = leading_tone_pc(slot=slot)
        if lead is None or (lead - 1) % _PCS not in slot.raised_natural_pcs:  # lawcheck: L028 pitch-class wrap: the natural a semitone below
            continue
        if runs and runs[-1][1] == slot.start and runs[-1][2] == lead:
            runs[-1] = (runs[-1][0], slot.end, lead)
        else:
            runs.append((slot.start, slot.end, lead))
    return runs


def states_leading_tones(*, prefix: list[Placed], block: list[Placed],
                         grid: HarmonicGrid | None) -> bool:
    """True iff every dominant run ``block`` COMPLETES -- its end lies inside the block's span --
    sounds its leading tone somewhere in the run, on ``prefix + block`` (a note overlapping the
    run counts). Runs the block does not complete are a later block's, or the close's."""
    if grid is None or not block:
        return True
    lo: Fraction = min(p.onset for p in block)
    hi: Fraction = max(p.off for p in block)
    surface: list[Placed] = prefix + block
    return all(
        any(p.pitch % _PCS == lead and p.onset < end and p.off > start for p in surface)  # lawcheck: L028 midi -> pitch class
        for start, end, lead in dominant_runs(grid) if lo < end <= hi)


def stating(*, stream: Stream, prefix: list[Placed], grid: HarmonicGrid | None) -> Stream:
    """``stream``'s candidates whose SOUNDED block (``weave_alteration.sounded``, the pitches the
    search then gates) states every dominant run it completes, in the stream's own order."""
    for block, coord in stream:
        if states_leading_tones(prefix=prefix, block=sounded(block=block, grid=grid), grid=grid):
            yield block, coord
