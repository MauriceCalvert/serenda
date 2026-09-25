"""The N-voice COMPANION STATE (prelude_voices.md S4.7 CompanionState, S10 S1.5a): where each voice closed a spun
span, and whether that close SEEDS the voice's first position in the next one.

HEAD starts every spun span unseeded: `render_spun_span` threads the second voice's position window to window and
restarts it at None on each span. S1.5a threads it ACROSS a span start while the voice keeps its seat class, and this
module states that rule once. The span-render loop (`span_render_loop.render_spans`) holds the state between spans;
`realize_spun_delegate` builds it from what a span rendered (`companion_after`); the loop reads it for the next span
(`companion_seed`) and hands the seed to `realize_span`.

THE SEED, per the build plan's decisions (S10 S1.5a):

- **What is carried** is the voice's last NATURAL pitch (MIDI), re-expressed EXACTLY in the new span's key
  (`register.skeleton.key_midi_pos`). In the same key that is the identical position; across a key seam a pitch that
  is no degree of the new key is DECLINED (`NOT_DEGREE`), never snapped to the nearest degree (L025) -- a declined
  start is HEAD's own unseeded state (L021).
- **Who threads** is the span's PRINCIPAL, and only while its seat CLASS (`SeatRole.klass`, read off the planned
  texture, A005) is unchanged: a close whose class was not principal starts it unseeded -- which is how a carrier
  swap shows at N=2, the previous span's runner close now the principal. A voice seated T on either side has no
  state: a runner-alone span is never seeded, and leaves no close (`companion_after`).
- **Adjacency.** A close threads only from the span ending at `start_bar - 1`, and only spun span to spun span: a
  pedal span, a cadence gap and the piece start leave none (a pedal span is declined here and returns no close).
- **The planned window.** A seed is admitted only inside the principal's planned lane for the span's first chord
  window (`gait_variant.lanes[principal][(start_bar, 0)]`); outside it the start is declined (`OUT_OF_LANE`). The
  rule bounds the threaded STATE, not a ranking key: `prev` ranks voice-leading inside the planned window and never
  chooses a seat (planner_authority_rejected.md S8).

Every decision but NONE is traced by the loop through `companion_label`, the one statement of its text (D003).
"""
from __future__ import annotations

from dataclasses import dataclass

from common import voice_layout
from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_ROLE_TACET
from common.domain import FigurationSpec, Scoring
from common.domain_lane import WindowLane
from realizer.spun_request import SpunSpanRender
from register.skeleton import key_midi_pos
from register.span_frame import span_roles

# A span start's seed decision: nothing threads (no close for its principal from the adjacent spun span, or a class
# change); seeded; declined, the close outside the principal's first planned lane; declined, the close no degree of
# the new key.
NONE, SEEDED, OUT_OF_LANE, NOT_DEGREE = "none", "seeded", "out_of_lane", "not_degree"
DECISIONS: frozenset[str] = frozenset({NONE, SEEDED, OUT_OF_LANE, NOT_DEGREE})


@dataclass(frozen=True)
class CompanionClose:
    """One sounding voice's close of a spun span: its seat class there, the span's last bar, its last natural pitch."""
    voice: int
    klass: str
    bar: int
    midi: int


@dataclass(frozen=True)
class CompanionState:
    """The closes one span hands the next: at most one per voice, in voice order."""
    closes: tuple[CompanionClose, ...]

    def __post_init__(self) -> None:
        voices: list[int] = [c.voice for c in self.closes]
        assert voices == sorted(set(voices)), (
            f"a companion state holds at most one close per voice, in voice order: got voices {voices}")


EMPTY_COMPANION_STATE: CompanionState = CompanionState(closes=())


@dataclass(frozen=True)
class CompanionSeed:
    """A span start's seed decision and, SEEDED only, the principal's position in the span's key."""
    decision: str
    pos: int | None

    def __post_init__(self) -> None:
        assert self.decision in DECISIONS, f"companion seed decision {self.decision!r} outside {sorted(DECISIONS)}"
        assert (self.decision == SEEDED) == (self.pos is not None), (
            f"a companion seed carries a position if and only if it is {SEEDED!r}: got {self.decision!r} at "
            f"{self.pos}")


NO_SEED: CompanionSeed = CompanionSeed(decision=NONE, pos=None)


def companion_seed(*, state: CompanionState, spec: FigurationSpec, scoring: Scoring) -> CompanionSeed:
    """The seed of *spec*'s principal from *state*, the closes of the span before it (module docstring): NONE for a
    span with no spun cell, a runner-alone span, no close for the principal, a close not from the adjacent bar, or a
    close whose class was not principal; else NOT_DEGREE or OUT_OF_LANE, or SEEDED at the close's position in the
    span's key."""
    texture = spec.texture
    assert texture is not None, (
        f"the span at bar {spec.start_bar} carries no planned texture: the companion thread reads its seats' classes "
        f"(prelude_voices.md S10 S1.5a) -- every span of a spun-path Form is stamped by planner.texture_plan (L021)")
    if spec.spun_cell is None or texture.runner_alone:
        return NO_SEED
    walk: int = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring)).walk_voice
    assert texture.principal == walk, (
        f"the span at bar {spec.start_bar} seats its principal v{texture.principal} but its rank roles walk "
        f"v{walk}: the render's second voice is the walk, so the seed would thread the wrong voice (L021) -- the "
        f"texture planner seats the principal on the walk")
    close = next((c for c in state.closes if c.voice == walk), None)
    if close is None or close.bar != spec.start_bar - 1 or close.klass != SEAT_CLASS_PRINCIPAL:
        return NO_SEED
    pos: int | None = key_midi_pos(key=spec.from_key)(close.midi)
    if pos is None:
        return CompanionSeed(decision=NOT_DEGREE, pos=None)
    return CompanionSeed(decision=SEEDED, pos=pos) if in_first_lane(
        spec=spec, voice=walk, midi=close.midi) else CompanionSeed(decision=OUT_OF_LANE, pos=None)


def in_first_lane(*, spec: FigurationSpec, voice: int, midi: int) -> bool:
    """Whether *midi* lies inside *voice*'s planned lane for the span's first chord window -- the seed's admission
    (module docstring), stated once for the thread and for S1.5a's dark reporter, which reads a start's first note
    against the same lane. Every spun window has a lane since S1.1a."""
    gv = spec.gait_variant
    lane: WindowLane | None = None if gv is None or gv.lanes is None else gv.lanes.get(voice, {}).get(
        (spec.start_bar, 0))
    assert lane is not None, (
        f"the spun span at bar {spec.start_bar} carries no lane for v{voice} at its first chord window: every spun "
        f"window is laned since S1.1a (attach_register_plan stamps it), and the companion seed is admitted only "
        f"inside it -- fix the stamp, never seed lane-less")
    return lane.lo <= midi <= lane.hi


def companion_after(*, spec: FigurationSpec, render: SpunSpanRender) -> CompanionState:
    """The closes *spec*'s render hands the next span: one per sounding seat, with the seat's class read off the
    planned texture and the span's last bar. A runner-alone span leaves none (its principal is T, and the runner's
    close would be read by no one)."""
    texture = spec.texture
    assert texture is not None, f"the span at bar {spec.start_bar} carries no planned texture (L021)"
    if texture.runner_alone:
        assert texture.principal not in render.closes, (
            f"the D.solo span at bar {spec.start_bar} closes its T principal v{texture.principal}: a runner-alone "
            f"render sounds its runner only (S1.4 B1), so a principal close is a render defect")
        return EMPTY_COMPANION_STATE
    sounding = [s for s in texture.seats if s.role != SEAT_ROLE_TACET]
    assert sorted(render.closes) == [s.voice for s in sounding], (
        f"the span at bar {spec.start_bar} closes voices {sorted(render.closes)} but seats "
        f"{[s.voice for s in sounding]} sounding: every sounding seat closes, and no other voice does")
    return CompanionState(closes=tuple(CompanionClose(
        voice=s.voice, klass=s.klass, bar=spec.start_bar + spec.bars - 1, midi=render.closes[s.voice])
        for s in sounding))


def companion_label(*, seed: CompanionSeed, voice: int) -> str:
    """The one statement of the seed decision's trace text (D003): the realise leaf's suffix in tree mode and the tail
    of the flat `L2c companion` line -- `v1 seeded`, `v1 unseeded (out_of_lane)` -- and empty where nothing threads
    (NONE), so nothing prints."""
    if seed.decision == NONE:
        return ""
    return f"v{voice} seeded" if seed.decision == SEEDED else f"v{voice} unseeded ({seed.decision})"
