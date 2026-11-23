"""Translate one SFZ attack region into browser playback parameters."""

import soundfile

from publisher.sfz_regions import sfz_key


def preview_region(region: dict[str, str], asset: dict) -> dict:
    pitch = sfz_key(region["pitch_keycenter"])
    return {**asset, "pitch": pitch,
            "low": sfz_key(region.get("lokey", "0")),
            "high": sfz_key(region.get("hikey", "127")),
            "db": float(region.get("volume", "0")),
            "cc1_gain_db": float(region.get("gain_cc1", "0")),
            "cc1_default": int(region.get("set_cc1", "0")),
            "tune": float(region.get("tune", "0")),
            "offset": int(region.get("offset", "0")) / soundfile.info(asset["file"]).samplerate,
            "velocity_low": int(region.get("lovel", "0")),
            "velocity_high": int(region.get("hivel", "127"))}
