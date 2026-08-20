"""weight.yaml loading + validation, and the per-metre template index
(cadence_redesign.md sec 7.1).

Defensive parse of the realisation-WEIGHT table into the frozen `WeightModel`
(assume the YAML is faulty), including the sec 6.3 loader guard that no interior
slot may offer a full/grand weight. `templates_for_metre` reads templates.yaml to
tell the draw which shapes exist for a metre. Split out of `cadence_grammar` for
M008; the public names are re-exported from `cadence.cadence_grammar`.
"""

from pathlib import Path

import yaml

from cadence.cadence_grammar_model import WeightGesture, WeightModel
from common.constants import (
    CADENCE_INTERIOR_WEIGHTS,
    CADENCE_SLOT_FINAL,
    CADENCE_SLOTS,
    CADENCE_WEIGHTS,
)

_WEIGHT_CACHE: dict[str, WeightModel] = {}
_METRES_CACHE: dict[str, dict[str, frozenset[str]]] = {}


def templates_for_metre(templates_path: Path, metre: tuple[int, int]) -> frozenset[str]:
    """The template names that define a variant for this metre. The family draw is
    metre-AWARE (like the old policy's realise): a close whose template has no entry
    for the metre is not drawn, so e.g. the grand flourish is simply skipped in a
    metre that has no grande variant, never stamped into a load failure."""
    key: str = str(templates_path)
    if key not in _METRES_CACHE:
        assert templates_path.exists(), f"Cadence templates not found: {templates_path}"
        with templates_path.open(encoding="ascii") as fh:
            data: object = yaml.safe_load(fh)
        assert isinstance(data, dict), f"Cadence templates {templates_path}: top level must be a mapping"
        out: dict[str, frozenset[str]] = {}
        for name, entry in data.items():
            assert isinstance(entry, dict), (
                f"Cadence templates {templates_path}: {name!r} must map metre -> spec"
            )
            out[str(name)] = frozenset(str(m) for m in entry)
        _METRES_CACHE[key] = out
    metre_key: str = f"{metre[0]}/{metre[1]}"
    return frozenset(
        name for name, metres in _METRES_CACHE[key].items() if metre_key in metres
    )


def load_weight_model(path: Path) -> WeightModel:
    """Load and validate the weight model, caching by path."""
    key: str = str(path)
    if key in _WEIGHT_CACHE:
        return _WEIGHT_CACHE[key]

    assert path.exists(), f"Weight table not found: {path}"
    with path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Weight table {path}: top level must be a mapping"
    for required in ("order", "gesture", "by_slot"):
        assert required in data, f"Weight table {path}: missing top-level key {required!r}"

    order: tuple[str, ...] = tuple(str(w) for w in data["order"])
    assert frozenset(order) == CADENCE_WEIGHTS, (
        f"Weight table {path}: order {list(order)} must be exactly {sorted(CADENCE_WEIGHTS)}"
    )
    gesture: dict[str, WeightGesture] = _parse_gesture(data["gesture"], order, path)
    by_slot: dict[str, tuple[str, ...]] = _parse_by_slot(data["by_slot"], order, path)

    model: WeightModel = WeightModel(order=order, gesture=gesture, by_slot=by_slot)
    _WEIGHT_CACHE[key] = model
    return model


def _parse_gesture(raw: object, order: tuple[str, ...], path: Path) -> dict[str, WeightGesture]:
    assert isinstance(raw, dict), f"Weight table {path}: gesture must be a mapping"
    out: dict[str, WeightGesture] = {}
    for w in order:
        assert w in raw, f"Weight table {path}: gesture missing weight {w!r}"
        g: object = raw[w]
        assert isinstance(g, dict) and "max_bars" in g, (
            f"Weight table {path}: gesture {w!r} needs max_bars"
        )
        out[w] = WeightGesture(
            max_bars=int(g["max_bars"]),
            suspension=bool(g.get("suspension", False)),
            trill=bool(g.get("trill", False)),
            hemiola=bool(g.get("hemiola", False)),
            downbeat_landing=bool(g.get("downbeat_landing", False)),
        )
    return out


def _parse_by_slot(raw: object, order: tuple[str, ...], path: Path) -> dict[str, tuple[str, ...]]:
    assert isinstance(raw, dict), f"Weight table {path}: by_slot must be a mapping"
    out: dict[str, tuple[str, ...]] = {}
    for slot, weights in raw.items():
        assert slot in CADENCE_SLOTS, (
            f"Weight table {path}: unknown slot {slot!r}; known: {sorted(CADENCE_SLOTS)}"
        )
        seq: tuple[str, ...] = tuple(str(w) for w in weights)
        assert seq, f"Weight table {path}: slot {slot!r} has no weights"
        for w in seq:
            assert w in order, f"Weight table {path}: slot {slot!r} unknown weight {w!r}"
        # The mechanical D017 cap (sec 6.3): every INTERIOR slot omits full/grand, so
        # a ceremonial close is unreachable at a joint by construction. An interior
        # row that offers a non-interior weight is a load-time assertion, not a silent
        # pass (sec 7.1).
        if slot != CADENCE_SLOT_FINAL:
            offenders: frozenset[str] = frozenset(seq) - CADENCE_INTERIOR_WEIGHTS
            assert not offenders, (
                f"Weight table {path}: interior slot {slot!r} offers {sorted(offenders)}, "
                f"but D017 caps every interior at {sorted(CADENCE_INTERIOR_WEIGHTS)} "
                f"(cadence_redesign.md sec 6.3): no interior may draw a full/grand stop"
            )
        out[str(slot)] = seq
    assert CADENCE_SLOT_FINAL in out, (
        f"Weight table {path}: the {CADENCE_SLOT_FINAL!r} slot must declare its weights"
    )
    return out
