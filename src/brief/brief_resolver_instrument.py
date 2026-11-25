"""Resolve the consort binding and its single-line stems.

Extracted from brief_resolver.resolve (M008 size split): the consort validation, and the binding's
`single_line_stems` the canon's voice bodies read (`line_stems`). brief_resolver re-imports
resolve_instrument. The retired `instrumentation:` key is refused by name before this runs
(brief_resolver_genre._RETIRED_KNOBS; deleted at the parts core's K12, nvoice_parts.md S10.6 item
158). The former scalar `instrument_profile` parse was retired
(2026-07-10): the per-voice physical facts (leap, breath) now live in the
instrument YAML and flow through Scoring/VoiceCapability, not a genre-authored
keyboard scalar.
"""

from dataclasses import dataclass

from common.constants import CONSORTS_DIR
from common.domain_formation_binding import FormationBinding


@dataclass(frozen=True)
class InstrumentResolution:
    """The instrument-derived values resolve threads into the ResolvedBrief. `line_stems` is the consort
    binding's `FormationBinding.single_line_stems` (None with no consort, or when every part sits on a
    keyboard's hand): the canon's voice bodies read it (nvoice_parts.md S10.6 item 158). `formation` is the consort's
    formation name (None with no consort): the genre's PER-FORMATION keys are projected on it (KB3.4,
    `brief.brief_formation_keys`); it is no ResolvedBrief field, so no written `.brief` changes."""

    consort: str | None
    layout: str | None
    line_stems: tuple[str, ...] | None
    formation: str | None
    binding: FormationBinding | None


def _resolve_consort(
    *, merged: dict, voice_count: int,
) -> tuple[str | None, FormationBinding | None, str | None]:
    """Resolve the consort and its binding's single-line stems (`FormationBinding.single_line_stems`; None with no
    consort, or when every part sits on a keyboard's hand)."""
    # Consort (render_mix spec section 2): the named binding of who plays. Validated thinly
    # here (the file exists); the
    # driver's `load_consort` does the deep validation (voice-count match, per-
    # library files) because it owns the voice count and the scoring pass.
    consort_raw: object = merged.get("consort")
    if consort_raw is None:
        assert merged.get("consort_layout") is None, "consort_layout requires a named consort."
        return None, None, None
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
    # The consort's binding IS the compose-side instrument map (render_mix spec section 2.1). The
    # render-mix half is loaded separately by the driver (the loader split).
    from mix.consort import load_consort_binding
    from mix.consort_layouts import consort_document, select_layout
    data = consort_document(consort_raw)
    occasions = data.get("occasions")
    assert occasions is None or merged.get("occasion") in occasions, (
        f"{consort_raw} is available for {occasions}; choose another consort for {merged.get('occasion')!r}")
    layout, _ = select_layout(data, name=consort_raw, voice_count=voice_count, layout=merged.get("consort_layout"))
    binding: FormationBinding = load_consort_binding(consort_raw, voice_count=voice_count, layout=layout)
    # The binding's own test: some row seats its part on a single-line player (no actuator).
    return consort_raw, binding, layout


def resolve_instrument(*, merged: dict, voice_count: int) -> InstrumentResolution:
    """Resolve the consort and its binding's single-line stems."""
    consort, binding, layout = _resolve_consort(merged=merged, voice_count=voice_count)
    return InstrumentResolution(consort=consort, layout=layout, binding=binding,
                                line_stems=binding.single_line_stems if binding else None,
                                formation=binding.formation.name if binding else None)
