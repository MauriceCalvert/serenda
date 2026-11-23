"""Display names for the locally installed Affekt presets."""

from driver_scoring import AFFECTS_DIR


_AFFECT_LABELS = {
    "Freude": "Freude (Joy)",
    "Klage": "Klage (Lament)",
    "Majestaet": "Majest\u00e4t (Majesty)",
    "Sehnsucht": "Sehnsucht (Longing)",
    "Seufzer": "Seufzer (Sigh)",
    "Stolz": "Stolz (Pride)",
    "Zaertlichkeit": "Z\u00e4rtlichkeit (Tenderness)",
    "Zorn": "Zorn (Anger)",
}


def affect_options() -> dict[str, str]:
    return {name: label for name, label in _AFFECT_LABELS.items()
            if (AFFECTS_DIR / f"{name.lower()}.yaml").is_file()}
