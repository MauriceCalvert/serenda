"""Pure planning for phase 2: what movements and windows a source claims (POP section 2).

Nothing here writes; ``plan_source`` turns one source's parsed name plus its given
facts (max tick, marker rows) into a MovementClaim list, and ``movement_from_claims``
resolves the several sources that may attest one movement. Keeping the judgement pure
is what lets the reject fixtures drive it without a database (A008).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from corpus.tools.canonical.source_names import MovementRules, SourceName


@dataclass(frozen=True)
class MarkerRow:
    at_tick: int
    text: str


@dataclass(frozen=True)
class MovementClaim:
    ordinal: int
    title: str
    authority: str
    confidence: float
    tick_lo: int
    tick_hi: int


@dataclass(frozen=True)
class SourcePlan:
    claims: tuple[MovementClaim, ...]
    unsegmented_reason: str      # '' when the source yielded claims


@dataclass(frozen=True)
class SourceReject:
    """Why one loaded source produced no encoding -- persisted, never only logged.

    `kind` is a SEGMENT_REJECTS member (the coarse rule that fired) and `detail` the
    specific reason the planner computed. Both are needed: the kind is queryable, the
    detail is the sentence that tells an operator what to fix.
    """
    source_id: int
    path: str
    kind: str
    detail: str


def usable_markers(markers: tuple[MarkerRow, ...], *,
                   rules: MovementRules) -> tuple[MarkerRow, ...]:
    """Markers whose text is a plausible movement label (POP section 2d junk filter).

    One marker per tick: a multi-track export repeats the same label on several
    chunks, and two labels at one tick cannot both open a window. First in
    (tick, text) order wins, so the choice is deterministic.
    """
    kept = [m for m in markers
            if not any(p.search(m.text) for p in rules.marker_junk)]
    seen: set[int] = set()
    unique: list[MarkerRow] = []
    for marker in sorted(kept, key=lambda m: (m.at_tick, m.text)):
        if marker.at_tick in seen:
            continue
        seen.add(marker.at_tick)
        unique.append(marker)
    return tuple(unique)


def plan_single(*, name: SourceName, ordinal: int, authority: str, confidence: float,
                max_tick: int) -> SourcePlan:
    """One movement covering the whole source."""
    claim = MovementClaim(ordinal=ordinal, title=name.title, authority=authority,
                          confidence=confidence, tick_lo=0, tick_hi=max_tick + 1)
    return SourcePlan(claims=(claim,), unsegmented_reason="")


def _terminated(markers: tuple[MarkerRow, ...], *,
                terminator: tuple[re.Pattern[str], ...],
                max_tick: int) -> tuple[tuple[MarkerRow, ...], int]:
    """The markers up to the source's own END mark, and the tick the work stops at.

    A terminator is NOT junk, and conflating the two is what let finding 0275 happen. Junk
    is ignored, so junk-filtering `End` would merge its window into its predecessor and
    leave every marker AFTER it still numbered as a further movement of the same work --
    which is exactly how BWV 1087's fourteen canons became Goldberg movements 34..47.

    A terminator says the encoded work ends here. So the markers after it are not this
    work's movements, and the last real window closes at the terminator's tick instead of
    running to `max_tick + 1` and swallowing the music that follows.

    The FIRST match wins: a second `End` is inside the region already discarded.
    """
    stop = next((i for i, m in enumerate(markers)
                 if any(p.search(m.text) for p in terminator)), None)
    if stop is None:
        return markers, max_tick + 1
    return markers[:stop], markers[stop].at_tick


def plan_marker_windows(*, name: SourceName, markers: tuple[MarkerRow, ...],
                        max_tick: int, confidence: float, expected: int | None,
                        cap: int, terminator: tuple[re.Pattern[str], ...]) -> SourcePlan:
    """Consecutive label ticks become half-open windows (POP section 2d).

    The work's END is read FIRST, so every rule below counts the markers this work
    actually claims: the count oracle compares `expected` against the truncated list, and
    the window cap is not spent on another work's labels.
    """
    markers, end_tick = _terminated(markers, terminator=terminator, max_tick=max_tick)
    if len(markers) < _MIN_MARKERS:
        return SourcePlan(claims=(), unsegmented_reason="combined: no usable labels")
    if len(markers) > cap:
        return SourcePlan(claims=(), unsegmented_reason=(
            f"combined: {len(markers)} labels exceeds the {cap} plausible as movement "
            f"boundaries -- a per-syllable lyric channel, not a movement list"))
    if expected is not None and expected != len(markers):
        return SourcePlan(claims=(), unsegmented_reason=(
            f"combined: {len(markers)} markers but {expected} movements attested"))
    bounds = [m.at_tick for m in markers] + [end_tick]
    claims = tuple(
        MovementClaim(ordinal=i + 1, title=markers[i].text, authority="midi_marker",
                      confidence=confidence, tick_lo=bounds[i], tick_hi=bounds[i + 1])
        for i in range(len(markers)))
    bad = [c for c in claims if c.tick_lo >= c.tick_hi]
    if bad:
        return SourcePlan(claims=(), unsegmented_reason=(
            f"combined: {len(bad)} empty marker window(s)"))
    return SourcePlan(claims=claims, unsegmented_reason="")


_MIN_MARKERS = 2          # one marker names no boundary -- it is a label, not a split


@dataclass(frozen=True)
class Attestation:
    source_path: str
    claim: MovementClaim


def best_attestation(attestations: tuple[Attestation, ...]) -> Attestation:
    """Highest confidence wins; ties break on the lexicographically first path."""
    assert attestations, "best_attestation needs at least one attestation"
    return min(attestations, key=lambda a: (-a.claim.confidence, a.source_path))
