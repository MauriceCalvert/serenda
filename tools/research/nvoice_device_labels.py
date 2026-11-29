"""A staged analysis run's DEVICE labels, read back through that run's own catalogue identity.

#0484: the cello-split rebuild moved every movement id above about 375, so a staged run's piece ids
address other music now. The labels are mapped through the run's own `args.json` feats -- catalogue
triples -- and a run movement no feat identifies is RECORDED rather than resolved.
"""
from __future__ import annotations

import json
from pathlib import Path
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from analysis.io.paths import mined_dir
from nvoice_movement_key import MovementKey
from nvoice_settings import PROVENANCE_FILE


DEVICE_PRECEDENCE = ("D.close", "D.solo", "D.pedal", "D.sequence.up", "D.sequence.down", "D.modulate",
                     "D.imitate", "D.trade")

UNIDENTIFIED_FIELD = "unidentified_detected_piece_ids_of_that_run"
_RUN_FILES = ("args.json", "detected_raw.json", PROVENANCE_FILE)


def _bar_numbers(spec: str, *, source: str) -> list[int]:
    out: list[int] = []
    for part in (p.strip() for p in spec.split(",") if p.strip()):
        first, _, last = part.partition("-")
        assert first.isdigit() and (not last or last.isdigit()), f"{source}: bad bar range {part!r} in {spec!r}"
        out.extend(range(int(first), int(last or first) + 1))
    return out



def _feats(args: Mapping[str, Any], provenance: Mapping[str, Any],
           *, source: str) -> tuple[dict[int, MovementKey], tuple[int, ...]]:
    """({that run's own piece id: catalogue key}, the run ids no feat identifies).

    A feat is a movement the run BOTH loaded and extracted features for, so the feats are a SUBSET of the
    run's movements, never equal to them: the staged preludes run lists 96 movements and detects 96 pieces
    against 92 feats. The four without a feat have no catalogue identity in that run, and their ids are of
    that run's pre-cello-split generation (#0484), so they are RECORDED as unidentified and never resolved
    against the live corpus. A feat that is not a movement of the run is the real one-run fault and throws."""
    feats = {int(f["n"]): MovementKey(str(f["cat"]), str(f["num"]), int(f["ord"])) for f in args["feats"]}
    movements = {int(m) for m in provenance["movements"]}
    stray = sorted(set(feats) - movements)
    assert not stray, (
        f"{source}: args.json feats {stray} are not movements of provenance.json; the two files are not one run")
    return feats, tuple(sorted(movements - set(feats)))

@dataclass(frozen=True)
class StagedLabels:
    """One run's device labels by catalogue key, with the provenance a table drawn through them must carry."""
    slice_name: str
    corpus: Any                                        # that run's corpus stamp, as it stamped it
    labels: Mapping[MovementKey, dict[int, str]]
    unidentified: tuple[int, ...]                      # ids of that run's generation; recorded, never resolved

    def record(self) -> dict[str, object]:
        return {"slice": self.slice_name, "corpus": self.corpus, UNIDENTIFIED_FIELD: list(self.unidentified)}

def _piece_labels(piece: Mapping[str, Any], *, source: str) -> dict[int, str]:
    """{bar index (0-based): most specific device} for one detected piece; the pipeline's bars minus one."""
    unknown = [d["name"] for d in piece["devices"] if d["name"] not in DEVICE_PRECEDENCE]
    assert not unknown, f"{source}: devices {unknown} have no precedence; add them to DEVICE_PRECEDENCE"
    labels: dict[int, str] = {}
    for device in sorted(piece["devices"], key=lambda d: -DEVICE_PRECEDENCE.index(d["name"])):
        labels.update({b - 1: device["name"] for b in _bar_numbers(device["bars"], source=source)})
    return labels

def staged_labels(args: Mapping[str, Any], detected: Mapping[str, Any], provenance: Mapping[str, Any],
                  *, source: str, slice_name: str, required: Sequence[MovementKey] = ()) -> StagedLabels:
    """ONE run read through its OWN feats: never an id join against the live corpus (#0484).

    A detected piece no feat identifies carries no catalogue key, so it is LEFT OUT and its id recorded --
    there is nothing to file its labels under, and minting an identity for it is the join #0484 forbids.
    `required` names the movements the caller's table reads: one of them without labels is refused here rather
    than read as an unlabelled 'none'."""
    assert detected.get("corpus") == provenance.get("corpus"), (
        f"{source}: detected_raw.json and provenance.json name different corpus generations; not one run")
    feats, unidentified = _feats(args, provenance, source=source)
    out: dict[MovementKey, dict[int, str]] = {}
    for piece in detected["pieces"]:
        piece_id = int(piece["piece_id"])
        assert piece_id in feats or piece_id in unidentified, (
            f"{source}: detected piece {piece_id} is not a movement of the run at all")
        if piece_id in unidentified:
            continue
        out[feats[piece_id]] = _piece_labels(piece, source=source)
    missing = [k.label for k in required if k not in out]
    assert not missing, (
        f"{source}: {missing} carry no device labels in that run; a device table would read them as 'none'")
    return StagedLabels(slice_name=slice_name, corpus=detected.get("corpus"), labels=out, unidentified=unidentified)

def device_labels_from(args: Mapping[str, Any], detected: Mapping[str, Any], provenance: Mapping[str, Any],
                       *, source: str) -> dict[MovementKey, dict[int, str]]:
    """The labels alone, for a run assembled in memory: a live DETECT over ids it resolved itself, so its feats
    and its movements are the same list by construction and it can have no unidentified id to record."""
    return dict(staged_labels(args, detected, provenance, source=source, slice_name=source).labels)

def device_labels(slice_name: str, required: Sequence[MovementKey] = ()) -> StagedLabels:
    """A STAGED run's labels, read from its own three files: the one reader every S0 table shares."""
    folder = Path(mined_dir(slice_name))
    read = {name: json.loads((folder / name).read_text(encoding="utf-8")) for name in _RUN_FILES}
    return staged_labels(read["args.json"], read["detected_raw.json"], read[PROVENANCE_FILE],
                         source=str(folder), slice_name=slice_name, required=required)
