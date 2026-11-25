"""The SOURCE-SIMILARITY gate: a composed line may not sound a run of its genre's study source
(`docs/Tier3_Design/chaconne/_readme.md` S8.6; R10).

A TOKEN is one move of the top line from one onset to the next: its interval in semitones and the time between the
two onsets in quarters. A FINGERPRINT holds a hash of every run of `run` consecutive tokens of the source, built by a
corpus tool, so the gate reads hashes and never the source's notes. A composed piece whose top line sounds any run the
fingerprint holds is a `source_copy` ERROR, one fault per stretch of overlapping matches. The token and the hash are
defined here once, for the tool and the gate alike (A007).
"""
from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from checker.piece_checker_faults import PieceFault
from common.constants_ticks import TICKS_PER_QUARTER
from common.domain_note import Note
from common.ticks import time_ticks

KIND = "source_copy"
_SEVERITY = "error"
_HASH_CHARS = 16
_KEYS = frozenset({"run", "source", "hashes"})
_QUARTERS_PER_WHOLE = 4

Token = tuple[int, Fraction]


@dataclass(frozen=True)
class Fingerprint:
    run: int
    hashes: frozenset[str]


def tokens(*, events: Sequence[tuple[Fraction, int]]) -> list[Token]:
    """The top line's moves over `events` (onset in quarters, pitch): the highest pitch at each onset, then each move's
    interval and inter-onset time."""
    tops: dict[Fraction, int] = {}
    for onset, pitch in events:
        tops[onset] = max(pitch, tops.get(onset, pitch))
    onsets = sorted(tops)
    return [(tops[b] - tops[a], b - a) for a, b in zip(onsets, onsets[1:])]


def run_hash(run: Sequence[Token]) -> str:
    text = ";".join(f"{interval}:{gap.numerator}/{gap.denominator}" for interval, gap in run)
    return hashlib.sha1(text.encode("ascii")).hexdigest()[:_HASH_CHARS]


def run_hashes(*, toks: Sequence[Token], run: int) -> list[str]:
    return [run_hash(toks[i:i + run]) for i in range(len(toks) - run + 1)]


def load_fingerprint(*, path: Path) -> Fingerprint:
    """The fingerprint at `path`, refused unless it holds exactly a positive `run`, its `source` and its hashes."""
    assert path.is_file(), f"{path}: the similarity rule names this fingerprint; build it with its corpus tool"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and set(doc) == _KEYS, f"{path}: a fingerprint holds exactly {sorted(_KEYS)}"
    assert isinstance(doc["run"], int) and doc["run"] > 0, f"{path}: `run` is a positive count of tokens"
    hashes = doc["hashes"]
    assert isinstance(hashes, list) and hashes and all(isinstance(h, str) and len(h) == _HASH_CHARS for h in hashes), (
        f"{path}: `hashes` is a non-empty list of {_HASH_CHARS}-character run hashes")
    return Fingerprint(run=doc["run"], hashes=frozenset(hashes))


def similarity_faults(*, notes: Sequence[Note], fingerprint: Fingerprint | None) -> list[PieceFault]:
    """One `source_copy` ERROR per stretch of the top line whose runs the fingerprint holds."""
    if fingerprint is None:
        return []
    events = [(Fraction(time_ticks(n.onset), TICKS_PER_QUARTER), n.pitch) for n in notes]
    onsets = sorted({onset for onset, _ in events})
    hits = {i for i, h in enumerate(run_hashes(toks=tokens(events=events), run=fingerprint.run))
            if h in fingerprint.hashes}
    starts = sorted(i for i in hits if i - 1 not in hits)
    return [PieceFault(kind=KIND, onset=onsets[i] / _QUARTERS_PER_WHOLE, voices=tuple(sorted({n.voice for n in notes})),
                       severity=_SEVERITY,
                       detail=f"the line's moves from here sound a run of {fingerprint.run} the study source sounds: "
                              f"a copy, which R10 forbids -- the generator drew it, so the fault is in the draw")
            for i in starts]
