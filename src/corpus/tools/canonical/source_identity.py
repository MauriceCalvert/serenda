"""Re-point a source whose FILENAME names the wrong catalogue work (finding 0275).

The IO half of an authored roster, split from `source_names` on the same seam
`source_rules_load` uses (A008): everything in `source_names` is a pure function of a
filename string, and this reads a file and validates external data.

`reidentify` is the pure half and is the whole of the rule -- a declared override of the
work key, applied to the `SourceName` before anything consults it. Deliberately NOT a
match on titles, contents or heuristics: the roster's own header says why, and #0275 is
what an unauthored guess costs.

Applying it to the NAME rather than at the work lookup is what keeps it one fact. The name's
`(catalog, number, letter)` is read by four separate consumers -- `_work_of`, the
`catalogue_movements` key, `plan_file`'s `catalog_number`, and the track-name agreement check
-- so overriding the lookup alone would leave three of them still answering BWV 988 for a
file the operator has declared is BWV 1087.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import yaml

from corpus.tools.canonical.source_names import SourceName


@dataclass(frozen=True)
class SourceIdentity:
    """One operator statement: this file is that work."""
    file: str
    catalog: str
    number: str
    reason: str
    detail: str


def load_identities(path: str) -> dict[str, SourceIdentity]:
    """basename -> the declared identity. Every key is checked on the way in.

    External data is assumed faulty (CLAUDE.md), and a roster is exactly the input that
    acquires a typo and then quietly stops matching -- which here would read as "the
    corpus decided this file is BWV 988 after all", the very defect the roster exists to
    remove. A malformed entry throws; it is never skipped.
    """
    assert os.path.isfile(path), f"source identities not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("identities"), list), (
        f"{path}: expected a mapping with an 'identities' list")
    out: dict[str, SourceIdentity] = {}
    for entry in raw["identities"]:
        assert isinstance(entry, dict), f"{path}: each identity must be a mapping"
        for key in ("file", "catalog", "number", "reason", "detail"):
            assert key in entry, f"{path}: identity missing required key {key!r}"
        name = str(entry["file"])
        assert name not in out, (
            f"{path}: {name!r} is re-pointed twice. One file has one identity; two "
            f"entries mean the roster disagrees with itself.")
        # A number is a catalogue KEY, not arithmetic -- '1087' and 1087 join differently
        # against tWork.catalog_number, and YAML will happily hand over the int.
        assert isinstance(entry["number"], str), (
            f"{path}: {name!r} states number {entry['number']!r} as a {type(entry['number']).__name__}. "
            f"Quote it -- a catalogue number is a string key, and an unquoted 1087 would "
            f"never match tWork.catalog_number.")
        out[name] = SourceIdentity(file=name, catalog=str(entry["catalog"]),
                                   number=entry["number"], reason=str(entry["reason"]),
                                   detail=str(entry["detail"]))
    return out


def assert_roster_real(identities: dict[str, SourceIdentity], *,
                       source_names: frozenset[str], catalogue_keys: frozenset[
                           tuple[str, str]]) -> None:
    """Both halves of every statement must still exist, or the build stops.

    `operator_pins.yaml`'s header states the principle for pins and it is the same one: a
    declaration naming something absent "fails the pass loudly rather than silently
    selecting nothing". A renamed source or a retired catalogue number would otherwise send
    the file straight back to the filename's wrong answer, with no line anywhere saying the
    operator's statement had stopped applying.
    """
    missing = sorted(set(identities) - set(source_names))
    assert not missing, (
        f"source_identity.yaml re-points files absent from the source directory: "
        f"{missing} -- fix the roster, it must mirror reality.")
    unknown = sorted(f"{i.catalog} {i.number} (for {i.file!r})" for i in identities.values()
                     if (i.catalog, i.number) not in catalogue_keys)
    assert not unknown, (
        f"source_identity.yaml re-points onto works the catalogue does not carry: "
        f"{unknown} -- a re-pointed file must land on a real catalogue work, or it "
        f"would be filed as unidentified and lost.")


def reidentify(name: SourceName, *,
               identities: dict[str, SourceIdentity]) -> tuple[SourceName, str]:
    """The name with its declared work key, and a note for the identity report ('' if none).

    Only the work key moves. The ordinal, the title and every movement-level claim are
    still the filename's own, because the roster states what WORK the file holds and
    nothing about how it divides -- the 14 canons' ordinals come from their markers, as
    they did before.

    The variant letter is cleared rather than carried: it qualifies the number it was
    parsed beside, so keeping a `letter` from BWV 988 next to a declared 1087 would build
    the key '1087a' and resolve to nothing.
    """
    found = identities.get(os.path.basename(name.path))
    if found is None:
        return name, ""
    was = f"{name.catalog or 'BWV'} {name.number}{name.letter}"
    return (SourceName(path=name.path, catalog=found.catalog, number=found.number,
                       letter="", ordinal=name.ordinal, authority=name.authority,
                       confidence=name.confidence, title=name.title,
                       shift_group=name.shift_group, span=name.span,
                       sub_position=name.sub_position,
                       multi_position=name.multi_position),
            f"{os.path.basename(name.path)}: filename says {was}, roster says "
            f"{found.catalog} {found.number} ({found.reason}) -- {found.detail}")
