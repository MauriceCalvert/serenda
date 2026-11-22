"""Serialize exact, stable plan values while preserving tree and event ownership."""
from dataclasses import fields, is_dataclass
from fractions import Fraction as F
from typing import Mapping

from .tree_frame import Frame
from .tree_schedule_schema import PORTS

def encode(value: object) -> object:
    if is_dataclass(value):
        return {field.name: encode(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, Mapping):
        return {key: encode(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return tuple(encode(item) for item in value)
    return str(value) if isinstance(value, F) else value


def encode_tree(frame: Frame, bar: F) -> dict:
    result = {"id": frame.id, "address": frame.address, "start": str(frame.start), "end": str(frame.end),
              "span": str(frame.end - frame.start), "parts": frame.parts, "operator": frame.op,
              "children": tuple(encode_tree(child, bar) for child in frame.children)}
    if frame.op in PORTS:
        result["bars"] = clipped_bars(frame, bar)
    return result


def clipped_bars(frame: Frame, bar: F) -> tuple[dict, ...]:
    start = frame.start
    index = start // bar  # lawcheck: L028 Find the containing bar on the exact time grid.
    bars = []
    while start < frame.end:
        end = min((index + 1) * bar, frame.end)  # lawcheck: L028 Locate the next barline.
        bars.append({"bar": index + 1, "start": str(start), "end": str(end)})
        start = end
        index += 1
    return tuple(bars)
