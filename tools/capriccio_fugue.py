"""Compose a CAPRICCIO WITH ITS FUGUE INSIDE, one work (docs/Tier3_Design/toccata.md S6o.1; his "Harpsichord, fugue
inside", after Bach's manualiter toccatas BWV 910-916): the `capriccio_fugue` assembly (data/taxonomy/suites.yaml: the
capriccio, then a `fugue4` in its key), or another capriccio suite (`--occasion`: `capriccio_imitation_fugue` puts a
slow imitative section between them,
toccata_implement.md S4e; `capriccio_arioso_fugue` makes the capriccio's body an arioso, S4f), its movements joined in
order (`assembly.section_join`), checked whole and rendered.

    .venv\\Scripts\\python.exe tools\\capriccio_fugue.py --home-key Dm --seed 1002 --fugue-seed 1002 --out output\\t3

The movements compose one after the other in this process (`assembly.suite_composer`), each at its suite seed (the
fugue's is the capriccio's plus the suite salt, or `--fugue-seed` outright), so a fugue the planner refuses fails the
run, naming it -- no other seed is tried behind his back. Writes `<out>/<occasion>_<key>_<seed>.*` (`.note`,
`.mid`, `.human.mid`, `.formation`, `.trace`, `.flac`), the movements' own runs under `<out>/_sections/`:
- the `.note` and the `.mid`: the sections on one grid, the `.mid` with each section's tempo;
- the `.human.mid`: ONE tempo, each later section's ticks rescaled to its own speed (REAPER reads one tempo, S6o.1's
  F1), the one that is rendered.
Exit 0 on a whole, error-clean piece.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mido

from annotation.formation_line import PREFIX
from assembly.section_join import join_midi, join_notes
from assembly.suite_composer import compose_suite
from assembly.suite_plan import movement_genres as _movement_genres
from driver import ComposeResult
from publisher.render import render_flac

_REPO: Path = Path(__file__).resolve().parents[1]
_OCCASION: str = "capriccio_fugue"           # the default suite; --occasion names another (S4e)
_CONSORT: str = "harpsichord4_hands"       # the suite's one consort (suites.yaml), read by the render
_WOVEN: dict[str, str] = {"sinfonia": "harpsichord3_woven"}  # a genre's consort when --fugue-consort names none
_FUGUES: frozenset[str] = frozenset({"fugue4", "sinfonia"})  # the woven movements' genres: the four-part fugues (and
# S4e's slow imitative section), and the three-part one (toccata.md S6aa: Bach's toccata fugues sound three voices at
# 23-69% of onsets, four at 0-16%)
_METRE: str = "4/4"                        # both movements compose in 4/4 only
_BAR: Fraction = Fraction(1)               # a 4/4 bar in whole notes
_BEATS: int = 4                            # quarter notes a 4/4 bar


def _bars(note_text: str) -> int:
    return max(int(row.split(",")[4]) for row in note_text.splitlines()[1:])


def _formation(results: list[ComposeResult], *, starts: list[int], last_bar: int) -> str:
    """The work's FORMATION line (Bob's score information, `tools/bob_sheet.py`): the movements' one line where they
    share it, else each movement's own line with its bars -- a woven fugue's four players are not the capriccio's one
    player, and a read told one player for every bar grades the fugue's crossings and stretches as one hand's."""
    lines: list[str] = []
    for r in results:
        sidecar: list[str] = r.note_path.with_suffix(".formation").read_text(encoding="utf-8").splitlines()
        assert len(sidecar) == 1 and sidecar[0].startswith(PREFIX), (
            f"{r.note_path.with_suffix('.formation')}: not a FORMATION sidecar (one line starting {PREFIX!r}), got "
            f"{sidecar!r}; the driver writes it beside every composed .note")
        lines.append(sidecar[0])
    if len(set(lines)) == 1:
        return lines[0]
    ends: list[int] = [s - 1 for s in starts[1:]] + [last_bar]
    return PREFIX + "; ".join(f"bars {s}-{e}: {line[len(PREFIX):]}" for s, e, line in zip(starts, ends, lines))


def _padded(mid: mido.MidiFile, *, tracks: int) -> mido.MidiFile:
    """*mid* with empty tracks appended up to *tracks*: a three-part fugue (`capriccio_work`, toccata.md S6aa)
    joins a four-part capriccio on its own first tracks, the fourth silent through it."""
    assert len(mid.tracks) <= tracks, f"a later movement has {len(mid.tracks)} tracks, more than the work's {tracks}"
    for _ in range(tracks - len(mid.tracks)):
        mid.tracks.append(mido.MidiTrack())
    return mid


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
        grid = join_midi(grid, _padded(mido.MidiFile(r.mid_path), tracks=len(grid.tracks)),
                         ticks=bars * _BEATS * grid.ticks_per_beat, one_tempo=False)
        human = join_midi(human, _padded(mido.MidiFile(r.human_mid_path), tracks=len(human.tracks)), one_tempo=True,
                          ticks=bars * _BEATS * human.ticks_per_beat if k == 1 else 0)
        trace += (f"\n\n==== movement {k + 1}, from bar {bars + 1} ({r.trace_path.stem}; its bars count from 1) ===="
                  f"\n\n" + r.trace_path.read_text(encoding="utf-8"))
    work.with_suffix(".note").write_text(note, encoding="ascii")
    grid.save(f"{work}.mid")
    human.save(f"{work}.human.mid")
    work.with_suffix(".formation").write_text(_formation(results, starts=starts, last_bar=_bars(note)) + "\n",
                                               encoding="utf-8")
    work.with_suffix(".trace").write_text(trace, encoding="utf-8")
    return starts


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home-key", required=True, help="the work's key, e.g. D or Dm")
    parser.add_argument("--seed", type=int, required=True, help="the work's seed (the capriccio's)")
    parser.add_argument("--fugue-seed", type=int, default=None,
                        help="the fugue's seed outright (default: the suite's salted seed)")
    parser.add_argument("--fugue-consort", default=None,
                        help="the fugue's consort outright (default: the suite's one player); harpsichord4_woven "
                             "is four players on the one harpsichord, S6o.3")
    parser.add_argument("--occasion", default=_OCCASION, help="the suite (data/taxonomy/suites.yaml): capriccio_fugue, "
                        "capriccio_imitation_fugue (toccata_implement.md S4e), capriccio_arioso_fugue (S4f), "
                        "capriccio_fast_arioso_fugue (toccata.md S6s) or "
                        "capriccio_work (S4g: one of Bach's chains drawn by the seed, its fugue in three parts, toccata.md "
                        "S6aa), or capriccio_work_four (its fugue in four)")
    parser.add_argument("--out", type=Path, required=True, help="the folder to write the work into")
    parser.add_argument("--no-render", action="store_true", help="skip the REAPER render")
    args = parser.parse_args()
    # Every fugue4 movement is woven (the fugues, and the slow imitative section of toccata_implement.md S4e), so the
    # fugue's consort names each one's; a capriccio movement keeps the suite's. --fugue-seed names the LAST fugue's seed;
    # an earlier fugue (capriccio_work's two-fugue chains, S4g) takes its salted seed.
    genres: list[str] = _movement_genres(args.occasion, seed=args.seed)
    last: int = max(i for i, g in enumerate(genres) if g in _FUGUES)
    suite = compose_suite(occasion=args.occasion, home_key=args.home_key, seed=args.seed,
                          output_dir=args.out / "_sections",
                          seeds=tuple(args.fugue_seed if i == last else None for i in range(len(genres))),
                          consorts=tuple(args.fugue_consort or _WOVEN.get(g) if g in _FUGUES else None
                                         for g in genres))
    results = [m.result for m in suite.movements]
    work = args.out / f"{args.occasion}_{args.home_key}_{args.seed}"
    starts = _join(results, work=work)
    print(f"{work.name}: the chain {suite.chain or '(one list)'}: {' | '.join(genres)}")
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
