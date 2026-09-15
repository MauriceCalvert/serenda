"""Tests for the Sforzando .rpp SFZ-path codec + surgeon (publisher.rpp_sforzando).

The synthetic fixtures build a VST block in REAPER's own layout (finding #0367): a header
line declaring the state's length, the state lines -- a real CEGP container, a
zlib-compressed `<Slot name="...sfz">` behind A/D/inflated_len length fields -- and the
program trailer on its own line. They exercise read, repoint, round-trip, idempotency,
multi-block splicing, existence-check, and the falsifiable rejects of an unrecognised
frame. One check reads the committed fx_sources (never a sample library), so the frame
model is pinned to what REAPER actually writes, not only to the fixtures' idea of it.
"""
import base64
import struct
import zlib
from pathlib import Path

import pytest

from publisher.rpp_sforzando import apply_remaps, repoint_file

_FX_SOURCES: Path = Path(__file__).resolve().parent.parent / "src" / "publisher" / "fx_sources"
_SFORZANDO_ID: int = 395535903
_VST3_MAGIC: int = 0xFEED5EEE
_VST2_MAGIC: int = 0xFEEDFACE
_TRAILER: bytes = b"\x00" * 6       # REAPER's program trailer line for an unnamed program
_STATE_TAIL: bytes = b"\x00" * 8    # what Sforzando's state carries after the zlib stream
_STATE_LEN_AT: int = 32             # header offset of the state length: no inputs, two outputs
_WRAP: int = 128                    # REAPER's base64 columns


def _lines(header: bytes, state: bytes, trailer: bytes) -> list[str]:
    body: str = base64.b64encode(state).decode()
    return ["    " + base64.b64encode(header).decode(),
            *(f"    {body[i:i + _WRAP]}" for i in range(0, len(body), _WRAP)),
            "    " + base64.b64encode(trailer).decode()]


def _state(sfz: str, *, d_override: int | None = None, cegp_copies: int = 1) -> bytes:
    """A Sforzando plugin state carrying one `<Slot name="{sfz}">`. `d_override` forges a
    wrong D length field; `cegp_copies` forges a second CEGP -- both for the rejects."""
    xml: bytes = f'<AITblock><Slot id="0" name="{sfz}" poly="64"/></AITblock>'.encode()
    z: bytes = zlib.compress(xml, 9)
    cegp: bytes = (b"CEGP" + struct.pack("<I", len(xml)) + z) * cegp_copies
    d: int = d_override if d_override is not None else len(cegp)
    return struct.pack("<IIII", d + 8, 1, 0, d) + cegp + _STATE_TAIL


def _sforzando_block(sfz: str, *, misdeclare: int = 0, **kw: object) -> list[str]:
    """`misdeclare` forges a header whose state length is off by that many bytes."""
    state: bytes = _state(sfz, **kw)  # type: ignore[arg-type]
    header: bytes = (struct.pack("<IIII", _SFORZANDO_ID, _VST3_MAGIC, 0, 2)
                     + struct.pack("<QQ", 1, 2)
                     + struct.pack("<III", len(state) + misdeclare, 1, 0xFFFF))
    head: str = '  <VST "VST3i: sforzando (Plogue Art et Technologie, Inc)" sforzando.vst3 0 "" 1{2} ""'
    return [head, *_lines(header, state, _TRAILER), "  >"]


def _native_block() -> list[str]:
    """A non-Sforzando FX block: its state has no CEGP (a ReaVerb stand-in, VST2 header)."""
    state: bytes = b"REAVERB-native-state-no-cegp-here" * 3
    header: bytes = (struct.pack("<III", 1, _VST2_MAGIC, 2) + struct.pack("<QQ", 1, 2)
                     + struct.pack("<I", 2) + struct.pack("<QQ", 1, 2)
                     + struct.pack("<III", len(state), 1, 0x100000))
    return ['  <VST "VST: ReaVerb (Cockos)" reaverb.dll 0 "" 99{0} ""',
            *_lines(header, state, b"\x00\x00\x10\x00\x00\x00"), "  >"]


def _write(tmp: Path, *blocks: list[str]) -> Path:
    lines: list[str] = ["<REAPER_PROJECT 0.1>", "  <TRACK"]
    for b in blocks:
        lines += b
    lines += ["  >", ">"]
    p: Path = tmp / "inst.rpp"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def _written_block(path: Path) -> tuple[list[str], bytes, bytes, bytes]:
    """The first Sforzando block of a written file, decoded WITHOUT the codec: its base64
    lines, header, state and trailer -- an independent reading of what was written."""
    lines: list[str] = path.read_text(encoding="utf-8").splitlines()
    start: int = next(i for i, ln in enumerate(lines) if "<VST" in ln and "sforzando" in ln)
    close: int = next(i for i in range(start, len(lines)) if lines[i].strip() == ">")
    b64: list[str] = [ln.strip() for ln in lines[start + 1:close]]
    decoded: list[bytes] = [base64.b64decode(s) for s in b64]
    return b64, decoded[0], b"".join(decoded[1:-1]), decoded[-1]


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


def check_rewrite_declares_the_new_state_length_in_reaper_layout(tmp_path: Path) -> None:
    """The header's state length follows the rebuilt state (#0367): read back without the
    codec, it equals the state lines' length, the state is wrapped at 128 columns, and the
    program trailer is still its own last line. Lengthening the path makes it non-vacuous."""
    p = _write(tmp_path, _sforzando_block("D:/lib/Bass.sfz"))
    remaps = (("D:/lib/", "P:/a/much/longer/relocated/sample/library/root/"),)
    p.write_text(repoint_file(p, remaps).new_text, encoding="utf-8")
    b64, header, state, trailer = _written_block(p)
    assert len(state) != len(_state("D:/lib/Bass.sfz"))
    assert struct.unpack_from("<I", header, _STATE_LEN_AT)[0] == len(state)
    assert trailer == _TRAILER
    assert len(b64) >= 4 and all(len(s) == _WRAP for s in b64[1:-2])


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


# --- the committed fx_sources ----------------------------------------------

def check_committed_fx_sources_read_and_rewrite_under_the_frame(tmp_path: Path) -> None:
    """Every committed fx_source satisfies the frame the codec asserts (reading refuses
    otherwise), and each Sforzando one survives a real relocation of its slot path: the
    rewritten file reads back, through the same asserts, with the new path."""
    files: list[Path] = sorted(_FX_SOURCES.glob("*.rpp"))
    assert files, f"no committed fx_sources under {_FX_SOURCES}"
    rewritten: int = 0
    for src in files:
        slots = repoint_file(src, ()).slots
        if not slots:
            continue  # a reverb bus: native FX only
        remaps = tuple((s.old[:3], s.old[:3] + "relocated/library/") for s in slots)
        result = repoint_file(src, remaps)
        copy: Path = tmp_path / src.name
        copy.write_text(result.new_text, encoding="utf-8")
        assert [s.old for s in repoint_file(copy, ()).slots] == [s.new for s in result.slots]
        rewritten += 1
    assert rewritten > 0, "no committed fx_source carries a Sforzando slot"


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


def check_rejects_a_header_that_misdeclares_its_state(tmp_path: Path) -> None:
    """FALSIFIABLE (#0367): a header whose declared state length disagrees with the state
    lines is a frame REAPER never writes, and it is refused on READ -- before any slot path
    is trusted, let alone rewritten."""
    p = _write(tmp_path, _sforzando_block("D:/lib/Bass.sfz", misdeclare=2))
    with pytest.raises(AssertionError, match="header declares"):
        repoint_file(p, ())
