"""Tests for what a temperament certificate is keyed by (publisher.certificate_key, #0412).

A certificate stays in force exactly as long as its key does, so the key must change whenever
anything that decides the sounding tuning does. These build a synthetic fx_source (a Sforzando
state naming a patch in a temp directory, in REAPER's own frame, via the #0367 fixtures) and show
the key moving with the tuned patch copy the render loads (#0469), the fx_source itself, the
compass and the declared tuning -- and refusing an unwritten tuned copy, and slots that are not
the consort's voices in order.
"""
from pathlib import Path

import pytest

from publisher.certificate_key import (
    VoiceSlot, certificate_key, instrument_compass, sounding_compass,
)
from publisher.rpp_sforzando import repoint_file
from publisher.temperament import load_temperament, write_tuned_patch
from publisher.temperament_certificate import key_difference
from tests.rpp_sforzando_test import _sforzando_block, _write

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"


def _slot(tmp_path: Path, instrument: str = "flute_concert") -> VoiceSlot:
    """One voice whose fx_source loads the library patch tmp_path/patch.sfz."""
    patch = tmp_path / "patch.sfz"
    patch.write_text("<group>\npitch_random=12\n<region>\nsample=a.wav\n", encoding="utf-8")
    rpp = _write(tmp_path, _sforzando_block(patch.as_posix()))
    return VoiceSlot(index=0, mix="flute_concert", instrument=instrument,
                     fx_source="fx/inst.rpp", fx_path=rpp, resonance=None)


def _key(slot: VoiceSlot, *, reference_hz: float = 415.0, tonic: str = "C") -> dict:
    """The key, after writing the tuned copy -- as the render and the certifier do."""
    temperament = load_temperament(scale=_WERCK3, tonic=tonic)
    for library in repoint_file(slot.fx_path, ()).slots:
        write_tuned_patch(Path(library.old), temperament)
    return certificate_key(slots=[slot], scale="data/tuning/werck3.scl", scale_path=_WERCK3,
                           tonic=tonic, reference_hz=reference_hz, temperament=temperament)


def check_the_same_inputs_give_the_same_key(tmp_path: Path) -> None:
    """HOLD: nothing changed, nothing stale; the patch keyed is the tuned copy."""
    slot = _slot(tmp_path)
    assert key_difference(_key(slot), _key(slot)) is None
    assert [p["file"].rsplit("/", 1)[-1] for p in _key(slot)["voices"][0]["patches"]] == [
        "patch (werck3 on C).sfz"]


def check_editing_the_library_patch_stales_the_key(tmp_path: Path) -> None:
    """MUST-REJECT: pitch_random lives in the patch text, and the tuned copy carries it."""
    slot = _slot(tmp_path)
    before = _key(slot)
    (tmp_path / "patch.sfz").write_text("<region>\nsample=a.wav\n", encoding="utf-8")
    assert "patches[0].sha256" in key_difference(before, _key(slot))


def check_a_key_needs_the_tuned_copy_written(tmp_path: Path) -> None:
    """MUST-REJECT: a key over a tuned copy nobody wrote would hash nothing the render loads."""
    slot = _slot(tmp_path)
    with pytest.raises(AssertionError, match="not written yet"):
        certificate_key(slots=[slot], scale="data/tuning/werck3.scl", scale_path=_WERCK3,
                        tonic="C", reference_hz=415.0,
                        temperament=load_temperament(scale=_WERCK3, tonic="C"))


def check_the_fx_source_compass_and_tuning_each_stale_the_key(tmp_path: Path) -> None:
    """MUST-REJECT: the saved Sforzando state (patch, reference), a wider compass,
    another reference pitch, another tonic -- each is a different sounding tuning."""
    slot = _slot(tmp_path)
    before = _key(slot)
    (tmp_path / "resaved").mkdir()
    other_state = _write(tmp_path / "resaved", _sforzando_block((tmp_path / "patch.sfz").as_posix()))
    other_state.write_text(other_state.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    moved = VoiceSlot(index=0, mix=slot.mix, instrument=slot.instrument,
                      fx_source=slot.fx_source, fx_path=other_state, resonance=None)
    assert "fx_source_sha256" in key_difference(before, _key(moved))
    wider = VoiceSlot(index=0, mix=slot.mix, instrument="recorder_bass",
                      fx_source=slot.fx_source, fx_path=slot.fx_path, resonance=None)
    assert instrument_compass("recorder_bass") != instrument_compass("flute_concert")
    assert "compass" in key_difference(before, _key(wider))
    assert "reference_hz" in key_difference(before, _key(slot, reference_hz=440.0))
    assert "tonic" in key_difference(before, _key(slot, tonic="G"))


def check_the_keyboard_compass_is_the_whole_keyboard() -> None:
    """A voice bound to one hand still reaches every key (consort_hand_binding.md)."""
    assert instrument_compass("harpsichord") == (29, 89)


def check_the_sounding_compass_stops_where_the_patch_has_no_samples(tmp_path: Path) -> None:
    """HOLD: a patch mapping keys only up to 84 under a compass reaching 91 -- the shape of the
    organ's gap (#0420). The keys above are silent in every render, so the probe reads to 84."""
    patch = tmp_path / "short.sfz"
    patch.write_text("<region> sample=a.wav lokey=40 hikey=84\n", encoding="utf-8")
    assert sounding_compass("flute_concert", [patch]) == (60, 84)


def check_a_patch_with_a_hole_or_nothing_in_the_compass_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a silent key inside the range breaks the octave bands; a patch sounding no
    key of the compass has no register to certify."""
    holed = tmp_path / "holed.sfz"
    holed.write_text("<region> sample=a.wav lokey=60 hikey=70\n"
                     "<region> sample=b.wav lokey=72 hikey=91\n", encoding="utf-8")
    with pytest.raises(AssertionError, match=r"sounds nothing at keys \[71\]"):
        sounding_compass("flute_concert", [holed])
    elsewhere = tmp_path / "elsewhere.sfz"
    elsewhere.write_text("<region> sample=a.wav lokey=20 hikey=40\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="no key of flute_concert's compass"):
        sounding_compass("flute_concert", [elsewhere])


def check_slots_must_be_the_consorts_voices_in_order(tmp_path: Path) -> None:
    """MUST-REJECT: a key for voices 1 and 0, or 0 twice, keys the wrong channels."""
    slot = _slot(tmp_path)
    swapped = VoiceSlot(index=1, mix=slot.mix, instrument=slot.instrument,
                        fx_source=slot.fx_source, fx_path=slot.fx_path, resonance=None)
    temperament = load_temperament(scale=_WERCK3, tonic="C")
    with pytest.raises(AssertionError, match="not the consort's voices"):
        certificate_key(slots=[swapped, slot], scale="data/tuning/werck3.scl", scale_path=_WERCK3,
                        tonic="C", reference_hz=415.0, temperament=temperament)


def check_an_fx_source_keys_the_same_with_lf_or_crlf_line_endings(tmp_path: Path) -> None:
    """HOLD (2026-09-21): a tool rewrote organ.rpp with LF and it was certified at once, and no
    CRLF checkout ever matched. The key is the checkout's CRLF form, whatever is on disk -- and a
    real content change still stales it (the test above)."""
    slot = _slot(tmp_path)
    crlf = _key(slot)
    text: bytes = slot.fx_path.read_bytes()
    assert b"\r\n" in text or b"\n" in text
    slot.fx_path.write_bytes(text.replace(b"\r\n", b"\n"))
    lf = _key(slot)
    slot.fx_path.write_bytes(text.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert _key(slot) == lf == crlf


def check_a_resonator_bank_is_keyed_only_while_it_is_on(tmp_path: Path) -> None:
    """HOLD + MUST-REJECT (2026-09-29, bowed_string_dynamics.md 8.2): a voice with no bank keys
    exactly as before the bank existed (no `resonance` entry, so every certificate measured then
    stays current); a voice with one keys it, and another level or pitch in it stales the key --
    the bank sits after the sampler, in the chain the probe measures."""
    import dataclasses
    slot = _slot(tmp_path)
    off = _key(slot)
    assert "resonance" not in off["voices"][0]
    bank = {"jsfx": "serenda/sympathetic_strings.jsfx", "jsfx_sha256": "0" * 64,
            "sliders": [62.11, 92.849, 138.803, 207.5, 0.0, 0.0, 1.0, 0.25, 2000.0, -24.0]}
    on = _key(dataclasses.replace(slot, resonance=bank))
    assert on["voices"][0]["resonance"] == bank
    assert "resonance" in key_difference(off, on)
    louder = {**bank, "sliders": [*bank["sliders"][:-1], -20.0]}
    assert key_difference(on, _key(dataclasses.replace(slot, resonance=louder))) is not None
