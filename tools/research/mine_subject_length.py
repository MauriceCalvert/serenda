"""Mine a slice's SUBJECT LENGTHS, by two instruments, and report where they agree.

    python tools/research/mine_subject_length.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/subject_length.yaml`. Two measurements, both stated:

  * the ONSET method -- voice B's entry after voice A, read off the NOTES. It is the P1
    census this campaign inherited, and it is measurable only where the second voice enters
    after the first; an accompanied opening is SKIPPED with its reason. Its `bars:` map is
    what `brief_resolver_subject_length` draws from.
  * the THEME method -- the corpus's own head-to-answer distance, read off the Tier-2
    labels. It speaks for the movements the onset method must skip: the ones whose first
    voice RESTS under the answer (a fugal exposition, which the onset method's window tests
    read as a solo handover) and the ones whose encoding sounds more than one actuator from
    the downbeat.

On all six inventions the onset method can measure, the two give the same Fraction. That
agreement is why the second is trusted where the first is silent -- and the overlap flag is
why it is not trusted blindly.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.form.subject_span import (SKIP_REASONS, AnswerSpan, SubjectSpan, answer_span,
                                        subject_span)
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_head, render_mapping, render_rows
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, actuator_ordinals,
                                         metre_or_refusal, voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "subject_length.yaml"
_USAGE: str = "python tools/research/mine_subject_length.py --db <canonical.db> --slice <name>"
_THEME_SQL = ("SELECT off_lo, off_hi, role FROM tTheme WHERE movement = ? "
              "AND role IN ('head', 'answer') ORDER BY off_lo")


def _theme_answer(conn: sqlite3.Connection, *, movement: int,
                  metre: tuple[int, int]) -> "AnswerSpan | None":
    """The corpus's own head-to-answer distance, or None where it states no answer."""
    rows = conn.execute(_THEME_SQL, (movement,)).fetchall()
    heads = [(Fraction(str(lo)), Fraction(str(hi))) for lo, hi, role in rows if role == "head"]
    answers = [Fraction(str(lo)) for lo, _hi, role in rows if role == "answer"]
    if not heads or not answers:
        return None
    return answer_span(head=heads[0], answer_off_lo=answers[0], metre=metre)


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice and measure each movement by both instruments."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    spans: dict[str, SubjectSpan] = {}
    answers: dict[str, AnswerSpan] = {}
    skipped: list[list[str]] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        if isinstance(metre, str):
            assert metre in METRE_REFUSALS, f"{work}: unknown metre refusal {metre!r}"
            skipped.append([work, metre])
            continue
        measured = subject_span(voices=voice_rows(conn, movement), metre=metre,
                                ordinal_of=actuator_ordinals(conn, movement))
        assert not isinstance(measured, str) or measured in SKIP_REASONS, (
            f"{work}: unknown skip reason {measured!r}")
        if isinstance(measured, str):
            skipped.append([work, measured])
        else:
            spans[work] = measured
        stated = _theme_answer(conn, movement=movement, metre=metre)
        if stated is not None:
            answers[work] = stated
    conn.close()
    return {"stamp": stamp, "spans": spans, "answers": answers, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(by_work)}


def _head(result: dict) -> list[str]:
    """The artefact's comment head and its declared blocks."""
    answers: dict[str, AnswerSpan] = result["answers"]
    return render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Subject length per movement, by two instruments. ONSET: the time from voice A's",
            "first attack to voice B's entry, read off the notes; an accompanied opening",
            "states no length and is skipped WITH ITS REASON. THEME: the corpus's own",
            "head-to-answer distance, read off the Tier-2 labels, which also speaks for the",
            "movements the onset method must skip. Method: src/analysis/form/subject_span.py.",
            "`bars` is the subject library's 4/4 FRAME length (the onset span rounded up) and",
            "is the only block brief_resolver_subject_length reads.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "onset_measured": len(result["spans"]),
                    "onset_skipped": len(result["skipped"]),
                    "theme_measured": len(answers),
                    "theme_overlapping": sum(1 for a in answers.values() if a.overlaps_head)},
        caveats=[
            "A skipped movement is a REAL datum (the notes state no length there), not a "
            "failure; the `skipped` rows name which test refused it -- one of the four "
            "window tests, or a metre the corpus cannot give one bar length for.",
            "bars_own_metre is the span divided by the movement's bar length; frame bars are "
            "4/4 bars, so the two disagree for every movement not in 4/4.",
            "`bars` counts ONLY the onset measurements, so a slice with few of them states "
            "few frames. The theme series is reported beside it and is NOT folded in; which "
            "series a genre draws from is W7's ruling, not this tool's.",
            "The `head` row spans the head alone (interpret_theme.HEAD = five intervals, six "
            "notes) and is never a subject length. It is read here only to anchor the "
            "head-to-answer distance and to test the overlap.",
            "`theme_entry_overlaps_head` true means the stated answer begins INSIDE the head: "
            "a stretto or a mislabelled accompanied opening, and no subject length at all.",
        ])


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    spans: dict[str, SubjectSpan] = result["spans"]
    answers: dict[str, AnswerSpan] = result["answers"]
    frames: dict[int, int] = {}
    for span in spans.values():
        frames[span.frame_bars_4_4] = frames.get(span.frame_bars_4_4, 0) + 1
    lines = _head(result)
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += render_rows(result["skipped"], indent=2)
    lines += ["subjects_whole_notes:"]
    lines += render_mapping({w: spans[w].whole_notes for w in spans}, indent=2)
    lines += ["subjects_bars_own_metre:"]
    lines += render_mapping({w: spans[w].bars_own_metre for w in spans}, indent=2)
    lines += ["bars:"]
    lines += render_mapping({n: frames[n] for n in sorted(frames)}, indent=2)
    lines += ["theme_entry_whole_notes:"]
    lines += render_mapping({w: answers[w].whole_notes for w in answers}, indent=2)
    lines += ["theme_entry_bars_own_metre:"]
    lines += render_mapping({w: answers[w].bars_own_metre for w in answers}, indent=2)
    lines += ["theme_entry_overlaps_head:"]
    lines += render_mapping({w: answers[w].overlaps_head for w in answers}, indent=2)
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: onset {len(result['spans'])}/{result['n_works']}, "
          f"theme {len(result['answers'])}/{result['n_works']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
