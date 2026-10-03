"""What a temperament certificate is keyed by (#0412): the content of everything that decides how a
consort's voices sound the declared temperament, so that changing any of it makes the certificate
stale instead of silently still in force.

Per voice:

- **its index** -- the MIDI channel it sounds on;
- **its mix** and **the fx_source it resolves to**, hashed in its checkout form (CRLF, as
  ``.gitattributes`` pins every ``.rpp``): the saved Sforzando state holds which
  library patch it names and the A4 reference (``globalTuning``);
- **every SFZ file its TUNED copy loads** (``publisher.temperament``, #0469), includes too,
  hashed: the text holds every key's ``tune=`` -- the temperament itself -- and ``pitch_random``;
- **its sounding compass** -- the registers the probe certified: the instrument's compass, cut
  to the keys its patch has samples for (``publisher.sfz_keys``). A key outside it is either
  beyond the instrument, or silent in every render -- nothing to be in temperament. A wider
  sounding compass is a register nobody measured;
- **its sympathetic resonator bank, while its instrument's open strings are switched on**
  (``publisher.sympathetic_strings``, 2026-09-29): the bank sits after the sampler in the voice's
  chain and sounds the open strings' pitches, so the probe measures through it. A voice with the
  bank off keys exactly as it did before the bank existed.

And for the consort: the scale file (hashed), its tonic, the declared reference pitch, and the 12
offsets the scale gives -- the temperament as tuned.

Deliberately NOT keyed: pan, send, level_db, duck, profile and an instrument's tone shelf (its mix's
`high_shelf`, `publisher.tone_shelf`: a linear filter, timbre only). None can move a pitch, and keying
them would make every by-ear balance tweak cost a re-certification. The sampler and REAPER
binaries and the sample WAVs are outside the key too; re-certify after updating them.
"""
import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from common.constants import INSTRUMENTS_DIR
from playability.playability_schema_loader import load_instrument_reach
from publisher.rpp_sforzando import repoint_file
from publisher.sfz_keys import sounding_keys
from publisher.temperament import Temperament, patch_files, tuned_patch_path

_OFFSET_DECIMALS: int = 3
_CRLF: bytes = b"\r\n"
_LF: bytes = b"\n"


@dataclass(frozen=True)
class VoiceSlot:
    """One consort voice as the render builds it: its index, its mix stem and compass
    instrument, the fx_source path as ``reaper.yaml`` configures it, that path resolved, and the
    key of the resonator bank the render adds to its chain (None: it adds none)."""
    index: int
    mix: str
    instrument: str
    fx_source: str
    fx_path: Path
    resonance: dict | None


def instrument_compass(instrument: str) -> tuple[int, int]:
    """Every key the instrument can sound: the span of all its actuators. A keyboard hand bound
    to one voice keeps the whole keyboard's compass (consort_hand_binding.md), so the union is
    what any voice of it can play."""
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{instrument}.yaml")
    return min(a.lo for a in reach.actuators), max(a.hi for a in reach.actuators)


def _sha256(path: Path) -> str:
    assert path.is_file(), f"{path} does not exist, so the temperament certificate cannot key it"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _checkout_sha256(path: Path) -> str:
    """An fx_source's hash in the form every checkout holds it: CRLF line endings (.gitattributes
    pins ``*.rpp`` to CRLF), whatever the file on disk has. A tool that rewrites an fx_source
    with LF and certifies at once then keys the same bytes a checkout will give; on 2026-09-21
    the organ's certificate hashed an LF organ.rpp, and no checkout ever matched it."""
    assert path.is_file(), f"{path} does not exist, so the temperament certificate cannot key it"
    return hashlib.sha256(path.read_bytes().replace(_CRLF, _LF).replace(_LF, _CRLF)).hexdigest()


def sounding_compass(instrument: str, patches: Sequence[Path]) -> tuple[int, int]:
    """The part of *instrument*'s compass its *patches* sound, as one unbroken range."""
    low, high = instrument_compass(instrument)
    mapped: frozenset[int] = frozenset().union(*(sounding_keys(p) for p in patches))
    sounding: list[int] = [k for k in range(low, high + 1) if k in mapped]
    assert sounding, (
        f"no key of {instrument}'s compass {low}-{high} sounds through {[str(p) for p in patches]}")
    holes: list[int] = [k for k in range(sounding[0], sounding[-1] + 1) if k not in mapped]
    assert not holes, (
        f"{[str(p) for p in patches]} sounds nothing at keys {holes} inside {instrument}'s "
        f"compass: those notes are silent, and the probe's octave bands cannot span them")
    return sounding[0], sounding[-1]


def _voice_key(slot: VoiceSlot, temperament: Temperament) -> dict:
    library: list[Path] = [Path(s.old) for s in repoint_file(_checked(slot), ()).slots]
    assert library, (
        f"{slot.fx_path} loads no Sforzando patch, so voice {slot.index + 1} has nothing to certify")
    patches: list[Path] = [tuned_patch_path(p, temperament) for p in library]
    missing: list[str] = [str(p) for p in patches if not p.is_file()]
    assert not missing, (
        f"voice {slot.index + 1}'s tuned patch copies {missing} are not written yet; the render "
        f"and tools/certify_temperament.py write them before keying a certificate")
    return {"index": slot.index, "mix": slot.mix,
            "compass": list(sounding_compass(slot.instrument, patches)),
            "fx_source": slot.fx_source, "fx_source_sha256": _checkout_sha256(slot.fx_path),
            "patches": [{"file": f.as_posix(), "sha256": _sha256(f)}
                        for patch in patches for f in patch_files(patch)],
            **({} if slot.resonance is None else {"resonance": slot.resonance})}


def _checked(slot: VoiceSlot) -> Path:
    assert slot.fx_path.is_file(), (
        f"voice {slot.index + 1}'s fx_source {slot.fx_source!r} resolves to {slot.fx_path}, which "
        f"does not exist")
    return slot.fx_path


def certificate_key(*, slots: Sequence[VoiceSlot], scale: str, scale_path: Path, tonic: str,
                    reference_hz: float, temperament: Temperament) -> dict:
    """The key document: plain lists, dicts, strings and numbers, so it round-trips through YAML
    and compares by value."""
    assert [s.index for s in slots] == list(range(len(slots))), (
        f"voice slots {[s.index for s in slots]} are not the consort's voices 0..{len(slots) - 1}")
    return {"tuning": {"scale": scale, "scale_sha256": _sha256(scale_path), "tonic": tonic,
                       "reference_hz": float(reference_hz),
                       "offsets_cents": [round(c, _OFFSET_DECIMALS)
                                         for c in temperament.offsets_cents]},
            "voices": [_voice_key(s, temperament) for s in slots]}
