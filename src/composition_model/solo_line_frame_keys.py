# Degree convention: 1-based (tonic=1, leading tone=7)

"""PLACE a frame in a key: its coordinates on the instrument, and the placement SEARCH for its pin passages
(`docs/Tier3_Design/violin_prelude.md` S11.2, S11.4; `cello_prelude_passage.md` S5.4 G4).

COORDINATES come from the instrument alone (`Scoring`) and the frame's records: T is the lowest tonic at or
above the lowest open string; D is the lowest dominant at or above it (`dominant: lowest`, V1's) or the lowest
dominant above T (`above_tonic`, G4); and the apex is the lowest member of the realised tonic triad strictly
above T plus the frame's `apex` offset -- refused unless the compass reaches it (L021).

THE SEARCH works through every combination of pin candidates, one per pin passage in the order the
passages sound, each passage's candidates in the order `solo_line_frame_pins` gives them (every pin, then
every walker against it). For each combination the walk's conditioning is computed
(`solo_line_frame_walk.frame_admits`, under the degrees the sections fix: each `anchor` on its first bar and
each `lands` on its last, `section_anchors`) and read through the walk's own anchors (`admitted_roots`, one
copy of them, A007):

  1. a combination leaving any bar no root is SKIPPED -- it cannot walk, and saying so costs no pass;
  2. the rest are walked backward (`bar_rules`, `backward`) under the walk's guards (`walk_guards`) and the
     FIRST whose start state is live is taken;
  3. if none is live the placement refuses, naming every candidate tried (L021).

THE WALK'S GUARDS are `walk_guards`, the one definition the search and the placed plan read (`cello_prelude_passage.md`
S12): every fall bar but each passage's first is GUARDED (`solo_line_frame_walk.guarded_bars`: a second hold running
is refused), and a fall over a PEDAL refuses at its guarded bars the holds its pedal's rule (`frame.yaml`
`pedal_holds`) names -- `once` none (V1's guard alone), `never` every root, `never_on_root` the chord on the pedal's own
pitch class, its pinned bass. A fall over a free bass names no pedal and keeps the guard alone.

Nothing is drawn here: a placement is a pure function of the draw, the key and the instrument.
"""
from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from itertools import product

from common.domain_frame import FIGURES, FrameWalkView, Passage
from common.domain_frame_rules import BASSES, FrameRules
from common.domain_model_parts import PITCH_CLASSES
from common.note_event import midi_name
from composition_model.solo_line_frame_pins import pin_candidates, walkers
from composition_model.solo_line_frame_view import Span
from composition_model.solo_line_frame_walk import DOMINANT_INDEX, frame_admits, guarded_bars, realised_triad
from composition_model.solo_line_walk import backward, start_state
from composition_model.solo_line_walk_anchors import admitted_roots, bar_keys, natural_scale
from composition_model.solo_line_walk_grammar import WalkGrammar
from composition_model.solo_line_walk_rules import bar_rules
from theory.harmony_scale import parse_key

_FALL, _PIN = FIGURES
LOWEST = "lowest"              # `frame.yaml` dominant: the lowest dominant at or above the lowest open string (V1's)
ABOVE_TONIC = "above_tonic"    # `frame.yaml` dominant: the lowest dominant above T (G4)
DOMINANTS = (LOWEST, ABOVE_TONIC)   # the rules `coordinates` implements
ONCE = "once"                  # `frame.yaml` pedal_holds: V1's guard alone -- one hold may enter, never two running
NEVER = "never"                # `frame.yaml` pedal_holds: no hold enters a guarded fall bar over the pedal
NEVER_ON_ROOT = "never_on_root"   # pedal_holds: no hold of the chord on the pedal's own root; any other keeps ONCE
PEDAL_HOLDS = (ONCE, NEVER, NEVER_ON_ROOT)   # the rules `walk_guards` implements


@dataclass(frozen=True)
class Placement:
    """The candidate a placement took (1-based), how many before it were skipped on an empty bar, its passages
    in bar order, and the conditioning they give the walk."""
    candidate: int
    skipped:   int
    passages:  tuple[Passage, ...]
    admits:    dict[int, frozenset[int]]
    walks:     bool


def coordinates(*, home_key: str, apex_above: int, dominant_rule: str, open_strings: frozenset[int],
                compass: tuple[int, int]) -> tuple[int, int, int]:
    """(T, D, apex): the lowest tonic at or above the lowest open string, the dominant by `dominant_rule` (at or
    above that string, or above T), and the apex."""
    assert open_strings, "a frame is placed in instrument coordinates: the instrument must name its open strings"
    assert dominant_rule in DOMINANTS, (
        f"`dominant` is one of {DOMINANTS}, the rules `coordinates` implements; got {dominant_rule!r}")
    scale, floor = natural_scale(parse_key(home_key)), min(open_strings)
    tonic = next(p for p in range(floor, floor + PITCH_CLASSES)
                 if p % PITCH_CLASSES == scale[0])  # lawcheck: L028 pitch-class fold
    base = floor if dominant_rule == LOWEST else tonic + 1
    dominant = next(p for p in range(base, base + PITCH_CLASSES)
                    if p % PITCH_CLASSES == scale[DOMINANT_INDEX])  # lawcheck: L028 pitch-class fold
    triad = realised_triad(key=home_key, root=scale[0])
    apex = next(p for p in range(tonic + apex_above + 1, tonic + apex_above + 1 + PITCH_CLASSES)
                if p % PITCH_CLASSES in triad)  # lawcheck: L028 pitch-class fold
    assert apex <= compass[1], (
        f"{home_key}: the apex {midi_name(apex)} lies above the compass top {midi_name(compass[1])}; the frame's "
        f"apex rule needs an instrument reaching T+{apex - tonic}")
    return tonic, dominant, apex


def placement(*, view: FrameWalkView, spans: tuple[Span, ...], rules: FrameRules, keys: tuple[str, ...],
              coords: tuple[int, int, int], compass: tuple[int, int], open_strings: frozenset[int],
              grammar: WalkGrammar) -> Placement:
    """The first combination of pin candidates that walks."""
    tried: list[str] = []
    found = next((c for c in _candidates(view=view, spans=spans, rules=rules, keys=keys, coords=coords,
                                         compass=compass, open_strings=open_strings, grammar=grammar, tried=tried)
                  if c.walks), None)
    assert found is not None, (
        f"{view.model} in {view.home_key}: no placement of its pin passages walks. Every candidate tried: {tried}")
    return found


def section_anchors(*, spans: tuple[Span, ...]) -> dict[int, str]:
    """Bar -> the degree numeral a section fixes there: its `anchor` on its first bar and its `lands` on its last.
    One bar gets one degree: the loader refuses a section that can be one bar long with the two differing."""
    return {bar: degree for s, first, last in spans for bar, degree in ((first, s.anchor), (last, s.lands))
            if degree is not None}


def _candidates(*, view: FrameWalkView, spans: tuple[Span, ...], rules: FrameRules, keys: tuple[str, ...],
                coords: tuple[int, int, int], compass: tuple[int, int], open_strings: frozenset[int],
                grammar: WalkGrammar, tried: list[str]) -> Iterator[Placement]:
    """Every combination, evaluated in order: skipped on an empty bar, else walked backward."""
    tonic, dominant, apex = coords
    falls = tuple(Passage(role=s.role, figure=_FALL, first_bar=a, last_bar=b, pin=None, pin_kind=None, side=None,
                          walker=(), bass=dict(zip(BASSES, (tonic, dominant, None)))[s.bass])
                  for s, a, b in spans if s.passage == _FALL)
    pins = [(s, a, b) for s, a, b in spans if s.passage == _PIN]
    options = [[(pin, kind, side, line)
                for pin, kind in pin_candidates(key=keys[a - 1], rules=rules.passages, tonic=tonic, apex=apex,
                                                floor=compass[0], open_strings=open_strings)
                for side, line in walkers(key=keys[a - 1], pin=pin, bars=b - a + 1, rules=rules.passages,
                                          floor=compass[0], apex=apex)] for _s, a, b in pins]
    anchors = section_anchors(spans=spans)
    walk_keys, regions = bar_keys(plan=view)
    skipped = 0
    for number, combo in enumerate(product(*options), start=1):
        placed = tuple(Passage(role=s.role, figure=_PIN, first_bar=a, last_bar=b, bass=None, pin=pin, pin_kind=kind,
                               side=side, walker=line) for (s, a, b), (pin, kind, side, line) in zip(pins, combo))
        passages = tuple(sorted(falls + placed, key=lambda p: p.first_bar))
        admits = frame_admits(keys=keys, passages=passages, anchors=anchors, floor=compass[0], apex=apex,
                              rules=rules.passages)
        empty = not all(admitted_roots(plan=view, keys=walk_keys, regions=regions, admits=admits))
        walks = not empty and _walks(view=view, admits=admits, guards=walk_guards(
            spans=spans, passages=passages, pedal_holds=rules.pedal_holds), grammar=grammar)
        skipped += empty
        tried.append(f"#{number} " + "; ".join(f"{p.role} {p.pin_kind} {midi_name(p.pin)} walker {p.side} "
                                               f"{'-'.join(midi_name(w) for w in p.walker)}" for p in placed)
                     + (" (an empty bar)" if empty else " (walks)" if walks else " (no walk)"))
        yield Placement(candidate=number, skipped=skipped, passages=passages, admits=admits, walks=walks)


def walk_guards(*, spans: tuple[Span, ...], passages: tuple[Passage, ...],
                pedal_holds: Mapping[str, str]) -> tuple[frozenset[int], dict[int, frozenset[int]]]:
    """(guarded, unheld) for these passages: every fall bar but each passage's first, and, of those, each bar of a
    fall over a pedal whose rule refuses some hold, mapped to the roots it refuses (a bar refusing none is not
    named). A fall passage is joined to its section's pedal through `spans`."""
    rules = {s.role: pedal_holds[s.pedal.name] for s, _a, _b in spans if s.passage == _FALL and s.pedal is not None}
    unheld = {bar: _refused(rule=rules[p.role], bass=p.bass) for p in passages if p.role in rules
              for bar in guarded_bars(passages=(p,))}
    return guarded_bars(passages=passages), {bar: roots for bar, roots in unheld.items() if roots}


def _refused(*, rule: str, bass: int | None) -> frozenset[int]:
    """The roots `rule` refuses a hold on, over a pedal re-struck on `bass`: each rule mapped explicitly, none by
    default -- `once` nothing, `never` every pitch class, `never_on_root` the pedal's own."""
    assert rule in PEDAL_HOLDS and bass is not None, (
        f"a pedal's hold rule is one of {PEDAL_HOLDS}, over the pedal's own pitch, a pinned bass; got {rule!r} over "
        f"{bass!r} -- a fall naming a pedal stands on `bass: tonic` or `dominant`")
    return {ONCE: frozenset(), NEVER: frozenset(range(PITCH_CLASSES)),
            NEVER_ON_ROOT: frozenset({bass % PITCH_CLASSES})}[rule]


def _walks(*, view: FrameWalkView, admits: dict[int, frozenset[int]],
           guards: tuple[frozenset[int], dict[int, frozenset[int]]], grammar: WalkGrammar) -> bool:
    """Whether some walk honours every rule from bar 1, under the walk's `guards` (`walk_guards`)."""
    rules = bar_rules(plan=view, admits=admits, guarded=guards[0], unheld=guards[1])
    return start_state(rules=rules) in backward(rules=rules, grammar=grammar)[0]
