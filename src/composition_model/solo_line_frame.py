"""DRAW a frame from the slice and the seed, then PLACE it in a key on an instrument
(`docs/Tier3_Design/violin_prelude.md` S11.2, S11.6).

    drawn_frame(slice_name=..., seed=..., mode=...) -> FrameDraw
    placed_frame(draw=..., home_key=..., open_strings=..., compass=..., walk_grammar=...) -> FramePlan

The DRAW is key-free and draws everything the piece's frame decides by chance: the metre, the departure's
timing (from the mode's own pool), the head's length (from the drawn metre's own pool, `cello_prelude_passage.md`
S5.4 G3) and the MIDDLE (from the mode's middle pool, G11: which optional sections sound; a slice stating no
middle pool draws its one empty option), then the LENGTHS (one per pooled length record) and last each passage
section's FIGURE (`solo_line_figure_pool.drawn_figures`; both `violin_prelude.md` S13.10). Each pool is drawn whole,
by one `choice` over its options in the file's order, with no weights, from ONE salted stream consumed in the order
metre -> timing -> head -> middle -> lengths -> figures -- append a draw after these, never insert one, or every
seed's frame changes (the middle, the lengths and the figures were APPENDED, so no seed's metre,
timing or head moved). The sections then follow from the rules: those the drawn timing admits, less the optional
sections the drawn middle does not keep, each with its length (the head and the return take the drawn head
length). `frame_draw` is that assembly without the chance, which a census reads for a
chosen combination.

The PLACEMENT draws nothing: coordinates, the key regions and pedals (`solo_line_frame_view`), the pin
passages' search (`solo_line_frame_keys`), and the walk's conditioning (`solo_line_frame_walk`; its guards,
`solo_line_frame_keys.walk_guards`, the one definition the search reads too). It refuses
a draw that puts a pin passage in a MINOR region (S11.4, L021). The frame's pools never draw one -- minor
leaves early, and departs to a major key -- so a minor pin bar is reached only by the plan census's
fixture (a), a hand-built minor home passage under which no walk exists.

Both are memoized: every hook that asks for the frame gets the same one, drawn once. Their arguments are
the cache key, which is why the walk grammar and the instrument come in as a slice name, a frozenset and a
tuple -- `WalkGrammar` and `Scoring` hold dicts and cannot be one.
"""
from __future__ import annotations

import random
from dataclasses import replace
from functools import lru_cache

from common.domain_frame import FIGURES, MODES, FrameDraw, FramePlan
from composition_model.solo_line_figure_pool import drawn_figures
from composition_model.solo_line_frame_keys import coordinates, placement, walk_guards
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import frame_view, section_spans
from composition_model.solo_line_frame_walk import plain_bars
from composition_model.solo_line_walk_anchors import bar_keys
from composition_model.solo_line_walk_grammar import load_walk_grammar
from theory.harmony_scale import parse_key

_FRAME_RNG_SALT = 7307            # the frame draw's own stream, apart from every other solo-line draw
_PIN = FIGURES[1]
_MAJOR = MODES[0]


@lru_cache(maxsize=None)
def drawn_frame(*, slice_name: str, seed: int, mode: str) -> FrameDraw:
    """The key-free frame this seed draws in `mode`."""
    rules = load_frame_rules(slice_name=slice_name)
    assert mode in rules.timings, f"a frame is drawn in a mode among {sorted(rules.timings)}, got {mode!r}"
    rng = random.Random(seed + _FRAME_RNG_SALT)
    metre = rng.choice(rules.metres)
    timing = rng.choice(rules.timings[mode])
    head = rng.choice(rules.heads[metre])
    middle = rng.choice(rules.middles[mode])        # APPENDED after the head: insert nothing before it
    lengths = tuple((name, rng.choice(pool)) for name, pool in rules.lengths.items())   # APPENDED (S13.10)
    draw = frame_draw(slice_name=slice_name, seed=seed, mode=mode, metre=metre, timing=timing, head=head,
                      middle=middle, lengths=lengths)
    figures = drawn_figures(rules=rules, metre=draw.metre, roles=draw.roles, rng=rng)  # APPENDED last (S13.10)
    return replace(draw, figures=figures)


def frame_draw(*, slice_name: str, seed: int, mode: str, metre: tuple[int, int], timing: str, head: int,
               middle: tuple[str, ...], lengths: tuple[tuple[str, int], ...] = ()) -> FrameDraw:
    """The frame the rules give for these pool choices: the sections `timing` admits, less the optional ones (a
    role some option of the mode's middle pool names) the drawn `middle` does not keep, with their bars -- a
    pooled length record's drawn bar count where `lengths` names one, its one value otherwise."""
    rules = load_frame_rules(slice_name=slice_name)
    assert tuple(middle) in rules.middles[mode], (
        f"{slice_name}: the middle {tuple(middle)} is not an option of the {mode} middle pool {rules.middles[mode]}")
    drawn = dict(lengths)
    assert all(name in rules.lengths and bars in rules.lengths[name] for name, bars in drawn.items()), (
        f"{slice_name}: the lengths {drawn} are not options of the lengths pool {dict(rules.lengths)}")
    optional = {role for option in rules.middles[mode] for role in option}
    return FrameDraw(slice_name=slice_name, seed=seed, metre=tuple(metre), mode=mode, head=head, timing=timing,
                     middle=tuple(middle), lengths=tuple(lengths),
                     roles=tuple((s.role, head if s.bars is None else drawn.get(s.length, s.bars))
                                 for s in rules.sections if timing in s.timings
                                 and (s.role not in optional or s.role in middle)))


@lru_cache(maxsize=None)
def placed_frame(*, draw: FrameDraw, home_key: str, open_strings: frozenset[int], compass: tuple[int, int],
                 walk_grammar: str) -> FramePlan:
    """The draw placed in `home_key` on an instrument of these open strings and this compass, its harmonic
    walk to follow the `walk_grammar` slice's grammar."""
    rules = load_frame_rules(slice_name=draw.slice_name)
    assert parse_key(home_key)[1] == draw.mode, f"a {draw.mode} frame draw cannot be placed in {home_key}"
    spans = section_spans(draw=draw, rules=rules)
    view = frame_view(draw=draw, rules=rules, home_key=home_key, spans=spans)
    _parsed, regions = bar_keys(plan=view)
    keys = tuple(view.regions[region].key for region in regions)
    minor = [f"{s.role} in {keys[a - 1]}" for s, a, _b in spans
             if s.passage == _PIN and parse_key(keys[a - 1])[1] != _MAJOR]
    assert not minor, (
        f"{view.model}: no pin passage lies in a minor region (S11.4), but this {draw.mode} {draw.timing} draw "
        f"places {minor}. The frame's pools must never draw it: minor leaves early, to a major key")
    coords = coordinates(home_key=home_key, apex_above=rules.apex_above, dominant_rule=rules.dominant,
                         open_strings=open_strings, compass=compass)
    found = placement(view=view, spans=spans, rules=rules, keys=keys, coords=coords, compass=compass,
                      open_strings=open_strings, grammar=load_walk_grammar(slice_name=walk_grammar))
    guarded, unheld = walk_guards(spans=spans, passages=found.passages, pedal_holds=rules.pedal_holds)
    walk = replace(view, admits=found.admits, guarded=guarded, unheld=unheld,
                   plain=plain_bars(bars=view.bars, applied=[(a, b) for s, a, b in spans if s.applied]))
    return FramePlan(draw=draw, home_key=home_key, tonic=coords[0], dominant=coords[1], apex=coords[2],
                     compass=compass, candidate=found.candidate, skipped=found.skipped, passages=found.passages,
                     walk=walk)
