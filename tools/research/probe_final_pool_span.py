"""Would a FLOOR-aware retrieved-final draw have anything to choose? (#0417)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_final_pool_span.py <genre> <key> <seed>

#0417's retrieved half stopped at a measured fact: the drawn gesture has exactly ONE legal
whole-octave seat, so no seat-side repair can lift the close off the compass floor. Its
conclusion -- "the root is the DRAW, not the seat" -- only bites if the POOL holds finals that
could be seated higher. This measures the pool the piece's own request draws from, per candidate:

  * SPAN -- the gesture's own width, `max(hi) - min(lo)` after the key transposition. Against a
    60-semitone body compass, a 53-semitone gesture admits one seat and a 41-semitone one admits
    two; the seat count is what a floor-aware draw would be choosing among.
  * SEATS -- `final_seat.shared_seat_shifts`, the legal whole-octave shifts for the piece's own
    compasses and tonic. This is the number the draw filters on today (SEATABLE, #0481), asked of
    every candidate rather than only of the one it stops at.
  * DIP -- how far the close's lowest note falls BELOW its own last bass note. Bach's own closes
    end on their floor (`probe_close_floor.py`: `under_floor` median -1), so a gesture with a
    large dip speaks below its ending wherever it is seated.

Mechanical only: it reports the pool, never which member the piece should draw.
"""
# lawcheck: M008 a measurement script -- one function per statistic
import sys
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from cadence.cadence_line_sources import line_source
from cadence.cadence_line_walks import widens
from cadence.cadence_retrieval import outer_frame_finals, seatable_in
from cadence.final_seat import shared_seat_shifts
from common.domain import RetrievedFinal
from driver import ComposeResult, compose
from planner.cadence_final_draw import FinalCadenceRequest, key_tonic_pc
from planner.key_planner import is_major


def _request(result: ComposeResult) -> FinalCadenceRequest:
    """The piece's own final request, from the model that states it (#0346)."""
    from composition_model import get_model
    model = get_model(result.brief.composition_model)
    request = model.final_cadence_request(brief=result.brief, scoring=result.scoring)
    assert request is not None, "this genre appends no close, so there is no pool to measure"
    assert request.running_subdivision is not None, (
        "this piece draws a TEMPLATE final, not a retrieved one -- there is no pool")
    return request


def _span(*, final: RetrievedFinal, delta_pc: int) -> int:
    """The gesture's own width in semitones after the key transposition."""
    pitches = [m + delta_pc for line in final.lines for _o, _d, m in line]
    return max(pitches) - min(pitches)


def _dip(final: RetrievedFinal) -> int:
    """How far the close's lowest note falls below its own last bass note."""
    return final.lo[-1][2] - min(m for _o, _d, m in final.lo)


def _row(*, final: RetrievedFinal, request: FinalCadenceRequest, tonic_pc: int) -> str:
    """One candidate's width, legal seats and dip."""
    delta_pc: int = (tonic_pc - final.source_tonic_pc) % 12  # lawcheck: L028 pc minus pc, mod 12 = the transposing pc delta
    seats = shared_seat_shifts(lines=final.lines, delta_pc=delta_pc,
                               compasses=request.compasses)
    fit: str = "SEATABLE" if seatable_in(final=final, tonic_pc=tonic_pc,
                                         compasses=request.compasses) else "--------"
    return (f"  BWV {final.bwv:<12} bars {final.bars}  span {_span(final=final, delta_pc=delta_pc):3}"
            f"  seats {len(seats):2} {str(sorted(seats)):<18} dip {_dip(final):3}  {fit}")


def main(argv: list[str]) -> int:
    """probe_final_pool_span.py <genre> <key> <seed>"""
    assert len(argv) == 4, "usage: probe_final_pool_span.py <genre> <key> <seed>"
    result: ComposeResult = compose(
        {"genre": argv[1], "home_key": argv[2], "seed": int(argv[3])},
        output_dir=None, trace=False, humanise_profile=None)
    request: FinalCadenceRequest = _request(result)
    tonic_pc: int = key_tonic_pc(key=request.local_key)
    mode: str = "major" if is_major(key=request.local_key) else "minor"
    drawn = max(result.plan.cadences, key=lambda c: c.bar).retrieved
    print(f"{argv[1]} {argv[2]}/{argv[3]}: mode={mode} metre={request.metre} "
          f"subdivision={request.running_subdivision} compasses={request.compasses}")
    print(f"  DREW BWV {drawn.bwv if drawn is not None else '(template)'}, "
          f"body compass width {request.compasses[0][1] - request.compasses[-1][0]}")
    pool = list(outer_frame_finals(mode=mode, metre=request.metre,
                                   subdivision=request.running_subdivision, variant=0,
                                   authentic_frame=request.authentic_frame,
                                   widened=widens(source=line_source(voice_count=2), mode=mode, metre=request.metre,
                                                  subdivision=request.running_subdivision, voice_count=2,
                                                  tonic_pc=tonic_pc, compasses=request.compasses,
                                                  authentic_frame=request.authentic_frame)))
    for final in pool:
        print(_row(final=final, request=request, tonic_pc=tonic_pc))
    seatable = [f for f in pool
                if seatable_in(final=f, tonic_pc=tonic_pc, compasses=request.compasses)]
    multi = [f for f in seatable
             if len(shared_seat_shifts(lines=f.lines,
                                       delta_pc=(tonic_pc - f.source_tonic_pc) % 12,  # lawcheck: L028 pc minus pc, mod 12 = the transposing pc delta
                                       compasses=request.compasses)) > 1]
    print(f"  pool {len(pool)}   seatable {len(seatable)}   with MORE THAN ONE seat {len(multi)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
