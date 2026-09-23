"""The upper strand's GRAMMAR (S3e, `docs/Tier3_Design/cello_prelude.md` S13): what the roofs are drawn with.

Two sources, both promoted, exactly as the bass's are. The slice FAMILY's habits are its grammar's
`walk_top.yaml`: the band every top is seated in; how a bar line reaches one, by the member it reaches --
a top that HOLDS becomes a non-chord tone, a third is reached by a step, so the two are drawn together; the
share of each size a step or a leap takes; and the family's GAP between the two strands, as a histogram and
not merely a range -- Bach wrote a gap of 3 semitones once in 179 bars and one of 12 twenty-nine times, so
a band admitted uniformly would crowd the line into registers he barely used. The MODEL's own
numbers are its model file's `top` block, read into `PlanTop` (read with the surface from the ONE model
file in the piece's metre, cello_prelude_rules_layer.md S6.4): which member
its tops take, its own gap band, and the tie between the top's move and the BASS's at the same bar line --
which is a per-model table because it INVERTS between models (five preludes leap both strands together; BWV
1007's bass leaps while its top steps, S13.3). Everything is checked here: a malformed promotion fails at
load, naming the entry.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain_top import (COARSE_MOVES, PlanTop, TOP_MEMBERS, TOP_MOVES, SHARE_TOLERANCE, WindowGap,
                               WindowMotion)
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_slice import read_grammar

_TOP_FILE = "walk_top.yaml"


@dataclass(frozen=True)
class TopGrammar:
    """`band`: the lowest and highest top anchor (MIDI, inclusive). `into_free[member][class]`: the COUNT of
    the family's lines reaching a top on that member by that class -- counts, not shares, because
    `solo_line_top_tables` reads the table BOTH ways round (which class reached a member, and which member a
    class reached) and a share normalised within the member cannot be turned back. `steps` and `leaps`: per size in
    semitones, its share within its class; every step is smaller than every leap, and a size in neither is
    never drawn. `gap`: the family's band between the two anchors, inclusive. `gap_sizes`: per size in
    semitones, the family's share of the bars whose two anchors sat that far apart; a size it never wrote
    is never drawn."""
    band:      tuple[int, int]
    into_free: dict[str, dict[str, int]]
    steps:     dict[int, float]
    leaps:     dict[int, float]
    gap:       tuple[int, int]
    gap_sizes: dict[int, float]


def parse_top_grammar(*, top: dict, where: str) -> TopGrammar:
    """The family's top habits from the promoted `walk_top.yaml` document."""
    band = part.need(_entry(top, ("register", "band"), where), "value", list, where)
    assert len(band) == 2, f"{where}: register.band {band} must be [lowest, highest]"
    low, high = (part.midi(name, where) for name in band)
    assert low < high, f"{where}: the top band {band} is empty"
    lines = {kind: part.need(_entry(top, ("bar_lines", kind), where), "value", dict, where)
             for kind in ("into_free", "steps", "leaps")}
    for kind in ("steps", "leaps"):
        assert lines[kind] and all(type(s) is int and s > 0 and type(n) is int and n > 0
                                   for s, n in lines[kind].items()), (
            f"{where}: bar_lines.{kind} {lines[kind]} must count positive sizes, each seen")
    assert max(lines["steps"]) < min(lines["leaps"]), f"{where}: a step must be smaller than every leap"
    assert set(lines["into_free"]) == set(TOP_MEMBERS), (
        f"{where}: bar_lines.into_free must count the lines reaching each of {TOP_MEMBERS}")
    gap = part.need(_entry(top, ("gap", "band"), where), "value", list, where)
    assert len(gap) == 2 and all(type(g) is int for g in gap) and 0 < gap[0] <= gap[1], (
        f"{where}: gap.band {gap} must be [lowest, highest] semitones, the top above the bass")
    sizes = part.need(_entry(top, ("gap", "sizes"), where), "value", dict, where)
    assert sizes and all(type(s) is int and gap[0] <= s <= gap[1] and type(n) is int and n > 0
                         for s, n in sizes.items()), (
        f"{where}: gap.sizes {sizes} must count positive sizes, each seen, each inside gap.band {gap}")
    return TopGrammar(band=(low, high),
                      into_free={m: _classes(lines["into_free"][m], where) for m in TOP_MEMBERS},
                      steps=_shares(lines["steps"]), leaps=_shares(lines["leaps"]),
                      gap=(gap[0], gap[1]), gap_sizes=_shares(sizes))


def load_top_grammar(*, slice_name: str) -> TopGrammar:
    return parse_top_grammar(top=read_grammar(slice_name=slice_name, name=_TOP_FILE),
                             where=f"{slice_name}/{_TOP_FILE}")


def model_top(*, model: dict, where: str) -> PlanTop:
    """The model file's `top` block: its own members, the tie to its bass's move, its gap band, and the two
    WINDOW-grain tables the soprano is drawn from (S19)."""
    block = part.need(model, "top", dict, where)
    members = part.need(block, "members", dict, where)
    assert set(members) == set(TOP_MEMBERS), (
        f"{where}: top.members {sorted(members)} must count each of {TOP_MEMBERS}")
    tied = part.need(block, "by_bass_move", dict, where)
    assert set(tied) == set(COARSE_MOVES), (
        f"{where}: top.by_bass_move {sorted(tied)} must key each of {COARSE_MOVES}")
    for name, row in sorted(tied.items()):
        assert isinstance(row, dict) and set(row) == set(COARSE_MOVES), (
            f"{where}: top.by_bass_move.{name} {row} must count each of {COARSE_MOVES}")
    band = part.need(block, "gap_band", list, where)
    assert len(band) == 2, f"{where}: top.gap_band {band} must be [lowest, highest] semitones"
    return PlanTop(members=tuple((m, members[m]) for m in TOP_MEMBERS),
                   by_bass_move=tuple((c, tuple((k, tied[c][k]) for k in COARSE_MOVES))
                                      for c in COARSE_MOVES),
                   gap_band=(band[0], band[1]),
                   window_motion=_window_motion(block=block, where=where),
                   window_gap=_window_gap(block=block, where=where))


def _window_motion(*, block: dict, where: str) -> WindowMotion:
    """The model's `top.window_motion`, with its own summary read back as a GATE.

    The promoted `same_step_leap`, `up_share` and `down_share` are not carried: `by_class` already states
    all three, so they are re-derived from it and compared here. A model file therefore keeps the summary
    a reader needs while a promotion that disagrees with itself -- one table re-mined, the other not --
    fails at load naming the entry, instead of composing a soprano on two grammars at once."""
    found = part.need(block, "window_motion", dict, where)
    motion = WindowMotion(by_class=tuple(
        (name, n) for name, n in part.need(found, "by_class", dict, where).items()))
    coarse = motion.coarse()
    stated = part.need(found, "same_step_leap", dict, where)
    assert set(stated) == set(COARSE_MOVES), (
        f"{where}: top.window_motion.same_step_leap {sorted(stated)} must key each of {COARSE_MOVES}")
    for name in COARSE_MOVES:
        assert abs(coarse[name] - stated[name]) <= SHARE_TOLERANCE, (
            f"{where}: top.window_motion states {name} at {stated[name]} but its by_class counts "
            f"{coarse[name]:.3f} -- the two tables were promoted from different runs of the mine")
    up, down = motion.directions()
    for field, computed in (("up_share", up), ("down_share", down)):
        want = part.need(found, field, float, where)
        assert abs(computed - want) <= SHARE_TOLERANCE, (
            f"{where}: top.window_motion states {field} at {want} but its by_class counts {computed:.3f}")
    return motion


def _window_gap(*, block: dict, where: str) -> WindowGap:
    """The model's `top.window_gap`: the band between the two strands ONE FIGURE WINDOW at a time, and the
    histogram inside it that seats a drawn roof."""
    found = part.need(block, "window_gap", dict, where)
    band = part.need(found, "band", list, where)
    assert len(band) == 2 and all(type(g) is int for g in band), (
        f"{where}: top.window_gap.band {band} must be [lowest, highest] semitones")
    sizes = part.need(found, "sizes", dict, where)
    assert sizes and all(str(size).lstrip("-").isdigit() for size in sizes), (
        f"{where}: top.window_gap.sizes {sizes} must count semitone sizes")
    return WindowGap(band=(band[0], band[1]),
                     sizes=tuple((int(size), n) for size, n in sorted(sizes.items(), key=lambda kv: int(kv[0]))))


def _classes(counts: dict, where: str) -> dict[str, int]:
    """One member's line counts, class by class, in the order the vocabulary names them."""
    assert set(counts) == set(TOP_MOVES) and all(type(n) is int and n >= 0 for n in counts.values()), (
        f"{where}: {counts} must count each of {TOP_MOVES}")
    return {c: counts[c] for c in TOP_MOVES}


def _entry(doc: dict, path: tuple[str, ...], where: str) -> dict:
    """The promoted entry at `path`, each level asserted to be a mapping."""
    node = doc
    for key in path:
        node = part.need(node, key, dict, f"{where} {'.'.join(path)}")
    return node


def _shares(counts: dict[int, int]) -> dict[int, float]:
    total = sum(counts.values())
    return {size: n / total for size, n in sorted(counts.items())}
