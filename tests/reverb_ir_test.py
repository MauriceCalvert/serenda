"""Checks for `publisher.reverb_ir` -- reading the impulse-response path out of a
reverb-bus REAPER project so a missing room fails LOUDLY instead of hanging a
headless render on a modal dialog, or rendering silently dry past it (#0240).

Every negative here is a reject fixture (E007): the read must refuse a bus with no
FILELDR block, a hand-patched length prefix, two ReaVerb instances, an unterminated
VST block, and -- the one that matters at render time -- an IR that is not on disk.

The committed asset is checked for SHAPE, not for the existence of its absolute
path: that path is machine-specific by design (reaper.yaml S3.1), so asserting it
here would bind the suite to one machine. Existence is asserted at render time,
which is where it can do something about it.
"""
import base64
import struct
from pathlib import Path

import pytest

from publisher.reverb_ir import (assert_impulse_response_present,
                                 impulse_response_path)

_ROOT: Path = Path(__file__).resolve().parent.parent
_BUS: Path = _ROOT / "src" / "publisher" / "fx_sources" / "reverb_bus.rpp"
_KIND: int = 60          # ReaVerb's file-kind field, ahead of the path
_PREAMBLE: bytes = b"bver" + b"\x00" * 16   # ReaVerb state ahead of the FILELDR block


def _state(path: str, *, block_len: int | None = None) -> bytes:
    """A ReaVerb state naming `path`. `block_len` overrides the length prefix, which
    is how a hand-patched chunk is simulated."""
    encoded: bytes = path.encode("utf-8") + b"\x00"
    declared: int = len(encoded) + 4 if block_len is None else block_len
    return (_PREAMBLE + b"FILELDR\x00"
            + struct.pack("<II", declared, _KIND) + encoded)


def _rpp(*states: bytes) -> str:
    """A minimal reverb-bus project holding one ReaVerb <VST> block per state."""
    blocks: list[str] = []
    for state in states:
        chunk: str = base64.b64encode(state).decode("ascii")
        blocks.append(
            '      <VST "VST: ReaVerb (Cockos)" reaverb.dll 0 "" 1<2> ""\n'
            f"        {chunk}\n"
            "        AAAQAAAA\n"
            "      >")
    body: str = "\n".join(blocks)
    return ('<REAPER_PROJECT 0.1 "7.78" 1 0\n'
            "  <TRACK {G}\n    <FXCHAIN\n" + body + "\n    >\n  >\n>")


def check_the_path_is_read_out_of_the_base64_state() -> None:
    wanted: str = r"D:\rooms\st_margarets.wav"
    assert impulse_response_path(rpp_text=_rpp(_state(wanted))) == Path(wanted)


def check_the_committed_reverb_bus_names_an_impulse_response() -> None:
    """The shipped room must name a `.wav` inside an `ir/` directory. Shape only --
    the absolute path itself is machine-specific and is checked at render time."""
    ir: Path = impulse_response_path(rpp_text=_BUS.read_text(encoding="utf-8"))
    assert ir.suffix == ".wav", f"the reverb bus names {ir}, which is not a wav IR"
    assert ir.parent.name == "ir", f"the reverb bus names {ir}, not an ir/ asset"


def check_the_repo_carries_the_ir_the_committed_bus_names() -> None:
    """The room travels WITH the repo: whatever absolute path the chunk carries, a
    file of that name must be committed under fx_sources/ir, or a fresh clone has
    no way to re-point the bus at anything."""
    ir: Path = impulse_response_path(rpp_text=_BUS.read_text(encoding="utf-8"))
    assert (_BUS.parent / "ir" / ir.name).exists(), (
        f"the committed bus names {ir.name}, which is not under {_BUS.parent / 'ir'}")


def check_a_missing_impulse_response_is_refused_before_reaper(
        tmp_path: Path) -> None:
    """The reject fixture the finding demands: the render must not reach REAPER."""
    bus: Path = tmp_path / "bus.rpp"
    absent: str = str(tmp_path / "gone" / "nowhere.wav")
    bus.write_text(_rpp(_state(absent)), encoding="utf-8")
    with pytest.raises(AssertionError, match="nowhere.wav"):
        assert_impulse_response_present(rpp_path=bus)


def check_a_present_impulse_response_is_accepted(tmp_path: Path) -> None:
    ir: Path = tmp_path / "room.wav"
    ir.write_bytes(b"RIFF")
    bus: Path = tmp_path / "bus.rpp"
    bus.write_text(_rpp(_state(str(ir))), encoding="utf-8")
    assert assert_impulse_response_present(rpp_path=bus) == ir


def check_a_bus_naming_no_impulse_response_is_refused() -> None:
    """No FILELDR block at all: the convolution is empty, so the render would be dry
    while reporting success -- exactly the failure #0240 is about."""
    with pytest.raises(AssertionError, match="no impulse response"):
        impulse_response_path(rpp_text=_rpp(_PREAMBLE))


def check_a_hand_patched_length_prefix_is_refused() -> None:
    """A text substitution inside the base64 moves the path without moving its length
    prefix. That must be rejected, not silently read as a truncated path."""
    stale: bytes = _state(r"D:\rooms\st_margarets.wav", block_len=9)
    with pytest.raises(AssertionError, match="hand-patched"):
        impulse_response_path(rpp_text=_rpp(stale))


def check_two_reaverb_instances_are_refused() -> None:
    """One shared room, configured once (reverb_setup.md); two is ambiguous."""
    both: str = _rpp(_state(r"D:\a.wav"), _state(r"D:\b.wav"))
    with pytest.raises(AssertionError, match="exactly ONE ReaVerb"):
        impulse_response_path(rpp_text=both)


def check_an_unterminated_vst_block_is_refused() -> None:
    """Every closing line stripped: the walk runs off the end of the file rather
    than mistaking a later `>` for the VST's own."""
    text: str = _rpp(_state(r"D:\a.wav"))
    kept: list[str] = [ln for ln in text.split("\n") if ln.strip() != ">"]
    with pytest.raises(AssertionError, match="never closed"):
        impulse_response_path(rpp_text="\n".join(kept))
