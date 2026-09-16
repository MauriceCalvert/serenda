"""Resolve the instrumentation / consort bindings.

Extracted from brief_resolver.resolve (M008 size split): the instrumentation validation
and the consort binding that supersedes instrumentation. brief_resolver re-imports
resolve_instrument. The former scalar `instrument_profile` parse was retired
(2026-07-10): the per-voice physical facts (leap, breath) now live in the
instrument YAML and flow through Scoring/VoiceCapability, not a genre-authored
keyboard scalar.
"""

from dataclasses import dataclass

from common.constants import CONSORTS_DIR, INSTRUMENTS_DIR
from playability.playability_schema_loader import load_instrument_data


def _instrument_is_keyboard(instrument: str) -> bool:
    """True if *instrument* is a polyphonic KEYBOARD -- more than one actuator (the
    harpsichord's two hands) -- not a single-line consort voice. A keyboard consort
    is a render-only binding: it must NOT populate instrumentation, because the scoring and
    playability passes reject a multi-actuator instrument as a (single-line) instrumentation
    voice (cd28e08 handles it in scoring; this keeps it out of instrumentation entirely).
    Read through the validated loader (#0380): `actuators` is a non-empty list by then."""
    data: dict = load_instrument_data(INSTRUMENTS_DIR / f"{instrument}.yaml")
    return len(data["actuators"]) > 1


@dataclass(frozen=True)
class InstrumentResolution:
    """The instrument-derived values resolve threads into the ResolvedBrief."""

    instrumentation: tuple[str, ...] | None
    consort: str | None


def _resolve_instrumentation(*, merged: dict, voice_count: int) -> tuple[str, ...] | None:
    """Validate the optional per-voice consort against the instrument registry."""
    # Instrumentation axis (three_voice_texture.md TV-3): an optional per-voice
    # consort. Absent -> the keyboard default (None). When present it is one
    # monophonic instrument name per voice, so its length pins to
    # voice_count; the driver loads each named instrument file when scoring.
    instrumentation_raw = merged.get("instrumentation")
    instrumentation: tuple[str, ...] | None = None
    if instrumentation_raw is not None:
        if not isinstance(instrumentation_raw, list) or not all(
            isinstance(f, str) for f in instrumentation_raw
        ):
            raise ValueError(
                f"instrumentation must be a list of instrument-file names (strings), "
                f"got {instrumentation_raw!r}; fix the genre file or brief"
            )
        if len(instrumentation_raw) != voice_count:
            raise ValueError(
                f"instrumentation lists one instrument per voice, so its length must "
                f"equal voice_count ({voice_count}), got {len(instrumentation_raw)}: "
                f"{instrumentation_raw!r}; fix the genre file or brief"
            )
        # Validate the declarative binding against the instrument registry
        # (A003, voice_instrument_model.md section 3): a `instrumentation:` name with no
        # data/instruments/<name>.yaml is an authoring error, caught here at
        # the declarative surface rather than deep in the scoring pass.
        for f in instrumentation_raw:
            if not (INSTRUMENTS_DIR / f"{f}.yaml").exists():
                raise ValueError(
                    f"instrumentation names instrument {f!r} but "
                    f"{INSTRUMENTS_DIR / f'{f}.yaml'} does not exist; "
                    f"fix the genre's instrumentation list or add the instrument file"
                )
        instrumentation = tuple(instrumentation_raw)
    return instrumentation


def _resolve_consort(
    *, merged: dict, voice_count: int, instrumentation: tuple[str, ...] | None,
) -> tuple[str | None, tuple[str, ...] | None]:
    """Resolve the consort binding, which supersedes instrumentation when present."""
    # Consort (render_mix spec section 2): a named bundle that SUPERSEDES instrumentation
    # (operator ruling 2026-06-26). Validated thinly here (the file exists); the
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
        if instrumentation is not None:
            raise ValueError(
                f"a genre/brief names BOTH consort {consort_raw!r} and instrumentation "
                f"{list(instrumentation)}; the consort supersedes instrumentation -- drop one "
                f"(operator ruling 2026-06-26)"
            )
        if not (CONSORTS_DIR / f"{consort_raw}.yaml").exists():
            raise ValueError(
                f"consort names {consort_raw!r} but "
                f"{CONSORTS_DIR / f'{consort_raw}.yaml'} does not exist; "
                f"fix the genre's consort or add the file"
            )
        consort = consort_raw
        # The consort's binding IS the compose-side instrument map: populate
        # instrumentation from it so the subject generator's compass clamp and the scoring
        # pass see the consort EXACTLY as a instrumentation: genre does (render_mix spec
        # section 2.1, 'feeds the compass clamp exactly as instrumentation does'). Without
        # this the consort would engrave as a keyboard (no compass clamp) and the
        # .note would change for any seed whose subject needs the consort re-span.
        # The render-mix half is loaded separately by the driver (the loader split).
        from mix.consort import load_consort_binding
        instruments = load_consort_binding(
            consort_raw, voice_count=voice_count).instruments
        # ...EXCEPT a KEYBOARD consort (one polyphonic instrument, both hands): it is
        # a render-only binding, so the piece keeps the DEFAULT keyboard scoring and
        # instrumentation stays unpopulated -- the scoring pass (scoring_from_consort, cd28e08)
        # and the playability veto both reject a multi-actuator instrument as a
        # single-line instrumentation voice. A multi-INSTRUMENT consort populates instrumentation
        # with its stems; one that binds keyboard HANDS (flute + harpsichord right/left hand)
        # contributes the keyboard's stem per hand, and every compass reader scores the consort's
        # binding instead (docs/Tier3_Design/consort_hand_binding.md).
        if not all(_instrument_is_keyboard(i) for i in instruments):
            instrumentation = instruments
    return consort, instrumentation


def resolve_instrument(*, merged: dict, voice_count: int) -> InstrumentResolution:
    """Resolve the instrumentation list and the consort that supersedes it."""
    instrumentation = _resolve_instrumentation(merged=merged, voice_count=voice_count)
    consort, instrumentation = _resolve_consort(
        merged=merged, voice_count=voice_count, instrumentation=instrumentation,
    )
    return InstrumentResolution(
        instrumentation=instrumentation,
        consort=consort,
    )
