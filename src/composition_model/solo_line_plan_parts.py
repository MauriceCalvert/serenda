"""The parts of a model file, read defensively into the plan's typed pieces.

A model file (`data/models/<dir>/<model>.yaml`, contract in that directory's `_readme.md`) is external
data: every value read here is checked for type and shape, and a malformed one throws naming the file
and the field. Nothing is defaulted -- a missing field is a broken promotion, fixed at the mine
(cello_prelude.md ruling R7), never here. `solo_line_plan` assembles these parts into a `ModelPlan`.
"""
from __future__ import annotations

import re

from common.constants import KEY_PC, PIECE_VALID_METRE_DENOMINATORS
from common.domain import PlanApex, PlanBars, PlanClose, PlanDevice, PlanPedal, PlanPhase
from theory.root_motion import LINK_CLASSES

_PITCH = re.compile(r"^([A-G][#b]?)(-?[0-9])$")
_KEY = re.compile(r"^([A-G][#b]?) (major|minor)$")
_METRE = re.compile(r"^([0-9]+)/([0-9]+)$")
_AT_BAR = re.compile(r"^([0-9]+):[0-9]+$")
_POSITION = re.compile(r"^([0-9]+)\.([0-9]+):[A-G][#b]?$")
_DOWNBEAT = 1
_HARMONY = {"pedal": True, "static": False}
_PITCH_CLASSES = 12
_MIDI_OCTAVE_OFFSET = 1          # MIDI numbers octaves from -1: C4 = (4 + 1) * 12 = 60


def need(node: object, key: str, kind: type, where: str) -> object:
    """`node[key]`, asserted to be a `kind` (a bool is never an int here)."""
    assert isinstance(node, dict) and key in node, f"{where}: no `{key}`"
    value = node[key]
    assert isinstance(value, kind) and not (kind is int and isinstance(value, bool)), (
        f"{where}: `{key}` must be {kind.__name__}, got {value!r}")
    return value


def rows(model: dict, block: str, where: str) -> list[dict]:
    """The `rows` list of a model block: a non-empty list of mappings."""
    found = need(need(model, block, dict, where), "rows", list, f"{where} {block}")
    assert found and all(isinstance(r, dict) for r in found), f"{where}: `{block}.rows` is empty or malformed"
    return found


def midi(name: str, where: str) -> int:
    """A scientific pitch name (`G2`, `A#3`) as MIDI."""
    match = _PITCH.match(name) if isinstance(name, str) else None
    assert match and match.group(1) in KEY_PC, f"{where}: {name!r} is not a pitch name like G2"
    return KEY_PC[match.group(1)] + (int(match.group(2)) + _MIDI_OCTAVE_OFFSET) * _PITCH_CLASSES


def tonic(home_key: str, where: str) -> tuple[int, str]:
    """A model's `home_key` (`G major`) as (tonic pitch class, mode)."""
    match = _KEY.match(home_key) if isinstance(home_key, str) else None
    assert match and match.group(1) in KEY_PC, f"{where}: home_key {home_key!r} is not like 'G major'"
    return KEY_PC[match.group(1)], match.group(2)


def metre(text: str, where: str) -> tuple[int, int]:
    """A model's `metre` (`3/4`) as a composing metre. A numerator of 1 is an anacrusis marker."""
    match = _METRE.match(text) if isinstance(text, str) else None
    assert match, f"{where}: metre {text!r} is not like 3/4"
    numerator, denominator = int(match.group(1)), int(match.group(2))
    assert numerator > 1 and denominator in PIECE_VALID_METRE_DENOMINATORS, (
        f"{where}: metre {text!r} is not a composing metre")
    return numerator, denominator


def arch(model: dict, where: str) -> tuple[PlanBars, ...]:
    return tuple(
        PlanBars(name=need(r, "type", str, where), first_bar=need(r, "first_bar", int, where),
                 last_bar=need(r, "last_bar", int, where))
        for r in rows(model, "arch", where))


def phases(model: dict, where: str) -> tuple[PlanPhase, ...]:
    return tuple(
        PlanPhase(name=need(r, "name", str, where), first_bar=need(r, "first_bar", int, where),
                  last_bar=need(r, "last_bar", int, where),
                  arch=tuple(str(a) for a in need(r, "arch", list, where)))
        for r in rows(model, "phases", where))


def pedals(model: dict, transpose: int, where: str) -> tuple[PlanPedal, ...]:
    out: list[PlanPedal] = []
    for r in rows(model, "pedals", where):
        harmony = need(r, "harmony", str, where)
        assert harmony in _HARMONY, f"{where}: pedal harmony {harmony!r} is not one of {sorted(_HARMONY)}"
        model_midi = midi(need(r, "pitch", str, where), where)
        out.append(PlanPedal(
            degree=need(r, "degree", str, where),
            pitch_class=(model_midi + transpose) % _PITCH_CLASSES,  # lawcheck: L028 pitch-class fold
            model_midi=model_midi, first_bar=need(r, "first_bar", int, where),
            last_bar=need(r, "last_bar", int, where), changes_harmony=_HARMONY[harmony],
            block=need(r, "block", bool, where), holds_apex=need(r, "holds_apex", bool, where)))
    return tuple(out)


def block(model: dict, found: tuple[PlanPedal, ...], where: str) -> tuple[int, str]:
    """The dominant block's index in the pedal rows, and which end of the tile its pedal occupies."""
    spec = need(need(model, "pedals", dict, where), "dominant_block", dict, where)
    run = need(spec, "run", int, where)
    assert 0 <= run < len(found), f"{where}: dominant_block.run {run} is not a pedal row"
    row = found[run]
    assert (row.model_midi, row.first_bar, row.last_bar) == (
        midi(need(spec, "pitch", str, where), where), need(spec, "first_bar", int, where),
        need(spec, "last_bar", int, where)), f"{where}: dominant_block disagrees with pedal row {run}"
    return run, need(spec, "occupies_tile", str, where)


def apex(model: dict, where: str) -> PlanApex:
    """The model's apex BARS and its climb. Its pitch is not read: a plan names where the apex sounds,
    and the pitch is that bar's chord's, inside the slice's top band (`solo_line_windows.apex_seat`)."""
    top = need(model, "apex", dict, where)
    climb = need(model, "climb", dict, where)
    return PlanApex(
        bars=tuple(need(top, "bars", list, where)),
        climb=need(climb, "method", str, where), climb_start_bar=need(climb, "start_bar", int, where),
        climb_semitones=need(climb, "gain_semitones", int, where),
        climb_bars=need(climb, "bars_to_apex", int, where))


def devices(model: dict, where: str) -> tuple[PlanDevice, ...]:
    """The model's hand chains and period-2 runs, in bar order (cello_prelude.md S8.11), each chain with
    the class of its bass (S8.13). A model may have none of either (1007 has no chain), so an empty row
    list is legal here."""
    chains = need(need(need(model, "chains", dict, where), "hand", dict, where), "rows", list, where)
    runs = need(need(model, "sequences", dict, where), "rows", list, where)
    found = [_device(kind="chain", classes=(need(r, "class", str, where),), row=r, where=where,
                     bass=need(r, "bass", str, where)) for r in chains]
    found += [_device(kind="sequence", classes=tuple(need(r, "classes", str, where).split("+")), row=r,
                      where=where, bass=None) for r in runs]
    return tuple(sorted(found, key=lambda d: (d.first_bar, d.last_bar)))


def _device(*, kind: str, classes: tuple[str, ...], row: dict, where: str, bass: str | None) -> PlanDevice:
    assert all(c in LINK_CLASSES for c in classes), (
        f"{where}: {kind} classes {classes} are not all root-motion classes {LINK_CLASSES}")
    positions: list[int] = []
    for token in need(row, "roots", str, where).split():
        match = _POSITION.match(token)
        assert match, f"{where}: device chord {token!r} is not like '9.1:B'"
        assert int(match.group(2)) == _DOWNBEAT, (
            f"{where}: the device chord {token} falls off the downbeat; the walk holds one chord per bar "
            f"(S8.11), so an in-bar device needs the beat-3 clock (S3c) first")
        positions.append(int(match.group(1)))
    assert len(positions) == need(row, "chords", int, where), (
        f"{where}: a {kind} of {row['chords']} chords lists {len(positions)} positions")
    return PlanDevice(kind=kind, classes=classes, first_bar=need(row, "first_bar", int, where),
                      last_bar=need(row, "last_bar", int, where), positions=tuple(positions), bass=bass)


def close(model: dict, where: str) -> PlanClose:
    window = need(model, "close", dict, where)
    final = need(window, "final_chord", dict, where)
    at = _AT_BAR.match(need(final, "at", str, where))
    assert at, f"{where}: final_chord.at must be like '42:1'"
    return PlanClose(
        first_bar=need(window, "first_bar", int, where), last_bar=need(window, "last_bar", int, where),
        final_bar=int(at.group(1)),
        final_intervals=tuple(need(final, "intervals_from_lowest", list, where)))
