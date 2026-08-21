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
  remap, rebuild the ``CEGP`` container, and return the new text (the caller writes).

Bullet-proof by construction: it touches only VST blocks whose state is a Sforzando
``CEGP`` chunk (a ReaVerb/ReaEQ block is left untouched), the codec asserts the exact
frame invariants and REFUSES on anything else, and every rewrite is re-decoded and
verified before it is ever written. No engine imports -- pure ``.rpp`` bytes.
"""
import dataclasses
from pathlib import Path

from publisher.rpp_sforzando_cegp import (
    CEGP, SLOT_PATH, decode_state, inflate, rebuild_state, encode_block, vst_blocks,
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
    chunk: bytes = decode_state(b64_lines)
    if CEGP not in chunk:
        return lines, []  # a native FX (ReaVerb/ReaEQ), not Sforzando
    inflated, _, _ = inflate(chunk)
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
        lines = encode_block(lines, header, close, rebuild_state(chunk, new_inflated))
    return lines, slots


def repoint_file(
    path: Path,
    remaps: tuple[Remap, ...],
    *,
    check_exists: bool = False,
) -> FileResult:
    """Read *path*, repoint every Sforzando slot by *remaps*, and return a
    ``FileResult``. Pure: computes the rewritten text but never writes it (the caller
    decides). ``check_exists`` stamps each slot with whether its target ``.sfz`` is
    present on disk. Blocks are rewritten LAST-to-FIRST so a splice never invalidates
    an earlier block's line indices."""
    lines: list[str] = path.read_text(encoding="utf-8").splitlines()
    found: list[tuple[int, SlotResult]] = []
    for header, close in reversed(vst_blocks(lines)):
        lines, slots = _repoint_block(lines, header, close, remaps, check_exists)
        found.extend((header, s) for s in slots)
    ordered: list[SlotResult] = [s for _, s in sorted(found, key=lambda hs: hs[0])]
    changed: bool = any(s.changed for s in ordered)
    new_text: str | None = ("\n".join(lines) + "\n") if changed else None
    return FileResult(path=path, slots=tuple(ordered), new_text=new_text)
