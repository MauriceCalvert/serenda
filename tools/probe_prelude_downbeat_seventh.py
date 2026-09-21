"""Where does the prelude's heard seventh come from -- the DRAW or the FIGURE? (#0404)

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    PYTHONPATH=. .venv/Scripts/python.exe tools/probe_prelude_downbeat_seventh.py \
        <genre> <home-key> <seed> [<seed> ...]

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

The BLAS caps are the runbook's (section 0): uncapped, the worker pool emits garbage pieces.
"""
import sys

sys.path.insert(0, "src")
from common.domain_harmony import HarmonicSlot
from common.domain_note import Note
from driver import compose

_SEVENTHS: frozenset[int] = frozenset({10, 11})
_THIRDS: frozenset[int] = frozenset({3, 4})
_UPPER_VOICE: int = 0


def _upper_in(*, notes: list[Note], slot: HarmonicSlot) -> list[Note]:
    """The upper voice's notes inside one slot, in onset order."""
    return sorted(
        (n for n in notes
         if n.voice == _UPPER_VOICE and slot.start <= n.onset < slot.end),
        key=lambda n: n.onset)


def piece_row(*, genre: str, home_key: str, seed: int) -> str:
    """One composed piece's three counts, each stated n/n."""
    result = compose({"genre": genre, "home_key": home_key, "seed": seed},
                     output_dir=None, trace=False, humanise_profile=None)
    slots = result.plan.harmonic_grid.slots
    drawn: int = sum(1 for s in slots if len(s.chord_pcs) >= 4)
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
    assert len(argv) >= 3, (
        f"needs <genre> <home-key> <seed> [<seed> ...], got {argv} -- e.g. "
        f"`probe_prelude_downbeat_seventh.py toccata_prelude C 1 2 3`")
    genre, home_key = argv[0], argv[1]
    for seed in argv[2:]:
        print(piece_row(genre=genre, home_key=home_key, seed=int(seed)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
