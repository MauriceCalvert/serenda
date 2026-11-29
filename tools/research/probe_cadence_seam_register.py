"""Where does the upper voice enter each CADENCE, against where the body just left it? (#0416)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_cadence_seam_register.py <genre> <key>:<seed> ...

#0416 measured the MEDIAL seam of the binary dances at +11 in 77 of 80 pieces and traced the
mechanism to a BAND: `cadence_planner_octaves._octaves_for` seats the cadence soprano in
`arc_planner.register_target`'s band at the stamp's own bar -- the arc's climb to its apex --
while a GAIT body sits on the gait's seat target for its first part (`data/seat_targets/gait_2v.yaml`),
a value the arc never sees. Its root, in the finding's own words, is that "the cadence and the gait
body are seated by two different register authorities that have never been reconciled".

This asks that question of any genre, so the claim can be read where the body is seated by the
solved REGISTER SCRIPT rather than by the gait's seat targets -- the imitative and device-schedule
genres, which is every genre still in play. Per cadence:

  * **seam** -- the signed upper-voice interval from its last BODY note before the stamp into its
    first note inside the stamp's window `[bar - bars + 1, bar]`. Bach's own upper voice steps or
    repeats across a four-bar phrase barline 55% of the time and plays exactly +11 in 5 of 1544
    (0.32%, #0416 section 3).
  * **arc** -- the soprano window `_octaves_for` seated the stamp in, recomputed from the plan by
    the same two calls. A retrieved final carries its own gesture and no template soprano, so it
    reports none.
  * **script** -- what the BODY's own authority says the upper voice should be doing in the bar
    the stamp begins from: the solved register script's window and target. Where the two columns
    agree the finding's root is absent by construction; where they disagree it is live.
  * **body** -- what the upper voice actually did in that last body bar, so a seam can be
    attributed: a close that sits inside the script's window while the body sits outside it is
    the body leaving the plan, not the cadence.
  * **over** -- how far the stamp's upper voice speaks ABOVE the ceiling the body held, the exact
    mirror of #0417's `under_floor`. Bach exceeds his own body's ceiling in 1 of 77 strict-2-voice
    movements, by +4 (`probe_close_floor.py --voice upper`), and his upper-voice seam into the
    close is a median 0 with a floor of -10 and no octave drop at all.

Mechanical only: it reports where the pitches are, never whether they belong there.
"""
# lawcheck: M008 a measurement script -- one function per statistic, one per column of the census
import statistics
import sys
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import CadenceSpec, Note
from driver import ComposeResult, compose
from planner import arc_planner, entry_planner


def _top(result: ComposeResult) -> int:
    """The UPPER part: the formation's first part, the one the template close's soprano sounds on
    (`cadence_planner_octaves._octaves_for`, the parts core's K6)."""
    formation = result.scoring.formation
    assert formation is not None, (
        "the composed scoring carries no formation, but the close's soprano is the formation's first part; "
        "compose scores every piece from its formation binding (driver_scoring.scoring_from_formation)")
    return formation.first_in_order()


def _top_notes(result: ComposeResult) -> list[Note]:
    """The UPPER voice's notes, in onset order."""
    top: int = _top(result)
    return sorted((n for n in result.notes if n.voice == top), key=lambda n: n.onset)


def _seam(*, notes: list[Note], window_start: float) -> tuple[int, int] | None:
    """(last body pitch, first close pitch) around `window_start`, or None when the upper
    voice is silent on either side (nothing to measure, never a zero)."""
    before = [n for n in notes if n.onset < window_start]
    inside = [n for n in notes if n.onset >= window_start]
    if not before or not inside:
        return None
    return before[-1].pitch, inside[0].pitch


def _arc_band(*, result: ComposeResult, spec: CadenceSpec, start_bar: int) -> str:
    """The soprano window `_octaves_for` seated this stamp in -- the SAME two calls, asked
    again from the plan. A retrieved final has no template soprano and reports none."""
    if spec.template is None:
        return "arc       - "
    template: CadenceTemplate = load_cadence_template(
        templates_path=CADENCE_TEMPLATES_PATH, name=spec.template,
        metre=result.brief.metre)
    inst = result.scoring.assignments[_top(result)]
    fitted: tuple[int, int] = entry_planner.fit_register(
        degrees=list(template.soprano.degrees), key=spec.local_key,
        register=arc_planner.register_target(
            arc=result.plan.arc, voice=_top(result), bar=start_bar, scoring=result.scoring,
            total_bars=result.plan.body_bars),
        instrument_range=(inst.sounding_low, inst.sounding_high),
        voice=_top(result), bar=start_bar)
    return f"arc {fitted[0]:3}-{fitted[1]:3} "


def _script_window(*, result: ComposeResult, bar: int) -> str:
    """The BODY's authority for the upper voice in `bar`: the solved register script's window
    and target. Empty for a genre that declares no `register_slice` and so solves no script,
    and TACET where the script gives that bar no window."""
    script = result.plan.register_script
    if script is None:
        return "script         -      "
    bl = result.plan.bar_length
    window = script.window(voice=_top(result), bar=bar, bar_length=bl, onset=(bar - 1) * bl)
    if window is None:
        return "script     TACET      "
    return f"script {window.lo:3}-{window.hi:3}@{window.target:3} "


def _over_ceiling(*, result: ComposeResult, spec: CadenceSpec, start_bar: int) -> str:
    """How far the stamp's upper voice speaks ABOVE the ceiling the body held -- the mirror of
    #0417's `under_floor`, and the statistic `probe_close_floor.py --voice upper` asks of Bach,
    who over 77 strict-2-voice movements exceeds his own body's ceiling in ONE, by +4."""
    bl = result.plan.bar_length
    body = [n.pitch for n in _top_notes(result) if n.onset < (start_bar - 1) * bl]
    close = [n.pitch for n in _top_notes(result)
             if (start_bar - 1) * bl <= n.onset < spec.bar * bl]
    if not body or not close:
        return "over    -"
    return f"over {max(close) - max(body):+3}"


def _body_bar(*, result: ComposeResult, bar: int) -> str:
    """What the upper voice actually did in `bar` -- its median pitch, or silence."""
    bl = result.plan.bar_length
    pitches = [n.pitch for n in _top_notes(result)
               if (bar - 1) * bl <= n.onset < bar * bl]
    if not pitches:
        return "body    -"
    return f"body {int(statistics.median(pitches)):3}"


def _row(*, result: ComposeResult, spec: CadenceSpec, label: str) -> str:
    """One cadence's seam, the two register authorities, and what the body did."""
    start_bar: int = spec.bar - spec.bars + 1
    pair = _seam(notes=_top_notes(result),
                 window_start=float((start_bar - 1) * result.plan.bar_length))
    drawn: str = spec.template if spec.template is not None else f"BWV {spec.retrieved.bwv}"
    seam: str = "silent" if pair is None else f"{pair[1] - pair[0]:+3} ({pair[0]:3} -> {pair[1]:3})"
    return (f"{label:20} {spec.slot:8} bar {spec.bar:3} {spec.local_key:4} {drawn:18} "
            f"{_arc_band(result=result, spec=spec, start_bar=start_bar)}"
            f"{_script_window(result=result, bar=start_bar - 1)}"
            f"{_body_bar(result=result, bar=start_bar - 1)}  "
            f"{_over_ceiling(result=result, spec=spec, start_bar=start_bar)}  seam {seam}")


def _piece(*, genre: str, key: str, seed: int) -> list[str]:
    """Every cadence of one composed piece, in bar order."""
    result: ComposeResult = compose({"genre": genre, "home_key": key, "seed": seed},
                                    output_dir=None, trace=False, humanise_profile=None)
    assert result.plan.cadences, f"{genre} {key}/{seed} states no cadence"
    return [_row(result=result, spec=spec, label=f"{genre} {key}/{seed}")
            for spec in sorted(result.plan.cadences, key=lambda c: c.bar)]


def main(argv: list[str]) -> int:
    """probe_cadence_seam_register.py <genre> <key>:<seed> [<key>:<seed> ...]"""
    assert len(argv) >= 3, "usage: probe_cadence_seam_register.py <genre> <key>:<seed> ..."
    for piece in argv[2:]:
        key, _, seed = piece.partition(":")
        assert seed, f"{piece!r} is not <key>:<seed>"
        for line in _piece(genre=argv[1], key=key, seed=int(seed)):
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
