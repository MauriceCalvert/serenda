"""Does OUR final close still speak below the floor its own body held? (#0417)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_ours_close_floor.py <genre> <key>:<seed> ...

`probe_close_floor.py` asked this of BACH and produced #0417's falsifiable target: over 82
two-voice movements the close's lowest note sits a median 1 semitone ABOVE the body's floor,
goes under at all in 10 of 82, and by at most +7; the step into the close is a median -1 and
never worse than -19. This asks the same two questions of OUR pieces, with the same signs, so
the two tables are read side by side:

  * **under_floor** -- (the body's lowest lower-voice note) minus (the close's lowest). POSITIVE
    means the close speaks below a floor the body never broke. Target: <= +7.
  * **seam_step** -- the signed lower-voice interval from its last BODY note into its first CLOSE
    note. Negative is a drop. Target: no worse than -19.

The close window is the PLAN's own: the final `CadenceSpec` spans `[bar - bars + 1, bar]`, which
is what the close engine appended. `final` names the drawn gesture (a BWV for a retrieved Bach
close, `template` for a stamped clausula), because the two halves of #0417 are seated by
different authorities and a row is unreadable without knowing which one it is.

Mechanical only: it reports where the close sits, never whether it belongs there.
"""
# lawcheck: M008 a measurement script -- one function per statistic
import sys
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from common.close_order import close_compasses, close_parts
from common.domain import CadenceSpec, Note
from cadence.cadence_gesture_render import render_retrieved
from cadence.final_seat import _line_bounds, shared_seat_shifts
from driver import ComposeResult, compose
from theory.harmony import parse_key

# Bach's own worst case: over 82 two-voice movements the close goes under the body's floor in 10,
# and by at most this many semitones (`probe_close_floor.py`, #0417's step 1).
_CORPUS_UNDER_FLOOR_MAX: int = 7


def _final(result: ComposeResult) -> CadenceSpec:
    """The piece's final cadence -- the one the close engine appended."""
    assert result.plan.cadences, "this piece states no cadence, so it has no close to measure"
    return max(result.plan.cadences, key=lambda c: c.bar)


def _foundation(result: ComposeResult) -> int:
    """The FOUNDATION part: the close's last line in close order (`common.close_order`, the parts core's K6), the
    part whose floor the close handover reads (S39)."""
    return close_parts(scoring=result.scoring)[-1]


def _line(*, result: ComposeResult, first: int, last: int) -> list[Note]:
    """The FOUNDATION's notes in bars [first, last], in onset order."""
    bass: int = _foundation(result)
    bl = result.plan.bar_length
    return sorted((n for n in result.notes
                   if n.voice == bass and (first - 1) * bl <= n.onset < last * bl),
                  key=lambda n: n.onset)


def _script_floor(*, result: ComposeResult, last_body_bar: int) -> int | None:
    """The BODY's floor as the PLAN states it: the lowest per-bar window low the solved register
    script gives the foundation over the body's bars (#0417's own design note -- it tracks the
    realised floor to ~3 semitones, where the frame's `home` band misses by 7-16). None wherever
    no script was solved (a genre with no `register_slice`)."""
    script = result.plan.register_script
    if script is None:
        return None
    bass: int = _foundation(result)
    bl = result.plan.bar_length
    lows = [w.lo for w in (script.window(voice=bass, bar=bar, bar_length=bl,
                                         onset=(bar - 1) * bl)
                           for bar in range(1, last_body_bar + 1)) if w is not None]
    return min(lows) if lows else None


def _seat_options(*, result: ComposeResult, final: CadenceSpec, floor: int | None) -> str:
    """The legal whole-octave seats once the foundation's compass (the last in close order) is FLOORED at the
    corpus bound (`body_floor - 7`), and the `under_floor` each would give. This is the question the finding's
    'exactly one seat exists' answered for one gesture and one tree: does the offender have
    anywhere else to sit?"""
    if final.retrieved is None or floor is None:
        return ""
    lines = final.retrieved.lines
    delta_pc: int = (_tonic_pc(final.local_key) - final.retrieved.source_tonic_pc) % 12  # lawcheck: L028 pc minus pc, mod 12 = the transposing pc delta
    compasses = close_compasses(scoring=result.scoring)
    floored = compasses[:-1] + ((max(compasses[-1][0], floor - _CORPUS_UNDER_FLOOR_MAX),
                                 compasses[-1][1]),)
    seats = shared_seat_shifts(lines=lines, delta_pc=delta_pc, compasses=floored)
    legal = shared_seat_shifts(lines=lines, delta_pc=delta_pc, compasses=compasses)
    seated: int = (min(n.pitch for n in render_retrieved(
        spec=final, metre=result.brief.metre, scoring=result.scoring)
        if n.voice == _foundation(result))
        - _line_bounds(line=lines[-1], delta_pc=delta_pc)[0])
    return (f"  script_floor {floor:3} seat {seated:+3} legal {sorted(legal)} "
            f"floored {sorted(seats)}{'  MOVES' if seated not in seats else ''}"
            f"{'  NO FLOORED SEAT' if not seats else ''}")


def _tonic_pc(key: str) -> int:
    """The key's tonic pitch class."""
    return parse_key(key=key)[0]


def _row(*, genre: str, key: str, seed: int) -> str:
    """One composed piece's under_floor and seam_step, against the corpus targets."""
    result: ComposeResult = compose({"genre": genre, "home_key": key, "seed": seed},
                                    output_dir=None, trace=False, humanise_profile=None)
    final: CadenceSpec = _final(result)
    close_from: int = final.bar - final.bars + 1
    body = _line(result=result, first=1, last=close_from - 1)
    close = _line(result=result, first=close_from, last=final.bar)
    assert body and close, (
        f"{genre} {key}/{seed}: the lower voice is silent in the body or the close "
        f"(bars 1-{close_from - 1} / {close_from}-{final.bar}), so neither bound is measurable")
    under: int = min(n.pitch for n in body) - min(n.pitch for n in close)
    drawn: str = f"BWV {final.retrieved.bwv}" if final.retrieved is not None else "template"
    return (f"{genre:16} {key}/{seed:<5} bars {final.bar:3} close {close_from}-{final.bar}  "
            f"{drawn:<12} body_floor {min(n.pitch for n in body):3} close_floor "
            f"{min(n.pitch for n in close):3}  under_floor {under:+3}  "
            f"seam {close[0].pitch - body[-1].pitch:+3}"
            f"{'   OVER +7' if under > _CORPUS_UNDER_FLOOR_MAX else ''}"
            + _seat_options(result=result, final=final,
                            floor=_script_floor(result=result,
                                                last_body_bar=close_from - 1)))


def main(argv: list[str]) -> int:
    """probe_ours_close_floor.py <genre> <key>:<seed> [<key>:<seed> ...]"""
    assert len(argv) >= 3, "usage: probe_ours_close_floor.py <genre> <key>:<seed> ..."
    for piece in argv[2:]:
        key, _, seed = piece.partition(":")
        assert seed, f"{piece!r} is not <key>:<seed>"
        print(_row(genre=argv[1], key=key, seed=int(seed)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
