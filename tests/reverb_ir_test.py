"""Checks for `publisher.reverb_ir` -- the impulse response a reverb-bus REAPER project
convolves with: reading it out of ReaVerb's VST state, pointing it at the repo's own copy for a
render, and refusing a render whose IR is not on disk (#0240, #0470).

Every negative here is a reject fixture (E007): the read must refuse a bus with no FILELDR block,
two FILELDR blocks, a length prefix that disagrees with its path, bytes after the path, a
non-ASCII path, two ReaVerb instances and an unterminated VST block; the render must refuse a bus
whose IR is not in `ir/` beside it, a project whose IR is not on disk, a bus whose ReaVerb passes
its dry signal (the chamber bus's slap until 2026-09-25) and a bus whose Wet is -inf.

The committed buses are checked through the render's own route: whatever absolute path their
chunks carry, the render must find the named IR in the repo and point ReaVerb at it. That is
machine-independent, so the suite can assert it.
"""
import base64
import struct
from pathlib import Path

import pytest

from publisher.reverb_ir import (
    assert_impulse_response_present, impulse_response_path, reaverb_gains, render_bus_text,
    with_impulse_response, with_reaverb_gains,
)
from publisher.rpp_sforzando_cegp import decode_block, vst_blocks

_ROOT: Path = Path(__file__).resolve().parent.parent
_FX: Path = _ROOT / "src" / "publisher" / "fx_sources"
_KIND: int = 60                                   # ReaVerb's file-kind field, ahead of the path
_ONE: bytes = b"\x00\x00\x80\x3f"                  # 1.0, a little-endian f32
_ZERO: bytes = b"\x00\x00\x00\x00"
# 40 bytes, as REAPER writes them for a wet-only bus: -9.0, Wet 1.0, Dry 0.0, then seven 1.0s.
_PARAMS: bytes = b"\x00\x00\x10\xc1" + _ONE + _ZERO + _ONE * 7
_TRAILER: bytes = b"\x00\x00\x10\x00\x00\x00"


def _state(path: str, *, block_len: int | None = None, tail: bytes = b"",
           tags: int = 1, params: bytes = _PARAMS) -> bytes:
    """A ReaVerb state naming *path*. *block_len* overrides the length prefix (a hand-patched
    chunk), *tail* appends bytes after the path, *tags* repeats the FILELDR block, *params* replaces
    the 40 parameter bytes."""
    encoded: bytes = path.encode("utf-8") + b"\x00"
    declared: int = len(encoded) + 4 if block_len is None else block_len
    block: bytes = b"FILELDR\x00" + struct.pack("<II", declared, _KIND) + encoded
    return params + block * tags + tail


def _params(wet: float, dry: float) -> bytes:
    return _PARAMS[:4] + struct.pack("<ff", wet, dry) + _PARAMS[12:]


def _header(state_len: int) -> bytes:
    """REAPER's VST frame header: id, magic, two input pins, two output pins, the state length."""
    return (struct.pack("<II", 0x72656276, 0xFEED5EEE) + struct.pack("<I", 2)
            + struct.pack("<QQ", 1, 2) + struct.pack("<I", 2) + struct.pack("<QQ", 1, 2)
            + struct.pack("<I", state_len) + struct.pack("<Q", 0x00100000_00000001))


def _rpp(*states: bytes) -> str:
    """A minimal reverb-bus project holding one ReaVerb <VST> block per state."""
    blocks: list[str] = []
    for state in states:
        blocks.append(
            '      <VST "VST: ReaVerb (Cockos)" reaverb.dll 0 "" 1<2> ""\n'
            f"        {base64.b64encode(_header(len(state))).decode()}\n"
            f"        {base64.b64encode(state).decode()}\n"
            f"        {base64.b64encode(_TRAILER).decode()}\n"
            "      >")
    return ('<REAPER_PROJECT 0.1 "7.78" 1 0\n'
            "  <TRACK {G}\n    <FXCHAIN\n" + "\n".join(blocks) + "\n    >\n  >\n>")


def _reaverb_frame(text: str) -> tuple[bytes, bytes, bytes]:
    lines: list[str] = text.split("\n")
    ((h, c),) = [(h, c) for h, c in vst_blocks(lines) if "ReaVerb" in lines[h]]
    return decode_block([lines[i].strip() for i in range(h + 1, c)])


# --- reading ------------------------------------------------------------------------------------

def check_the_path_is_read_out_of_the_vst_state() -> None:
    wanted: str = r"D:\rooms\st_margarets.wav"
    assert impulse_response_path(rpp_text=_rpp(_state(wanted))) == Path(wanted)


def check_a_bus_naming_no_impulse_response_is_refused() -> None:
    """No FILELDR block: the convolution is empty, so the render would be dry while reporting
    success -- exactly the failure #0240 is about."""
    with pytest.raises(AssertionError, match="0 FILELDR blocks"):
        impulse_response_path(rpp_text=_rpp(_PARAMS))


def check_two_fileldr_blocks_are_refused() -> None:
    with pytest.raises(AssertionError, match="2 FILELDR blocks"):
        impulse_response_path(rpp_text=_rpp(_state(r"D:\a.wav", tags=2)))


def check_a_hand_patched_length_prefix_is_refused() -> None:
    """A text substitution inside the chunk moves the path without moving its length prefix."""
    with pytest.raises(AssertionError, match="not REAPER's own"):
        impulse_response_path(rpp_text=_rpp(_state(r"D:\rooms\st_margarets.wav", block_len=9)))


def check_bytes_after_the_path_are_refused() -> None:
    """An unknown layout: rewriting the path would move data REAPER expects in place."""
    with pytest.raises(AssertionError, match="bytes follow ReaVerb's IR path"):
        impulse_response_path(rpp_text=_rpp(_state(r"D:\a.wav", tail=b"\x01\x02")))


def check_a_non_ascii_path_is_refused() -> None:
    with pytest.raises(AssertionError, match="not ASCII"):
        impulse_response_path(rpp_text=_rpp(_state("D:\\salle\u00e9.wav")))


def check_two_reaverb_instances_are_refused() -> None:
    """One shared room, configured once (reverb_setup.md); two is ambiguous."""
    with pytest.raises(AssertionError, match="exactly ONE ReaVerb"):
        impulse_response_path(rpp_text=_rpp(_state(r"D:\a.wav"), _state(r"D:\b.wav")))


def check_an_unterminated_vst_block_is_refused() -> None:
    kept: list[str] = [ln for ln in _rpp(_state(r"D:\a.wav")).split("\n") if ln.strip() != ">"]
    with pytest.raises(AssertionError, match="unterminated"):
        impulse_response_path(rpp_text="\n".join(kept))


# --- rewriting ----------------------------------------------------------------------------------

def _outside_the_chunk(text: str) -> list[str]:
    return [ln for ln in text.split("\n") if not ln.startswith("        ")]


@pytest.mark.parametrize("new", [r"D:\x.wav", r"D:\a\much\longer\path\to\the\room\st_margarets.wav"])
def check_a_rewrite_changes_only_the_path_and_its_lengths(new: str) -> None:
    """HOLD: shorter and longer paths. The parameters, kind field and trailer are kept byte for
    byte, the FILELDR length and the header's state length follow the path, and every line
    outside the ReaVerb block is untouched."""
    old_text: str = _rpp(_state(r"D:\projects\Barok\old\ir\st_margarets.wav"))
    new_text: str = with_impulse_response(rpp_text=old_text, ir=Path(new))
    assert impulse_response_path(rpp_text=new_text) == Path(new)
    header, state, trailer = _reaverb_frame(new_text)
    assert state == _state(new) and trailer == _TRAILER
    assert header == _header(len(_state(new)))
    assert _outside_the_chunk(new_text) == _outside_the_chunk(old_text)


def check_rewriting_to_the_same_path_is_the_identity() -> None:
    text: str = _rpp(_state(r"D:\rooms\a.wav"))
    assert with_impulse_response(rpp_text=text, ir=Path(r"D:\rooms\a.wav")) == text


def check_a_rewrite_refuses_a_path_it_cannot_encode() -> None:
    with pytest.raises(AssertionError, match="must be ASCII"):
        with_impulse_response(rpp_text=_rpp(_state(r"D:\a.wav")), ir=Path("D:\\salle\u00e9.wav"))


# --- the wet and dry gains ------------------------------------------------------------------------

def check_the_gains_are_read_out_of_the_vst_state() -> None:
    text: str = _rpp(_state(r"D:\a.wav", params=_params(0.25, 1.0)))
    assert reaverb_gains(rpp_text=text) == (0.25, 1.0)


def check_setting_the_gains_changes_only_their_eight_bytes() -> None:
    """HOLD: the chamber bus's own repair, Dry 1.0 -> 0.0 at Wet 0.2512. Every other parameter
    byte, the path, the kind and the trailer are kept."""
    old_text: str = _rpp(_state(r"D:\rooms\a.wav", params=_params(0.25, 1.0)))
    new_text: str = with_reaverb_gains(rpp_text=old_text, wet=0.25, dry=0.0)
    assert reaverb_gains(rpp_text=new_text) == (0.25, 0.0)
    _, state, trailer = _reaverb_frame(new_text)
    assert state == _state(r"D:\rooms\a.wav", params=_params(0.25, 0.0)) and trailer == _TRAILER
    assert _outside_the_chunk(new_text) == _outside_the_chunk(old_text)


def _bus(tmp_path: Path, params: bytes) -> Path:
    (tmp_path / "ir").mkdir()
    (tmp_path / "ir" / "room.wav").write_bytes(b"RIFF")
    bus: Path = tmp_path / "bus.rpp"
    bus.write_text(_rpp(_state(r"D:\old\ir\room.wav", params=params)), encoding="utf-8")
    return bus


def check_the_render_refuses_a_bus_that_passes_its_dry_signal(tmp_path: Path) -> None:
    """MUST-REJECT: the chamber bus as committed until 2026-09-25 (Wet 0.2512, Dry 1.0), which
    replayed every voice one pre-delay late at the send's own level."""
    with pytest.raises(AssertionError, match="passes ReaVerb's DRY signal"):
        render_bus_text(rpp_path=_bus(tmp_path, _params(0.25118864, 1.0)))


def check_the_render_refuses_a_bus_with_no_wet_signal(tmp_path: Path) -> None:
    """MUST-REJECT: Wet -inf renders dry while reporting a room."""
    with pytest.raises(AssertionError, match="Wet at -inf"):
        render_bus_text(rpp_path=_bus(tmp_path, _params(0.0, 0.0)))


# --- the render's route -------------------------------------------------------------------------

def check_the_render_points_a_stale_bus_at_the_ir_beside_it(tmp_path: Path) -> None:
    """HOLD, the #0470 case: the chunk names a checkout that no longer exists; the render finds
    the IR of that name in ir/ beside the bus and writes its real path."""
    (tmp_path / "ir").mkdir()
    ir: Path = tmp_path / "ir" / "room.wav"
    ir.write_bytes(b"RIFF")
    bus: Path = tmp_path / "bus.rpp"
    bus.write_text(_rpp(_state(r"D:\projects\Barok\gone\ir\room.wav")), encoding="utf-8")
    text, found = render_bus_text(rpp_path=bus)
    assert found == ir.resolve()
    assert impulse_response_path(rpp_text=text) == ir.resolve()
    assert assert_impulse_response_present(rpp_text=text, where="the test project") == ir.resolve()
    assert "Barok" not in str(impulse_response_path(rpp_text=text))
    assert impulse_response_path(rpp_text=bus.read_text(encoding="utf-8")).name == "room.wav"
    assert "Barok" in str(impulse_response_path(rpp_text=bus.read_text(encoding="utf-8"))), (
        "a render never rewrites the committed bus")


def check_the_render_refuses_a_bus_whose_ir_is_not_beside_it(tmp_path: Path) -> None:
    """MUST-REJECT: the named IR is not in the repo's ir/ -- nothing to point ReaVerb at."""
    bus: Path = tmp_path / "bus.rpp"
    bus.write_text(_rpp(_state(r"D:\old\ir\room.wav")), encoding="utf-8")
    with pytest.raises(AssertionError, match="'room.wav', which is not in"):
        render_bus_text(rpp_path=bus)


def check_a_project_naming_a_missing_ir_is_refused_before_reaper(tmp_path: Path) -> None:
    """MUST-REJECT: the render must not reach REAPER, which would hang on a modal dialog."""
    absent: str = str(tmp_path / "gone" / "nowhere.wav")
    with pytest.raises(AssertionError, match="nowhere.wav"):
        assert_impulse_response_present(rpp_text=_rpp(_state(absent)), where="the test project")


@pytest.mark.parametrize("bus", ["reverb_bus.rpp", "reverb_bus_organ.rpp"])
def check_every_committed_bus_renders_with_the_repos_own_ir(bus: str) -> None:
    """HOLD on the shipped buses, whatever machine path their chunks carry: the render resolves
    their IR inside this checkout, and the rewritten chunk reads back as that file."""
    text, ir = render_bus_text(rpp_path=_FX / bus)
    assert ir.parent == (_FX / "ir").resolve() and ir.suffix == ".wav" and ir.is_file()
    assert impulse_response_path(rpp_text=text) == ir
