"""The temperament certificate's rule, and the render gate that requires a certificate (#0412).

A certificate is the evidence, measured once on the consort's probe (``publisher.temperament_probe``)
rather than on every piece, that each voice's tuned patch sounds the declared temperament's offsets
at their full size in every register it can play, at the declared reference pitch (#0469). It stores the
MEASUREMENTS (``publisher.certificate_io``) and the key they were measured under
(``publisher.certificate_key``); the verdict is recomputed from them wherever it is needed, so the
rule below has one home and a stored verdict can never outlive it.

The rule. A band certifies when its slope is decisively the full-size offsets -- within
``_TOLERANCE`` (0.25, half the gap to a tuning reaching the audio at half size) of 1 by
``_STANDARD_ERRORS`` (3) standard errors -- and its per-key means sit on that line to within the
same fraction of the declared offsets' own RMS: a band the line does not describe has no slope
worth trusting. A voice certifies when every band does and its declared render sounds A4 within
half a semitone of the declared reference: an error that large is another pitch standard (A = 440
is 101.8 cents above 415, A = 430 is 61.5), not an instrument's intonation.

The gate refuses a render whose consort has no certificate, a stale one, or one that fails the
rule. A missing or stale certificate names the command that re-certifies; a FAILING one is a
render defect -- the tuning does not reach that voice as declared -- which re-certifying cannot
cure.
"""
from pathlib import Path

import numpy as np

from publisher.certificate_io import (
    CERTIFY_COMMAND, Certificate, certificate_path, read_certificate,
)
from publisher.probe_reading import BandReading
from publisher.temperament import Temperament

_TOLERANCE: float = 0.25
_STANDARD_ERRORS: float = 3.0
_REFERENCE_TOLERANCE_CENTS: float = 50.0
_OCTAVE_CENTS: float = 1200.0


def _band_refusal(band: BandReading, temperament: Temperament) -> str | None:
    keys: str = f"keys {band.low}-{band.low + 11}"
    if abs(band.slope - 1.0) + _STANDARD_ERRORS * band.slope_se >= _TOLERANCE:
        return (f"{keys} move by {band.slope:.3f} +/- {band.slope_se:.3f} of the declared "
                f"offsets: not decisively the full size (the slope must sit within {_TOLERANCE} "
                f"of 1 by {_STANDARD_ERRORS:g} standard errors)")
    offsets_rms: float = float(np.sqrt(np.mean(np.square(temperament.offsets_cents))))
    if band.fit_rms_cents >= _TOLERANCE * offsets_rms:
        return (f"{keys} sit {band.fit_rms_cents:.2f} cents RMS off their fitted line, more than "
                f"{_TOLERANCE * offsets_rms:.2f}: the band does not move as one tuning")
    return None


def certificate_refusals(certificate: Certificate, temperament: Temperament,
                         reference_hz: float) -> list[str]:
    """Why *certificate* does not certify its consort -- empty when it does."""
    out: list[str] = []
    for voice in certificate.voices:
        error: float = _OCTAVE_CENTS * float(np.log2(voice.a4_hz / reference_hz))
        if abs(error) >= _REFERENCE_TOLERANCE_CENTS:
            out.append(f"voice {voice.index + 1} sounds A4 at {voice.a4_hz:.2f} Hz, {error:+.1f} "
                       f"cents from the declared {reference_hz:g} Hz: its fx_source is set to "
                       f"another pitch standard")
        out += [f"voice {voice.index + 1}: {refusal}" for refusal in
                (_band_refusal(band, temperament) for band in voice.bands) if refusal is not None]
    return out


def key_difference(certified: object, current: object, where: str = "key") -> str | None:
    """The first place two key documents disagree, as a path with both values, or None."""
    same_dict: bool = (isinstance(certified, dict) and isinstance(current, dict)
                       and certified.keys() == current.keys())
    same_list: bool = (isinstance(certified, list) and isinstance(current, list)
                       and len(certified) == len(current))
    if same_dict:
        found = (key_difference(certified[k], current[k], f"{where}.{k}") for k in certified)
        return next((f for f in found if f is not None), None)
    if same_list:
        found = (key_difference(a, b, f"{where}[{i}]")
                 for i, (a, b) in enumerate(zip(certified, current)))
        return next((f for f in found if f is not None), None)
    return None if certified == current else f"{where}: certified {certified!r}, now {current!r}"


def assert_certified(*, consort: str, key: dict, temperament: Temperament,
                     directory: Path) -> None:
    """Refuse unless *consort* holds a certificate in *directory*, measured under *key*, that
    certifies every voice (#0412)."""
    path: Path = certificate_path(directory, consort)
    family, separator, layout = consort.partition("--")
    command: str = CERTIFY_COMMAND.format(consort=family)
    if separator:
        command += f" --consort-layout {layout}"
    assert path.is_file(), (
        f"consort {consort!r} has no temperament certificate ({path}), so nothing shows that its "
        f"voices sound the declared temperament. Certify it: {command}")
    certificate: Certificate = read_certificate(path, consort=consort)
    stale: str | None = key_difference(certificate.key, key)
    assert stale is None, (
        f"consort {consort!r}'s temperament certificate is stale -- {stale} -- so it no longer "
        f"describes what this render plays. Re-certify: {command}")
    refusals: list[str] = certificate_refusals(certificate, temperament,
                                               key["tuning"]["reference_hz"])
    assert not refusals, (
        f"consort {consort!r}'s temperament certificate does NOT certify it: "
        + "; ".join(refusals) + ". That is a render defect -- those voices do not sound the "
        "temperament the render sends -- and re-certifying will not cure it (#0412)")
