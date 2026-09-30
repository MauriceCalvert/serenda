"""`brief_resolver_instrument.resolve_instrument` threads the consort binding's single-line stems
(`InstrumentResolution.line_stems`, the binding's `FormationBinding.single_line_stems`; docs/Tier3_Design/
nvoice_parts.md S10.6 item 158): the canon's voice bodies read it. A consort of single-line players names each part's
stem (harp: two parts on ONE body, yet single-line); a keyboard consort and no consort give None. The consorts named
are data (M010 binds `src/`); every expected stem is read from the consort file, never copied from it.
"""
from __future__ import annotations

import yaml

from brief.brief_resolver_instrument import resolve_instrument
from common.constants import CONSORTS_DIR
from common.formation_binding import load_default_formation
from mix.consort import consort_voice_count

_SINGLE_LINE_CONSORT: str = "harp"
_KEYBOARD_CONSORT: str = "harpsichord"


def _row_stems(consort: str) -> tuple[str, ...]:
    """Each row's `instrument:`, in row order, read straight from `data/consorts/<consort>.yaml`."""
    doc: dict = yaml.safe_load((CONSORTS_DIR / f"{consort}.yaml").read_text(encoding="utf-8"))
    return tuple(str(v["instrument"]) for v in doc["voices"])


def check_a_single_line_consort_threads_its_stems() -> None:
    got = resolve_instrument(merged={"consort": _SINGLE_LINE_CONSORT},
                             voice_count=consort_voice_count(_SINGLE_LINE_CONSORT))
    assert got.line_stems == _row_stems(_SINGLE_LINE_CONSORT), got


def check_a_keyboard_consort_threads_no_stems() -> None:
    """REJECT a `consort is not None` predicate: every part on a keyboard's hand, so no single-line stem."""
    got = resolve_instrument(merged={"consort": _KEYBOARD_CONSORT}, voice_count=consort_voice_count(_KEYBOARD_CONSORT))
    assert got.consort == _KEYBOARD_CONSORT and got.line_stems is None, got


def check_no_consort_threads_no_stems() -> None:
    """A consort-less genre composes on the default binding, at its formation's part count."""
    got = resolve_instrument(merged={}, voice_count=len(load_default_formation().parts))
    assert got.consort is None and got.line_stems is None, got
