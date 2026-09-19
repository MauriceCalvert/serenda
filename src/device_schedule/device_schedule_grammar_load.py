"""Load + validate a device-schedule grammar.yaml (house parse/validate idiom, A003).

A grammar.yaml is a per-TYPE mined device schedule:

    meta:        {type, n_pieces, modes}
    schedule:
      R:          <float in [0,1)>          # length knob (repeatability)
      start:      {<device>: <count>, ...}  # first-device distribution (raw counts)
      transitions:{<device>: {<succ>: <count>, ...}, ...}   # succ may be END
      span_bars:  {<device>: <bars>, ...}   # OPTIONAL: this slice's own mined device lengths
    members:     [{piece_id, mode, bars, path: [<device>, ...]}, ...]   # for the lambda dial

All weights are integer COUNTS (never tidied to 100); the walk normalises rows at sample time.

`span_bars` is how long each device RUNS, measured on this slice by
`analysis.device.extract_span_bars`, and it OVERRIDES `base_recipes.yaml` PER DEVICE for this
slice only. The eight base numbers are authored, shared by every device-schedule genre, and the
first of them the ear ever tested was wrong by a factor of six (D.solo, 2026-08-03) -- but a
length mined from fifteen inventions must not re-size five prelude genres, which is the
classifier's collision moved into a different column. Absent, or missing a device, the base
recipe stands, so a slice that has not been span-mined composes exactly as before.

Defensive: external YAML is assumed faulty (fail loud with a message that makes the fix obvious).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

# The device vocabulary the schedule may name (core devices + the terminal END). START is only a
# key in `start`, never a value. A token outside this set is a typo -> fail loud.
DEVICES: frozenset[str] = frozenset({
    "D.imitate", "D.trade", "D.sequence.down", "D.sequence.up",
    "D.pedal", "D.modulate", "D.solo", "D.close",
})
_SUCCESSORS: frozenset[str] = DEVICES | {"END"}

# The top-level spans a slice grammar may carry. `figures` is the slice's own mined
# figure-realisation overlay, read by the realizer (composition_model.device_schedule_vm_route),
# not by this loader -- but it is whitelisted HERE because an unknown key is silently absorbed
# otherwise, and a silently-absorbed `figures:` reads as "this slice has none" and serves another
# slice's mine in its place.
_TOP_KEYS: frozenset[str] = frozenset({"meta", "schedule", "members", "figures"})


@dataclass(frozen=True)
class Member:
    """One corpus piece's device PATH (for lambda: rebuild its degenerate schedule)."""
    piece_id: int
    mode: str
    bars: int
    path: tuple[str, ...]


@dataclass(frozen=True)
class ScheduleGrammar:
    type_name: str
    r_default: float
    start: dict[str, int]                      # device -> count
    transitions: dict[str, dict[str, int]]     # predecessor -> {successor: count}
    members: tuple[Member, ...]
    span_bars: dict[str, int]                  # device -> this slice's mined length (may be {})

    def bars_of(self, name: str, *, base: int) -> int:
        """This slice's mined span for *name*, else the shared authored *base* recipe. Per
        DEVICE, not per file: a slice may have mined five of the eight and declined the rest."""
        return self.span_bars.get(name, base)

    def member(self, piece_id: int) -> Member:
        for m in self.members:
            if m.piece_id == piece_id:
                return m
        known = ", ".join(str(m.piece_id) for m in self.members)
        raise AssertionError(f"mold_piece {piece_id} not a member of type '{self.type_name}'; "
                             f"members are: {known}")



def _int_count_map(raw: object, *, where: str) -> dict[str, int]:
    assert isinstance(raw, dict), f"{where} must be a map of device->count, got {type(raw).__name__}"
    assert raw, f"{where} is empty; a distribution needs at least one entry"
    out: dict[str, int] = {}
    for k, v in raw.items():
        assert isinstance(v, int) and v > 0, f"{where}[{k!r}] must be a positive integer count, got {v!r}"
        out[str(k)] = int(v)
    return out


def parse_schedule_grammar(data: object, *, source: str) -> ScheduleGrammar:
    """Pure parse+validate of a loaded YAML dict (testable without the filesystem)."""
    assert isinstance(data, dict), f"{source}: top level must be a mapping, got {type(data).__name__}"
    assert set(data) >= {"meta", "schedule"}, f"{source}: missing top keys; need meta+schedule, have {sorted(data)}"
    unknown = set(data) - _TOP_KEYS
    assert not unknown, (
        f"{source}: unknown top-level key(s) {sorted(unknown)}; known: {sorted(_TOP_KEYS)}. A "
        f"misspelled `figures:` is the one that bites silently -- the realizer would fall back to "
        f"the shared (other-slice) figure_recipes.yaml and this grammar would look mined when it "
        f"is not, exactly the span_bars typo hazard one span up.")
    meta = data["meta"]
    assert isinstance(meta, dict) and "type" in meta, f"{source}: meta must carry a 'type'"
    type_name = str(meta["type"])

    sched = data["schedule"]
    assert isinstance(sched, dict), f"{source}: schedule must be a mapping"
    assert set(sched) >= {"R", "start", "transitions"}, \
        f"{source}: schedule needs R+start+transitions, have {sorted(sched)}"

    r_default = sched["R"]
    assert isinstance(r_default, (int, float)) and 0.0 <= float(r_default) < 1.0, \
        f"{source}: schedule.R must be a float in [0,1) (R=1 never terminates), got {r_default!r}"

    start = _int_count_map(sched["start"], where=f"{source}: schedule.start")
    bad = set(start) - DEVICES
    assert not bad, f"{source}: schedule.start names unknown device(s) {sorted(bad)}; known: {sorted(DEVICES)}"

    raw_trans = sched["transitions"]
    assert isinstance(raw_trans, dict) and raw_trans, f"{source}: schedule.transitions must be a non-empty map"
    transitions: dict[str, dict[str, int]] = {}
    for pred, row in raw_trans.items():
        assert pred in DEVICES, f"{source}: transitions predecessor {pred!r} is not a known device"
        r = _int_count_map(row, where=f"{source}: transitions[{pred}]")
        bad = set(r) - _SUCCESSORS
        assert not bad, f"{source}: transitions[{pred}] names unknown successor(s) {sorted(bad)}"
        transitions[str(pred)] = r

    span_bars = _parse_span_bars(sched.get("span_bars", {}), source=source)
    members = _parse_members(data.get("members", []), source=source)
    return ScheduleGrammar(type_name=type_name, r_default=float(r_default),
                           start=start, transitions=transitions, members=members,
                           span_bars=span_bars)


def _parse_span_bars(raw: object, *, source: str) -> dict[str, int]:
    """The slice's mined device lengths, or {} when it has not been span-mined. A device named
    here that the walk does not know is a typo the base recipe would silently absorb -- the
    override would never fire and the grammar would look mined when it is not."""
    if not raw:
        return {}
    out = _int_count_map(raw, where=f"{source}: schedule.span_bars")
    bad = set(out) - DEVICES
    assert not bad, (
        f"{source}: schedule.span_bars names unknown device(s) {sorted(bad)}; "
        f"known: {sorted(DEVICES)}")
    return out


def _parse_members(raw: object, *, source: str) -> tuple[Member, ...]:
    assert isinstance(raw, list), f"{source}: members must be a list"
    out: list[Member] = []
    for i, m in enumerate(raw):
        assert isinstance(m, dict) and {"piece_id", "mode", "bars", "path"} <= set(m), \
            f"{source}: members[{i}] needs piece_id+mode+bars+path, have {sorted(m) if isinstance(m, dict) else m!r}"
        path = tuple(str(d) for d in m["path"])
        bad = set(path) - DEVICES
        assert not bad, f"{source}: members[{i}] path names unknown device(s) {sorted(bad)}"
        out.append(Member(piece_id=int(m["piece_id"]), mode=str(m["mode"]),
                          bars=int(m["bars"]), path=path))
    return tuple(out)


def load_schedule_grammar(path: str | Path) -> ScheduleGrammar:
    p = Path(path)
    assert p.is_file(), f"device-schedule grammar not found: {p}"
    return parse_schedule_grammar(yaml.safe_load(p.read_text(encoding="utf-8")), source=str(p))
