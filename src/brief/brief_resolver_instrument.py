"""Resolve the consort binding (and refuse the retired `instrumentation:` key).

Extracted from brief_resolver.resolve (M008 size split): the consort validation, whose
stems fill `ResolvedBrief.instrumentation` for a consort of single-line players, and the binding's
`single_line_stems` the canon's voice bodies read (`line_stems`). brief_resolver re-imports
resolve_instrument. The former scalar `instrument_profile` parse was retired
(2026-07-10): the per-voice physical facts (leap, breath) now live in the
instrument YAML and flow through Scoring/VoiceCapability, not a genre-authored
keyboard scalar.
"""

from dataclasses import dataclass

from common.constants import CONSORTS_DIR, INSTRUMENTS_DIR
from common.domain_formation_binding import FormationBinding
from playability.playability_schema_loader import load_instrument_data


def _instrument_is_keyboard(instrument: str) -> bool:
    """True if *instrument* is a polyphonic KEYBOARD -- more than one actuator (the
    harpsichord's two hands) -- not a single-line consort voice. An all-keyboard consort does
    not populate instrumentation: its compass readers score its formation binding, and the
    playability veto's instrumentation path is for single-line players.
    Read through the validated loader (#0380): `actuators` is a non-empty list by then."""
    data: dict = load_instrument_data(INSTRUMENTS_DIR / f"{instrument}.yaml")
    return len(data["actuators"]) > 1


@dataclass(frozen=True)
class InstrumentResolution:
    """The instrument-derived values resolve threads into the ResolvedBrief. `line_stems` is the consort
    binding's `FormationBinding.single_line_stems` (None with no consort, or when every part sits on a
    keyboard's hand): the canon's voice bodies read it (nvoice_parts.md S10.6 item 158)."""

    instrumentation: tuple[str, ...] | None
    consort: str | None
    line_stems: tuple[str, ...] | None


def _refuse_instrumentation(*, merged: dict) -> None:
    """The authored `instrumentation:` key is RETIRED (nvoice_parts.md S9.5, K1): who plays is a consort,
    `data/consorts/<name>.yaml`, bound to a formation. No genre, brief or suite in data/ sets it; one that
    does is refused here, naming the fix. (`ResolvedBrief.instrumentation` stays: it is filled from the
    consort's stems below, and K12 deletes it with the key path.)"""
    assert merged.get("instrumentation") is None, (
        f"`instrumentation: {merged.get('instrumentation')!r}` is retired: name the players with "
        f"`consort: <data/consorts/ stem>` instead (docs/Tier3_Design/nvoice_parts.md S9.5)"
    )


def _resolve_consort(
    *, merged: dict, voice_count: int,
) -> tuple[str | None, tuple[str, ...] | None, tuple[str, ...] | None]:
    """Resolve the consort binding, the instrument stems it fills `instrumentation` with, and the binding's
    single-line stems (`FormationBinding.single_line_stems`; None with no consort)."""
    instrumentation: tuple[str, ...] | None = None
    line_stems: tuple[str, ...] | None = None
    # Consort (render_mix spec section 2): the named binding of who plays. Validated thinly
    # here (the file exists); the
    # driver's `load_consort` does the deep validation (voice-count match, per-
    # library files) because it owns the voice count and the scoring pass.
    consort_raw = merged.get("consort")
    consort: str | None = None
    if consort_raw is not None:
        if not isinstance(consort_raw, str) or not consort_raw:
            raise ValueError(
                f"consort must be a non-empty data/consorts/<name> stem, got "
                f"{consort_raw!r}; fix the genre file or brief"
            )
        if not (CONSORTS_DIR / f"{consort_raw}.yaml").exists():
            raise ValueError(
                f"consort names {consort_raw!r} but "
                f"{CONSORTS_DIR / f'{consort_raw}.yaml'} does not exist; "
                f"fix the genre's consort or add the file"
            )
        consort = consort_raw
        # The consort's binding IS the compose-side instrument map: populate
        # instrumentation from its stems so the subject generator's compass clamp reads the
        # consort's players (render_mix spec section 2.1). The render-mix half is loaded
        # separately by the driver (the loader split).
        from mix.consort import load_consort_binding
        binding: FormationBinding = load_consort_binding(consort_raw, voice_count=voice_count)
        instruments = binding.instruments
        # ...EXCEPT an all-KEYBOARD consort (one polyphonic instrument, both hands): its
        # compass readers score its formation binding (the keyboard's hands, one body), so
        # instrumentation stays unpopulated. A consort with a single-line player populates it
        # with its stems; one that binds keyboard HANDS beside a flute contributes the
        # keyboard's stem per hand (docs/Tier3_Design/consort_hand_binding.md).
        if not all(_instrument_is_keyboard(i) for i in instruments):
            instrumentation = instruments
        # The binding's own test: some row seats its part on a single-line player (no actuator).
        line_stems = binding.single_line_stems
    return consort, instrumentation, line_stems


def resolve_instrument(*, merged: dict, voice_count: int) -> InstrumentResolution:
    """Resolve the consort and the instrument stems it binds (the `instrumentation:` key is refused)."""
    _refuse_instrumentation(merged=merged)
    consort, instrumentation, line_stems = _resolve_consort(merged=merged, voice_count=voice_count)
    return InstrumentResolution(
        instrumentation=instrumentation,
        consort=consort,
        line_stems=line_stems,
    )
