"""DETECT: a decorated piece -> the discovery-schema dict (item 3).

The deterministic counterpart of model discovery: given the catalogued vocabulary, re-derive the
figure/device/rule labels with no model, in the SAME schema (`{piece_id, mode, tonic, voices,
figures[], devices[], rules[]}`) so `device_relations`/`extract_type_grammars` consume it unchanged.
Figures reuse the item-1 partition; devices/rules are structural. Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.detect_devices import detect_devices
from analysis.device.detect_rules import detect_rules
from analysis.device.detect_figures import detect_figures


def detect_piece(piece: DecoratedPiece) -> dict:
    """The discovery-schema dict DETECTed over one decorated piece."""
    return {"piece_id": piece.piece_id, "mode": piece.mode, "tonic": piece.tonic,
            "voices": piece.n_voices, "figures": detect_figures(piece),
            "devices": detect_devices(piece), "rules": detect_rules(piece)}
