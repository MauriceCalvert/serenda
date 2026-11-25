"""Parse one record of a phrase-exchange slice, refusing anything malformed with the fix named
(`docs/Tier3_Design/intrada/_readme.md` S4). Every record carries its `source`: what grounds it."""
from __future__ import annotations

from composition_model.phrase_exchange_records import (BASS_MODES, CALL_TOKEN, ECHO_TOKEN, OTHERS_MODES, ROLES, SAME_TOKEN, STRENGTHS,
                                                       Cell, Departure, PhraseKind, Row)

# What a record may stand on: the genre's own sources, the comparative corpus, or an operator ruling.
BASES: tuple[str, ...] = ("sources", "corpus", "ruling")
_MIN_WITNESSES = 2
_MAX_STEP = 4
INHERITED: tuple[str, ...] = (CALL_TOKEN, ECHO_TOKEN)   # a restating kind takes that phrase's progression


def source(where: str, raw: object) -> None:
    """A record's provenance: a basis and its witnesses (two for a measured basis, the ruling's words for a ruling)."""
    assert isinstance(raw, dict) and set(raw) == {"basis", "witnesses"}, (
        f"{where}: state `source: {{basis: ..., witnesses: [...]}}`")
    assert raw["basis"] in BASES, f"{where}: source basis {raw['basis']!r} is not one of {BASES}"
    witnesses = raw["witnesses"]
    floor = 1 if raw["basis"] == "ruling" else _MIN_WITNESSES
    assert isinstance(witnesses, list) and len(witnesses) >= floor and all(
        isinstance(w, str) and w.strip() for w in witnesses), (
        f"{where}: a {raw['basis']} record names at least {floor} witness(es) as non-empty strings")


def cell(name: str, raw: object, *, window_units: int) -> Cell:
    where = f"cell {name!r}"
    assert isinstance(raw, dict) and set(raw) == {"weights", "steps", "source"}, (
        f"{where}: state exactly weights, steps and source")
    source(where, raw["source"])
    weights, steps = raw["weights"], raw["steps"]
    assert isinstance(weights, list) and weights and all(type(w) is int and w != 0 for w in weights), (
        f"{where}: weights are non-zero integers (a negative one is a rest)")
    assert sum(abs(w) for w in weights) == window_units, f"{where}: the weights must fill one window, {window_units} units"
    sounding = sum(1 for w in weights if w > 0)
    assert isinstance(steps, list) and len(steps) == sounding and all(
        s is None or (type(s) is int and abs(s) <= _MAX_STEP) for s in steps), (
        f"{where}: one diatonic step (at most a fifth, or null to tie) per sounding note, {sounding} of them")
    assert all(s is not None for s in steps[1:]) and (steps[0] is not None or weights[0] > 0), (
        f"{where}: only the first note may tie, and it must sound from the window line")
    return Cell(name=name, weights=tuple(weights), steps=tuple(steps))


def _row(where: str, raw: object, cells: set[str]) -> Row:
    assert isinstance(raw, list) and len(raw) == 5, f"{where}: a row is [carrier, [cells], others, bass, top]"
    carrier, pool, others, bass, top = raw
    lead, _, third = str(carrier).partition("+")
    assert lead in ROLES or lead == "", f"{where}: carrier {carrier!r} is not a role {ROLES}, role+role, nor ''"
    assert third == "" or (third in ROLES and third not in (lead, "foundation")), f"{where}: bad third part {third!r}"
    tokens = {CALL_TOKEN, SAME_TOKEN, ECHO_TOKEN}
    assert isinstance(pool, list) and all(c in tokens or c in cells for c in pool), f"{where}: unknown cell in {pool}"
    assert not set(pool) & tokens or len(pool) == 1, f"{where}: a token ({sorted(tokens)}) stands alone in its pool"
    assert bool(pool) == bool(lead), f"{where}: a carrier needs a cell pool and a pool needs a carrier"
    assert others in OTHERS_MODES and bass in BASS_MODES, f"{where}: others in {OTHERS_MODES}, bass in {BASS_MODES}"
    assert (bass == "carry") == (lead == "foundation"), f"{where}: the foundation carries exactly when bass is carry"
    assert top is None or (type(top) is int and 1 <= top <= 7), f"{where}: top is a scale degree 1-7 or null"
    return Row(carrier=lead, third=third, cells=tuple(pool), others=others, bass=bass, top=top)


def kind(name: str, raw: object, *, cells: set[str]) -> PhraseKind:
    where = f"phrase kind {name!r}"
    assert isinstance(raw, dict) and set(raw) == {"rows", "progressions", "source"}, (
        f"{where}: state exactly rows, progressions and source")
    source(where, raw["source"])
    rows = tuple(_row(f"{where} row {i + 1}", r, cells) for i, r in enumerate(raw["rows"]))
    assert rows and len(rows) % 2 == 0, f"{where}: whole bars of two windows each, got {len(rows)} rows"  # lawcheck: L028 -- two windows a bar
    assert rows[0].cells != (SAME_TOKEN,), f"{where}: the first row has no previous cell to repeat"
    progs = raw["progressions"]
    if progs in INHERITED:
        assert all(r.cells == (progs,) for r in rows if r.carrier), (
            f"{where}: a kind restating the {progs} carries its cells on every row")
        return PhraseKind(name=name, rows=rows, progressions=(), inherits=progs)
    assert isinstance(progs, list) and progs and all(
        isinstance(p, list) and len(p) == len(rows) and all(type(d) is int and 1 <= d <= 7 for d in p) for p in progs), (
        f"{where}: progressions are {INHERITED} or lists of one root degree 1-7 per row ({len(rows)})")
    return PhraseKind(name=name, rows=rows, progressions=tuple(tuple(p) for p in progs))


def departure(name: str, raw: object) -> Departure:
    where = f"departure {name!r}"
    assert isinstance(raw, dict) and {"strength", "source"} <= set(raw), f"{where}: state strength and source"
    source(where, raw["source"])
    assert raw["strength"] in STRENGTHS, f"{where}: strength {raw['strength']!r} is not one of {STRENGTHS}"
    params = {k: v for k, v in raw.items() if k not in ("strength", "source")}
    return Departure(name=name, strength=raw["strength"], params=params)
