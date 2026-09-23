"""Written-out repeats folded at source, and the fold map that unfolds them again (solo-string commit).

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.1 "Repeats"). A section declared
in the commit table as (start, lag) in PLAYED ticks is heard twice: pass 1 is the notes with onset in
[start, start + lag), pass 2 those in [start + lag, start + 2 lag). Folding keeps pass 1, drops pass 2
and pulls everything after it back by `lag`. It is refused unless the two passes are the same text --
every (onset in the pass, pitch) of one is in the other, a volta or a playback error is not a repeat.
Gate and velocity differences between the passes are performance (recorded, never mined), and the
fold map keeps them, so `unfold` rebuilds the played source note for note: onset, release, pitch and
velocity. The table's sections are validated in order and non-overlapping (`solo_strings_commit_table`).
"""
from __future__ import annotations

import dataclasses

from solo_strings_audit_midi import SourceNote
from solo_strings_audit_names import pitch_name
from solo_strings_commit_table import Section

_SHOWN: int = 6          # differences quoted in a refusal


def fold_tick(tick: int, sections: tuple[Section, ...]) -> int | None:
    """The committed tick of a played tick; None inside a dropped second pass."""
    pulled = 0
    for s in sections:
        if s.start + s.lag <= tick < s.start + 2 * s.lag:
            return None
        pulled += s.lag if tick >= s.start + 2 * s.lag else 0
    return tick - pulled


def _pass(notes: tuple[SourceNote, ...], lo: int, hi: int) -> dict[tuple[int, int], SourceNote]:
    return {(n.onset - lo, n.pitch): n for n in notes if lo <= n.onset < hi}


def _section(notes: tuple[SourceNote, ...], s: Section, sections: tuple[Section, ...]) -> dict:
    one, two = _pass(notes, s.start, s.start + s.lag), _pass(notes, s.start + s.lag, s.start + 2 * s.lag)
    only = sorted(set(one) ^ set(two))
    assert one and not only, (
        f"section {s.label} (start {s.start}, lag {s.lag}): the passes are not the same text -- "
        f"{len(only)} (offset in pass, pitch) differ, first {[(o, pitch_name(p)) for o, p in only[:_SHOWN]]}; "
        "a volta or a playback error is not a written-out repeat, and it is not folded")
    perf = [{"offset": k[0], "pitch": k[1], "gate": two[k].release - two[k].onset, "velocity": two[k].velocity}
            for k in sorted(one) if (one[k].release - one[k].onset, one[k].velocity)
            != (two[k].release - two[k].onset, two[k].velocity)]
    return {"label": s.label, "played_start": s.start, "lag": s.lag, "notes_per_pass": len(one),
            "committed_start": fold_tick(s.start, sections), "pass2_performance": perf}


def fold(notes: tuple[SourceNote, ...], sections: tuple[Section, ...]) -> tuple[tuple[SourceNote, ...], list[dict]]:
    """(the folded notes, the fold map: one record per section)."""
    records = [_section(notes, s, sections) for s in sections]
    kept = []
    for note in notes:
        tick = fold_tick(note.onset, sections)
        if tick is not None:
            kept.append(dataclasses.replace(note, onset=tick, release=note.release - note.onset + tick))
    return tuple(sorted(kept, key=lambda n: (n.onset, n.pitch))), records


def _copy(note: SourceNote, lag: int, perf: dict | None) -> SourceNote:
    onset = note.onset + lag
    if perf is None:
        return dataclasses.replace(note, onset=onset, release=note.release + lag)
    return dataclasses.replace(note, onset=onset, release=onset + perf["gate"], velocity=perf["velocity"])


def unfold(notes: tuple[SourceNote, ...], records: list[dict]) -> tuple[SourceNote, ...]:
    """The played source again: each section's second pass restored from its first, last section first."""
    out = list(notes)
    for rec in reversed(records):
        start, lag = rec["committed_start"], rec["lag"]
        perf = {(p["offset"], p["pitch"]): p for p in rec["pass2_performance"]}
        one = [n for n in out if start <= n.onset < start + lag]
        out = [dataclasses.replace(n, onset=n.onset + lag, release=n.release + lag) if n.onset >= start + lag
               else n for n in out]
        out += [_copy(n, lag, perf.get((n.onset - start, n.pitch))) for n in one]
    return tuple(sorted(out, key=lambda n: (n.onset, n.pitch)))
