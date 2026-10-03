"""The sympathetic resonator bank on a bowed voice's track: what the render writes into REAPER.

The strings nobody is bowing answer the ones that are (docs/Tier5_Guides/bowed_string_dynamics.md
8.2). The bank is a JSFX committed beside the fx_sources, `fx_sources/jsfx/sympathetic_strings.jsfx`,
added after the sampler in the voice track's FX chain when the voice's mix has its open strings
switched on (`mix.mix_open_strings`). Its sliders are written here: each open string's pitch AS
THE RENDER PLAYS THAT KEY -- the temperament's offset at the host's reference pitch, the same
`declared_hz` the patch's intonation probe reads against -- then the mix's decay and level.

REAPER loads a JSFX only from its own `Effects` folder (an absolute path in the project hangs a
headless render on a dialog, measured 2026-09-29), so the render installs the committed file there
under `serenda/` and refuses a copy that differs from it (`install_jsfx`).

The bank is part of what a temperament certificate measures -- it sits after the sampler and
sounds pitches of its own -- so `resonance_key` is keyed into the certificate while it is on
(`publisher.certificate_key`), and a voice with the bank switched off keys exactly as before.
"""
import hashlib
from collections.abc import Sequence
from pathlib import Path

from common.constants import SYMPATHETIC_STRING_SLOTS
from mix.mix_open_strings import SympatheticResonance
from publisher.patch_intonation_reading import declared_hz
from publisher.temperament import Temperament

JSFX_SOURCE: Path = Path(__file__).resolve().parent / "fx_sources" / "jsfx" / "sympathetic_strings.jsfx"
# The name REAPER gives the installed copy: its path under the resource folder's Effects/.
JSFX_NAME: str = "serenda/sympathetic_strings.jsfx"
# REAPER writes 64 slider values for every JSFX; a slider the effect does not declare is "-".
_REAPER_SLIDERS: int = 64
_UNUSED: str = "-"
_DIGITS: int = 6
_REAPER_INI: str = "reaper.ini"   # beside reaper.exe exactly when the install is portable
# The key hashes the effect in the LF form .gitattributes pins every checkout to (`*.jsfx`), so a
# tool rewriting it with CRLF cannot certify a form no checkout holds (the organ.rpp lesson, #0412).
_CRLF: bytes = b"\r\n"
_LF: bytes = b"\n"


def resonance_sliders(*, open_midis: Sequence[int], resonance: SympatheticResonance,
                      temperament: Temperament, reference_hz: float) -> tuple[float, ...]:
    """The bank's slider values: each open string's pitch in Hz (low to high, the unused slots
    0), then the T60 at the fundamental, the T60 at the reference frequency, that frequency, and
    the level -- the layout the JSFX declares."""
    assert 0 < len(open_midis) <= SYMPATHETIC_STRING_SLOTS, (
        f"the resonator bank tunes 1-{SYMPATHETIC_STRING_SLOTS} strings, got {list(open_midis)}")
    hz: list[float] = [round(declared_hz(k, temperament, reference_hz), _DIGITS) for k in open_midis]
    return (*hz, *([0.0] * (SYMPATHETIC_STRING_SLOTS - len(hz))), resonance.decay_s,
            resonance.decay_high_s, resonance.decay_high_hz, resonance.level_db)


def slider_line(sliders: Sequence[float]) -> str:
    """The JS block's one parameter line: the sliders, then REAPER's unused slots."""
    return " ".join([*(f"{v:.{_DIGITS}f}" for v in sliders),
                     *([_UNUSED] * (_REAPER_SLIDERS - len(sliders)))])


def resonance_key(sliders: Sequence[float]) -> dict:
    """What a temperament certificate keys for a voice whose bank is on: the effect's source,
    hashed, and every slider it is given."""
    source: bytes = JSFX_SOURCE.read_bytes().replace(_CRLF, _LF)   # the pinned form, whatever is on disk
    return {"jsfx": JSFX_NAME, "jsfx_sha256": hashlib.sha256(source).hexdigest(),
            "sliders": [round(v, _DIGITS) for v in sliders]}


def reaper_effects_dir(executable: Path, appdata: str | None) -> Path:
    """REAPER's Effects folder: beside reaper.exe for a portable install (a reaper.ini there),
    else under the user's application data -- REAPER's own rule. Refused when absent."""
    portable: bool = (executable.parent / _REAPER_INI).is_file()
    assert portable or appdata, (
        f"{executable} is not a portable install and APPDATA is not set, so REAPER's Effects "
        f"folder cannot be found to install the resonator bank into")
    effects: Path = (executable.parent if portable else Path(str(appdata)) / "REAPER") / "Effects"
    assert effects.is_dir(), f"REAPER's Effects folder {effects} does not exist; run REAPER once"
    return effects


def install_jsfx(effects: Path, *, committed: Path = JSFX_SOURCE, name: str = JSFX_NAME) -> Path:
    """Put a committed JSFX (by default the bank; the tone shelf passes its own, `publisher.tone_shelf`) where
    REAPER loads it, and refuse unless the copy there is the committed file byte for byte. Never edited in
    place: rewritten whenever it differs."""
    source: bytes = committed.read_bytes()
    installed: Path = effects / name
    if not installed.is_file() or installed.read_bytes() != source:
        installed.parent.mkdir(parents=True, exist_ok=True)
        installed.write_bytes(source)
    assert installed.read_bytes() == source, f"{installed} does not hold {committed}"
    return installed
