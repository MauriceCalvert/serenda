"""The offline subject-library fill (design S7).

The solver runs ONCE, inside the DCP subject search, to fill the subject library with
clean pairs STRATIFIED BY INVERTIBILITY mode. Composing later DRAWS a pair from the
library and never runs the solver; per-seed determinism is therefore not required.
"Output everything legal" is realised as filling the library with a diverse bounded
sample of the legal set per mode -- the acceptance measure is coverage of the invertible
prize subset, not literal exhaustion.

The modes are independent solves and parallelise across FRAMES and MODES (the design's
N-thread fill); this reference fill is serial (and so deterministic), which the offline
context permits.
"""

from collections.abc import Callable
from dataclasses import dataclass

from common.domain import GeneratedSubjectPair
from counterpoint.frame import INVERTIBILITY_MODES, SolveFrame
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve import enumerate_pairs


@dataclass(frozen=True)
class LibraryEntry:
    """One clean pair and the strongest invertibility mode it was solved under."""
    pair: GeneratedSubjectPair
    invertibility: str


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    return (
        tuple(pair.subject_degrees), tuple(pair.subject_durations),
        tuple(pair.cs1_degrees), tuple(pair.cs1_durations),
    )


def fill_library(
    frame_for_mode: Callable[[str], SolveFrame],
    per_mode_limit: int,
    modes: tuple[str, ...] = INVERTIBILITY_MODES,
    answer_type: str = "real",
) -> list[LibraryEntry]:
    """Fill the library by solving each invertibility mode and tagging its survivors.

    A pair solved under a stronger mode (triple > twelfth > tenth > octave > plain) also
    satisfies the weaker ones, so it is recorded once, under the strongest mode that
    yielded it -- which is how the DCP layer reads invertibility off the library instead
    of hunting for it."""
    seen: dict[tuple, LibraryEntry] = {}
    for mode in modes:
        frame: SolveFrame = frame_for_mode(mode)
        assert frame.invertibility == mode, (
            f"frame_for_mode({mode!r}) returned a frame in mode {frame.invertibility!r}"
        )
        rank: int = INVERTIBILITY_MODES.index(mode)
        for solved in enumerate_pairs(frame=frame, limit=per_mode_limit):
            pair: GeneratedSubjectPair = to_generated_pair(solved=solved, answer_type=answer_type)
            key: tuple = _dedup_key(pair)
            prev: LibraryEntry | None = seen.get(key)
            if prev is None or rank > INVERTIBILITY_MODES.index(prev.invertibility):
                seen[key] = LibraryEntry(pair=pair, invertibility=mode)
    return list(seen.values())
