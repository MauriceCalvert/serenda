"""Temperament certificates as repo data: ``data/tuning/certificates/<consort>.yaml`` (#0412).

One YAML file per consort, written by ``tools/certify_temperament.py`` and committed, so every
checkout renders under the same evidence. Reading assumes the file is faulty until shown
otherwise: every field is type- and range-checked, and each voice's bands must be exactly the
bands its keyed compass tiles into (``publisher.temperament_probe.band_lows``) -- a hand-edited or
truncated certificate refuses, naming what is wrong, rather than certifying what nobody measured.
"""
import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import _ROOT
from publisher.probe_reading import BandReading
from publisher.temperament_probe import band_lows

CERTIFICATES_DIR: Path = _ROOT / "data" / "tuning" / "certificates"
CERTIFY_COMMAND: str = r".venv\Scripts\python.exe tools\certify_temperament.py --consort {consort}"
_HEADER: str = (
    "# Temperament certificate (finding #0412), written by tools/certify_temperament.py.\n"
    "# Measurements, not verdicts: the render gate re-judges them. Never edit by hand;\n"
    "# re-certify instead.\n")


def _finite(value: object) -> bool:
    return math.isfinite(value)


def _non_negative(value: object) -> bool:
    return math.isfinite(value) and value >= 0


def _positive(value: object) -> bool:
    return math.isfinite(value) and value > 0


# Each band field: its type and the range a measurement can take. A slope may be anything a
# render does -- a reversed offset reads negative -- so only finiteness is checked there.
_BAND_FIELDS: dict[str, tuple[type, Callable[[object], bool]]] = {
    "low": (int, _non_negative), "slope": (float, _finite), "slope_se": (float, _non_negative),
    "fit_rms_cents": (float, _non_negative), "pairs": (int, _positive)}


@dataclass(frozen=True)
class VoiceReading:
    """One voice's probe reading: its consort index, the A4 its declared render sounds, and
    every band's fit."""
    index: int
    a4_hz: float
    bands: tuple[BandReading, ...]


@dataclass(frozen=True)
class Certificate:
    """The certificate of one consort: the key it was measured under, the passes per key, and
    every voice's reading."""
    consort: str
    key: dict
    passes: int
    voices: tuple[VoiceReading, ...]


def certificate_document(certificate: Certificate) -> dict:
    """*certificate* as the plain document its YAML file holds."""
    return {"consort": certificate.consort, "key": certificate.key,
            "probe": {"passes": certificate.passes},
            "voices": [{"index": v.index, "a4_hz": round(v.a4_hz, 3),
                        "bands": [{"low": b.low, "slope": round(b.slope, 5),
                                   "slope_se": round(b.slope_se, 5),
                                   "fit_rms_cents": round(b.fit_rms_cents, 4), "pairs": b.pairs}
                                  for b in v.bands]} for v in certificate.voices]}


def certificate_path(directory: Path, consort: str) -> Path:
    """Where *consort*'s certificate lives in *directory*; the name must be a bare file stem."""
    assert consort not in ("", ".", "..") and "/" not in consort and "\\" not in consort, (
        f"consort name {consort!r} is not a bare file stem, so it cannot name a certificate")
    return directory / f"{consort}.yaml"


def write_certificate(certificate: Certificate, directory: Path) -> Path:
    path: Path = certificate_path(directory, certificate.consort)
    directory.mkdir(parents=True, exist_ok=True)
    body: str = yaml.safe_dump(certificate_document(certificate), sort_keys=False, width=100,
                               default_flow_style=None)
    path.write_text(_HEADER + body, encoding="utf-8")
    return path


def _field(where: str, data: object, name: str, kind: type,
           valid: Callable[[object], bool]) -> object:
    """``data[name]``, asserted present, of *kind* (an int is accepted as a float, a bool as
    neither) and *valid*."""
    assert isinstance(data, dict) and name in data, f"{where}: `{name}` is missing"
    value: object = data[name]
    numeric_float: bool = kind is float and type(value) is int
    assert (isinstance(value, kind) or numeric_float) and not isinstance(value, bool), (
        f"{where}: `{name}` must be {kind.__name__}, got {value!r}")
    assert valid(value), f"{where}: `{name}` = {value!r} is out of range"
    return float(value) if kind is float else value


def _compass(where: str, key_voice: object) -> tuple[int, int]:
    compass: object = _field(where, key_voice, "compass", list, lambda v: len(v) == 2)
    assert all(type(k) is int for k in compass) and compass[0] < compass[1], (
        f"{where}: keyed compass {compass} is not two ascending MIDI keys")
    return compass[0], compass[1]


def _voice(where: str, data: object, compass: tuple[int, int]) -> VoiceReading:
    bands: object = _field(where, data, "bands", list, lambda v: len(v) > 0)
    readings: tuple[BandReading, ...] = tuple(
        BandReading(**{name: _field(f"{where} band {i + 1}", band, name, kind, valid)
                       for name, (kind, valid) in _BAND_FIELDS.items()})
        for i, band in enumerate(bands))
    assert tuple(b.low for b in readings) == band_lows(compass), (
        f"{where}: bands start at {[b.low for b in readings]}, but the keyed compass {compass} "
        f"tiles into {list(band_lows(compass))}")
    return VoiceReading(index=_field(where, data, "index", int, _non_negative),
                        a4_hz=_field(where, data, "a4_hz", float, _positive), bands=readings)


def read_certificate(path: Path, *, consort: str) -> Certificate:
    """The certificate at *path*, which must be *consort*'s, validated field by field."""
    data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    where: str = str(path)
    owner: object = _field(where, data, "consort", str, lambda v: len(v) > 0)
    assert owner == consort, f"{where} is consort {owner!r}'s certificate, not {consort!r}'s"
    key: object = _field(where, data, "key", dict, lambda v: isinstance(v.get("voices"), list))
    voices: object = _field(where, data, "voices", list, lambda v: len(v) == len(key["voices"]))
    probe: object = _field(where, data, "probe", dict, lambda v: True)
    readings: tuple[VoiceReading, ...] = tuple(
        _voice(f"{where} voice {i + 1}", voice,
               _compass(f"{where} key voice {i + 1}", key["voices"][i]))
        for i, voice in enumerate(voices))
    assert [r.index for r in readings] == list(range(len(readings))), (
        f"{where}: voices are indexed {[r.index for r in readings]}, not 0..{len(readings) - 1}")
    return Certificate(consort=consort, key=key, voices=readings,
                       passes=_field(where, probe, "passes", int, lambda v: v >= 2))
