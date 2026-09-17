r"""Repoint the SFZ sample-library paths baked into REAPER ``.rpp`` files.

Every consort instrument in ``src/publisher/fx_sources/`` is a saved REAPER project
whose one track hosts the **Sforzando** VST3 sampler, and Sforzando stores *which*
``.sfz`` patch it loaded as an **absolute path**. That path is not plain text in the
``.rpp``: it lives inside the plugin's opaque state chunk -- base64 in the file,
which decodes to a small REAPER frame wrapping a ``CEGP`` container whose payload is
a zlib-compressed XML ``<Slot name="...sfz">`` (frame details in
:mod:`publisher.rpp_sforzando_cegp`). Move a sample library (e.g. off the repo tree
onto ``P:\``) and every render silently loads nothing unless those baked paths are
repointed.

This module is the public surgeon:

* ``repoint_file`` -- read a ``.rpp``, rewrite each Sforzando slot path by prefix
  remap, rebuild the plugin state and the header length that declares it, and return
  the new text (the caller writes).

It touches only VST blocks whose state is a Sforzando ``CEGP`` chunk (a ReaVerb/ReaEQ
block is left untouched), the codec asserts the exact frame invariants -- the header's
declared state length included -- and REFUSES on anything else, and every rewrite is
re-decoded and verified before it is ever written. No engine imports -- pure ``.rpp``
bytes.
"""
import dataclasses
from pathlib import Path

from publisher.rpp_sforzando_cegp import (
    SLOT_PATH, decode_block, encode_block, inflate, is_sforzando, rebuild_state, vst_blocks,
)

# A prefix remap: any slot path beginning with ``src`` is repointed under ``dst``.
Remap = tuple[str, str]


@dataclasses.dataclass(frozen=True)
class SlotResult:
    """One Sforzando slot in a ``.rpp``: its old path, the repointed path, and
    whether that target ``.sfz`` exists on disk (``None`` when not checked)."""
    old: str
    new: str
    exists: bool | None

    @property
    def changed(self) -> bool:
        return self.old != self.new


@dataclasses.dataclass(frozen=True)
class FileResult:
    """The outcome of processing one ``.rpp``: every Sforzando slot found, and the
    rewritten file text (``None`` when nothing changed)."""
    path: Path
    slots: tuple[SlotResult, ...]
    new_text: str | None

    @property
    def changed(self) -> bool:
        return self.new_text is not None


def apply_remaps(path: str, remaps: tuple[Remap, ...]) -> str:
    """The first remap whose source prefix matches wins; unmatched paths are
    returned unchanged. Prefix-anchored so a remap is exact, not a loose substring."""
    for src, dst in remaps:
        if path.startswith(src):
            return dst + path[len(src):]
    return path


def _repoint_block(
    lines: list[str], header: int, close: int,
    remaps: tuple[Remap, ...], check_exists: bool,
) -> tuple[list[str], list[SlotResult]]:
    """Repoint one VST block. Returns the (possibly rewritten) lines and the slots
    found -- empty when the block is a native FX, not a Sforzando CEGP state."""
    b64_lines: list[str] = [lines[i].strip() for i in range(header + 1, close)]
    if not is_sforzando(b64_lines):
        return lines, []  # a native FX (ReaVerb/ReaEQ), not Sforzando
    vst_header, state, trailer = decode_block(b64_lines)
    inflated, _, _ = inflate(state)
    new_inflated: bytes = inflated
    slots: list[SlotResult] = []
    for match in SLOT_PATH.findall(inflated):
        old: str = match.decode()
        new: str = apply_remaps(old, remaps)
        exists: bool | None = Path(new).is_file() if check_exists else None
        slots.append(SlotResult(old=old, new=new, exists=exists))
        if new != old:
            new_inflated = new_inflated.replace(old.encode(), new.encode())
    if new_inflated != inflated:
        rebuilt: bytes = rebuild_state(state, new_inflated)
        lines = encode_block(lines, header, close, (vst_header, rebuilt, trailer))
    return lines, slots


def repoint_text(
    text: str,
    remaps: tuple[Remap, ...],
    *,
    check_exists: bool = False,
) -> tuple[str | None, tuple[SlotResult, ...]]:
    """Repoint every Sforzando slot in the ``.rpp`` *text* by *remaps*: the rewritten text
    (None when nothing changed) and the slots found, in file order. Pure. ``check_exists``
    stamps each slot with whether its target ``.sfz`` is present on disk. Blocks are rewritten
    LAST-to-FIRST so a splice never invalidates an earlier block's line indices."""
    lines: list[str] = text.splitlines()
    found: list[tuple[int, SlotResult]] = []
    for header, close in reversed(vst_blocks(lines)):
        lines, slots = _repoint_block(lines, header, close, remaps, check_exists)
        found.extend((header, s) for s in slots)
    ordered: tuple[SlotResult, ...] = tuple(s for _, s in sorted(found, key=lambda hs: hs[0]))
    changed: bool = any(s.changed for s in ordered)
    return (("\n".join(lines) + "\n") if changed else None), ordered


def repoint_file(
    path: Path,
    remaps: tuple[Remap, ...],
    *,
    check_exists: bool = False,
) -> FileResult:
    """Read *path* and repoint it by *remaps* (``repoint_text``). Pure: computes the rewritten
    text but never writes it (the caller decides)."""
    new_text, slots = repoint_text(path.read_text(encoding="utf-8"), remaps,
                                   check_exists=check_exists)
    return FileResult(path=path, slots=slots, new_text=new_text)
