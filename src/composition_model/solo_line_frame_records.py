"""The RECORD discipline of an authored rule file (`docs/Tier3_Design/violin_prelude.md` S6.3, S11.0;
`cello_prelude_passage.md` S7.0).

A slice whose rules are AUTHORED rather than mined -- the passage engine's `frame.yaml` and `passages.yaml`
-- states every decision as a RECORD: a mapping holding a `value` and its provenance. Rule admission (S6.3)
is enforced here, on the whole file, before anything reads a value:

  * a record's `witnesses` each name their movement first (`BWV nnnn/m`, then the bars if the class is a
    passage), and they are counted by PIECE -- two passages of one movement are one witness (B2);
  * a record names witnesses from two or more pieces (a law n/n, or a pool option with two witnesses of its
    own), or it opens a `door:` -- `sentence` (a listener sentence the operator adopted, its `clause:` quoted
    verbatim from the ruling), `provisional`, or `ruling` (a value the operator admitted by a ruling on ADMISSION
    itself, violin_prelude.md S13.10: a length inside the family's range, a figure the slice's rules generate) --
    tagged with the ruling that admitted it (`ruled:`);
  * every ruling a record cites is quoted in the file's own `rulings:` header with its date;
  * no mapping anywhere carries a `min`, `max` or `band` key: a band at tiny n lands in the empty middle
    of a bimodal family (S4), so a quantity is a law, a pool option or a sentence, never a range.

A mapping carrying `value` or any provenance key IS a record and is held to all of this; any other mapping
is structure (a pool, a group of records, a section inside a record's value). Nothing is skipped and
nothing is repaired: a file that fails refuses, naming the record and the fix (L021).
"""
from __future__ import annotations

import re
from collections.abc import Iterator

_FORBIDDEN = frozenset({"min", "max", "band"})
_VALUE = "value"
_PROVENANCE = frozenset({"witnesses", "door", "ruled", "clause"})
_RECORD = _PROVENANCE | {_VALUE, "weak", "note"}
_SENTENCE = "sentence"
_DOORS = (_SENTENCE, "provisional", "ruling")
_WITNESSES = 2                              # a law or a pool option needs witnesses from two pieces (S6.3)
_PIECE = re.compile(r"BWV \d+/\d+")          # a witness's movement, `BWV nnnn/m`: the unit a witness counts in
_RULINGS = "rulings"
_RULING = frozenset({"date", "ruling"})
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def checked(*, doc: object, path: str) -> dict:
    """The rule file `doc` (read from `path`), refused unless its rulings header quotes every ruling it
    cites, every record carries its provenance, and no mapping is a band."""
    assert isinstance(doc, dict) and isinstance(doc.get(_RULINGS), dict) and doc[_RULINGS], (
        f"{path}: an authored rule file opens with a `rulings:` header quoting, with its date, every ruling "
        f"its records cite")
    rulings = {rid: _ruling(rid=rid, entry=entry, path=path) for rid, entry in doc[_RULINGS].items()}
    for trail, node in _mappings(node=doc, trail=path):
        banned = _FORBIDDEN & set(node)
        assert not banned, (
            f"{trail}: `{sorted(banned)[0]}` is a band key; a rule is a law, a pool option or a listener "
            f"sentence, never a range (S6.3) -- state the value its witnesses or its door admit")
        if _VALUE in node or _PROVENANCE & set(node):
            _record(record=node, trail=trail, rulings=rulings)
    return doc


def at(*, doc: dict, path: tuple[str, ...], where: str) -> object:
    """The node `path` reaches in a checked file, refused -- naming the missing step -- if it is absent."""
    node: object = doc
    for depth, key in enumerate(path):
        assert isinstance(node, dict) and key in node, (
            f"{where}: `{'.'.join(path[:depth + 1])}` is missing; the rule file must state it")
        node = node[key]
    return node


def value_of(*, doc: dict, path: tuple[str, ...], where: str) -> object:
    """The `value` of the record `path` names."""
    record = at(doc=doc, path=path, where=where)
    assert isinstance(record, dict) and _VALUE in record, (
        f"{where}: `{'.'.join(path)}` is not a record; state it as `value:` with its provenance")
    return record[_VALUE]


def _mappings(*, node: object, trail: str) -> Iterator[tuple[str, dict]]:
    """Every mapping in the document, with the path that reaches it."""
    if isinstance(node, dict):
        yield trail, node
    children = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for key, child in children:
        yield from _mappings(node=child, trail=f"{trail}.{key}")


def _ruling(*, rid: object, entry: object, path: str) -> str:
    """One header entry's quoted ruling, whitespace folded, refused unless it is dated and quoted."""
    assert isinstance(rid, str) and isinstance(entry, dict) and set(entry) == _RULING and isinstance(
        entry["date"], str) and _DATE.fullmatch(entry["date"]) and isinstance(entry["ruling"], str) and (
        entry["ruling"].strip()), (
        f"{path}: rulings.{rid} must hold exactly `date: 'YYYY-MM-DD'` and `ruling:` quoting it, got {entry!r}")
    return " ".join(entry["ruling"].split())


def _record(*, record: dict, trail: str, rulings: dict[str, str]) -> None:
    """One record held to its provenance: witnesses from two pieces, or a door tagged with the ruling behind it."""
    assert _VALUE in record and set(record) <= _RECORD, (
        f"{trail}: a record holds a `value` and only {sorted(_RECORD)}, got {sorted(record)}")
    witnesses, door, ruled = record.get("witnesses", []), record.get("door"), record.get("ruled")
    assert isinstance(witnesses, list) and all(isinstance(w, str) and _PIECE.match(w) for w in witnesses), (
        f"{trail}: `witnesses` is a list of named movements, each naming its movement first (`BWV nnnn/m`, then "
        f"its bars), got {witnesses!r}")
    pieces = sorted({_PIECE.match(w).group() for w in witnesses})
    assert ruled is None or ruled in rulings, (
        f"{trail}: `ruled: {ruled}` is not in the file's rulings header {sorted(rulings)} -- quote that "
        f"ruling there, with its date")
    assert door is not None or len(pieces) >= _WITNESSES, (
        f"{trail}: a value whose {len(witnesses)} witness(es) name {len(pieces)} piece(s) {pieces} is admitted "
        f"only through a door -- two passages of one piece are one witness; name a witness from a second piece, "
        f"or open `door:` (one of {_DOORS}) tagged `ruled:` with the ruling that admitted it")
    assert door is None or (door in _DOORS and ruled is not None), (
        f"{trail}: `door: {door}` must be one of {_DOORS} and tagged `ruled: <id>` with its ruling")
    clause = record.get("clause")
    assert (door == _SENTENCE) == (clause is not None), (
        f"{trail}: a `door: {_SENTENCE}` quotes the clause of the sentence it serves in `clause:`, and only it")
    assert clause is None or (isinstance(clause, str) and " ".join(clause.split()) in rulings[ruled]), (
        f"{trail}: clause {clause!r} is not verbatim in ruling {ruled}'s quoted text; quote the sentence")
    assert isinstance(record.get("weak", False), bool), f"{trail}: `weak` is true or false"
