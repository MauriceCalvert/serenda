"""The PLAN of one of OUR fugues, read off its `.trace` (docs/Tier3_Design/toccata/toccata_implement.md S1): where the
planner put its subject entries, episodes and cadences, and its key journey. The study tools read Bach's entries,
episodes and cadences off `tTheme` and `tCadence`; ours are known exactly, from the plan that wrote the notes.

A `fugue4` trace may state its plan twice: when the weave substitutes a subject (`L2w Re-plan`), the plan the notes
play is the LAST one, so every list here is read after the last `L1 Plan:` line (the journey and the subject, which
precede it, from the last of theirs). A trace that states no plan is refused.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_ENTRY = re.compile(r"^L2 Entry +bar (\d+) (\S+) (\S+) voice=(\d+) cause=(\S+)$")
_EPISODE = re.compile(r"^L2 Episode bars (\d+)-(\d+) (\S+) -> (\S+) device=(\S+) .* sequence step=([+-]?\d+) ")
_CADENCE = re.compile(r"^L2 Cadence bar (\d+) (\S+) (PAC|IAC|HC|DC|PC) \[")
_JOURNEY = re.compile(r"^L1 KeyJourney: (.+)$")
_STOP = re.compile(r"^(\S+)@(\d+)$")
_SUBJECT = re.compile(r"^L1 Subject: library row (\S+)")
_PLAN: str = "L1 Plan:"


@dataclass(frozen=True)
class Entry:
    bar: int
    key: str           # the plan's key token, e.g. 'G', 'Em'
    form: str          # statement, inversion, stretto, mirror_stretto, ...
    voice: int
    cause: str


@dataclass(frozen=True)
class Episode:
    lo: int
    hi: int
    key: str
    device: str
    step: int          # the plan's sequence step, in degrees


@dataclass(frozen=True)
class Cadence:
    bar: int
    key: str
    kind: str


@dataclass(frozen=True)
class Plan:
    subject: str                              # the library row the notes play
    journey: tuple[tuple[str, int], ...]      # (key, first bar)
    entries: tuple[Entry, ...]
    episodes: tuple[Episode, ...]
    cadences: tuple[Cadence, ...]


def read_plan(path: Path) -> Plan:
    """The last plan stated in the trace at *path* (module docstring)."""
    lines: list[str] = path.read_text(encoding="utf-8").splitlines()
    starts: list[int] = [i for i, line in enumerate(lines) if line.startswith(_PLAN)]
    assert starts, f"{path}: no '{_PLAN}' line; is it a fugue's trace?"
    head, body = lines[:starts[-1]], lines[starts[-1]:]
    subjects: list[str] = [m.group(1) for line in head if (m := _SUBJECT.match(line))]
    journeys: list[str] = [m.group(1) for line in head if (m := _JOURNEY.match(line))]
    assert subjects and journeys, f"{path}: the plan names no subject row or no key journey before line {starts[-1]}"
    stops: list[re.Match[str] | None] = [_STOP.match(token) for token in journeys[-1].split()]
    assert all(stops), f"{path}: key journey {journeys[-1]!r} is not 'KEY@BAR ...'"
    return Plan(subject=subjects[-1],
                journey=tuple((m.group(1), int(m.group(2))) for m in stops if m),
                entries=tuple(Entry(int(m.group(1)), m.group(2), m.group(3), int(m.group(4)), m.group(5))
                              for line in body if (m := _ENTRY.match(line))),
                episodes=tuple(Episode(int(m.group(1)), int(m.group(2)), m.group(3), m.group(5), int(m.group(6)))
                               for line in body if (m := _EPISODE.match(line))),
                cadences=tuple(Cadence(int(m.group(1)), m.group(2), m.group(3))
                               for line in body if (m := _CADENCE.match(line))))
