# Duration convention: whole-note units.

"""The general canon SPEC resolution, split from `brief_resolver` (M008): the genre's
`canon:` block (v1 translated, v2 or a preset parsed) into `ResolvedBrief.canon_spec`,
beside the shipped `CanonLock` through the staged migration (canon_engine.md section 11).
"""

from fractions import Fraction
from pathlib import Path

from canon.canon_spec import spec_from_block
from common.domain import CanonSpec
from brief.brief_resolver_instrument import InstrumentResolution

# The shared physical body every voice of a keyboard genre rides (the keyboard formations,
# data/formations/keyboard_*.yaml: every part on ONE body). The exact id is irrelevant to the
# canon crossing refusal, which only reads body EQUALITY; a single constant expresses "all one
# body" without re-reading the formation that owns `Instrument.body`.
_CANON_KEYBOARD_BODY = "keyboard"


def _canon_voice_bodies(
    *, instrument: InstrumentResolution, voice_count: int,
) -> dict[int, str]:
    """Per-voice physical-body id for the canon crossing refusal (design section 6). A
    keyboard (the binding seats no single-line player: `FormationBinding.single_line_stems`
    None) rides ONE body -- all voices share it. A consort of single-line players gives voice i
    the body of its stem i; two voices on the same-named instrument share a body. (An exact
    `.body` grouping across DISTINCT instruments is deferred to Stage 3, when a shared-body
    multi-instrument consort is first auditioned; no current or Stage-0 consort has one, so the
    name-equivalence here never yields a false refusal.)"""
    if instrument.line_stems is None:
        return {v: _CANON_KEYBOARD_BODY for v in range(voice_count)}
    return {v: name for v, name in enumerate(instrument.line_stems)}


def resolve_canon_spec(
    *, merged: dict, genres_dir: Path, metre: tuple[int, int], voice_count: int,
    instrument: InstrumentResolution,
) -> CanonSpec | None:
    """The general canon SPEC, or None when the genre declares no `canon:` block."""
    block: object = merged.get("canon")
    if block is None:
        return None
    ground_raw: object = merged.get("ground")
    return spec_from_block(
        block=block, presets_dir=genres_dir.parent / "canon" / "presets",
        voice_count=voice_count, bar_length=Fraction(metre[0], metre[1]),
        voice_bodies=_canon_voice_bodies(instrument=instrument, voice_count=voice_count),
        ground=(None if ground_raw is None else tuple(ground_raw)),
    )
