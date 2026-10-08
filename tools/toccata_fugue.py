"""Compose a TOCCATA WITH ITS FUGUE INSIDE, one work (docs/Tier3_Design/toccata.md S6o.1; his "Harpsichord, fugue
inside", BWV 910-916): the `toccata_fugue` assembly (data/taxonomy/suites.yaml: the toccata, then a `fugue4` in its
key, one consort for one player), its two movements joined (`assembly.section_join`), checked whole and rendered.

    .venv\\Scripts\\python.exe tools\\toccata_fugue.py --home-key Dm --seed 1002 --fugue-seed 1002 --out output\\t3

The movements compose one after the other in this process (`assembly.suite_composer`), each at its suite seed (the
fugue's is the toccata's plus the suite salt, or `--fugue-seed` outright), so a fugue the planner refuses fails the
run, naming it -- no other seed is tried behind his back. Writes `<out>/toccata_fugue_<key>_<seed>.*` (`.note`,
`.mid`, `.human.mid`, `.formation`, `.trace`, `.flac`), the movements' own runs under `<out>/_sections/`:
- the `.note` and the `.mid`: the two sections on one grid, the `.mid` with each section's tempo;
- the `.human.mid`: ONE tempo, the fugue's ticks rescaled to its own speed (REAPER reads one tempo, S6o.1's F1), the
  one that is rendered.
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
from assembly.suite_composer import compose_suite
from driver import ComposeResult
from publisher.render import render_flac

_REPO: Path = Path(__file__).resolve().parents[1]
_OCCASION: str = "toccata_fugue"
_CONSORT: str = "harpsichord4_hands"       # the suite's one consort (suites.yaml), read by the render
_METRE: str = "4/4"                        # both movements compose in 4/4 only
_BAR: Fraction = Fraction(1)               # a 4/4 bar in whole notes
_BEATS: int = 4                            # quarter notes a 4/4 bar


def _join(toccata: ComposeResult, fugue: ComposeResult, *, work: Path) -> int:
    """Write the joined work's files (module docstring); the toccata's bars."""
    for r in (toccata, fugue):
        assert r.note_path and r.mid_path and r.human_mid_path and r.trace_path, "a movement wrote no files"
    first = toccata.note_path.read_text(encoding="ascii")
    bars: int = max(int(row.split(",")[4]) for row in first.splitlines()[1:])
    work.with_suffix(".note").write_text(join_notes(first, fugue.note_path.read_text(encoding="ascii"), bars=bars,
                                                    bar_length=_BAR), encoding="ascii")
    for src_a, src_b, suffix, one_tempo in ((toccata.mid_path, fugue.mid_path, ".mid", False),
                                            (toccata.human_mid_path, fugue.human_mid_path, ".human.mid", True)):
        a, b = mido.MidiFile(src_a), mido.MidiFile(src_b)
        join_midi(a, b, ticks=bars * _BEATS * a.ticks_per_beat, one_tempo=one_tempo).save(f"{work}{suffix}")
    shutil.copyfile(toccata.note_path.with_suffix(".formation"), work.with_suffix(".formation"))
    work.with_suffix(".trace").write_text(
        toccata.trace_path.read_text(encoding="utf-8")
        + f"\n\n==== the fugue, from bar {bars + 1} ({fugue.trace_path.stem}; its bars count from 1) ====\n\n"
        + fugue.trace_path.read_text(encoding="utf-8"), encoding="utf-8")
    return bars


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
    parser.add_argument("--out", type=Path, required=True, help="the folder to write the work into")
    parser.add_argument("--no-render", action="store_true", help="skip the REAPER render")
    args = parser.parse_args()
    suite = compose_suite(occasion=_OCCASION, home_key=args.home_key, seed=args.seed,
                          output_dir=args.out / "_sections", seeds=(None, args.fugue_seed),
                          consorts=(None, args.fugue_consort))
    toccata, fugue = (m.result for m in suite.movements)
    work = args.out / f"toccata_fugue_{args.home_key}_{args.seed}"
    bars = _join(toccata, fugue, work=work)
    check = subprocess.run([sys.executable, str(_REPO / "tools" / "check_piece_cli.py"), "--metre", _METRE,
                            str(work.with_suffix(".note"))], capture_output=True, text=True, check=False, cwd=_REPO)
    print(check.stdout[-2000:] + check.stderr[-2000:])
    print(f"{work.name}: toccata bars 1-{bars}, fugue {fugue.trace_path.stem} from bar {bars + 1}; "
          f"checker exit {check.returncode}")
    if check.returncode or args.no_render:
        return check.returncode
    flac = render_flac(human_mid=Path(f"{work}.human.mid"), out_flac=work.with_suffix(".flac"), consort=_CONSORT)
    work.with_suffix(".rpp").unlink(missing_ok=True)
    print(f"rendered {flac}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
