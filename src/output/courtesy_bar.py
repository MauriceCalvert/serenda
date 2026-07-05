"""Per-bar courtesy-trigger evaluation (notation_output.md S4.3).

`courtesy_hits_for_bar` walks one bar's sounding notes in stream order and
returns the indices that earn a cautionary glyph, plus the set of pitches
altered against the signature this bar (the next bar's T2 look-back). The
per-note trigger split -- T1/T3 against notes already printed earlier in the
bar, T2 against the prior bar, T4 against the key-region cancellation -- is
isolated so the assembly loop in `output.courtesy` stays a thin driver.
"""

from output.score_types import NotatedNote


def _printed_scan_hit(
    *,
    n: NotatedNote,
    pos: int,
    printed: list[tuple[int, int]],
    notes: tuple[NotatedNote, ...],
) -> bool:
    """T1 (other octave, same voice) or T3 (cross-relation, other voice)."""
    hit: bool = False
    for j, jpos in printed:
        if jpos >= pos or notes[j].letter != n.letter:
            continue
        same_voice: bool = notes[j].voice == n.voice
        if same_voice and notes[j].octave != n.octave:
            hit = True  # T1: other octave, same voice
        if not same_voice and notes[j].alter != n.alter:
            hit = True  # T3: cross-relation against another voice
    return hit


def courtesy_hits_for_bar(
    *,
    indices: list[int],
    notes: tuple[NotatedNote, ...],
    glyphs: list[str | None],
    sig: dict[str, int],
    prev_altered: set[tuple[int, str, int]],
    t4: tuple[str, ...],
) -> tuple[list[int], set[tuple[int, str, int]]]:
    """Indices earning a courtesy in this bar, plus the bar's altered set."""
    hits: list[int] = []
    printed: list[tuple[int, int]] = []  # (stream index, position in bar)
    done: set[tuple[int, str, int]] = set()
    cancelled_seen: set[tuple[int, str]] = set()
    altered_now: set[tuple[int, str, int]] = set()
    for pos, i in enumerate(indices):
        n = notes[i]
        if glyphs[i] is not None and n.alter != sig.get(n.letter, 0):
            altered_now.add((n.voice, n.letter, n.octave))
        if glyphs[i] is not None:
            printed.append((i, pos))
            continue
        if n.tie_stop or (n.voice, n.letter, n.octave) in done:
            continue
        hit: bool = _printed_scan_hit(n=n, pos=pos, printed=printed, notes=notes)
        if (n.voice, n.letter, n.octave) in prev_altered:
            hit = True      # T2: altered in the previous bar
        if n.letter in t4 and (n.voice, n.letter) not in cancelled_seen:
            cancelled_seen.add((n.voice, n.letter))
            hit = True      # T4: key change cancelled this letter
        if hit:
            hits.append(i)
            done.add((n.voice, n.letter, n.octave))
    return hits, altered_now
