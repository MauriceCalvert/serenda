"""Compose a TOCCATA WITH ITS FUGUE INSIDE, one work (docs/Tier3_Design/toccata.md S6o.1; his "Harpsichord, fugue
inside", BWV 910-916): the `toccata_fugue` assembly (data/taxonomy/suites.yaml: the toccata, a slow imitative
section, then a `fugue4` in its key; toccata_implement.md S4e), its movements joined in order (`assembly.section_join`),
checked whole and rendered.

    .venv\\Scripts\\python.exe tools\\toccata_fugue.py --home-key Dm --seed 1002 --fugue-seed 1002 --out output\\t3

The movements compose one after the other in this process (`assembly.suite_composer`), each at its suite seed (the
fugue's is the toccata's plus the suite salt, or `--fugue-seed` outright), so a fugue the planner refuses fails the
run, naming it -- no other seed is tried behind his back. Writes `<out>/toccata_fugue_<key>_<seed>.*` (`.note`,
`.mid`, `.human.mid`, `.formation`, `.trace`, `.flac`), the movements' own runs under `<out>/_sections/`:
- the `.note` and the `.mid`: the sections on one grid, the `.mid` with each section's tempo;
- the `.human.mid`: ONE tempo, each later section's ticks rescaled to its own speed (REAPER reads one tempo, S6o.1's
  F1), the one that is rendered.
Exit 0 on a whole, error-clean piece.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mido

from assembly.section_join import join_midi, join_notes
from assembly.suite_composer import _movement_genres, compose_suite
from driver import ComposeResult
from publisher.render import render_flac

_REPO: Path = Path(__file__).resolve().parents[1]
_OCCASION: str = "toccata_fugue"           # the default suite; --occasion names another (S4e)
_CONSORT: str = "harpsichord4_hands"       # the suite's one consort (suites.yaml), read by the render
_METRE: str = "4/4"                        # both movements compose in 4/4 only
_BAR: Fraction = Fraction(1)               # a 4/4 bar in whole notes
_BEATS: int = 4                            # quarter notes a 4/4 bar


def _bars(note_text: str) -> int:
    return max(int(row.split(",")[4]) for row in note_text.splitlines()[1:])


def _join(results: list[ComposeResult], *, work: Path) -> list[int]:
    """Write the joined work's files (module docstring), the movements in order; each movement's first bar. A later
    movement of the ONE-tempo `.human.mid` enters after the joined movements' last event (a slower or faster movement
    before it was rescaled, so the grid's bar count no longer measures its ticks)."""
    for r in results:
        assert r.note_path and r.mid_path and r.human_mid_path and r.trace_path, "a movement wrote no files"
    note: str = results[0].note_path.read_text(encoding="ascii")
    grid, human = mido.MidiFile(results[0].mid_path), mido.MidiFile(results[0].human_mid_path)
    trace: str = results[0].trace_path.read_text(encoding="utf-8")
    starts: list[int] = [1]
    for k, r in enumerate(results[1:], start=1):
        bars: int = _bars(note)
        starts.append(bars + 1)
        note = join_notes(note, r.note_path.read_text(encoding="ascii"), bars=bars, bar_length=_BAR)
        grid = join_midi(grid, mido.MidiFile(r.mid_path), ticks=bars * _BEATS * grid.ticks_per_beat, one_tempo=False)
        human = join_midi(human, mido.MidiFile(r.human_mid_path), one_tempo=True,
                          ticks=bars * _BEATS * human.ticks_per_beat if k == 1 else 0)
        trace += (f"\n\n==== movement {k + 1}, from bar {bars + 1} ({r.trace_path.stem}; its bars count from 1) ===="
                  f"\n\n" + r.trace_path.read_text(encoding="utf-8"))
    work.with_suffix(".note").write_text(note, encoding="ascii")
    grid.save(f"{work}.mid")
    human.save(f"{work}.human.mid")
    shutil.copyfile(results[0].note_path.with_suffix(".formation"), work.with_suffix(".formation"))
    work.with_suffix(".trace").write_text(trace, encoding="utf-8")
    return starts


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home-key", required=True, help="the work's key, e.g. D or Dm")
    parser.add_argument("--seed", type=int, required=True, help="the work's seed (the toccata's)")
    parser.add_argument("--fugue-seed", type=int, default=None,
                        help="the fugue's seed outright (default: the suite's salted seed)")
    parser.add_argument("--fugue-consort", default=None,
                        help="the fugue's consort outright (default: the suite's one player); harpsichord4_woven "
                             "is four players on the one harpsichord, S6o.3")
    parser.add_argument("--occasion", default=_OCCASION, help="the suite (data/taxonomy/suites.yaml): toccata_fugue, "
                        "or toccata_imitation_fugue (toccata_implement.md S4e)")
    parser.add_argument("--out", type=Path, required=True, help="the folder to write the work into")
    parser.add_argument("--no-render", action="store_true", help="skip the REAPER render")
    args = parser.parse_args()
    # The fugue is the LAST movement; every movement after the toccata is woven, so the fugue's consort names theirs too
    # (the slow imitative section of toccata_implement.md S4e is a woven fugue4 on the same four players).
    n: int = len(_movement_genres(args.occasion))
    suite = compose_suite(occasion=args.occasion, home_key=args.home_key, seed=args.seed,
                          output_dir=args.out / "_sections", seeds=(None,) * (n - 1) + (args.fugue_seed,),
                          consorts=(None,) + (args.fugue_consort,) * (n - 1))
    results = [m.result for m in suite.movements]
    work = args.out / f"{args.occasion}_{args.home_key}_{args.seed}"
    starts = _join(results, work=work)
    check = subprocess.run([sys.executable, str(_REPO / "tools" / "check_piece_cli.py"), "--metre", _METRE,
                            str(work.with_suffix(".note"))], capture_output=True, text=True, check=False, cwd=_REPO)
    print(check.stdout[-2000:] + check.stderr[-2000:])
    print(f"{work.name}: " + "; ".join(f"{r.trace_path.stem} from bar {b}" for r, b in zip(results, starts))
          + f"; checker exit {check.returncode}")
    if check.returncode or args.no_render:
        return check.returncode
    flac = render_flac(human_mid=Path(f"{work}.human.mid"), out_flac=work.with_suffix(".flac"), consort=_CONSORT)
    work.with_suffix(".rpp").unlink(missing_ok=True)
    print(f"rendered {flac}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
