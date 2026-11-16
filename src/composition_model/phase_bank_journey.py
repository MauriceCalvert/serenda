"""The arch prelude's KEY JOURNEY (docs/Tier3_Design/harmonic_journey_spine.md S9): the prelude's planned journey,
laid on the arch's SPIN.

The journey is drawn as the prelude's spine draws it (`plan_journey` over the slice's mined key-area alphabet, mode
`alphabet`, deterministic in the seed, A005). The arch keeps its FORM, so only the journey's INTERIOR -- what lies
between its opening and its closing tonic -- is placed, and only on the SPIN: the spin's owner turns are the seats,
each turn sounding in the key the journey holds at the turn's start scaled onto the interior. HEAD, GATHER and PEDAL
stay home. A key that falls between two turn starts is not realised (the prelude's block-alignment limit). Pure: the
planner's spine and `build_spans` both call it and must agree.
"""
from dataclasses import replace

from common.constants_phase_bank_arch import DOMINANT_PEDAL_BARS, HEAD_BARS, SPIN_SWAP_BARS, TONIC_PEDAL_BARS
from common.domain import FigurationSpec, ResolvedBrief
from common.domain_owner_schedule import OwnerTurn
from composition_model.device_schedule_spine import journey_vocab_path
from composition_model.solo_line_walk_anchors import NUMERALS
from planner.device_schedule_owner import even_split
from planner.harmonic_planner_dominant import dominant_root
from planner.journey_plan import HarmonicJourney, Phase
from planner.journey_planner import plan_journey
from planner.journey_vocabulary import load_journey_vocabulary
from theory.grid_harmony import natural_scale_pcs
from theory.harmony_scale import parse_key

_JOURNEY_MODE: str = "alphabet"          # the prelude spine's mode (device_schedule_spine.spine_phase_keys)


def spin_turns(*, body_end: int) -> tuple[OwnerTurn, ...]:
    """The SPIN's turns over body bars [1, *body_end*]: the bars between the HEAD and the two pedals, cut as the
    owner plan cuts them (`even_split`). Only their bars are read here; the owner is the rotation's business."""
    spin_total: int = body_end - HEAD_BARS - DOMINANT_PEDAL_BARS - TONIC_PEDAL_BARS
    return even_split(start_bar=1 + HEAD_BARS, total=spin_total, turn_bars=SPIN_SWAP_BARS, rotation=(0,))


def _key_of(journey: HarmonicJourney, bar: int) -> str:
    phase: Phase = next(p for p in journey.phases if p.start_bar <= bar <= p.end_bar)
    return phase.goal.key


def arch_key_journey(*, brief: ResolvedBrief, body_end: int) -> list[tuple[int, str]]:
    """The arch's `(bar, key)` arrivals (module docstring): home at bar 1, a key per spin turn where it changes, home
    again at the GATHER."""
    vocab_path = journey_vocab_path(schedule_type=brief.schedule_type)
    assert vocab_path is not None, (
        f"prelude_arch: schedule_type {brief.schedule_type!r} ships no mined *_journey.yaml, so the arch has no key "
        f"journey to travel; declare the preludes slice (data/mined/preludes/prelude_journey.yaml)")
    journey: HarmonicJourney = plan_journey(vocabulary=load_journey_vocabulary(vocab_path), seed=brief.seed,
                                            home_key=brief.home_key, mode=_JOURNEY_MODE)
    turns: tuple[OwnerTurn, ...] = spin_turns(body_end=body_end)
    spin_start: int = turns[0].start
    spin_total: int = sum(t.bars for t in turns)
    lo: int = journey.phases[0].end_bar + 1          # the interior: after the opening tonic ...
    hi: int = journey.phases[-1].start_bar           # ... before the closing one
    out: list[tuple[int, str]] = [(1, brief.home_key)]
    for turn in turns:
        key: str = brief.home_key if hi <= lo else _key_of(
            journey, lo + (turn.start - spin_start) * (hi - lo) // spin_total)  # lawcheck: L028 scales a bar index onto the interior
        if key != out[-1][1]:
            out.append((turn.start, key))
    if out[-1][1] != brief.home_key:
        out.append((spin_start + spin_total, brief.home_key))
    return out


def arrival_dominants(phases: list[tuple[str, FigurationSpec]],
                      ) -> tuple[list[tuple[str, FigurationSpec]], dict[int, tuple[str, str]]]:
    """Each key ARRIVAL's applied dominant, planned (S9): where a span's key differs from the span before it, that
    span's last bar takes the incoming key's dominant as its root and is stamped ``V/<degree>`` of the incoming key
    (the grid's `secondaries`, which raise its third: the leading tone the new key is heard by). Returns the spans
    with those roots, each under its phase label, and bar -> (incoming key, numeral). A seam whose incoming
    dominant or tonic is not diatonic in the outgoing key cannot be named there, so it arrives without one."""
    out: list[FigurationSpec] = [fg for _phase, fg in phases]
    planned: dict[int, tuple[str, str]] = {}
    for i in range(1, len(out)):
        leaving, arriving = out[i - 1], out[i]
        if leaving.from_key == arriving.from_key:
            continue
        scale: tuple[int, ...] = natural_scale_pcs(leaving.from_key)
        tonic_pc, mode = parse_key(arriving.from_key)
        dominant_pc: int = dominant_root(target=arriving.from_key)
        if dominant_pc not in scale or tonic_pc not in scale:
            continue
        numeral: str = NUMERALS[scale.index(tonic_pc)]
        planned[leaving.start_bar + leaving.bars - 1] = (
            arriving.from_key, "V/" + (numeral.lower() if mode == "minor" else numeral))
        out[i - 1] = replace(leaving, progression=leaving.progression[:-1] + (scale.index(dominant_pc) + 1,))
    return [(phase, fg) for (phase, _fg), fg in zip(phases, out)], planned


def key_at(journey: list[tuple[int, str]], bar: int) -> str:
    """The key *journey* holds at *bar*: its latest arrival at or before it."""
    return [k for b, k in journey if b <= bar][-1]


def spin_progressions(*, turns: tuple[OwnerTurn, ...], journey: list[tuple[int, str]], home: str,
                      circle: tuple[int, ...]) -> list[tuple[int, ...]]:
    """Each spin turn's roots, one degree a bar in the turn's own key. The spin runs as KEY AREAS (consecutive
    turns in one key): the area that continues the HEAD's home key spins *circle* with the tonic withheld, and
    every area the journey ARRIVES at opens on its own tonic, then spins *circle* -- the pivot before it (V of
    the incoming key, `pivot_seams`) resolving into that I, which is how the new key is heard. A circle that
    withholds tonic and dominant in every key states no key at all (S9: A minor's circle is C major's white
    notes)."""
    out: list[tuple[int, ...]] = []
    area: list[OwnerTurn] = []
    for k, turn in enumerate(turns):
        area.append(turn)
        if k + 1 < len(turns) and key_at(journey, turns[k + 1].start) == key_at(journey, turn.start):
            continue
        bars: int = sum(t.bars for t in area)
        arrives: bool = key_at(journey, area[0].start) != key_at(journey, area[0].start - 1)
        roots: tuple[int, ...] = ((1,) if arrives else ()) + tuple(
            circle[i % len(circle)] for i in range(bars - (1 if arrives else 0)))  # lawcheck: L028 index arithmetic over the circle
        at: int = 0
        for t in area:
            out.append(roots[at:at + t.bars])
            at += t.bars
        area = []
    assert key_at(journey, turns[0].start - 1) == home, f"the spin follows a HEAD at home, not {journey}"
    return out
