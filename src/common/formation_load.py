"""Load a FORMATION file, `data/formations/<name>.yaml` (docs/Tier3_Design/nvoice_parts.md S2.2).

Exact keys at every level (the `common.artefact_gates` pattern: a missing key and an extra one are both refused,
naming the file), typed values, then `common.formation_rules.validate`. In `common/`, beside `artefact_gates`,
so the planner, the checker and the mix may all read it (A009). The file names no instrument (M011).
"""
from fractions import Fraction
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants_formation import FORMATION_SCHEMA, FORMATIONS_DIR, HOME_KINDS_DRAWN
from common.domain_formation import BodySpec, Formation, GapSource, HomeGroup, HomeSource, PartSpec, PresenceSpec
from common.formation_rules import validate

_TOP: frozenset[str] = frozenset({"schema", "name", "why", "parts", "bodies", "home_groups", "eligible",
                                  "presence", "fusion_max_bars", "collision_max_beats"})
_PART: frozenset[str] = frozenset({"name", "body", "function", "band", "label", "home"})
_BODY: frozenset[str] = frozenset({"order", "hand_span", "staves", "staff_of"})


def assert_stem(*, name: str, what: str) -> None:
    """A data-file stem is one path component: `/`, `\\`, `.` and `..` are refused (CLAUDE.md, Coding)."""
    assert isinstance(name, str) and name and not any(c in name for c in "/\\") and name not in (".", ".."), (
        f"{what} {name!r} must be a bare file stem (no '/', '\\', '.' or '..')")
    assert not name.startswith("."), f"{what} {name!r} must not start with '.'"


def _int(raw: object, where: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool), f"{where}: expected an int, got {raw!r}"
    return raw


def _pair(raw: object, where: str) -> tuple[float, float]:
    assert isinstance(raw, list) and len(raw) == 2 and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in raw), f"{where}: expected [low, high], got {raw!r}"
    return float(raw[0]), float(raw[1])


def _home(raw: object, where: str) -> HomeSource:
    d = exact_keys(raw=raw, keys=frozenset({"kind"}), source=where,
                   optional=frozenset({"row", "artefact", "position", "half_width"}))
    return HomeSource(kind=str(d["kind"]), row=str(d.get("row", "")), artefact=str(d.get("artefact", "")),
                      position=None if "position" not in d else _pair(d["position"], where),
                      half_width=None if "half_width" not in d else _int(d["half_width"], where))


def _pace(raw: object, where: str) -> Fraction:
    """A part's `pace: [num, den]`: a positive fraction of a whole note no longer than a crotchet (a pace sets the
    shortest inter-onset; a longer one would strip the beat itself)."""
    assert isinstance(raw, list) and len(raw) == 2 and all(isinstance(x, int) and x > 0 for x in raw), (
        f"{where}: `pace` must be [num, den] of positive integers (a fraction of a whole note), got {raw!r}")
    pace = Fraction(raw[0], raw[1])
    assert pace <= Fraction(1, 4), f"{where}: `pace` {raw!r} is longer than a crotchet; a pace is a floor, not a beat"
    return pace


def _apex_above(raw: object, home: HomeSource, where: str) -> int:
    """A part's `apex_above`: a positive whole number of semitones over its DRAWN home (a home the formation does not
    draw has no centre to measure from)."""
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw > 0, (
        f"{where}: `apex_above` must be a positive whole number of semitones over the part's home, got {raw!r}")
    assert home.kind in HOME_KINDS_DRAWN, (
        f"{where}: `apex_above` measures from a DRAWN home ({sorted(HOME_KINDS_DRAWN)}), but this part's home is "
        f"{home.kind!r}; draw the home or drop the key")
    return raw


def _part(raw: object, where: str) -> PartSpec:
    d = exact_keys(raw=raw, keys=_PART, source=where, optional=frozenset({"pace", "apex_above"}))
    home: HomeSource = _home(d["home"], f"{where} home")
    return PartSpec(name=str(d["name"]), body=str(d["body"]), function=str(d["function"]), band=str(d["band"]),
                    home=home, label=str(d["label"]),
                    pace=None if "pace" not in d else _pace(d["pace"], f"{where} pace"),
                    apex_above=None if "apex_above" not in d else _apex_above(d["apex_above"], home,
                                                                             f"{where} apex_above"))


def _body(name: str, raw: object, where: str) -> BodySpec:
    d = exact_keys(raw=raw, keys=_BODY, source=f"{where} body {name!r}")
    assert isinstance(d["order"], list), f"{where} body {name!r}: `order` is a list of its parts, top to bottom"
    staff_of = exact_keys(raw=d["staff_of"], keys=frozenset(), source=f"{where} staff_of",
                          optional=frozenset(str(p) for p in d["order"]))
    return BodySpec(name=name, order=tuple(str(p) for p in d["order"]),
                    hand_span=None if d["hand_span"] is None else _int(d["hand_span"], f"{where} hand_span"),
                    staves=str(d["staves"]), staff_of=tuple((str(k), _int(v, where)) for k, v in staff_of.items()))


def _group(raw: object, where: str) -> HomeGroup:
    d = exact_keys(raw=raw, keys=frozenset({"members", "max_gap"}), source=where)
    g = exact_keys(raw=d["max_gap"], keys=frozenset({"kind"}), source=f"{where} max_gap",
                   optional=frozenset({"artefact", "semitones"}))
    return HomeGroup(members=tuple(str(m) for m in d["members"]),
                     max_gap=GapSource(kind=str(g["kind"]), artefact=str(g.get("artefact", "")),
                                       semitones=None if "semitones" not in g else _int(g["semitones"], where)))


def _tenure(raw: object, where: str) -> tuple[int, int]:
    """A `tenure: [lo, hi]` bound in whole bars, 2 <= lo <= hi (S4.2: a planned owner turn is never one bar long)."""
    assert isinstance(raw, list) and len(raw) == 2, f"{where}: `tenure` is a [lo, hi] pair of bar counts, got {raw!r}"
    lo, hi = _int(raw[0], where), _int(raw[1], where)
    assert 2 <= lo <= hi, f"{where}: `tenure` {raw!r} must satisfy 2 <= lo <= hi (a planned turn is never one bar)"
    return lo, hi


def _marks(raw: object, where: str) -> tuple[tuple[str, float], ...]:
    """`handoff_marks: {mark: share, ...}` as sorted (mark, share) pairs; the rule checks the marks and shares."""
    assert isinstance(raw, dict), f"{where}: `handoff_marks` is a mapping of mark -> share, got {raw!r}"
    return tuple(sorted((str(k), float(v)) for k, v in raw.items()))


def _trades(raw: object, where: str) -> tuple[tuple[str, str], ...]:
    """`trades: [[part, part], ...]` as (part, part) pairs; the rule checks the parts and their bodies."""
    assert isinstance(raw, list) and all(isinstance(p, list) and len(p) == 2 for p in raw), (
        f"{where}: `trades` is a list of [part, part] pairs, got {raw!r}")
    return tuple((str(a), str(b)) for a, b in raw)


def _register_order(raw: object, where: str) -> tuple[str, ...]:
    """`register_order: [part, ...]`, the parts top to bottom; the rule checks it against the parts and the bodies."""
    assert isinstance(raw, list) and all(isinstance(p, str) for p in raw), (
        f"{where}: `register_order` is a list of part names, top to bottom, got {raw!r}")
    return tuple(raw)


def _close_one_body(raw: object, where: str) -> bool:
    """`close_one_body: true` -- stated only to say so (absent is false), so a formation has one spelling of each."""
    assert raw is True, f"{where}: `close_one_body` is stated only as `true` (omit it for false), got {raw!r}"
    return True


def load_formation(name: str, directory: Path = FORMATIONS_DIR) -> Formation:
    """The formation `<directory>/<name>.yaml`, parsed and validated, or a refusal naming the fix."""
    assert_stem(name=name, what="formation")
    path = directory / f"{name}.yaml"
    assert path.is_file(), f"formation {name!r} not found at {path}; add the file or fix the name"
    d = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)), keys=_TOP,
                   source=str(path), optional=frozenset({"tenure", "handoff_marks", "trades", "close_one_body", "register_order"}))
    assert d["schema"] == FORMATION_SCHEMA and d["name"] == name and str(d["why"]).strip(), (
        f"{path}: `schema: {FORMATION_SCHEMA}`, `name: {name}` and a non-empty `why` are required")
    assert all(isinstance(d[k], list) for k in ("parts", "home_groups", "eligible")) and isinstance(d["bodies"], dict), (
        f"{path}: `parts`, `home_groups` and `eligible` are lists, `bodies` a mapping")
    presence = exact_keys(raw=d["presence"], keys=frozenset({"tacet_causes", "silent_bar_share"}), source=str(path))
    f = Formation(
        name=name, parts=tuple(_part(p, f"{path} part {i}") for i, p in enumerate(d["parts"])),
        bodies=tuple(_body(str(k), v, str(path)) for k, v in d["bodies"].items()),
        home_groups=tuple(_group(g, f"{path} group {i}") for i, g in enumerate(d["home_groups"])),
        eligible=tuple(str(e) for e in d["eligible"]),
        presence=PresenceSpec(tacet_causes=tuple(str(c) for c in presence["tacet_causes"]),
                              silent_bar_share=None if presence["silent_bar_share"] is None
                              else _pair(presence["silent_bar_share"], str(path))),
        fusion_max_bars=_int(d["fusion_max_bars"], str(path)),
        collision_max_beats=_int(d["collision_max_beats"], str(path)),
        tenure=None if "tenure" not in d else _tenure(d["tenure"], str(path)),
        handoff_marks=_marks(d.get("handoff_marks", {}), str(path)),
        trades=_trades(d.get("trades", []), str(path)),
        register_order=_register_order(d.get("register_order", []), str(path)),
        close_one_body="close_one_body" in d and _close_one_body(d["close_one_body"], str(path)))
    validate(f=f, where=str(path))
    return f
