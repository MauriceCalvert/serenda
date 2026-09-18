"""The model preludes under `data/models/cello_prelude/` are PROMOTIONS, and this is the gate.

Ruling R7 (`docs/Tier3_Design/cello_prelude.md` S9): every number distilled out of
`data/mined/cello_preludes/` at build stage S0 ships with a test proving it reproduces its mined
source. A model file therefore states, beside every field, the mined file and key path it was
copied from; this module re-reads each path and fails if the two disagree. A stale promotion --
the mine re-run, the model not -- is then a red test rather than a piece composed on numbers
nobody measured.

Three kinds of claim are checked, and the model file says which is which:

- `sources:` -- field equals the value at `<alias>#<dotted path>` in the mined file. The alias is
  a key of the model's own `mined:` map, so a model cannot cite a file it does not declare.
- `derived:` -- field equals a named rule computed from OTHER fields of the same model, each of
  them itself sourced (`home_mode` from `home_key`, the tile end from the block's seam landings).
  Every rule is implemented below; an unknown rule name is a failure, never a skip.
- `row_source:` + `row_fields:` -- a row list is element-for-element the mined list, each field
  read at its own path inside one mined element.

The structural claims the sources cannot make are checked separately: the phases, the coarse
arch types and the key regions must each TILE the piece exactly (no overlap, no gap, first bar 1,
last bar the mined bar count), the positions must be the piece's own fractions, and the model set
must be exactly the two major models R5 admits -- no BWV 1008 model until a major piece has
passed the operator's ear.

The rejects at the end are the falsifiers: a model whose phases overlap, one whose phases leave a
gap, one whose bar count disagrees with the mined movement, one whose sourced value has drifted,
one citing a path that does not exist, and one whose derived field is wrong. Each is a mutation of
a real model, so the fixtures cannot rot into something the checks would pass for another reason.
"""
from __future__ import annotations

import copy
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

import pytest
import yaml

_ROOT = Path(__file__).resolve().parents[2]
_MODELS = _ROOT / "data" / "models" / "cello_prelude"
_MODEL_NAMES: tuple[str, ...] = ("bwv1007", "bwv1009")
_POSITION_TOLERANCE = 0.001   # the mined fractions are rounded to three decimals


# ---- reading -----------------------------------------------------------------

def _load_yaml(path: Path) -> dict[str, Any]:
    """A mapping, or a message naming the file that is not one."""
    assert path.is_file(), f"missing {path}"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{path}: top level must be a mapping, got {type(doc).__name__}"
    return doc


def _model(name: str) -> dict[str, Any]:
    doc = _load_yaml(_MODELS / f"{name}.yaml")
    assert doc.get("model") == name, f"{name}.yaml: `model` is {doc.get('model')!r}, not {name!r}"
    for key in ("mined", "identity", "arch", "phases", "key_itinerary", "apex", "pedals",
                "climb", "chains", "close", "figure"):
        assert key in doc, f"{name}.yaml: no `{key}` block"
    return doc


def _mined_docs(model: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The mined files the model declares, by alias."""
    aliases = model["mined"]
    assert isinstance(aliases, dict) and aliases, "`mined` must be a non-empty alias -> path map"
    return {alias: _load_yaml(_ROOT / rel) for alias, rel in aliases.items()}


def _walk_path(node: Any, segments: list[str], where: str) -> Any:
    """Descend a parsed document: a list takes an index, a mapping takes a key."""
    for seg in segments:
        if isinstance(node, list):
            assert seg.lstrip("-").isdigit(), f"{where}: '{seg}' is not a list index"
            index = int(seg)
            assert -len(node) <= index < len(node), \
                f"{where}: index {index} outside a list of {len(node)}"
            node = node[index]
            continue
        assert isinstance(node, dict), \
            f"{where}: cannot descend into {type(node).__name__} at '{seg}'"
        assert seg in node, f"{where}: no key '{seg}' (keys here: {sorted(map(str, node))[:8]})"
        node = node[seg]
    return node


def _mined_value(docs: dict[str, dict[str, Any]], spec: str, where: str) -> Any:
    """Resolve `<alias>#<dotted path>` against the declared mined files."""
    assert isinstance(spec, str) and "#" in spec, \
        f"{where}: source {spec!r} must read '<alias>#<dotted path>'"
    alias, _, dotted = spec.partition("#")
    assert alias in docs, f"{where}: '{alias}' is not one of the declared files {sorted(docs)}"
    assert dotted, f"{where}: source {spec!r} carries no path"
    return _walk_path(docs[alias], dotted.split("."), f"{where} -> {spec}")


# ---- the derived rules -------------------------------------------------------

def _bwv_number_of_part_key(model: dict[str, Any], block: dict[str, Any]) -> str:
    words = str(model["identity"]["mined_part"]).split()
    assert len(words) == 2 and words[0] == "BWV", \
        f"mined_part {model['identity']['mined_part']!r} must read 'BWV <number>'"
    return words[1]


def _mode_word_of_key(model: dict[str, Any], block: dict[str, Any]) -> str:
    words = str(block["home_key"]).split()
    assert len(words) == 2, f"home_key {block['home_key']!r} must read '<tonic> <mode>'"
    return words[1]


def _unit_name_from_bars_and_metre(model: dict[str, Any], block: dict[str, Any]) -> str:
    unit = Fraction(str(block["unit_bars"]))
    # The metre is read as two numbers, never as a fraction: Fraction('4/4') is 1.
    beats = str(model["identity"]["metre"]).split("/")[0]
    assert beats.isdigit(), f"metre {model['identity']['metre']!r} must read '<beats>/<value>'"
    if unit == Fraction(1, int(beats)):
        return "beat"
    assert unit == Fraction(1, 2), f"unit_bars {unit} is neither a beat nor half a bar"
    return "half_bar"


def _tile_end_from_seam_landing(model: dict[str, Any], block: dict[str, Any]) -> str:
    seams = block["seams"]
    high, low = seams["landing_is_highest"], seams["landing_is_lowest"]
    assert high != low, f"seam landings tie at {high}: which end the pedal occupies is undecided"
    return "end" if high > low else "start"


def _arch_types_overlapping(model: dict[str, Any], row: dict[str, Any]) -> list[str]:
    spans = model["arch"]["rows"]
    return [s["type"] for s in spans
            if s["first_bar"] <= row["last_bar"] and row["first_bar"] <= s["last_bar"]]


def _apex_bar_inside_span(model: dict[str, Any], row: dict[str, Any]) -> bool:
    return any(row["first_bar"] <= bar <= row["last_bar"] for bar in model["apex"]["bars"])


_BLOCK_RULES: dict[str, Callable[[dict[str, Any], dict[str, Any]], Any]] = {
    "bwv_number_of_part_key": _bwv_number_of_part_key,
    "mode_word_of_key": _mode_word_of_key,
    "unit_name_from_bars_and_metre": _unit_name_from_bars_and_metre,
    "tile_end_from_seam_landing": _tile_end_from_seam_landing,
}
_ROW_RULES: dict[str, Callable[[dict[str, Any], dict[str, Any]], Any]] = {
    "arch_types_overlapping": _arch_types_overlapping,
    "apex_bar_inside_span": _apex_bar_inside_span,
}


# ---- the checks the fixtures also run ----------------------------------------

def _mappings(node: Any, where: str) -> list[tuple[str, dict[str, Any]]]:
    """Every mapping in the document, with a dotted trail for the message."""
    found: list[tuple[str, dict[str, Any]]] = []
    if isinstance(node, dict):
        found.append((where, node))
        for key, value in node.items():
            found.extend(_mappings(value, f"{where}.{key}" if where else str(key)))
    if isinstance(node, list):
        for i, value in enumerate(node):
            found.extend(_mappings(value, f"{where}.{i}"))
    return found


def _assert_sourced_values(model: dict[str, Any], docs: dict[str, dict[str, Any]]) -> int:
    """Every `sources:`/`derived:`/row claim in the model, against the mined files."""
    checked = 0
    for where, block in _mappings(model, ""):
        assert "source" not in block or where == "arch", \
            f"{where}: `source` is only the arch block's key -- did you mean `sources`?"
        assert "rows" not in block or {"row_source", "source"} & set(block), \
            f"{where}: rows checked by neither a row_source nor a source"
        assert "row_fields" not in block or "rows" in block, f"{where}: row_fields without rows"
        checked += _check_sources(model, docs, block, where)
        checked += _check_derived(model, block, where)
        checked += _check_rows(model, docs, block, where)
    return checked


def _check_sources(model: dict[str, Any], docs: dict[str, dict[str, Any]],
                   block: dict[str, Any], where: str) -> int:
    sources = block.get("sources", {})
    assert isinstance(sources, dict), f"{where}.sources must be a field -> source map"
    for field, spec in sources.items():
        expected = _mined_value(docs, spec, f"{where}.sources.{field}")
        got = _walk_path(block, str(field).split("."), f"{where}.{field}")
        assert got == expected, f"{where}.{field} = {got!r}, but {spec} = {expected!r}"
    return len(sources)


def _check_derived(model: dict[str, Any], block: dict[str, Any], where: str) -> int:
    derived = block.get("derived", {})
    assert isinstance(derived, dict), f"{where}.derived must be a field -> rule map"
    for field, rule in derived.items():
        assert rule in _BLOCK_RULES, f"{where}.derived.{field}: unknown rule {rule!r}"
        expected = _BLOCK_RULES[rule](model, block)
        assert block[field] == expected, \
            f"{where}.{field} = {block[field]!r}, but {rule} gives {expected!r}"
    return len(derived)


def _check_rows(model: dict[str, Any], docs: dict[str, dict[str, Any]],
                block: dict[str, Any], where: str) -> int:
    if "row_source" not in block:
        return 0
    mined_rows = _mined_value(docs, block["row_source"], f"{where}.row_source")
    rows, fields = block["rows"], block["row_fields"]
    assert isinstance(mined_rows, list), f"{where}.row_source does not address a list"
    assert len(rows) == len(mined_rows), \
        f"{where}: {len(rows)} rows against {len(mined_rows)} in {block['row_source']}"
    checked = 0
    for i, (row, mined_row) in enumerate(zip(rows, mined_rows)):
        for field, dotted in fields.items():
            expected = _walk_path(mined_row, str(dotted).split("."), f"{where}.{i}.{field}")
            assert row[field] == expected, \
                f"{where}.rows.{i}.{field} = {row[field]!r}, but mined {dotted} = {expected!r}"
            checked += 1
        for field, rule in block.get("row_derived", {}).items():
            assert rule in _ROW_RULES, f"{where}.row_derived.{field}: unknown rule {rule!r}"
            expected = _ROW_RULES[rule](model, row)
            assert row[field] == expected, \
                f"{where}.rows.{i}.{field} = {row[field]!r}, but {rule} gives {expected!r}"
            checked += 1
    return checked


def _assert_tiling(rows: list[dict[str, Any]], bars: int, where: str) -> None:
    """The spans must cover bars 1..bars once each: no overlap, no gap, no run past the end."""
    assert rows, f"{where}: no spans"
    expected_first = 1
    for i, row in enumerate(rows):
        first, last = row["first_bar"], row["last_bar"]
        assert first <= last, f"{where}.{i}: bars {first}-{last} run backwards"
        assert first == expected_first, (
            f"{where}.{i}: starts at bar {first}, but bar {expected_first} is where the previous "
            f"span ended -- {'an overlap' if first < expected_first else 'a gap'}")
        expected_first = last + 1
    assert expected_first - 1 == bars, \
        f"{where}: the spans end at bar {expected_first - 1}, the piece has {bars}"


def _parse_span(text: str, where: str) -> tuple[int, int]:
    """'16-36' or '42' as the mined phase_types map writes them."""
    parts = str(text).split("-")
    assert 1 <= len(parts) <= 2 and all(p.isdigit() for p in parts), \
        f"{where}: {text!r} is not a bar span"
    return int(parts[0]), int(parts[-1])


def _assert_arch_against_mined(model: dict[str, Any], docs: dict[str, dict[str, Any]]) -> None:
    """The coarse types are exactly the mined `phase_types` map, re-sorted into bar order."""
    mined = _mined_value(docs, model["arch"]["source"], "arch.source")
    assert isinstance(mined, dict), "arch.source does not address a phase_types map"
    expected = sorted((_parse_span(span, f"arch.source.{kind}") + (kind,))
                      for kind, spans in mined.items() for span in spans)
    got = sorted((r["first_bar"], r["last_bar"], r["type"]) for r in model["arch"]["rows"])
    assert got == expected, f"arch rows {got} against mined {expected}"


def _assert_positions(model: dict[str, Any]) -> None:
    """Every `at` is the span's own fraction of the piece, so a copied row cannot hide here."""
    bars = model["identity"]["bars"]
    for block in ("phases", "key_itinerary", "close"):
        for i, row in enumerate(model[block]["rows"]):
            first = row.get("first_bar", row.get("bar"))
            assert abs(row["at"] - (first - 1) / bars) < _POSITION_TOLERANCE, \
                f"{block}.rows.{i}: at {row['at']} is not bar {first} of {bars}"


def _assert_internal_agreement(model: dict[str, Any]) -> None:
    """The cross-references inside one model: the block's run, the close window, the apex bars."""
    bars = model["identity"]["bars"]
    block = model["pedals"]["dominant_block"]
    run = model["pedals"]["rows"][block["run"]]
    assert (run["pitch"], run["first_bar"], run["last_bar"]) == \
        (block["pitch"], block["first_bar"], block["last_bar"]), \
        f"dominant_block.run {block['run']} addresses {run['pitch']} {run['first_bar']}-{run['last_bar']}"
    assert run["block"] is True, "the dominant block's run is not marked block: true"
    assert block["apex_bars_inside"], "the dominant block holds no apex bar"
    close = model["close"]
    assert close["last_bar"] == bars, f"the close ends at {close['last_bar']}, not at bar {bars}"
    assert close["last_bar"] - close["first_bar"] + 1 == close["window_bars"], \
        "the close window does not span the bars its rows cover"
    for bar in model["apex"]["bars"]:
        assert 1 <= bar <= bars, f"apex bar {bar} is outside 1-{bars}"


def _verify_model_file(name: str) -> int:
    """Everything above, for one model. The fixtures below call it on mutated copies."""
    model = _model(name)
    return _verify_model(model)


def _verify_model(model: dict[str, Any]) -> int:
    docs = _mined_docs(model)
    checked = _assert_sourced_values(model, docs)
    _assert_arch_against_mined(model, docs)
    bars = model["identity"]["bars"]
    _assert_tiling(model["arch"]["rows"], bars, "arch.rows")
    _assert_tiling(model["phases"]["rows"], bars, "phases.rows")
    _assert_tiling(model["key_itinerary"]["rows"], bars, "key_itinerary.rows")
    _assert_positions(model)
    _assert_internal_agreement(model)
    return checked


# ---- the models -------------------------------------------------------------

@pytest.mark.parametrize("name", _MODEL_NAMES)
def check_every_promoted_value_reproduces_its_mined_source(name: str) -> None:
    """R7: each model's sourced, derived and row values against `data/mined/cello_preludes/`."""
    assert _verify_model_file(name) > 100, f"{name}: too few claims checked to mean anything"


@pytest.mark.parametrize("name", _MODEL_NAMES)
def check_the_model_identifies_a_real_mined_movement(name: str) -> None:
    """The part key is a key of the mined `parts`, and the movement id agrees with the slice."""
    model = _model(name)
    docs = _mined_docs(model)
    part = model["identity"]["mined_part"]
    assert part in docs["arc"]["parts"], f"{part} is not a part of arc.yaml"
    assert docs["arc"]["meta"]["movement_ids"][part] == model["identity"]["movement"]
    assert docs["chains"]["parts"][part]["final_home_return_bar"] == \
        model["key_itinerary"]["final_home_return_bar"], \
        "arc and chains disagree on the final home return; the model cannot carry both"


def check_only_the_two_major_models_are_promoted() -> None:
    """R5: 1007 and 1009 only. A BWV 1008 model would borrow its figures from the majors."""
    assert sorted(p.stem for p in _MODELS.glob("*.yaml")) == sorted(_MODEL_NAMES)
    assert (_MODELS / "_readme.md").is_file(), "the model directory must say what it holds"


# ---- rejects ----------------------------------------------------------------

def _mutated(name: str) -> dict[str, Any]:
    return copy.deepcopy(_model(name))


def check_overlapping_phases_are_refused() -> None:
    """REJECT: a phase reaching back over the one before it. Two phases would plan bar 9 twice."""
    model = _mutated("bwv1007")
    model["phases"]["rows"][1]["first_bar"] = 5
    with pytest.raises(AssertionError, match="an overlap"):
        _assert_tiling(model["phases"]["rows"], model["identity"]["bars"], "phases.rows")


def check_a_gap_between_phases_is_refused() -> None:
    """REJECT: bar 6 belonging to no phase -- a bar the plan layer would never reach."""
    model = _mutated("bwv1007")
    model["phases"]["rows"][1]["first_bar"] = 7
    with pytest.raises(AssertionError, match="a gap"):
        _assert_tiling(model["phases"]["rows"], model["identity"]["bars"], "phases.rows")


def check_phases_running_past_the_last_bar_are_refused() -> None:
    """REJECT: the spans tile cleanly but stop short of the mined bar count."""
    model = _mutated("bwv1009")
    model["phases"]["rows"][-1]["last_bar"] = 87
    with pytest.raises(AssertionError, match="the piece has 88"):
        _assert_tiling(model["phases"]["rows"], model["identity"]["bars"], "phases.rows")


def check_a_bar_count_disagreeing_with_the_mined_movement_is_refused() -> None:
    """REJECT: 1009 promoted as 87 bars. Every proportion in the model would be a bar out."""
    model = _mutated("bwv1009")
    model["identity"]["bars"] = 87
    with pytest.raises(AssertionError, match=r"identity\.bars = 87"):
        _verify_model(model)


def check_a_drifted_sourced_value_is_refused() -> None:
    """REJECT: the pedal block re-dated by hand instead of re-promoted from the mine."""
    model = _mutated("bwv1007")
    model["pedals"]["dominant_block"]["first_bar"] = 36
    with pytest.raises(AssertionError, match=r"dominant_block\.first_bar = 36"):
        _verify_model(model)


def check_a_source_path_that_does_not_exist_is_refused() -> None:
    """REJECT: a path into a file that no longer carries it -- the stale-mine case R7 is for."""
    model = _mutated("bwv1007")
    model["identity"]["sources"]["bars"] = "arc#parts.BWV 1007.bar_count"
    with pytest.raises(AssertionError, match="no key 'bar_count'"):
        _verify_model(model)


def check_an_undeclared_mined_file_is_refused() -> None:
    """REJECT: citing a file the model's own `mined:` map does not declare."""
    model = _mutated("bwv1009")
    model["identity"]["sources"]["bars"] = "register#preludes.BWV 1009.bars"
    with pytest.raises(AssertionError, match="not one of the declared files"):
        _verify_model(model)


def check_a_wrong_derived_field_is_refused() -> None:
    """REJECT: the tile end flipped. It decides which way every seam over the pedal leaps."""
    model = _mutated("bwv1009")
    model["pedals"]["dominant_block"]["occupies_tile"] = "end"
    with pytest.raises(AssertionError, match="tile_end_from_seam_landing gives 'start'"):
        _verify_model(model)


def check_a_row_copied_from_the_wrong_phase_is_refused() -> None:
    """REJECT: a phase row whose name no longer matches the mined phase at its index."""
    model = _mutated("bwv1009")
    model["phases"]["rows"][6]["name"] = "home_spin"
    with pytest.raises(AssertionError, match=r"phases\.rows\.6\.name"):
        _verify_model(model)


def check_a_mistyped_source_key_is_refused() -> None:
    """REJECT: `source:` where `sources:` was meant -- the whole block would go unchecked."""
    model = _mutated("bwv1007")
    model["climb"]["source"] = model["climb"].pop("sources")
    with pytest.raises(AssertionError, match="did you mean `sources`"):
        _verify_model(model)
