"""Resolve the genre's `texture:` key (prelude_voices.md S4.1 stage 1, S10 S1.0 C4).

A spun-path Form (one that runs tenure laws, `CompositionModel.tenure_laws` -- keyed on the FORM,
never on a genre name, M010) composes only with a texture preset, at any voice count, and every
other Form takes none. The preset must agree with the brief on the two things the brief already
decides -- the voice count and the two-voice contract (`contract:` stays a genre key, ruled a preset
2026-09-15) -- and with the Form on the two things the Form decides: its tenure law and its device
table. A preset's clock population must be a REFERENCE to its home: measured rows have no reader until
S2 builds the N=3 clock, and a preset carrying them would compose on the N=2 clock unannounced (S1.0
C21). The key names ONE
file, so it goes through `brief_slice.slice_name`, which refuses a path component (`/`, a backslash,
`.`, `..`).
"""
from __future__ import annotations

from brief.brief_slice import slice_name
from composition_model import get_model
from planner.texture_preset_load import load_texture_preset


def resolve_texture(*, merged: dict, composition_model: str, voice_count: int, contract: str,
                    formation: str | None) -> str:
    """The genre's texture preset name, validated against its Form, voice count, contract and -- where the piece names
    a consort -- the FORMATION the preset is written for (its hand-off policy's `formations`, nvoice_parts.md S3.3;
    KB3.4) ('' for a Form that takes none)."""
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
    assert model.device_table, (
        f"the {composition_model} Form runs tenure laws {sorted(model.tenure_laws)} but names no `device_table`: a Form "
        f"that plans an owner schedule states the device table it reads (CompositionModel.device_table)")
    preset = load_texture_preset(name=name)
    assert preset.voice_count == voice_count, (
        f"texture preset {name!r} is for {preset.voice_count} voices; the genre composes {voice_count}")
    assert preset.contract == contract, (
        f"texture preset {name!r} is the {preset.contract!r} contract's texture; the genre states "
        f"`contract: {contract}` -- name the preset for that contract")
    assert preset.clock.law in model.tenure_laws, (
        f"texture preset {name!r} runs the {preset.clock.law!r} tenure law; the {composition_model} Form "
        f"runs {sorted(model.tenure_laws)} -- name a preset built for this Form")
    assert preset.devices == model.device_table, (
        f"texture preset {name!r} names device table {preset.devices!r}; the {composition_model} Form reads "
        f"{model.device_table!r} -- name a preset built for this Form")
    assert formation is None or formation in preset.handoffs.formations, (
        f"texture preset {name!r} is written for formations {list(preset.handoffs.formations)}; the piece composes "
        f"on {formation!r} -- name the preset for that formation (a per-formation `texture:` map, KB3.4)")
    assert not preset.clock.population_rows, (
        f"texture preset {name!r} lists measured clock rows, which no owner schedule reads before S2 (the "
        f"N=3 clock): a preset at N=2 references its population's home (RQ2)")
    return name
