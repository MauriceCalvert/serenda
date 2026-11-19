"""The temperament a render is played in, tuned into each voice's PATCH (#0366, #0469).

Sforzando's own Scala microtuning never reaches the audio. Five renders were measured by FFT
against the MIDI they played, with a synthetic Werckmeister signal as the control that proves
the measurement can tell the difference, and every one was EQUAL temperament -- including a
GUI render with the scale freshly SET. Sforzando's `globalTuning` reference pitch, by contrast,
DOES apply, and so does an SFZ region's own ``tune=``: measured 2026-09-17 on the English
harpsichord's probe, a copy tuned key by key sounds the declared offsets at slope 0.998-1.001
with 0.003-0.025 cents of scatter, fractions of a cent included. So the host keeps the pitch
standard (A4 = 415, set in each fx_source) and the render loads a TUNED COPY of every patch
(``publisher.sfz_temper``), written beside the library's own so its relative sample paths
resolve.

Anchored on A, exactly as the retired FFT-verified MTS chain was (tools/tuning_scl.py, deleted
at fc765ea1): the pitch standard is defined on A4, so A carries no offset and keeps the host's
reference pitch while every other pitch class moves by its tempered deviation.

Why the patch and not the MIDI. From #0366 to #0469 the temperament was a pitch-wheel event
before each note on the voice's channel. One wheel serves a whole channel, so two notes sounding
together on it (a keyboard hand's double-stop, the duetto's pseudo-third voice) could not both
be in tune, and a released note's tail was retuned by the next note's bend. A temperament is a
property of the instrument, fixed per key; tuned into the patch it holds for every note however
many sound, and the pitch wheel is left to the performance.
"""
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import KEY_PC, _ROOT
from publisher.scala import parse_scala
from publisher.sfz_temper import temper_patch

_PITCH_CLASSES: int = 12
_ET_STEP_CENTS: float = 100.0
_ANCHOR_PC: int = KEY_PC["A"]   # the pitch standard is defined on A4
_INCLUDE: re.Pattern[str] = re.compile(r'#include\s+"([^"]+)"')


@dataclass(frozen=True)
class Temperament:
    """Per-pitch-class deviation from equal temperament in cents (index 0 = C), anchored so A
    is 0, and the ``label`` a patch tuned to it carries in its file name."""
    offsets_cents: tuple[float, ...]
    label: str

    def __post_init__(self) -> None:
        assert len(self.offsets_cents) == _PITCH_CLASSES, (
            f"a temperament needs one offset per pitch class (12), got {len(self.offsets_cents)}"
        )
        assert self.label and not set(self.label) & set('()/\\:*?"<>|'), (
            f"temperament label {self.label!r} must be a plain file-name fragment"
        )


def load_temperament(*, scale: Path, tonic: str) -> Temperament:
    """The Scala *scale* laid on *tonic*, as A-anchored deviations from equal temperament,
    labelled ``<scale stem> on <tonic>``."""
    degrees: list[float] = parse_scala(scale)
    assert len(degrees) == _PITCH_CLASSES, (
        f"{scale}: a keyboard temperament needs 12 degrees to the octave, got {len(degrees)}"
    )
    assert tonic in KEY_PC, (
        f"reaper.yaml tuning tonic {tonic!r} is not a pitch name; use one of {sorted(KEY_PC)}"
    )
    deviation: list[float] = [0.0] * _PITCH_CLASSES
    for step, cents in enumerate((0.0, *degrees[:-1])):
        deviation[(KEY_PC[tonic] + step) % _PITCH_CLASSES] = cents - _ET_STEP_CENTS * step
    anchor: float = deviation[_ANCHOR_PC]
    return Temperament(offsets_cents=tuple(d - anchor for d in deviation),
                       label=f"{scale.stem} on {tonic}")


def tuned_patch_path(source: Path, temperament: Temperament) -> Path:
    """Where *source*'s copy tuned to *temperament* lives: beside it, so relative sample paths
    resolve, named ``<source stem> (<label>).sfz``."""
    return source.with_name(f"{source.stem} ({temperament.label}).sfz")


def tuned_patch_text(source: Path, temperament: Temperament) -> str:
    """The text of *source* tuned key by key to *temperament*."""
    assert source.is_file() and source.suffix == ".sfz", (
        f"SFZ patch not found: {source} -- the render would load no sound")
    note: str = (f"GENERATED from \"{source.name}\" by publisher.temperament -- do not edit.\n"
                 f"Every key tuned to {temperament.label}: tune = the sample's own correction "
                 f"plus the key's tempered offset.")
    policies_path = _ROOT / "data" / "tuning" / "patch_playback.yaml"
    policies = yaml.safe_load(policies_path.read_text(encoding="utf-8"))
    assert isinstance(policies, dict), f"{policies_path} must map patch filenames to opcode lists"
    removed = policies.get(source.name, [])
    assert isinstance(removed, list) and all(isinstance(opcode, str) for opcode in removed), (
        f"{policies_path}: {source.name} must name a list of opcode strings")
    return temper_patch(source.read_text(encoding="utf-8", errors="replace"),
                        temperament.offsets_cents, note, removed_opcodes=removed)


def write_tuned_patch(source: Path, temperament: Temperament) -> Path:
    """Write *source*'s tuned copy unless it already holds exactly that text; its path.
    Render-edge IO (A008)."""
    path: Path = tuned_patch_path(source, temperament)
    text: str = tuned_patch_text(source, temperament)
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8", newline="\n")
    return path


def assert_tuned_patch(patch: Path, temperament: Temperament) -> None:
    """Refuse unless *patch* is a tuned copy for *temperament* holding exactly the text its
    source tunes to -- a library patch, a copy tuned to another temperament, and a stale or
    hand-edited copy all sound the wrong pitches."""
    suffix: str = f" ({temperament.label}).sfz"
    assert patch.name.endswith(suffix), (
        f"{patch} is not tuned to {temperament.label}: every voice must load its patch's tuned "
        f"copy (\"<patch>{suffix}\"), or it sounds equal temperament (#0469)")
    source: Path = patch.with_name(patch.name[:-len(suffix)] + ".sfz")
    assert patch.is_file() and patch.read_text(encoding="utf-8") == tuned_patch_text(
        source, temperament), (
        f"{patch} does not hold {source.name} tuned to {temperament.label} -- it is missing, "
        f"stale or edited by hand. Rendering writes it afresh; never edit a tuned copy")


def patch_files(sfz: Path) -> list[Path]:
    """*sfz* and every file it includes, transitively, each include resolved from *sfz*'s own
    directory as the SFZ format specifies: the whole text a patch loads -- what a temperament
    certificate hashes (#0412)."""
    found: list[Path] = []
    pending: list[Path] = [sfz]
    while pending:
        path: Path = pending.pop()
        assert path.is_file(), f"SFZ patch not found: {path} -- the render would load no sound"
        if path in found:
            continue
        found.append(path)
        text: str = path.read_text(encoding="utf-8", errors="replace")
        pending += [(sfz.parent / include).resolve() for include in _INCLUDE.findall(text)]
    return found
