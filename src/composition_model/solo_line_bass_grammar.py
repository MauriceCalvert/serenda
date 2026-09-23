"""The solo line's BASS GRAMMAR (S3d, `docs/Tier3_Design/cello_prelude.md` S8.13): what the anchors are drawn with.

Two sources, both promoted. The slice FAMILY's habits are its grammar's `walk_bass.yaml`: the band every
anchor is seated in (Bach's bass register is the instrument's, not the key's); how a bar line reaches a
free anchor, by the member it reaches -- a falling step lands on an inversion, a root is reached by a leap,
so the two are drawn together -- and how it enters a fixed one; and the share of each size a step or a leap
takes. The family instrument's open strings are `style.yaml`'s. The MODEL's own count of the member each of
its free anchors takes is its model file's `bass` block, read into `PlanBass` (a per-model table, read
with the surface from the ONE model file in the piece's metre, cello_prelude_rules_layer.md S6.4).
Everything is checked here: a malformed promotion fails at load, naming the entry.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import PlanBass
from common.domain_clock import PlanClock
from common.domain_bass import ANCHOR_MEMBERS, BASS_MOVES
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_slice import read_grammar

_BASS_FILE, _STYLE_FILE = "walk_bass.yaml", "style.yaml"


@dataclass(frozen=True)
class BassGrammar:
    """`band`: the lowest and highest anchor (MIDI, inclusive). `into_free[member][class]`: the share of each
    move class among the lines reaching a free anchor on that member; `into_fixed[class]` among the lines
    entering a fixed anchor. `steps` and `leaps`: per size in semitones, its share within its class; every
    step is smaller than every leap, and a size in neither is never drawn. `open_strings`: MIDI."""
    band:         tuple[int, int]
    into_free:    dict[str, dict[str, float]]
    into_fixed:   dict[str, float]
    steps:        dict[int, float]
    leaps:        dict[int, float]
    open_strings: tuple[int, ...]


def parse_bass_grammar(*, bass: dict, style: dict, where: str) -> BassGrammar:
    """The family's bass habits from the promoted `walk_bass.yaml` and `style.yaml` documents."""
    band = part.need(_entry(bass, ("register", "band"), where), "value", list, where)
    assert len(band) == 2, f"{where}: register.band {band} must be [lowest, highest]"
    low, high = (part.midi(name, where) for name in band)
    assert low < high, f"{where}: the bass band {band} is empty"
    lines = {kind: part.need(_entry(bass, ("bar_lines", kind), where), "value", dict, where)
             for kind in ("into_free", "into_fixed", "steps", "leaps")}
    for kind in ("steps", "leaps"):
        assert lines[kind] and all(type(s) is int and s > 0 and type(n) is int and n > 0
                                   for s, n in lines[kind].items()), (
            f"{where}: bar_lines.{kind} {lines[kind]} must count positive sizes, each seen")
    assert max(lines["steps"]) < min(lines["leaps"]), f"{where}: a step must be smaller than every leap"
    assert set(lines["into_free"]) == set(ANCHOR_MEMBERS), (
        f"{where}: bar_lines.into_free must count the lines reaching each of {ANCHOR_MEMBERS}")
    opens = tuple(part.midi(n, where) for n in part.need(
        _entry(style, ("parameters", "open_strings"), where), "value", list, where))
    assert opens, f"{where}: the family instrument names no open string"
    return BassGrammar(band=(low, high), into_free={m: _classes(lines["into_free"][m], where) for m in ANCHOR_MEMBERS},
                       into_fixed=_classes(lines["into_fixed"], where), steps=_shares(lines["steps"]),
                       leaps=_shares(lines["leaps"]), open_strings=opens)


def load_bass_grammar(*, slice_name: str) -> BassGrammar:
    return parse_bass_grammar(bass=read_grammar(slice_name=slice_name, name=_BASS_FILE),
                              style=read_grammar(slice_name=slice_name, name=_STYLE_FILE),
                              where=f"{slice_name}/{_BASS_FILE}")


def model_bass(*, model: dict, where: str) -> PlanBass:
    """The model file's `bass` block: how many of its free anchors take each chord member."""
    members = part.need(part.need(model, "bass", dict, where), "members", dict, where)
    assert set(members) == set(ANCHOR_MEMBERS), (
        f"{where}: bass.members {sorted(members)} must count each of {ANCHOR_MEMBERS}")
    return PlanBass(members=tuple((m, members[m]) for m in ANCHOR_MEMBERS))


def model_clock(*, model: dict, where: str) -> PlanClock:
    """The model file's `clock` block: WHEN the line re-strikes the anchor (S14).

    It lives beside `model_bass` because the clock is the BASS's -- the period is the model's own figure
    window, `strikes_free`/`strikes_pedal` say how many of a bar's windows carry the anchor in each
    context (S14.7), and `opens_window` how often a carrying window opens on it. The model files' older
    `restated` share is superseded and read by nothing; it stays promoted data, gated by its source."""
    block = part.need(model, "clock", dict, where)
    return PlanClock(opens_window=float(part.need(block, "opens_window", float, where)),
                     strikes_free=_strikes(block=block, name="strikes_free", where=where),
                     strikes_pedal=_strikes(block=block, name="strikes_pedal", where=where))


def _strikes(*, block: dict, name: str, where: str) -> tuple[tuple[int, int], ...]:
    """One promoted strike histogram, as (strikes in the bar, bars seen) pairs in strike order.

    The keys arrive as YAML strings because they are counts used as mapping keys, so they are parsed
    rather than trusted: a key that is not a positive decimal integer is a malformed promotion and says
    so, never a silently dropped bar."""
    found = part.need(block, name, dict, where)
    assert found, f"{where}: clock.{name} is empty; a model states the bars it was measured on"
    for key, bars in found.items():
        assert isinstance(key, str) and key.isdigit() and int(key) >= 1, (
            f"{where}: clock.{name} key {key!r} is not a positive whole number of strikes")
        assert type(bars) is int and bars >= 1, (
            f"{where}: clock.{name}[{key!r}] = {bars!r} must be a positive count of bars")
    return tuple(sorted((int(key), bars) for key, bars in found.items()))


def _classes(counts: dict, where: str) -> dict[str, float]:
    """A class table's shares; a member no line ever reached keeps all-zero shares, so it is never drawn."""
    assert set(counts) == set(BASS_MOVES) and all(type(n) is int and n >= 0 for n in counts.values()), (
        f"{where}: {counts} must count each of {BASS_MOVES}")
    total = sum(counts.values())
    return {c: counts[c] / total if total else 0.0 for c in BASS_MOVES}


def _entry(doc: dict, path: tuple[str, ...], where: str) -> dict:
    """The promoted entry at `path`, each level asserted to be a mapping."""
    node = doc
    for key in path:
        node = part.need(node, key, dict, f"{where} {'.'.join(path)}")
    return node


def _shares(counts: dict[int, int]) -> dict[int, float]:
    total = sum(counts.values())
    return {size: n / total for size, n in sorted(counts.items())}
