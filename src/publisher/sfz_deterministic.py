"""Use fixed sample playback in generated instrument patches."""

from collections.abc import Iterator, Sequence
import re

from publisher.sfz_regions import SfzBlock

_SEQUENCE = frozenset({"seq_position", "seq_length"})


def deterministic_blocks(blocks: Sequence[SfzBlock], *, removed_opcodes: Sequence[str] = ()) -> Iterator[SfzBlock]:
    """Keep the first sample group of each round robin and suppress random modulation."""
    assert all(re.fullmatch(r"delay_cc[0-9]+", opcode) for opcode in removed_opcodes), (
        "Patch playback policy only supports disabling controller-dependent delay")
    suppressed_group: bool = False
    for block in blocks:
        opcodes: dict[str, str] = dict(block.opcodes)
        assert not {"lorand", "hirand"} & opcodes.keys(), (
            "Random sample selection needs a fixed sample mapping before this patch can render")
        sequence: set[str] = _SEQUENCE & opcodes.keys()
        assert not sequence or (block.header == "group" and sequence == _SEQUENCE), (
            "Round-robin sample selection requires seq_length and seq_position together on a group")
        if block.header in ("global", "master", "group"):
            suppressed_group = opcodes.get("seq_position", "1") != "1"
        if suppressed_group and block.header in ("group", "region"):
            continue
        yield SfzBlock(block.header, tuple(
            (name, value) for name, value in block.opcodes
            if "random" not in name and name not in _SEQUENCE and name not in removed_opcodes))
