"""What ONE grip choice does against the other hand (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.6): the
HARD verdicts (a key in both hands -- playability; an unresolved struck 2nd -- an ERROR) and the WARNING units it adds.

Every per-vertical rule is the CHECKER's own function (`checker.piece_checker_sonority`, L017), never a copy: the
literal 2nd (`struck_second`) and the step-on test (`steps_on_any`) of `unresolved_struck_second`, the whole weak-beat
test of `exposed_second` (`exposed_second`: beat, minimum length, pedal on the lower pitch, leap isolation), the
envelope relations of `voice_crossing` / `voice_unison` (`hands_cross`, `shared_key`), and the raise of the cross
relation (`raised_natural`, WITH the line's melodic-minor ascent, `piece_checker_chromatic._ascent_slot`, for the
grip's tones -- its line note's ascent -- and for each of the other hand's notes alike, as the checker reads them).

Every count is MARGINAL: what the grip adds over its line note alone against what the other hand sounds -- its line
notes, and its grip tones where the search's state holds them (`other_grips`: the other hand's last decision and its
choice at this onset). Two approximations remain, both documented: a crossing or an exposed 2nd is counted once per
overlapping note pair (the checker files one per vertical), and a natural grip tone against the other hand's raise
counts even where that raise already meets its natural in the grip's own line (the checker files the raise once).
Both can only over-count, never miss a warning the checker would file. A grip-against-grip cross relation reads the
other hand's grips the state carries; two grips of one natural in one slot take one window mode
(`theory.grip_spelling`), so they can disagree only where the lines themselves change form inside the slot.

A struck 2nd is decided where it can be: a side steps on when its next CONTIGUOUS attack sounds a pitch within a step
(`steps_on_any`); a side whose next attack is itself a planned grip onset is PENDING -- an obligation the search
discharges when it decides that onset; past the span the right hand reads the cadence's first pitch (`departure`),
the left hand counts as failed (the conservative boundary).
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.piece_checker_chromatic import _ascent_slot
from checker.piece_checker_sonority import (
    exposed_second,
    hands_cross,
    raised_natural,
    shared_key,
    steps_on_any,
    struck_second,
)
from common.constants import PIECE_STEP_MAX_SEMITONES, PIECE_VERTICAL_MIN_DURATION
from common.ticks import of_ticks
from theory.grid_harmony import slot_at

from surface.surface_grip_context import GripScene, Planned

Alt = tuple[int, int, int]            # (voice, line index of its next attack, the pitch that must be stepped on from)
_PCS: int = 12


@dataclass(frozen=True)
class Verdict:
    """One choice's effect: a hard reason ("" when legal), its warning units, its open struck-2nd obligations."""
    hard: str
    warnings: int
    obligations: tuple[frozenset[Alt], ...]


def _steps(scene: GripScene, voice: int, idx: int, pitch: int, planned: frozenset[tuple[int, int]]) -> bool | Alt:
    """Does *pitch*, struck by line note *idx* of *voice*, step on? True, False, or the pending alternative."""
    line = scene.lines[voice]
    end: int = scene.span(voice, idx)[1]
    if idx + 1 < len(line) and line[idx + 1].onset.ticks == end:
        if steps_on_any(nxt=(line[idx + 1].pitch,), pitch=pitch):
            return True
        return (voice, idx + 1, pitch) if (voice, idx + 1) in planned else False
    last: bool = idx + 1 == len(line)
    return last and voice == scene.upper_voice and scene.departure is not None and steps_on_any(
        nxt=(scene.departure,), pitch=pitch)


def _struck(scene: GripScene, p: Planned, tones: tuple[int, ...], other: int,
            other_grips: dict[int, tuple[int, ...]], planned: frozenset[tuple[int, int]]) -> tuple[str, list]:
    """The struck-2nd verdict at the grip's onset against the other hand's attack there (module docstring)."""
    t, _e = scene.span(p.voice, p.idx)
    j: int | None = next((i for i, n in enumerate(scene.lines[other]) if n.onset.ticks == t), None)
    mine = scene.lines[p.voice][p.idx]
    if j is None or min(mine.duration, scene.lines[other][j].duration) < PIECE_VERTICAL_MIN_DURATION:
        return "", []
    theirs: tuple[int, ...] = (scene.lines[other][j].pitch,) + other_grips.get(j, ())
    out: list[frozenset[Alt]] = []
    for a in tones:
        for b in theirs:
            if not struck_second(a, b):
                continue
            sides = (_steps(scene, p.voice, p.idx, a, planned), _steps(scene, other, j, b, planned))
            if True in sides:
                continue
            pending: frozenset[Alt] = frozenset(s for s in sides if s is not False)
            if not pending:
                return "struck 2nd", []
            out.append(pending)
    return "", out


def _exposed(scene: GripScene, p: Planned, full: tuple[int, ...], other: int, i: int, at: int,
             theirs: tuple[int, ...]) -> bool:
    """A weak-beat exposed 2nd the grip ADDS at the vertical *at* against the other hand's note *i*: the checker's
    one-vertical test (`exposed_second`) on the grip's sounding pitches, where its line note alone made no 2nd."""
    mine_line = scene.lines[p.voice]
    if any(0 < abs(mine_line[p.idx].pitch - b) <= PIECE_STEP_MAX_SEMITONES for b in theirs):
        return False
    return exposed_second(at=of_ticks(at), a_line=mine_line, ia=p.idx, a_pitches=full, b_line=scene.lines[other],
                          ib=i, b_pitches=theirs, metre=scene.frame.melody_frame.metre) is not None


def _cross_relations(scene: GripScene, p: Planned, tones: tuple[int, ...], other: int,
                     other_grips: dict[int, tuple[int, ...]]) -> int:
    """Cross relations the grip's tones make with what the other hand sounds in its slot window (module docstring):
    a raised tone against a natural there, or a natural tone against a raise there, each raise read by the checker's
    `raised_natural` with its own line's ascent."""
    t, _e = scene.span(p.voice, p.idx)
    slot = slot_at(grid=scene.grid, onset=of_ticks(t))
    line = scene.lines[other]
    window: dict[int, tuple[int, ...]] = {k: (n.pitch,) + other_grips.get(k, ()) for k, n in enumerate(line)
                                          if slot.start <= n.onset < slot.end}
    naturals: set[int] = {pitch % _PCS for pitches in window.values() for pitch in pitches}
    raises: set[int | None] = {raised_natural(pitch=pitch, slot=slot, into_slot=_ascent_slot(line, k, scene.grid))
                               for k, pitches in window.items() for pitch in pitches}
    into = _ascent_slot(scene.lines[p.voice], p.idx, scene.grid)
    hits: int = 0
    for g in tones:
        raised: int | None = raised_natural(pitch=g, slot=slot, into_slot=into)
        hits += (raised is not None and raised in naturals) or (raised is None and g % _PCS in raises)
    return hits


def verdict(*, scene: GripScene, p: Planned, tones: tuple[int, ...], other_grips: dict[int, tuple[int, ...]],
            planned: frozenset[tuple[int, int]]) -> Verdict:
    """The choice of grip *tones* at *p*, given the other hand's grips on the notes it strikes or holds."""
    other: int = scene.lower_voice if p.upper else scene.upper_voice
    t, e = scene.span(p.voice, p.idx)
    line_pitch: int = scene.lines[p.voice][p.idx].pitch
    full: tuple[int, ...] = (line_pitch,) + tones
    warnings: int = _cross_relations(scene, p, tones, other, other_grips)
    for i in scene.sounding_during(other, t, e):
        theirs: tuple[int, ...] = (scene.lines[other][i].pitch,) + other_grips.get(i, ())
        if shared_key(tones, theirs):
            return Verdict(hard="key", warnings=0, obligations=())
        up, low = (full, theirs) if p.upper else (theirs, full)
        was_up, was_low = ((line_pitch,), theirs) if p.upper else (theirs, (line_pitch,))
        warnings += hands_cross(up, low) and not hands_cross(was_up, was_low)
        at: int = max(t, scene.span(other, i)[0])
        warnings += _exposed(scene, p, full, other, i, at, theirs)
    hard, obligations = _struck(scene, p, tones, other, other_grips, planned)
    return Verdict(hard=hard, warnings=warnings, obligations=tuple(obligations))
