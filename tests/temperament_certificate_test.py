"""Fixtures for certifying a consort in temperament by probe (finding #0412).

No REAPER: each fixture synthesises the probe's two renders -- the "declared" one with every note
moved by a chosen fraction of its Werckmeister III offset, the "equal" one unmoved -- writes them
as FLAC the way REAPER does, and reads them back through the certificate's own measurement
(``publisher.probe_reading``) and rule (``publisher.temperament_certificate``).

MUST-REJECT: bends that never arrive (slope 0); a half-size bend, as a patch whose wheel spans
half what the render assumes would give (slope 0.5); a probe sounding another pitch standard; a
missing certificate; a stale one; a hand-edited one. MUST-HOLD: a full-size bend certifies --
noise-free, and under a VPO-sized random detune at the design's pass count, which is the claim
the probe's size rests on.
"""
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
import yaml

from publisher.certificate_io import (
    Certificate, VoiceReading, certificate_path, read_certificate, write_certificate,
)
from publisher.probe_reading import band_reading, voice_a4_hz
from publisher.temperament import Temperament, load_temperament
from publisher.temperament_certificate import assert_certified, certificate_refusals
from publisher.temperament_probe import NOTE_SECONDS, PROBE_PASSES, ProbeNote, probe_notes

_RATE: int = 44100
_REFERENCE_HZ: float = 415.0
_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
_COMPASS: tuple[int, int] = (60, 71)
_FADE_S: float = 0.01             # each synthetic note fades out before the next begins
_CONSORT: str = "probe_fixture"


def _werckmeister() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=200.0)


def _key() -> dict:
    """A key document of the shape publisher.certificate_key builds, for one voice."""
    return {"tuning": {"scale": "data/tuning/werck3.scl", "scale_sha256": "0" * 64,
                       "tonic": "C", "reference_hz": _REFERENCE_HZ, "bend_range_cents": 200.0,
                       "wheel": [_werckmeister().bend(pc) for pc in range(12)]},
            "voices": [{"index": 0, "mix": "flute_concert", "compass": list(_COMPASS),
                        "fx_source": "src/publisher/fx_sources/flute_concert.rpp",
                        "fx_source_sha256": "1" * 64,
                        "patches": [{"file": "P:/lib/flute.sfz", "sha256": "2" * 64}]}]}


def _render(path: Path, notes: list[ProbeNote], *, size: float, a4_hz: float = _REFERENCE_HZ,
            detune: np.ndarray | None = None) -> Path:
    """A probe recording: each note an 8-partial decaying tone at its key, moved by *size* times
    its declared offset plus its entry in *detune* (cents)."""
    offsets = _werckmeister().offsets_cents
    length = int(NOTE_SECONDS * _RATE)
    t = np.arange(length) / _RATE
    envelope = np.exp(-3.0 * t) * np.clip((NOTE_SECONDS - t) / _FADE_S, 0.0, 1.0)
    signal = np.zeros(int((notes[-1].onset_seconds + 2 * NOTE_SECONDS) * _RATE))
    for i, note in enumerate(notes):
        cents = size * offsets[note.key % 12] + (0.0 if detune is None else detune[i])
        hz = a4_hz * 2.0 ** ((note.key - 69) / 12.0 + cents / 1200.0)
        start = round(note.onset_seconds * _RATE)
        signal[start:start + length] += 0.05 * envelope * sum(
            np.sin(2.0 * np.pi * h * hz * t) / h for h in range(1, 9))
    sf.write(str(path), np.stack([signal, signal], axis=1), _RATE, subtype="PCM_24")
    return path


def _certificate(tmp_path: Path, *, size: float, a4_hz: float = _REFERENCE_HZ, passes: int = 4,
                 detune: tuple[np.ndarray, np.ndarray] | None = None) -> Certificate:
    """Render the one-voice probe both ways, read it back, and wrap the reading."""
    notes = probe_notes(compasses=[_COMPASS], passes=passes)
    declared = _render(tmp_path / "declared.flac", notes, size=size, a4_hz=a4_hz,
                       detune=None if detune is None else detune[0])
    equal = _render(tmp_path / "equal.flac", notes, size=0.0, a4_hz=a4_hz,
                    detune=None if detune is None else detune[1])
    with sf.SoundFile(str(declared)) as bent, sf.SoundFile(str(equal)) as flat:
        band = band_reading(declared=bent, equal=flat, notes=notes, temperament=_werckmeister(),
                            reference_hz=_REFERENCE_HZ)
        a4 = voice_a4_hz(declared=bent, notes=notes, temperament=_werckmeister())
    return Certificate(consort=_CONSORT, key=_key(), passes=passes,
                       voices=(VoiceReading(index=0, a4_hz=a4, bands=(band,)),))


def _refusals(certificate: Certificate) -> list[str]:
    return certificate_refusals(certificate, _werckmeister(), _REFERENCE_HZ)


# --- the measurement and the rule --------------------------------------------------------------


def check_a_full_size_bend_certifies(tmp_path: Path) -> None:
    """HOLD: the render the design exists for -- every bend arrives, at its declared size."""
    certificate = _certificate(tmp_path, size=1.0)
    band = certificate.voices[0].bands[0]
    assert band.slope == pytest.approx(1.0, abs=0.01) and band.fit_rms_cents < 0.1
    assert band.pairs == 12 * 4
    assert certificate.voices[0].a4_hz == pytest.approx(_REFERENCE_HZ, abs=0.5)
    assert _refusals(certificate) == []


def check_bends_that_never_arrive_are_refused(tmp_path: Path) -> None:
    """MUST-REJECT, the #0366 failure: the declared render is as equal as the equal one."""
    certificate = _certificate(tmp_path, size=0.0)
    assert certificate.voices[0].bands[0].slope == pytest.approx(0.0, abs=0.01)
    refusals = _refusals(certificate)
    assert len(refusals) == 1 and "not decisively the full size" in refusals[0]


def check_a_half_size_bend_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a wheel spanning half what the render assumes moves every note by half its
    offset -- a real under-bend, never noise to certify around."""
    certificate = _certificate(tmp_path, size=0.5)
    assert certificate.voices[0].bands[0].slope == pytest.approx(0.5, abs=0.01)
    assert any("not decisively the full size" in r for r in _refusals(certificate))


def check_a_probe_at_another_pitch_standard_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: the bends arrive, but the fx_source sounds A = 440, not the declared 415 --
    the absolute check the differential cannot make, so the certificate makes it."""
    certificate = _certificate(tmp_path, size=1.0, a4_hz=440.0)
    assert certificate.voices[0].bands[0].slope == pytest.approx(1.0, abs=0.01)
    refusals = _refusals(certificate)
    assert len(refusals) == 1 and "another pitch standard" in refusals[0]


def check_a_full_size_bend_certifies_under_a_vpo_random_detune_at_the_design_size(
        tmp_path: Path) -> None:
    """HOLD, the claim the probe's size rests on: every note of both renders detuned by its own
    0..12-cent draw (VPO's pitch_random=12, unipolar in Sforzando), 40 passes a key -- the
    slope's standard error lands near the 0.037 the design predicts and the band certifies."""
    notes_per_render = 12 * PROBE_PASSES
    rng = np.random.default_rng(412)
    detune = (rng.uniform(0.0, 12.0, notes_per_render), rng.uniform(0.0, 12.0, notes_per_render))
    certificate = _certificate(tmp_path, size=1.0, passes=PROBE_PASSES, detune=detune)
    band = certificate.voices[0].bands[0]
    assert 0.025 < band.slope_se < 0.05
    assert _refusals(certificate) == []


# --- the certificate as data, and the gate -----------------------------------------------------


def _written(tmp_path: Path, size: float = 1.0) -> Path:
    directory = tmp_path / "certificates"
    write_certificate(_certificate(tmp_path, size=size), directory)
    return directory


def check_a_current_certificate_passes_the_gate(tmp_path: Path) -> None:
    """HOLD: written, read back, under the same key -- the render proceeds."""
    directory = _written(tmp_path)
    assert_certified(consort=_CONSORT, key=_key(), temperament=_werckmeister(),
                     directory=directory)


def check_a_missing_certificate_is_refused_naming_the_command(tmp_path: Path) -> None:
    """MUST-REJECT: nothing measured, nothing certified."""
    with pytest.raises(AssertionError, match=r"no temperament certificate.*certify_temperament"):
        assert_certified(consort=_CONSORT, key=_key(), temperament=_werckmeister(),
                         directory=tmp_path)


def check_a_stale_certificate_is_refused_naming_what_changed(tmp_path: Path) -> None:
    """MUST-REJECT: the patch text changed after certification (say, its pitch_random), so the
    certificate describes a patch this render no longer loads."""
    directory = _written(tmp_path)
    changed = _key()
    changed["voices"][0]["patches"][0]["sha256"] = "3" * 64
    with pytest.raises(AssertionError,
                       match=r"stale -- key\.voices\[0\]\.patches\[0\]\.sha256.*Re-certify"):
        assert_certified(consort=_CONSORT, key=changed, temperament=_werckmeister(),
                         directory=directory)


def check_a_certificate_that_fails_the_rule_is_refused_as_a_render_defect(tmp_path: Path) -> None:
    """MUST-REJECT: a current certificate whose band bends by half is not stale -- re-certifying
    measures the same half -- so the refusal says render defect, not re-certify."""
    directory = _written(tmp_path, size=0.5)
    with pytest.raises(AssertionError, match=r"does NOT certify.*render defect"):
        assert_certified(consort=_CONSORT, key=_key(), temperament=_werckmeister(),
                         directory=directory)


def check_a_hand_edited_certificate_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a band added by hand -- keys 72-83, which no probe of this compass played --
    would certify a register nobody measured; so would a slope that is not a number."""
    directory = _written(tmp_path)
    path = certificate_path(directory, _CONSORT)
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    bands = document["voices"][0]["bands"]
    path.write_text(yaml.safe_dump({**document, "voices": [{**document["voices"][0], "bands": [
        *bands, {**bands[0], "low": 72}]}]}), encoding="utf-8")
    with pytest.raises(AssertionError, match="tiles into"):
        read_certificate(path, consort=_CONSORT)
    path.write_text(yaml.safe_dump({**document, "voices": [{**document["voices"][0], "bands": [
        {**bands[0], "slope": "1.0"}]}]}), encoding="utf-8")
    with pytest.raises(AssertionError, match="must be float"):
        read_certificate(path, consort=_CONSORT)


def check_a_certificate_names_its_consort_and_a_bare_stem(tmp_path: Path) -> None:
    """MUST-REJECT: another consort's certificate, and a consort name that is a path."""
    directory = _written(tmp_path)
    with pytest.raises(AssertionError, match="certificate, not"):
        read_certificate(certificate_path(directory, _CONSORT), consort="violin_duo")
    with pytest.raises(AssertionError, match="bare file stem"):
        certificate_path(directory, "../harpsichord")
