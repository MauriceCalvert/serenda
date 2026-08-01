"""Read the impulse-response path out of a saved reverb-bus REAPER project.

ReaVerb stores its IR as an ABSOLUTE, machine-specific path inside an opaque
base64 VST state chunk, so a grep for the filename cannot see it and a moved
asset goes undetected. REAPER answers a missing IR with a modal "Replace missing
file" dialog, which a headless `-renderproject` cannot answer: the render BLOCKS
FOREVER rather than failing, and a render that gets past the dialog runs on with
the convolution offline, reports success, and produces a DRY file (#0240). This
module reads the path so `tools/reaper_render.py` can assert it exists BEFORE
invoking REAPER -- which turns an infinite hang into a message naming the file.

READ-ONLY by design. The chunk is REAPER's to write (operator ruling
2026-08-01): the asset is re-pointed by opening it in REAPER and re-saving,
never by hand-patching a length-prefixed field inside the base64.

Format basis: ReaVerb's state carries a `FILELDR` block -- the tag, a uint32
block length, a uint32 file-kind field, then the NUL-terminated path. The block
length is checked against the path it precedes, so a chunk that WAS hand-patched
is rejected loudly instead of yielding a truncated path.
"""
import base64
from pathlib import Path

_REAVERB_HEADER: str = '<VST "VST: ReaVerb'
_IR_TAG: bytes = b"FILELDR\x00"
_LEN_PREFIX_BYTES: int = 4        # uint32: the FILELDR block length
_KIND_FIELD_BYTES: int = 4        # uint32: ReaVerb's file-kind field, ahead of the path
_TERMINATOR_BYTES: int = 1        # the path's trailing NUL
_LITTLE: str = "little"


def _reaverb_state_base64(*, rpp_text: str) -> str:
    """The base64 leaf lines of the project's one ReaVerb instance, concatenated."""
    lines: list[str] = rpp_text.split("\n")
    opens: list[int] = [i for i, line in enumerate(lines)
                        if line.strip().startswith(_REAVERB_HEADER)]
    assert len(opens) == 1, (
        f"a reverb bus must hold exactly ONE ReaVerb instance, found {len(opens)}; "
        f"the shared convolution room is configured once by hand "
        f"(docs/Tier5_Guides/reverb_setup.md)")
    body: list[str] = []
    for line in lines[opens[0] + 1:]:
        if line.strip() == ">":
            return "".join(body)
        body.append(line.strip())
    assert False, (
        "the ReaVerb <VST> block is never closed; the reverb-bus .rpp is malformed "
        "and REAPER did not write it")


def impulse_response_path(*, rpp_text: str) -> Path:
    """The absolute IR path ReaVerb will open, decoded out of its VST state."""
    state: bytes = base64.b64decode(_reaverb_state_base64(rpp_text=rpp_text))
    at: int = state.find(_IR_TAG)
    assert at >= 0, (
        "the reverb bus names no impulse response: ReaVerb's state carries no "
        "FILELDR block, so its convolution is empty and every render through this "
        "bus is DRY. Load the IR in REAPER and re-save the project.")
    head: int = at + len(_IR_TAG)
    block_len: int = int.from_bytes(
        state[head:head + _LEN_PREFIX_BYTES], _LITTLE)
    raw: bytes = state[head + _LEN_PREFIX_BYTES + _KIND_FIELD_BYTES:]
    end: int = raw.find(b"\x00")
    assert end >= 0, (
        "the ReaVerb IR path has no NUL terminator; the VST state is truncated")
    assert block_len == _KIND_FIELD_BYTES + end + _TERMINATOR_BYTES, (
        f"the ReaVerb FILELDR block claims {block_len} bytes but the path that "
        f"follows it is {end} characters, so the base64 was hand-patched without "
        f"updating its length prefix. Re-point the IR by opening the project in "
        f"REAPER and re-saving it (operator ruling 2026-08-01), never by editing "
        f"the chunk.")
    return Path(raw[:end].decode("utf-8"))


def assert_impulse_response_present(*, rpp_path: Path) -> Path:
    """Refuse a reverb render whose IR is missing, BEFORE REAPER is invoked."""
    ir: Path = impulse_response_path(
        rpp_text=rpp_path.read_text(encoding="utf-8"))
    assert ir.exists(), (
        f"the reverb bus {rpp_path} names an impulse response that is not there:\n"
        f"    {ir}\n"
        f"REAPER meets a missing IR with a modal 'Replace missing file' dialog that "
        f"a headless -renderproject cannot answer, so this render would HANG; "
        f"dismissed, it renders DRY and still reports success. The path is absolute "
        f"and machine-specific by design (reaper.yaml S3.1) -- open the bus in "
        f"REAPER, re-point ReaVerb at the IR, re-save. Or pass --no-reverb to render "
        f"dry deliberately.")
    return ir
