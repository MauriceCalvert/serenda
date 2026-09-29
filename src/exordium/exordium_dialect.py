"""Each voice's MIDI DIALECT, for the writer: read from the instrument mix its consort seats it on.

A voice's dialect is a fact about the PATCH that plays it -- how loudness is carried (note
velocity, or a CC) and how articulation is selected (note length, or switch keys) -- so it is
declared where the patch is named: the voice's instrument mix (``mix.instrument_mix``: its
``target`` and its ``keyswitch``). It is kept SEPARATE from the phrasing (the ``MixPlan``: lead and
duck spans, fills, the level ride), because one route writes a dialect with no phrasing: a
standalone ``.mid`` humanised through a consort (``tools/humanise_midi.py --consort``) speaks the
patch's dialect but keeps its own note lengths. Compose passes both.

With no dialects (a genre that binds no consort -- the keyboard corpus) every voice speaks
none: no CC, no switch key, the composed velocity. That is the byte-identity path. A voice the
dialects do not cover is refused, never given the empty dialect (L021).

Before 2026-09-29 (the Philharmonia cello landing, phase B) the dialect was ONE operator-chosen
``--target`` applied to every voice alike, with a target-level fallback switch map: a mixed
consort could not be served, and a cello humanised with no consort mix armed the violin's keys.
"""
from dataclasses import dataclass

from humanisation.target import RenderTarget, VoiceCurves
from mix.instrument_mix import InstrumentMix


@dataclass(frozen=True)
class VoiceDialect:
    """What the writer emits for one voice: its `target` (None: no dialect), its switch keys,
    whether a dynamic CC stream and switch arms are written, and the pinned attack velocity
    (None keeps each note's own)."""

    target: RenderTarget | None
    keyswitch: dict[str, int]
    emit_cc: bool
    emit_ks: bool
    pin_velocity: int | None


def voice_dialect(*, ch: int, dialects: tuple[InstrumentMix, ...] | None,
                  curves: VoiceCurves | None) -> VoiceDialect:
    """Voice *ch*'s dialect: its instrument mix's target and switch keys, emitted only where its
    *curves* carry what the dialect writes (a dynamic curve for a CC; labels for the switches)."""
    if dialects is None:
        return VoiceDialect(target=None, keyswitch={}, emit_cc=False, emit_ks=False, pin_velocity=None)
    assert 0 <= ch < len(dialects), (
        f"voice {ch} has no dialect: the consort's instrument mixes cover voices 0..{len(dialects) - 1}. "
        f"Every voice of a consort render plays a patch, and every patch speaks a dialect -- pass one "
        f"instrument mix per voice (the consort's `mixes`)")
    target: RenderTarget = dialects[ch].target
    cc: bool = target.dynamic_mode == "cc"
    return VoiceDialect(
        target=target, keyswitch=dialects[ch].keyswitch,
        emit_cc=cc and curves is not None and curves.dynamic is not None,
        emit_ks=target.artic_mode == "keyswitch" and curves is not None and bool(curves.articulation),
        pin_velocity=target.attack_velocity if cc else None)


def roll_dialect(dialects: tuple[InstrumentMix, ...] | None) -> RenderTarget | None:
    """The one dialect that decides the chord roll (`exordium_perf._apply_chord_roll`), which spreads
    a vertical ACROSS voices: every voice's, and they must agree on it. None with no dialects.
    Voices that disagree are refused, never resolved by silently disabling the roll."""
    if dialects is None:
        return None
    rolls: set[tuple[float, bool]] = {(m.target.chord_roll_ms, m.target.chord_roll_up) for m in dialects}
    assert len(rolls) == 1, (
        f"the consort's voices disagree on the chord roll ({sorted(rolls)} across targets "
        f"{sorted({m.target.name for m in dialects})}), and a roll spreads one vertical across every "
        f"voice. Seat voices whose targets roll alike, or give the roll a per-voice rule first")
    return dialects[0].target
