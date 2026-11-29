"""The PART MAP: which actuator of a source file is which part of the score, and why the rest are not parts.

An actuator is not a part (the 2026-09-28 probes): BWV 525.1 has five actuators for three parts, two
identical and one an octave up; in BWV 1039.1 actuator 3 is a chordal realisation and actuator 4 doubles
the cello; BWV 1048.1 has four actuators for ten scored parts. The map says, per movement, what each
actuator IS. It is auto-proposed (`nvoice_part_propose`) and then REVIEWED; the reviewed file,
`data/selection/part_map.yaml`, is what the census measures, and `review:` says which entries a person
checked and which the proposer's unflagged output stands for.

Every actuator appears exactly once, as a part or as a dropped actuator with its kind and evidence; a
movement with an `unresolved` actuator is refused, never measured half (selection, never separation).
"""
from __future__ import annotations

from dataclasses import dataclass

from nvoice_parts_address import PartsAddress

KIND_DOUBLING = "doubling"          # an exact or octave duplicate of a part
KIND_REALISATION = "realisation"    # a chordal keyboard continuo realisation: harmony, not a line
KIND_EMPTY = "empty"
KIND_STRAY = "stray"                # too few notes to be a line
KIND_UNRESOLVED = "unresolved"      # the reviewer could not assign it: the movement is refused
DROP_KINDS = (KIND_DOUBLING, KIND_REALISATION, KIND_EMPTY, KIND_STRAY, KIND_UNRESOLVED)
REVIEW_AUTO = "auto"
REVIEW_CHECKED = "checked"
REVIEWS = (REVIEW_AUTO, REVIEW_CHECKED)


@dataclass(frozen=True)
class MappedPart:
    name: str
    actuator: int
    body: str
    division: str
    instrument: str     # `stem` or `stem:actuator` from the formation; '' when it names none
    aux: bool           # a second line of a body whose principal part is mapped: never a lead candidate


@dataclass(frozen=True)
class DroppedActuator:
    actuator: int
    kind: str
    of: str             # a doubling names the part it doubles; '' for every other kind
    evidence: str


@dataclass(frozen=True)
class PartMapEntry:
    address: PartsAddress
    formation: str
    review: str
    parts: tuple[MappedPart, ...]
    dropped: tuple[DroppedActuator, ...]
    refused: str        # '' when the movement is measured; otherwise why it is not
    flags: tuple[str, ...]
    note: str

    def __post_init__(self) -> None:
        where = self.address.label
        assert self.review in REVIEWS, f"{where}: review {self.review!r} is not one of {REVIEWS}"
        actuators = [p.actuator for p in self.parts] + [d.actuator for d in self.dropped]
        assert len(set(actuators)) == len(actuators), f"{where}: an actuator is mapped twice in {sorted(actuators)}"
        names = [p.name for p in self.parts]
        assert len(set(names)) == len(names), f"{where}: duplicate part names {names}"
        for d in self.dropped:
            assert d.kind in DROP_KINDS, f"{where}: actuator {d.actuator} kind {d.kind!r} is not one of {DROP_KINDS}"
            assert (d.kind == KIND_DOUBLING) == bool(d.of), f"{where}: only a doubling names the part it doubles"
            assert not d.of or self.refused or d.of in names, (
                f"{where}: actuator {d.actuator} doubles {d.of!r}, which is no part")
        unresolved = any(d.kind == KIND_UNRESOLVED for d in self.dropped)
        assert not unresolved or self.refused, f"{where}: an unresolved actuator refuses the movement; say why"
        assert self.refused or len(self.parts) >= 2, f"{where}: a measured texture needs two parts"

    def as_record(self) -> dict[str, object]:
        return {"address": self.address.as_record(), "formation": self.formation, "review": self.review,
                "parts": [{"name": p.name, "actuator": p.actuator, "body": p.body, "division": p.division,
                           "instrument": p.instrument, "aux": p.aux} for p in self.parts],
                "dropped": [{"actuator": d.actuator, "kind": d.kind, "of": d.of, "evidence": d.evidence}
                            for d in self.dropped],
                "refused": self.refused, "flags": list(self.flags), "note": self.note}
