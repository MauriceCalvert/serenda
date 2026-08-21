"""Tests for the Sforzando .rpp SFZ-path codec + surgeon (publisher.rpp_sforzando).

Self-contained: each test synthesises a REAPER VST block whose Sforzando state is a
real CEGP container (the same frame the shipped .rpp use -- a zlib-compressed
`<Slot name="...sfz">` behind A/D/inflated_len length fields), then exercises read,
repoint, round-trip, idempotency, multi-block splicing, existence-check, and the
falsifiable rejects of an unrecognised frame. No dependency on the shipped .rpp or on
any sample library.
"""
import base64
import struct
import zlib
from pathlib import Path

import pytest

from publisher.rpp_sforzando import apply_remaps, repoint_file

_MAGIC45: bytes = bytes(range(45))  # stand-in for the 45-byte VST magic (line0)


def _state_chunk(sfz: str, *, d_override: int | None = None, cegp_copies: int = 1) -> bytes:
    """A Sforzando VST-state chunk carrying one `<Slot name="{sfz}">`. `d_override`
    forges a wrong D length field; `cegp_copies` forges a second CEGP -- both for the
    falsifiable-reject tests."""
    xml: bytes = f'<AITblock><Slot id="0" name="{sfz}" poly="64"/></AITblock>'.encode()
    z: bytes = zlib.compress(xml, 9)
    cegp: bytes = b"CEGP" + struct.pack("<I", len(xml)) + z
    if cegp_copies > 1:
        cegp += b"CEGP" + struct.pack("<I", len(xml)) + z
    d: int = d_override if d_override is not None else len(cegp)
    tail: bytes = b"\x00" * 14
    return struct.pack("<IIII", d + 8, 1, 0, d) + cegp + tail


def _sforzando_block(sfz: str, **kw: object) -> list[str]:
    chunk: bytes = _state_chunk(sfz, **kw)  # type: ignore[arg-type]
    body: str = base64.b64encode(chunk).decode()
    magic: str = base64.b64encode(_MAGIC45).decode()
    wrapped: list[str] = [f"    {body[i:i + 128]}" for i in range(0, len(body), 128)]
    head: str = '  <VST "VST3i: sforzando (Plogue Art et Technologie, Inc)" sforzando.vst3 0 "" 1{2} ""'
    return [head, "    " + magic, *wrapped, "  >"]


def _native_block() -> list[str]:
    """A non-Sforzando FX block: its decoded state has no CEGP (a ReaVerb stand-in)."""
    chunk: bytes = b"REAVERB-native-state-no-cegp-here" * 3
    body: str = base64.b64encode(chunk).decode()
    magic: str = base64.b64encode(_MAGIC45).decode()
    wrapped: list[str] = [f"    {body[i:i + 128]}" for i in range(0, len(body), 128)]
    return ['  <VST "VST: ReaVerb (Cockos)" reaverb.dll 0 "" 99{0} ""',
            "    " + magic, *wrapped, "  >"]


def _write(tmp: Path, *blocks: list[str]) -> Path:
    lines: list[str] = ["<REAPER_PROJECT 0.1>", "  <TRACK"]
    for b in blocks:
        lines += b
    lines += ["  >", ">"]
    p: Path = tmp / "inst.rpp"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


# --- apply_remaps (pure) ---------------------------------------------------

def check_apply_remaps_prefix_first_match_wins() -> None:
    remaps = (("D:/old/", "P:/new/"), ("D:/", "Q:/"))
    assert apply_remaps("D:/old/foo.sfz", remaps) == "P:/new/foo.sfz"  # first wins
    assert apply_remaps("D:/other/bar.sfz", remaps) == "Q:/other/bar.sfz"
    assert apply_remaps("E:/x.sfz", remaps) == "E:/x.sfz"  # no match, unchanged


# --- read / repoint round-trip --------------------------------------------

def check_reads_current_slot_path(tmp_path: Path) -> None:
    p = _write(tmp_path, _sforzando_block("D:/lib/Recorder_CE/Bass.sfz"))
    result = repoint_file(p, ())
    assert [s.old for s in result.slots] == ["D:/lib/Recorder_CE/Bass.sfz"]
    assert result.new_text is None  # no remap -> nothing to write


def check_repoint_rewrites_and_round_trips(tmp_path: Path) -> None:
    """A prefix remap rewrites the baked path; the written file decodes back to the
    new path, and the length fields are consistent enough to re-inflate."""
    p = _write(tmp_path, _sforzando_block("D:/lib/Recorder_CE/Bass.sfz"))
    result = repoint_file(p, (("D:/lib/Recorder_CE/", "P:/Recorder_CE/"),))
    assert result.changed
    assert result.slots[0].old == "D:/lib/Recorder_CE/Bass.sfz"
    assert result.slots[0].new == "P:/Recorder_CE/Bass.sfz"
    p.write_text(result.new_text, encoding="utf-8")
    reread = repoint_file(p, ())  # independent decode of the written bytes
    assert [s.old for s in reread.slots] == ["P:/Recorder_CE/Bass.sfz"]


def check_repoint_is_idempotent(tmp_path: Path) -> None:
    p = _write(tmp_path, _sforzando_block("D:/lib/Recorder_CE/Bass.sfz"))
    remaps = (("D:/lib/Recorder_CE/", "P:/Recorder_CE/"),)
    p.write_text(repoint_file(p, remaps).new_text, encoding="utf-8")
    again = repoint_file(p, remaps)  # already remapped -> no source prefix matches
    assert not again.changed and again.new_text is None


def check_lf_terminated(tmp_path: Path) -> None:
    p = _write(tmp_path, _sforzando_block("D:/lib/x/Bass.sfz"))
    text = repoint_file(p, (("D:/lib/x/", "P:/y/"),)).new_text
    assert text is not None and "\r" not in text  # LF blob, per repo .gitattributes


# --- selectivity / multi-block --------------------------------------------

def check_native_fx_block_untouched(tmp_path: Path) -> None:
    p = _write(tmp_path, _native_block())
    result = repoint_file(p, (("D:/", "P:/"),))
    assert result.slots == () and result.new_text is None


def check_only_sforzando_block_repointed_others_preserved(tmp_path: Path) -> None:
    """With a native block before AND after the Sforzando block, only the Sforzando
    slot is repointed and the native blocks survive verbatim (last-to-first splice)."""
    p = _write(tmp_path, _native_block(),
               _sforzando_block("D:/lib/Bass.sfz"), _native_block())
    native_before = _native_block()
    result = repoint_file(p, (("D:/lib/", "P:/lib/"),))
    assert [s.new for s in result.slots] == ["P:/lib/Bass.sfz"]
    p.write_text(result.new_text, encoding="utf-8")
    written = p.read_text(encoding="utf-8")
    # both native blocks' base64 bodies are still present unchanged
    for ln in native_before[1:-1]:
        assert ln.strip() in written


# --- existence check -------------------------------------------------------

def check_check_exists_flags_present_and_missing(tmp_path: Path) -> None:
    real = tmp_path / "here.sfz"
    real.write_text("<control>", encoding="utf-8")
    p = _write(tmp_path, _sforzando_block("D:/nope/here.sfz"))
    remaps = (("D:/nope/", f"{tmp_path.as_posix()}/"),)
    result = repoint_file(p, remaps, check_exists=True)
    assert result.slots[0].exists is True   # remapped into the real temp file
    # and a slot pointing nowhere reads False
    p2 = _write(tmp_path, _sforzando_block("D:/gone/absent.sfz"))
    r2 = repoint_file(p2, (), check_exists=True)
    assert r2.slots[0].exists is False


# --- falsifiable rejects ---------------------------------------------------

def check_rejects_unknown_frame(tmp_path: Path) -> None:
    """FALSIFIABLE: a forged D length field (frame we do not recognise) is refused on
    rewrite, never blindly mangled."""
    p = _write(tmp_path, _sforzando_block("D:/lib/Bass.sfz", d_override=999))
    with pytest.raises(AssertionError, match="unrecognised CEGP frame"):
        repoint_file(p, (("D:/lib/", "P:/lib/"),))


def check_rejects_two_cegp_containers(tmp_path: Path) -> None:
    """FALSIFIABLE: a state with two CEGP containers is refused, not half-rewritten."""
    p = _write(tmp_path, _sforzando_block("D:/lib/Bass.sfz", cegp_copies=2))
    with pytest.raises(AssertionError, match="exactly one CEGP"):
        repoint_file(p, (("D:/lib/", "P:/lib/"),))
