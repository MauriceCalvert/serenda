# lawcheck: M008 analysis tool -- one function per statistic, read-then-report
"""probe_notes_moved -- what share of NOTES did a change actually move? The E011 gate.

    .venv\\Scripts\\python.exe tools\\probe_notes_moved.py --before output\\base --after output\\new

**E011 (operator ruling 2026-09-22): a fix which improves less than 2% of notes is not worth
the bother.** A green gate is not an effect. The ruling's own case raised a chord-tone rate
0.479 -> 0.563 with every gate clean and moved 12 notes in 1471 -- 0.82%, three of six pieces
bit-identical -- and was reverted: *"we're writing music not splitting statistical hairs."*

**IT COUNTS NOTES MOVED, AND THE LAW IS ABOUT NOTES IMPROVED.** The two are not the same and
this tool cannot tell you the second. A change cannot improve a note it does not move, so a
share below the bar REFUTES the change outright -- and a share above it confirms NOTHING. It
is a screen, not a verdict: cheap enough to run first, so a worthless change never costs
anyone a listen. Whether the moved notes are better is the ear's, and E011 leaves it there.

**It has nothing to say about an ERROR.** *"An error is an error"* -- E010 drives `error_count`
to zero at any share, and a legality repair that moves one note or none is not optional. Do not
point this tool at one.

**Nor about a fault a LISTENER NAMED.** E011's 2026-09-22 exception: where Bob or the operator has
named the fault, the bar does not apply and the fix is made however few notes it touches. The test
is PROVENANCE, not size -- this tool can only ever see the size. If you reached for it because a
measurement looked far from Bach, it answers; if you reached for it because someone said the music
was wrong, it does not.

TAKING THE MEASUREMENT. Compose the same seeds twice in the SAME checkout, with the change
parked and restored by patch -- never `git stash` in a worktree, where the stash stack is
shared repo-wide (`git_sop.md`):

    git diff > p.patch
    git checkout -- src/<the paths>
    <compose the seeds --out output/base>
    git apply --include='src/<the paths>' p.patch
    <compose the same seeds --out output/new>

A piece present in one directory and not the other is REPORTED and excluded, never silently
dropped: a change that stops a seed composing is not a 0% change, it is a different fact, and
folding it into a denominator would hide it. A piece whose note COUNT differs is compared over
the common prefix and flagged -- the shares are then a floor, because a length change means
the rows no longer line up and every later row may be spurious.

Exit code is 0 whatever the share: this reports, it does not adjudicate. Below the bar it can
refute; above it, only the ear can say anything at all.

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here, outside
`src/`, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

_PERCENT: int = 100
# The law's threshold. Stated here because this tool is where it is read.
_E011_MIN_SHARE: float = 2.0


def _midis(path: Path) -> list[str]:
    """The MIDI column of a `.note` file, in file order (which is onset order)."""
    with path.open(encoding="utf-8") as handle:
        return [row["midi"] for row in csv.DictReader(handle)]


def compare(*, before: Path, after: Path) -> tuple[int, int, bool]:
    """(notes moved, notes compared, lengths agreed) for one piece."""
    a: list[str] = _midis(before)
    b: list[str] = _midis(after)
    moved: int = sum(1 for x, y in zip(a, b) if x != y)
    return moved, min(len(a), len(b)), len(a) == len(b)


def sweep(*, before: Path, after: Path) -> tuple[list[tuple[str, int, int, bool]], list[str]]:
    """Per-piece rows, plus the names present in one directory only."""
    rows: list[tuple[str, int, int, bool]] = []
    a_names: set[str] = {p.name for p in before.glob("*.note")}
    b_names: set[str] = {p.name for p in after.glob("*.note")}
    for name in sorted(a_names & b_names):
        moved, compared, same_len = compare(before=before / name, after=after / name)
        rows.append((name, moved, compared, same_len))
    return rows, sorted(a_names ^ b_names)


def report(*, rows: list[tuple[str, int, int, bool]], orphans: list[str]) -> None:
    """One table, then the E011 reading."""
    total_moved: int = sum(m for _n, m, _c, _s in rows)
    total_notes: int = sum(c for _n, _m, c, _s in rows)
    identical: int = sum(1 for _n, m, _c, _s in rows if m == 0)
    for name, moved, compared, same_len in rows:
        share: float = _PERCENT * moved / compared if compared else 0.0
        flag: str = "" if same_len else "   <-- NOTE COUNT DIFFERS, share is a floor"
        print(f"  {name[:-5]:<28} {compared:>5} notes  {moved:>4} moved  {share:>6.2f}%{flag}")
    for name in orphans:
        print(f"  {name[:-5]:<28} PRESENT IN ONE SIDE ONLY -- excluded and reported")
    assert total_notes, (
        "no notes were compared: the two directories share no .note file. Check the paths, "
        "and that both composes actually wrote output."
    )
    share = _PERCENT * total_moved / total_notes
    print(f"\n  TOTAL {total_moved} of {total_notes} notes moved = {share:.2f}%")
    print(f"  pieces bit-identical: {identical} of {len(rows)}")
    if share < _E011_MIN_SHARE:
        print(f"\n  E011: {share:.2f}% MOVED is below the {_E011_MIN_SHARE:.0f}% bar, and")
        print("  nothing unmoved can have improved -- so this REFUTES the change. Revert it.")
        return
    print(f"\n  E011: {share:.2f}% moved, at or above the {_E011_MIN_SHARE:.0f}% bar. This")
    print("  screen has now proved NOTHING -- moved is not improved. The ear decides from here.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--before", required=True, help="output dir composed WITHOUT the change")
    parser.add_argument("--after", required=True, help="output dir composed WITH it")
    args = parser.parse_args(argv)
    before: Path = Path(args.before)
    after: Path = Path(args.after)
    for label, path in (("--before", before), ("--after", after)):
        assert path.is_dir(), (
            f"{label} {path} is not a directory. Point it at a compose --out dir holding "
            f".note files, composed from the SAME seeds as the other side."
        )
    rows, orphans = sweep(before=before, after=after)
    report(rows=rows, orphans=orphans)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
