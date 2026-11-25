"""Public genre names and their existing musical presets."""

_PUBLIC_NAMES: dict[str, str] = {
    "violin_prelude": "sonata_solo",
    "cello_prelude": "suite_solo",
    "capriccio": "fantasia",
}
_PRESETS: dict[str, str] = {name: preset for preset, name in _PUBLIC_NAMES.items()}


def public_genre_name(preset: str) -> str:
    """Name the genre in Composer, including when loading an older brief."""
    return _PUBLIC_NAMES.get(preset, preset)


def musical_preset_name(name: str) -> str:
    """Keep the same musical preset, seed inputs and corpus slice under its public name."""
    return _PRESETS.get(name, name)
