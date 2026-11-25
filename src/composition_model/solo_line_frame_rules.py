# Degree convention: 1-based (tonic=1, leading tone=7)

"""LOAD a slice's frame rules: its `frame.yaml` and `passages.yaml` as one `FrameRules`
(`docs/Tier3_Design/violin_prelude.md` S11.2, S11.4, S11.7; `cello_prelude_passage.md` S5.4, S7.0).

Both files are authored, and every value in them is a RECORD held to its provenance before a value is read
(`solo_line_frame_records.checked`: witnesses from two pieces or a door tagged with its ruling, every ruling
quoted, no band anywhere). This module then reads the values into types and holds each to what the code
implements: the sections' named lengths, anchors and pedals resolve to their records, a degree is a numeral,
the pin criteria are the ones the placement ranks by, and exactly one section is the walk's `close`. The
records each slice MUST state, because a silence there would pick a coordinate or a voicing for it (L031), are
held to the values the engine implements: the dominant coordinate (`dominant`, G4:
`solo_line_frame_keys.DOMINANTS`), the other rank (`other`, G7: `solo_line_frame_walk.OTHERS`), the fall's
voicing (`fall`) and its `spacing` above the bass (G5: whole semitones, at least one), and where the
departure's free bass enters (`departure_bass: {near, member}`, G8: semitones above T, and a member rule of
`solo_line_frame_walk.MEMBERS`). The head POOL is per metre (G3, `solo_line_passage_rules.by_metre`). A file
that disagrees refuses, naming the fix (L021). Every section STATES its `timing` (the timings it sounds in),
`applied` (whether its falling fifths may become applied dominants), `anchor` (its first bar's degree, or
`none`) and `lands` (its LAST bar's degree, or `none`, resolved through `anchors` as `anchor` is): a silence
there would decide the form (L031), so omission refuses, and a section one bar long in some draw may not fix
that bar to two different degrees. The keys a section may leave out (`opens`, `keeps`, `pedal`, `passage`,
`bass`, `gesture`) are absent where it sounds no such thing, and `FrameSection` holds them consistent. The KEY
REGIONS a section may open are the frame's `keys` records by name: `home` one record mapping each mode to its
itinerary label, every other key one record per mode. The MIDDLE pool (`pools.middle`, per mode, drawn after the
head) names in each option the optional sections a draw keeps; a slice stating none draws one empty option in
each mode, so every section sounds (G11). The LENGTHS pool (`pools.lengths`, drawn after the middle,
`violin_prelude.md` S13.10) lists each pooled length record's bar counts; a slice stating none keeps every
section's one value. `pedal_holds` is MANDATORY: one walk-hold rule per `pedals` record, every
pedal named and no other key (L031), each one of `solo_line_frame_keys.PEDAL_HOLDS` (`cello_prelude_passage.md`
S12). The SURFACE half of `passages.yaml` -- the grain, the
figures, the re-fits, the head, the summit and the last bar -- is `solo_line_passage_rules.surface_rules`,
held to the frame's metres.
"""
from __future__ import annotations

from functools import lru_cache

from common.domain_frame import MODES
from common.domain_frame_rules import HOME, FramePedal, FrameRules, FrameSection, PassageRules
from composition_model.solo_line_frame_keys import DOMINANTS, PEDAL_HOLDS
from composition_model.solo_line_frame_pins import PIN_CRITERIA
from composition_model.solo_line_frame_records import at, checked, value_of
from composition_model.solo_line_frame_walk import FALLS, MEMBERS, OTHERS
from composition_model.solo_line_passage_rules import by_metre, surface_rules
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk_anchors import CLOSE_ARCH, NUMERALS

_FRAME, _PASSAGES = "frame.yaml", "passages.yaml"
_HEAD = "head"                     # a section whose bars are the drawn head length
_NO_ANCHOR = "none"                # a section's `anchor` (`lands`) when its first (last) bar keeps to no degree
_DEGREES = (*NUMERALS, None)       # what a section's `anchor`, `lands` and `keeps` resolve to: a numeral, or none
# What every section states (L031: `timing`, `applied`, `anchor` and `lands` decide the form, so a silence there
# refuses), and every key a section may carry; the rest are absent where the section sounds no such thing.
_SECTION_STATES = frozenset({"role", "arch", "bars", "timing", "applied", "anchor", "lands"})
_SECTION_KEYS = _SECTION_STATES | {"opens", "keeps", "pedal", "passage", "bass", "gesture"}
_PEDAL_KEYS = frozenset({"degree", "changes_harmony", "block", "holds_apex"})
_MIDDLE = ("pools", "middle")      # the optional sections a draw keeps, per mode; a slice may state no such pool
_LENGTHS = ("pools", "lengths")    # each pooled length record's bar counts (S13.10); a slice may state none
_PROSE = "note"                    # the one key a pool block may carry beside its per-mode lists
_DEPARTURE_BASS = frozenset({"near", "member"})


@lru_cache(maxsize=None)
def load_frame_rules(*, slice_name: str) -> FrameRules:
    """The slice's frame rules, every record checked and every value typed."""
    frame = checked(doc=read_grammar(slice_name=slice_name, name=_FRAME), path=f"{slice_name}/{_FRAME}")
    where = f"{slice_name}/{_FRAME}"
    timings = {mode: _options(doc=frame, path=("pools", "timing", mode), where=where) for mode in MODES}
    metres = tuple(tuple(m) for m in _options(doc=frame, path=("pools", "metre", "options"), where=where))
    holds, pedals = (value_of(doc=frame, path=("pedal_holds",), where=where),
                     at(doc=frame, path=("pedals",), where=where))
    assert isinstance(holds, dict) and isinstance(pedals, dict) and set(holds) == set(pedals), (
        f"{where}: pedal_holds states exactly one walk-hold rule per `pedals` record -- "
        f"{sorted(pedals) if isinstance(pedals, dict) else pedals!r}, each named (L031: a silent pedal would pick its "
        f"guard) and no other; got {holds!r}")
    assert all(rule in PEDAL_HOLDS for rule in holds.values()), (
        f"{where}: each pedal_holds rule is one of {PEDAL_HOLDS}, the rules the walk implements; got {holds!r}")
    rules = FrameRules(
        slice_name=slice_name, metres=metres, timings=timings,
        heads=by_metre(doc=frame, path=("pools", "head"), metres=metres, where=where, read=_options),
        middles=_middles(frame=frame, where=where),
        keys=_keys(frame=frame, where=where),
        apex_above=value_of(doc=frame, path=("apex",), where=where),
        dominant=value_of(doc=frame, path=("dominant",), where=where),
        span=value_of(doc=frame, path=("span",), where=where),
        sections=_sections(frame=frame, where=where), pedal_holds=dict(holds),
        passages=_passage_rules(slice_name=slice_name),
        surface=surface_rules(slice_name=slice_name, metres=metres),
        lengths=_lengths(frame=frame, where=where))
    assert type(rules.apex_above) is int and type(rules.span) is int and all(
        type(h) is int and h >= 1 for heads in rules.heads.values() for h in heads) and all(
        len(m) == 2 and all(type(n) is int and n >= 1 for n in m) for m in rules.metres), (
        f"{where}: the apex offset, the span, the head lengths and the metres are whole numbers")
    assert rules.dominant in DOMINANTS, (
        f"{where}: dominant is one of {DOMINANTS}, the coordinate rules the placement implements; got "
        f"{rules.dominant!r}")
    assert [s.arch for s in rules.sections].count(CLOSE_ARCH) == 1, (
        f"{where}: exactly one section's `arch` is `{CLOSE_ARCH}`, the span the final cadence arrives on")
    shortest = min(h for heads in rules.heads.values() for h in heads)
    split = [s.role for s in rules.sections if None not in (s.anchor, s.lands) and s.anchor != s.lands
             and (shortest if s.bars is None else s.bars) == 1]
    assert not split, (
        f"{where}: section(s) {split} can be one bar long, so the bar `anchor` fixes is the bar `lands` fixes, and "
        f"the two name different degrees -- name one record for both, or `{_NO_ANCHOR}` for one of them")
    return rules


def _options(*, doc: dict, path: tuple[str, ...], where: str) -> tuple:
    """A pool's options' values, in the order the file writes them."""
    options = at(doc=doc, path=path, where=where)
    assert isinstance(options, list) and options and all(isinstance(o, dict) and "value" in o for o in options), (
        f"{where}: `{'.'.join(path)}` lists a pool's options, each a record with its `value`")
    return tuple(option["value"] for option in options)


def _sections(*, frame: dict, where: str) -> tuple[FrameSection, ...]:
    """The sections in the order they sound, each named record resolved."""
    raw = value_of(doc=frame, path=("sections",), where=where)
    assert isinstance(raw, list) and all(isinstance(s, dict) and _SECTION_STATES <= set(s) <= _SECTION_KEYS
                                         and isinstance(s["anchor"], str) and isinstance(s["lands"], str)
                                         for s in raw), (
        f"{where}: each section states {sorted(_SECTION_STATES)} -- `timing` the timings it sounds in, `applied` "
        f"true or false, `anchor` its first bar's degree and `lands` its last bar's, each an `anchors` record or "
        f"`{_NO_ANCHOR}` (L031: omitting any of them would decide the form by silence) -- and only "
        f"{sorted(_SECTION_KEYS)}")
    assert all(isinstance(s["timing"], list) and s["timing"] and all(isinstance(t, str) for t in s["timing"])
               for s in raw), f"{where}: each section's `timing` lists the timings it sounds in, by name"

    def named(block: str, name: object) -> object:
        return None if name is None else value_of(doc=frame, path=(block, str(name)), where=where)

    out = []
    for s in raw:
        record = {k: None if s[k] == _NO_ANCHOR else s[k] for k in ("anchor", "lands")} | {"keeps": s.get("keeps")}
        degree, pedal = {k: named("anchors", name) for k, name in record.items()}, s.get("pedal")
        assert all(degree[k] in _DEGREES for k in record), (
            f"{where}: section {s['role']}'s " + ", ".join(
                f"`{k}` names anchors.{record[k]} = {degree[k]!r}" for k in record if degree[k] not in _DEGREES)
            + f", not one of NUMERALS {NUMERALS} -- state that record's degree as a numeral")
        out.append(FrameSection(
            role=s["role"], arch=s["arch"], bars=None if s["bars"] == _HEAD else named("lengths", s["bars"]),
            length=None if s["bars"] == _HEAD else str(s["bars"]),
            timings=tuple(s["timing"]), opens=s.get("opens"), anchor=degree["anchor"], lands=degree["lands"],
            keeps=degree["keeps"],
            pedal=None if pedal is None else _pedal(name=pedal, value=named("pedals", pedal), where=where),
            passage=s.get("passage"), bass=s.get("bass"), gesture=s.get("gesture"), applied=s["applied"]))
    return tuple(out)


def _middles(*, frame: dict, where: str) -> dict[str, tuple[tuple[str, ...], ...]]:
    """The middle pool per mode, each option's value the optional sections a draw keeps, in the file's order; a
    slice stating no `pools.middle` draws one empty option in each mode."""
    if _MIDDLE[1] not in at(doc=frame, path=_MIDDLE[:1], where=where):
        return {mode: ((),) for mode in MODES}
    block = at(doc=frame, path=_MIDDLE, where=where)
    pools = {mode: _options(doc=frame, path=(*_MIDDLE, mode), where=where) for mode in MODES}
    assert set(block) - {_PROSE} == set(MODES) and all(
        isinstance(o, list) and all(isinstance(r, str) for r in o) for pool in pools.values() for o in pool), (
        f"{where}: `pools.middle` lists each mode's options, exactly {list(MODES)}, each option's value a list of "
        f"section roles; got {block!r}")
    return {mode: tuple(tuple(o) for o in pool) for mode, pool in pools.items()}


def _lengths(*, frame: dict, where: str) -> dict[str, tuple[int, ...]]:
    """The LENGTHS pool (violin_prelude.md S13.10): each pooled length record's bar counts in the file's order;
    none where the slice states no `pools.lengths`, so every section keeps its record's one value."""
    if _LENGTHS[1] not in at(doc=frame, path=_LENGTHS[:1], where=where):
        return {}
    block = at(doc=frame, path=_LENGTHS, where=where)
    assert isinstance(block, dict), f"{where}: `pools.lengths` maps each pooled length record to its options"
    return {name: _options(doc=frame, path=(*_LENGTHS, name), where=where) for name in block if name != _PROSE}


def _keys(*, frame: dict, where: str) -> dict[str, dict[str, str]]:
    """Every key region the sections may open, by name: `home` one record mapping each mode to its itinerary
    label, every other key one record per mode (FrameRules holds the stated keys to the opened ones)."""
    names = at(doc=frame, path=("keys",), where=where)
    assert isinstance(names, dict) and HOME in names and all(
        name == HOME or (isinstance(names[name], dict) and set(names[name]) == set(MODES)) for name in names), (
        f"{where}: `keys` names the key regions the sections open, `{HOME}` among them, and states every other "
        f"key as one record per mode, exactly {list(MODES)}; got {sorted(names) if isinstance(names, dict) else names}")
    return {name: _labels(value=value_of(doc=frame, path=("keys", HOME), where=where), where=where) if name == HOME
            else {mode: value_of(doc=frame, path=("keys", name, mode), where=where) for mode in MODES}
            for name in names}


def _labels(*, value: object, where: str) -> dict[str, str]:
    assert isinstance(value, dict) and all(isinstance(label, str) for label in value.values()), (
        f"{where}: keys.home maps each mode to its itinerary label, got {value!r}")
    return dict(value)


def _pedal(*, name: str, value: object, where: str) -> FramePedal:
    assert isinstance(value, dict) and set(value) == _PEDAL_KEYS and value["degree"] in NUMERALS and all(
        isinstance(value[flag], bool) for flag in _PEDAL_KEYS - {"degree"}), (
        f"{where}: pedals.{name} is {{degree: <numeral>, " + ", ".join(
            f"{flag}: <bool>" for flag in sorted(_PEDAL_KEYS - {"degree"})) + f"}}, got {value!r}")
    return FramePedal(name=name, **value)


def _passage_rules(*, slice_name: str) -> PassageRules:
    where = f"{slice_name}/{_PASSAGES}"
    doc = checked(doc=read_grammar(slice_name=slice_name, name=_PASSAGES), path=where)
    walker, entry = value_of(doc=doc, path=("walker",), where=where), value_of(
        doc=doc, path=("departure_bass",), where=where)
    assert isinstance(walker, dict) and set(walker) == {"step", "sides"} and type(walker["step"]) is int, (
        f"{where}: walker is {{step: <scale steps per bar>, sides: [...]}}, got {walker!r}")
    assert isinstance(entry, dict) and set(entry) == _DEPARTURE_BASS, (
        f"{where}: departure_bass is {{near: <semitones above T>, member: <one of {MEMBERS}>}}, both stated "
        f"(L031), got {entry!r}")
    rules = PassageRules(
        pin_degrees=tuple(value_of(doc=doc, path=("pin", "degrees"), where=where)),
        pin_order=tuple(value_of(doc=doc, path=("pin", "order"), where=where)),
        pin_near=value_of(doc=doc, path=("pin", "near"), where=where), walker_step=walker["step"],
        walker_sides=tuple(walker["sides"]), other=value_of(doc=doc, path=("other",), where=where),
        fall=value_of(doc=doc, path=("fall",), where=where),
        spacing=value_of(doc=doc, path=("spacing",), where=where),
        departure_near=entry["near"], departure_member=entry["member"])
    assert sorted(rules.pin_order) == sorted(PIN_CRITERIA) and rules.pin_degrees and all(
        type(d) is int and 1 <= d <= len(NUMERALS) for d in rules.pin_degrees) and type(rules.pin_near) is int, (
        f"{where}: pin.order orders exactly {PIN_CRITERIA}, pin.degrees are scale degrees 1-{len(NUMERALS)} and "
        f"pin.near is whole semitones; got {rules}")
    assert rules.other in OTHERS and rules.fall in FALLS, (
        f"{where}: other is one of {OTHERS} and fall one of {FALLS}, the rules the walk's conditioning "
        f"implements; got {rules.other!r} and {rules.fall!r}")
    assert type(rules.spacing) is int and rules.spacing >= 1 and type(rules.departure_near) is int and (
        rules.departure_member in MEMBERS), (
        f"{where}: spacing is whole semitones, at least 1, a fall's upper ranks lie above its bass; "
        f"departure_bass.near is whole semitones above T and departure_bass.member one of {MEMBERS}, the rules the "
        f"free bass implements; got spacing {rules.spacing!r}, near {rules.departure_near!r}, member "
        f"{rules.departure_member!r}")
    return rules
