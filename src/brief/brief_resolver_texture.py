"""Resolve the genre's `texture:` key (prelude_voices.md S4.1 stage 1, S10 S1.0 C4).

A spun-path Form (one that runs a tenure law, `CompositionModel.tenure_law` -- keyed on the FORM,
never on a genre name, M010) composes only with a texture preset, at any voice count, and every
other Form takes none. The preset must agree with the brief on the two things the brief already
decides -- the voice count and the two-voice contract (`contract:` stays a genre key, ruled a preset
2026-09-15) -- and with the Form on the one thing the Form decides: its tenure law. The key names ONE
file, so it goes through `brief_slice.slice_name`, which refuses a path component (`/`, a backslash,
`.`, `..`).
"""
from __future__ import annotations

from brief.brief_slice import slice_name
from composition_model import get_model
from planner.texture_preset_load import load_texture_preset


def resolve_texture(*, merged: dict, composition_model: str, voice_count: int, contract: str) -> str:
    """The genre's texture preset name, validated against its Form, voice count and contract ('' for a
    Form that takes none)."""
    name: str = slice_name(merged=merged, key="texture",
                           names="ONE texture preset file under data/grammars/device_schedule/textures/")
    model = get_model(composition_model)
    if not model.requires_texture:
        assert not name, (
            f"`texture: {name}` is set on the {composition_model} Form, which takes no texture preset "
            f"(only a spun-path Form reads one); remove the key from the genre file")
        return ""
    assert name, (
        f"the {composition_model} Form composes only with a texture preset: the genre file must name one "
        f"with `texture:` (data/grammars/device_schedule/textures/)")
    preset = load_texture_preset(name=name)
    assert preset.voice_count == voice_count, (
        f"texture preset {name!r} is for {preset.voice_count} voices; the genre composes {voice_count}")
    assert preset.contract == contract, (
        f"texture preset {name!r} is the {preset.contract!r} contract's texture; the genre states "
        f"`contract: {contract}` -- name the preset for that contract")
    assert preset.clock.law == model.tenure_law, (
        f"texture preset {name!r} runs the {preset.clock.law!r} tenure law; the {composition_model} Form "
        f"runs {model.tenure_law!r} -- name a preset built for this Form")
    return name
