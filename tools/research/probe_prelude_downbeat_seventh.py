"""Where does the prelude's heard seventh come from -- the DRAW or the FIGURE? (#0404)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_prelude_downbeat_seventh.py \
        [--draw-quality] <genre> <home-key> <seed> [<seed> ...]

#0404 reads three blind Bob reports -- "every one of the 22 downbeats is a seventh chord",
"the figure is always a triad a third above the bass root" -- as a fault in the QUALITY DRAW
and prescribes re-mining its table. That is a claim about two different populations and this
separates them, per piece:

  * DRAWN -- slots whose planned chord carries four pitch classes. This is the draw's own
    output, read from `result.plan.harmonic_grid`, never from the trace or the engraved
    chord band (both are prose).
  * SOUNDED -- slots in which the upper voice states a minor or major seventh above the
    slot's root at all, and slots whose upper voice OPENS on the third of the slot. A figure
    that builds its own triad on the third sounds a seventh over a root bass whatever the
    planner drew, so these two columns are the figure's contribution and not the draw's.

`--draw-quality` composes each seed TWICE -- once as it ships and once with the genre opt-in
`draw_chord_quality: true` forced on -- and adds the drawn count of the second build and the
number of slots whose chord differs between them. That is #0384's question: what does extending
the quality route to a genre that does not carry it actually deliver?

The probe caps BLAS itself before the engine loads (blas_caps; runbook section 0): uncapped, the worker pool emits
garbage pieces.
"""
import sys
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from common.domain_harmony import HarmonicSlot
from common.domain_note import Note
from driver import ComposeResult, compose

_SEVENTHS: frozenset[int] = frozenset({10, 11})
_THIRDS: frozenset[int] = frozenset({3, 4})
_UPPER_VOICE: int = 0


def _upper_in(*, notes: list[Note], slot: HarmonicSlot) -> list[Note]:
    """The upper voice's notes inside one slot, in onset order."""
    return sorted(
        (n for n in notes
         if n.voice == _UPPER_VOICE and slot.start <= n.onset < slot.end),
        key=lambda n: n.onset)


def _composed(*, genre: str, home_key: str, seed: int, draw: bool) -> ComposeResult:
    """One composed piece, with the genre quality opt-in forced on or left as it ships."""
    brief: dict = {"genre": genre, "home_key": home_key, "seed": seed}
    if draw:
        brief["draw_chord_quality"] = True
    return compose(brief, output_dir=None, trace=False, humanise_profile=None)


def _drawn(slots: tuple[HarmonicSlot, ...]) -> int:
    """Slots whose planned chord carries four pitch classes -- the draw's own output."""
    return sum(1 for s in slots if len(s.chord_pcs) >= 4)


def opt_in_row(*, genre: str, home_key: str, seed: int) -> str:
    """The same piece composed with and without the opt-in, compared slot by slot (#0384)."""
    a = _composed(genre=genre, home_key=home_key, seed=seed, draw=False).plan.harmonic_grid.slots
    b = _composed(genre=genre, home_key=home_key, seed=seed, draw=True).plan.harmonic_grid.slots
    assert len(a) == len(b), (
        f"{genre} {home_key}/{seed}: the opt-in changed the SLOT COUNT ({len(a)} -> {len(b)}); "
        f"the two builds are then not comparable slot by slot")
    differ: int = sum(1 for x, y in zip(a, b) if x.chord_pcs != y.chord_pcs)
    total: int = len(a)
    return (f"{genre} {home_key}/{seed:<5} slots {total:3}  drawn 7th off {_drawn(a):3}/{total:<3}"
            f"  on {_drawn(b):3}/{total:<3} {_drawn(b) / total:.2f}   "
            f"slots differing {differ:3}/{total:<3} {differ / total:.2f}")


def piece_row(*, genre: str, home_key: str, seed: int) -> str:
    """One composed piece's three counts, each stated n/n."""
    result = _composed(genre=genre, home_key=home_key, seed=seed, draw=False)
    slots = result.plan.harmonic_grid.slots
    drawn: int = _drawn(slots)
    sounded: int = 0
    opens_third: int = 0
    for slot in slots:
        upper = _upper_in(notes=result.notes, slot=slot)
        steps = [(n.pitch - slot.root_pc) % 12 for n in upper]
        sounded += any(step in _SEVENTHS for step in steps)
        opens_third += bool(steps) and steps[0] in _THIRDS
    total: int = len(slots)
    metre = result.brief.metre if result.brief is not None else None
    return (f"{genre} {home_key}/{seed:<5} metre {str(metre):8} slots {total:3}  "
            f"drawn 7th {drawn:3}/{total:<3} {drawn / total:.2f}   "
            f"upper voice sounds a 7th {sounded:3}/{total:<3} {sounded / total:.2f}   "
            f"upper voice opens on the 3rd {opens_third:3}/{total:<3} "
            f"{opens_third / total:.2f}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    opt_in: bool = "--draw-quality" in argv
    rest: list[str] = [a for a in argv if a != "--draw-quality"]
    assert len(rest) >= 3, (
        f"needs [--draw-quality] <genre> <home-key> <seed> [<seed> ...], got {argv} -- e.g. "
        f"`probe_prelude_downbeat_seventh.py prelude C 1 2 3`")
    genre, home_key = rest[0], rest[1]
    for seed in rest[2:]:
        row = (opt_in_row(genre=genre, home_key=home_key, seed=int(seed)) if opt_in
               else piece_row(genre=genre, home_key=home_key, seed=int(seed)))
        print(row)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
