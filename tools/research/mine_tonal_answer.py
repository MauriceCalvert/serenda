# lawcheck: M008 an analysis/reporting CLI -- the exposition detection plus one flat function per
# table, read as one report; cutting it at a statement count would separate the numbers from the
# census that explains them.

"""Measure what Bach's TONAL ANSWER does to the subject, note by note (#0489 and #0510).

    python tools/research/mine_tonal_answer.py [--db corpus/canonical.db] [--out <path>]

`counterpoint.answer.tonal_notes` decides which of a subject's notes the answer states a FOURTH
above instead of a fifth. Its 2026-09-16 grounding measured two cases only -- an opening degree 5
(12 of 14 mutate) and a PASSING degree 5 (3 of 50 mutate) -- and the classifier is binary, so every
third case falls to the mutating side by default. Two blind Bob refusals are that default heard:
the answer opens with a leap where the subject stepped (#0489) and it flattens a stepwise climb to
the dominant into a repeated note (#0510). Both are one mutation landing INSIDE a conjunct move.

This is the fresh read that settles them, and the measurement is committed so it is not lost twice:
the scripts behind the 2026-09-16 numbers were destroyed by a `worktree remove --force`.

**The population is the countersubject mine's** (`extract_countersubject_io.read_movements`, its own
78-movement assertion): the preferred inventions, sinfonias and WTC fugues. Voice A is the actuator
sounding first, voice B the next to start; the SUBJECT is A's line over [onset(A), onset(B)), the
ANSWER B's over [onset(B), onset(B) + L). Timing and sharp-spelled diatonic positions come from
`extract_countersubject_streams`, so this mine and the countersubject mine read one surface.

**Nothing here is assumed about the answer.** Each subject note is paired with the answer note at
the same offset from its own entry, and the pairing STOPS at the first offset that disagrees -- a
varied tail is not measured, it is excluded and counted. The transposition of a paired note is
`(answer position - subject position) mod 7`: 4 is a fifth, 3 a fourth, 0 an octave, anything else a
varied note. The modulus is deliberate -- an answer entering a fifth BELOW states each degree at the
fourth above it, and the tonal question is about degrees, never about octaves.

Exit code 0 always: this is a measurement, not a gate.
"""

import argparse
import json
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.device.countersubject_types import CsMovementRow, CsNote, CsNoteRow
from analysis.device.extract_countersubject_io import read_movements
from analysis.device.extract_countersubject_streams import metre_of, streams_of
from analysis.io.corpus_provenance import stamp_of, to_json
from common.constants import DIATONIC_DEGREE_COUNT
from corpus.tools.canonical.decorate_key import parse_key

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/tonal_answer.yaml"

# The transposition of one paired note, as the upward diatonic step in [0, 7) the answer applies --
# the representation `counterpoint.answer.answer_steps` issues.
_FIFTH: int = 4
_FOURTH: int = 3
_OCTAVE: int = 0
# The largest move that is a STEP, in diatonic steps; 0 is a repeat, 2 or more a leap.
_MAX_STEP: int = 1
# The letter index of the tonic after the mine transposes to C major / A minor (C = 0 ... B = 6).
_TONIC_LETTER: dict[str, int] = {"major": 0, "minor": 5}
_VOICES: int = 2
# Below this many paired notes there is no shape to read a transposition run off.
_MIN_PAIRED: int = 4

SKIP_ONE_VOICE: str = "fewer than two sounding actuators"
SKIP_EARLY_ENTRY: str = "B enters < 1 beat after A"
SKIP_SHORT: str = f"fewer than {_MIN_PAIRED} notes paired before the rhythm diverges"
SKIP_NO_KEY: str = "no parsable key label"

POPULATION: str = (
    "preferred movements of BWV 772-801 of corpus genre invention or sinfonia and BWV 846-893 of "
    "genre fugue; voice A = the actuator sounding first (tie: lower MIDI ordinal), voice B = the "
    "next to start, L = onset(B) - onset(A); the SUBJECT is A's line over [onset(A), onset(B)) "
    "and the ANSWER B's over [onset(B), onset(B) + L), one note per onset keeping the side away "
    "from the other voice; the two are paired by offset from their own entries and the pairing "
    "stops at the first offset that disagrees; skipped: L under one beat, an unparsable key "
    "label, fewer than 4 notes paired")


@dataclass(frozen=True)
class Exposition:
    """One movement's subject paired note for note with its answer."""
    label: str
    degrees: tuple[int, ...]        # the subject's scale degrees, 1-based
    levels: tuple[int, ...]         # the subject's diatonic positions, relative to its first note
    steps: tuple[int, ...]          # the answer's per-note upward transposition in [0, 7)
    subject_midi: tuple[int, ...]   # the subject's sounding pitches, as Bach wrote them
    answer_midi: tuple[int, ...]    # the answer's, so an interval can be read in SEMITONES
    paired: int                     # notes paired
    subject_notes: int              # notes the subject holds (paired <= this)


def _line(notes: list[CsNote], *, highest: bool, lo: Fraction, hi: Fraction) -> tuple[CsNote, ...]:
    """One note per onset in [lo, hi), keeping a chordal onset's highest or lowest note."""
    chosen: dict[Fraction, CsNote] = {}
    for n in (n for n in notes if lo <= n.onset < hi):
        cur: CsNote | None = chosen.get(n.onset)
        if cur is None or (n.midi > cur.midi if highest else n.midi < cur.midi):
            chosen[n.onset] = n
    return tuple(chosen[t] for t in sorted(chosen))


def _median_midi(notes: tuple[CsNote, ...]) -> float:
    """The median MIDI note of a line (the empty line sits at the floor, so it reads as below)."""
    if not notes:
        return 0.0
    ordered: list[int] = sorted(n.midi for n in notes)
    mid: int = len(ordered) // _VOICES
    return float(ordered[mid]) if len(ordered) % _VOICES else (ordered[mid - 1] + ordered[mid]) / 2


def extract_exposition(row: CsMovementRow, notes: list[CsNoteRow]) -> Exposition | str:
    """The movement's subject-against-answer pairing, or the reason it is skipped."""
    key: tuple[int, str] | None = parse_key((row.key_label or "").split(" / ")[0])
    if key is None:
        return SKIP_NO_KEY
    _metre, beat, _bpb = metre_of(row)
    streams: dict[int, list[CsNote]] = streams_of(row, notes)
    if len(streams) < _VOICES:
        return SKIP_ONE_VOICE
    a_ord, b_ord = sorted(streams, key=lambda o: (streams[o][0].onset, o))[:_VOICES]
    t0: Fraction = streams[a_ord][0].onset
    tb: Fraction = streams[b_ord][0].onset
    if tb - t0 < beat:
        return SKIP_EARLY_ENTRY
    t1: Fraction = tb + (tb - t0)
    a_above: bool = _median_midi(_line(streams[a_ord], highest=True, lo=tb, hi=t1)) >= _median_midi(
        _line(streams[b_ord], highest=True, lo=tb, hi=t1))
    subject: tuple[CsNote, ...] = _line(streams[a_ord], highest=a_above, lo=t0, hi=tb)
    answer: tuple[CsNote, ...] = _line(streams[b_ord], highest=not a_above, lo=tb, hi=t1)
    pairs: list[tuple[CsNote, CsNote]] = []
    for s, q in zip(subject, answer):
        if s.onset - t0 != q.onset - tb:
            break
        pairs.append((s, q))
    if len(pairs) < _MIN_PAIRED:
        return SKIP_SHORT
    tonic: int = _TONIC_LETTER[key[1]]
    base: int = pairs[0][0].pos
    return Exposition(
        label=row.label,
        degrees=tuple(((s.pos - tonic) % DIATONIC_DEGREE_COUNT) + 1 for s, _ in pairs),
        levels=tuple(s.pos - base for s, _ in pairs),
        steps=tuple((q.pos - s.pos) % DIATONIC_DEGREE_COUNT for s, q in pairs),
        subject_midi=tuple(s.midi for s, _ in pairs),
        answer_midi=tuple(q.midi for _, q in pairs),
        paired=len(pairs), subject_notes=len(subject))


def answer_class(exp: Exposition) -> str:
    """How the answer restates the subject over the paired notes: at the octave, at the fifth
    throughout (a REAL answer), a fifth mixed with fourths (a TONAL answer), or varied."""
    kinds: set[int] = set(exp.steps)
    if kinds == {_OCTAVE}:
        return "octave"
    if kinds == {_FIFTH}:
        return "real"
    if kinds == {_FIFTH, _FOURTH}:
        return "tonal"
    return "varied"


def _move(exp: Exposition, i: int) -> str:
    """The subject's motion INTO note i: 'repeat', 'step_up', 'step_down', 'leap_up', 'leap_down'."""
    delta: int = exp.levels[i] - exp.levels[i - 1]
    if delta == 0:
        return "repeat"
    size: str = "step" if abs(delta) <= _MAX_STEP else "leap"
    return f"{size}_{'up' if delta > 0 else 'down'}"


def note_context(exp: Exposition, i: int) -> str:
    """Where note i sits in the subject's line -- the classification `tonal_notes` cannot draw.

    `opening` is the subject's first note; `passing` is reached AND left by step or repeat;
    `rise_arrival` is reached by an ascending step and left by a leap (#0510's third case);
    `fall_arrival` its mirror; `from_leap` is reached by a leap; `final` is the last paired note
    with no note after it to be left by."""
    if i == 0:
        return "opening"
    into: str = _move(exp, i)
    if i + 1 == exp.paired:
        return "final"
    out_of: str = _move(exp, i + 1)
    stepwise: tuple[str, ...] = ("repeat", "step_up", "step_down")
    if into in stepwise and out_of in stepwise:
        return "passing"
    if into.startswith("leap"):
        return "from_leap"
    return "rise_arrival" if into == "step_up" else "fall_arrival"


def degree_table(expositions: list[Exposition], *, by_reach: bool) -> dict[str, Counter[str]]:
    """Per (degree, where the note sits), how many notes the answer states at the fourth against
    the fifth -- over the TONAL answers, the only ones where a fourth is on offer at all. With
    *by_reach* the cut is how the note is REACHED alone (the opening note, or the move into it),
    which is the cut `tonal_notes` has to make; without it, the fuller context."""
    table: dict[str, Counter[str]] = {}
    for exp in (e for e in expositions if answer_class(e) == "tonal"):
        for i, (degree, step) in enumerate(zip(exp.degrees, exp.steps)):
            where: str = ("opening" if i == 0 else _move(exp, i)) if by_reach else note_context(exp, i)
            key: str = f"deg{degree}_{where}"
            table.setdefault(key, Counter())["fourth" if step == _FOURTH else "fifth"] += 1
    return {k: table[k] for k in sorted(table)}


def runs_of(exp: Exposition) -> list[tuple[int, int, int]]:
    """The answer's transposition as (step, first index, last index) runs, in order."""
    out: list[tuple[int, int, int]] = []
    for i, step in enumerate(exp.steps):
        if out and out[-1][0] == step:
            out[-1] = (step, out[-1][1], i)
            continue
        out.append((step, i, i))
    return out


def run_table(expositions: list[Exposition]) -> dict[str, Counter[str] | Counter[int]]:
    """The fourth's RUN structure over the tonal answers: how many runs each answer holds, how
    long they are, the subject's move at each switch, and the move a run begins and ends on."""
    per_answer: Counter[int] = Counter()
    lengths: Counter[int] = Counter()
    at_switch: Counter[str] = Counter()
    run_start: Counter[str] = Counter()
    run_end: Counter[str] = Counter()
    for exp in (e for e in expositions if answer_class(e) == "tonal"):
        runs: list[tuple[int, int, int]] = runs_of(exp)
        per_answer[sum(1 for step, _, _ in runs if step == _FOURTH)] += 1
        for step, lo, hi in runs:
            if lo > 0:
                at_switch[_move(exp, lo)] += 1
            if step != _FOURTH:
                continue
            lengths[hi - lo + 1] += 1
            run_start["opening" if lo == 0 else _move(exp, lo)] += 1
            run_end["final" if hi + 1 == exp.paired else _move(exp, hi + 1)] += 1
    return {"fourth_runs_per_answer": per_answer, "fourth_run_lengths": lengths,
            "subject_move_at_switch": at_switch, "fourth_run_starts_at": run_start,
            "fourth_run_ends_at": run_end}


def _answer_move(exp: Exposition, answer_levels: list[int], i: int) -> str:
    """The answer's own motion into note i, named the way `_move` names the subject's."""
    delta: int = answer_levels[i] - answer_levels[i - 1]
    if delta == 0:
        return "repeat"
    size: str = "step" if abs(delta) <= _MAX_STEP else "leap"
    return f"{size}_{'up' if delta > 0 else 'down'}"


def interval_table(expositions: list[Exposition]) -> dict[str, Counter[str]]:
    """What the answer does to each subject interval, over the tonal answers: 'kept' (the same
    motion), 'opened' (a step widened to a leap, or a repeat to a step), 'closed' (a leap narrowed
    to a step) or 'FLATTENED' (a step collapsed to a repeat -- the fault both #0489 and #0510
    report as a repeated note where the subject moved). Counted over every interval and, because
    the exposition is where the subject is learnt, over the FIRST one on its own."""
    first: Counter[str] = Counter()
    every: Counter[str] = Counter()
    for exp in (e for e in expositions if answer_class(e) == "tonal"):
        answer_levels: list[int] = [lv + st for lv, st in zip(exp.levels, exp.steps)]
        for i in range(1, exp.paired):
            subject_move: str = _move(exp, i)
            answer_move: str = _answer_move(exp, answer_levels, i)
            subject_size, answer_size = subject_move.split("_")[0], answer_move.split("_")[0]
            order: dict[str, int] = {"repeat": 0, "step": 1, "leap": 2}
            verdict: str = "kept" if answer_move == subject_move else (
                "FLATTENED" if answer_size == "repeat" else
                "opened" if order[answer_size] > order[subject_size] else "closed")
            every[verdict] += 1
            if i == 1:
                first[verdict] += 1
    return {"first_interval": first, "every_interval": every}


def outline_table(expositions: list[Exposition]) -> dict[str, Counter[str] | Counter[int]]:
    """Bob's second sentence in #0489 -- *"outlines a tritone in its first three notes"* -- put to
    the corpus. The OUTLINE is the semitone interval from the first of three notes to the third;
    the tally is the subject's against the answer's over the head, plus how many tonal answers
    outline a TRITONE (6 semitones, an augmented fourth) where the subject does not."""
    tritone: int = 6
    head: int = 3
    subject_outlines: Counter[int] = Counter()
    answer_outlines: Counter[int] = Counter()
    fresh: Counter[str] = Counter()
    for exp in (e for e in expositions if answer_class(e) == "tonal" and e.paired >= head):
        s_outline: int = abs(exp.subject_midi[head - 1] - exp.subject_midi[0])
        a_outline: int = abs(exp.answer_midi[head - 1] - exp.answer_midi[0])
        subject_outlines[s_outline] += 1
        answer_outlines[a_outline] += 1
        fresh["answer outlines a tritone, subject does not" if a_outline == tritone
              and s_outline != tritone else "no fresh tritone"] += 1
    return {"head_outline_subject_semitones": subject_outlines,
            "head_outline_answer_semitones": answer_outlines, "head_fresh_tritone": fresh}


def flattened_answers(expositions: list[Exposition]) -> list[str]:
    """The tonal answers that FLATTEN one of the subject's steps into a repeated note -- the
    fault #0510 reports. Named, because a rule is only as good as its exceptions are known."""
    out: list[str] = []
    for exp in (e for e in expositions if answer_class(e) == "tonal"):
        answer_levels: list[int] = [lv + st for lv, st in zip(exp.levels, exp.steps)]
        hits: list[int] = [i for i in range(1, exp.paired)
                           if _move(exp, i) in ("step_up", "step_down")
                           and answer_levels[i] == answer_levels[i - 1]]
        out += [f"{exp.label} note {i}" for i in hits]
    return out


def _quoted(text: str) -> str:
    """A YAML single-quoted scalar (a literal quote doubled), so a key holding a space, a
    bracket or an apostrophe stays one string."""
    return "'" + text.replace("'", "''") + "'"


def _flow(counts: Counter[str] | Counter[int] | dict[str, int]) -> str:
    """A one-line YAML mapping in sorted key order; string keys quoted, integer keys bare."""
    items = sorted(counts.items(), key=lambda kv: str(kv[0]))
    return "{" + ", ".join(
        f"{_quoted(k) if isinstance(k, str) else k}: {n}" for k, n in items) + "}"


def _emit(*, expositions: list[Exposition], skipped: Counter[str], movements: int,
          stamp_json: str) -> str:
    """The committed YAML: provenance and census first, then every table."""
    classes: Counter[str] = Counter(answer_class(e) for e in expositions)
    tables: dict[str, Counter[str] | Counter[int]] = {
        **run_table(expositions), **interval_table(expositions),
        **outline_table(expositions)}
    lines: list[str] = [
        "# What Bach's TONAL ANSWER does to the subject, note by note -- the fresh corpus read",
        "# behind findings #0489 and #0510 (tools/research/mine_tonal_answer.py, which states the method).",
        "# Every count is NOTES unless its key says otherwise; a 'fourth' is a note the answer",
        "# states a diatonic fourth above the subject instead of the fifth it states elsewhere.",
        "# Regenerable: python tools/research/mine_tonal_answer.py --db <main checkout>/corpus/canonical.db",
        "meta:",
        f"  corpus: {stamp_json}",
        f"  population: {_quoted(POPULATION)}",
        f"  movements: {movements}",
        f"  used: {len(expositions)}",
        f"  skipped: {_flow(skipped)}",
        f"  answer_classes: {_flow(classes)}",
        f"  flattened: [{', '.join(_quoted(f) for f in flattened_answers(expositions))}]",
        "degree_by_reach:"]
    for key, counts in degree_table(expositions, by_reach=True).items():
        lines.append(f"  {key}: {_flow(counts)}")
    lines.append("degree_by_context:")
    for key, counts in degree_table(expositions, by_reach=False).items():
        lines.append(f"  {key}: {_flow(counts)}")
    lines += [f"{name}: {_flow(counts)}" for name, counts in tables.items()]
    lines.append("answers:")
    for exp in sorted(expositions, key=lambda e: e.label):
        lines.append(
            f"  - {{label: {_quoted(exp.label)}, kind: {answer_class(exp)}, paired: {exp.paired}, "
            f"subject_notes: {exp.subject_notes}, degrees: {list(exp.degrees)}, "
            f"subject_midi: {list(exp.subject_midi)}, answer_midi: {list(exp.answer_midi)}, "
            f"levels: {list(exp.levels)}, steps: {list(exp.steps)}}}")
    return "\n".join(lines) + "\n"


def _report(expositions: list[Exposition], skipped: Counter[str]) -> None:
    """The numbers the findings need, printed so reproducing the run checks them."""
    classes: Counter[str] = Counter(answer_class(e) for e in expositions)
    tonal: list[Exposition] = [e for e in expositions if answer_class(e) == "tonal"]
    print(f"  used {len(expositions)}; skipped {dict(sorted(skipped.items()))}")
    print(f"  answer classes: {dict(sorted(classes.items()))}  ({len(tonal)} tonal answers)")
    for by_reach in (True, False):
        print(f"  degree by {'REACH' if by_reach else 'context'}:")
        for key, counts in degree_table(expositions, by_reach=by_reach).items():
            total: int = counts["fourth"] + counts["fifth"]
            print(f"    {key}: {counts['fourth']} of {total} at the fourth")
    for name, counts in {**run_table(expositions), **interval_table(expositions),
                         **outline_table(expositions)}.items():
        print(f"  {name}: {dict(sorted(counts.items(), key=lambda kv: str(kv[0])))}")
    print(f"  answers that FLATTEN a step: {flattened_answers(expositions)}")
    for exp in sorted(tonal, key=lambda e: e.label):
        print(f"    {exp.label}: degrees {list(exp.degrees)} levels {list(exp.levels)} "
              f"steps {list(exp.steps)}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    parser = argparse.ArgumentParser(description="Measure Bach's tonal answers note by note.")
    parser.add_argument("--db", default=_DEFAULT_DB)
    parser.add_argument("--out", default=_DEFAULT_OUT)
    args = parser.parse_args(argv)
    db = Path(args.db)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main "
        f"checkout only (CLAUDE.md); run this mine with --db pointing at it.")
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    movements = read_movements(conn)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    expositions: list[Exposition] = []
    skipped: Counter[str] = Counter()
    for row, notes in movements:
        got: Exposition | str = extract_exposition(row, notes)
        if isinstance(got, str):
            skipped[got] += 1
            continue
        expositions.append(got)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_emit(expositions=expositions, skipped=skipped, movements=len(movements),
                         stamp_json=stamp_json), encoding="utf-8")
    print(f"{out}: {len(expositions)} expositions of {len(movements)} movements")
    _report(expositions, skipped)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
