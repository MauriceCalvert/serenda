"""Describe the exact device, attack, and timeline obligations of a bound plan."""
from fractions import Fraction as F
from typing import Mapping

from .tree_encoding import encode
from .tree_frame import Frame
from .tree_tonality import Slot
from .viability import Certificate
from .tree_emission import attack_id


def plan_records(root: Frame, bound: Mapping, harmony: tuple[Slot, ...],
                 proof: Certificate, continuation: Mapping, sources: Mapping) -> dict:
    frames = {frame.address: frame for frame in root.walk()}
    attacks = attack_records(proof, frames)
    by_owner = {address: [] for address in bound}
    for row in attacks:
        by_owner[row["owner"]].append(row)
    devices = {}
    for address, device in bound.items():
        frame = frames[address]
        devices[address] = {
            "operator": frame.op, "interval": (str(frame.start), str(frame.end)),
            "parts": frame.parts, "arguments": encode(device.arguments),
            "source": sources.get(f"nodes/{root.id}/{frame.id}"),
            "output_ports": encode(device.ports), "rhythm": by_owner[address],
            "obligations": (("playable pitch and exclusive attack ownership",) if frame.parts else ())
                           + (("one attack occupies its certified continuation",) if address in continuation else ()),
        }
    return {"devices": devices,
            "materials": {address: encode(device.ports["material"])
                          for address, device in bound.items() if "material" in device.ports},
            "timeline": timeline(attacks, frames, harmony, proof)}


def attack_records(proof: Certificate, frames: Mapping) -> list[dict]:
    records = []
    for step, group in enumerate(proof.groups):
        for row in group:
            frame = frames[row.owner]
            records.extend({"attack_id": attack_id(row, step, member), "onset": str(row.onset),
                            "local_offset": str(row.onset - frame.start), "duration": str(row.duration),
                            "part": row.part, "owner": row.owner, "pitch_domain": row.pitches,
                            "tie_anchor": encode(row.tie_anchor), "grip": bool(member),
                            "preferences": {"leap_semitones": row.leap_cost, "shape": row.prefer_shape,
                                            "chord_voicing": row.voiced_chord},
                            "obligations": ("new_pitch",) if row.must_move and member == 0 else ()}
                           for member in range(row.grip_size))
    return records


def timeline(attacks: list[dict], frames: Mapping, harmony: tuple[Slot, ...], proof: Certificate) -> list[dict]:
    events = [(F(row["onset"]), F(row["onset"]) + F(row["duration"]), row["attack_id"]) for row in attacks]
    times = {time for start, end, _ in events for time in (start, end)}
    times.update(time for frame in frames.values() for time in (frame.start, frame.end))
    times.update(time for slot in harmony for time in (slot.start, slot.end))
    proof_steps = {group[0].onset: index for index, group in enumerate(proof.groups)}
    return [{"time": str(at), "attacks": [ident for start, _, ident in events if start == at],
             "releases": [ident for _, end, ident in events if end == at],
             "active_holds": [ident for start, end, ident in events if start < at < end],
             "devices": [frame.address for frame in frames.values()
                         if not frame.children and frame.start <= at < frame.end],
             "harmony_index": next((i for i, slot in enumerate(harmony) if slot.start <= at < slot.end), None),
             "proof_step": proof_steps.get(at)} for at in sorted(times)]
