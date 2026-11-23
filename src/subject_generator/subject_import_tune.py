# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""A GIVEN TUNE read from its source `.mid` at compose time (docs/Tier3_Design/partite_genre.md S13).

The fugal import (`subject_import_build`) freezes a SUBJECT for a library row: it opens on degree 1 or 5 and on the
downbeat, because the row's countersubject, answer and seat are solved and rebuilt from there. A tune set by the
cantus variation Form needs none of that -- the Form reads the tune's line alone and composes every other line
itself -- so a tune is read here by the importer's own reader (`read_line`, `durations_on_grid`, `read_degrees`) and
neither rule applies: a song tune may open on an upbeat, and on any degree.

The tune's KEY is the one its `.mid` declares (its key signature), so its degrees are read in the key it was written
in and the brief names the tune alone.

A PICK-UP is read as the corpus reads one: the source pads it into a bar of its own, so the first attack falls
inside the first bar and the tune proper starts on the second bar's downbeat (corpus/tools/suite_split.py). It is
carried at the END of the tune's frame -- every onset rotated to `(onset - bar) mod span` -- because a tune stated
back to back sounds statement k's pick-up as the last beat of statement k-1. The rotated tune then tiles from the
downbeat, and `Tune.pickup` says how many of its last notes are the next statement's pick-up.
"""
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.constants import SUBJECT_LIBRARY_IMPORTED
from common.domain import Subject
from counterpoint.pair_export import subject_zones
from midi.subject_demo_seat import canonical_key
from subject_generator.subject_dcp_frame import library_root
from subject_generator.subject_import_degrees import DiatonicLine, read_degrees
from subject_generator.subject_import_grid import durations_on_grid
from subject_generator.subject_import_read import ImportedLine, read_line
from subject_generator.subject_tune_metadata import tune_key, tune_metre
from theory.harmony_scale import parse_key
from theory.metre import bar_length

# The folder under the imported library that holds the operator's own sources (its _readme.md, `_sources/`).
_SOURCES: str = "_sources"
# Path characters a tune name may never carry, checked EXPLICITLY rather than through os.sep (CLAUDE.md, Coding).
_PATH_CHARS: tuple[str, ...] = ("/", "\\", ".", ":")


@dataclass(frozen=True)
class Tune:
    """A tune as the cantus variation Form sets it: the rotated line as a subject, and how many of its LAST notes
    are the next statement's pick-up (0 for a tune that opens on the downbeat)."""
    subject: Subject
    pickup:  int


def tune_sources() -> tuple[str, ...]:
    """Available named MIDI sources for a given-tune brief."""
    return tuple(sorted(path.stem for path in (library_root(SUBJECT_LIBRARY_IMPORTED) / _SOURCES).glob("*.mid")
                        if path.stem.isascii() and path.stem.isidentifier() and tune_key(path) is not None))


def tune_path(name: str) -> Path:
    """The source `.mid` of the tune *name*. A name is an ASCII word, never a path."""
    assert name and name.isascii() and name.isidentifier() and not any(ch in name for ch in _PATH_CHARS), (
        f"tune {name!r} must be an ASCII word of letters, digits and underscores: it names "
        f"data/counterpoint/imported/{_SOURCES}/<tune>.mid")
    path: Path = library_root(SUBJECT_LIBRARY_IMPORTED) / _SOURCES / f"{name}.mid"
    assert path.is_file(), f"tune {name!r}: no source at {path}; put the tune's .mid there first"
    return path


def rotated(*, line: ImportedLine, metre: tuple[int, int], bars: int) -> tuple[ImportedLine, int]:
    """*line* with its pick-up carried to the end of its *bars*-bar frame, and the pick-up's note count. A line
    attacking its first downbeat is returned as it is, with 0. Refuses a pick-up of a bar or more, a downbeat the
    tune does not attack, and a last note sounding into the frame's final pick-up span -- each naming its fix."""
    first: Fraction = line.onsets[0]
    if first == 0:
        return line, 0
    bar: Fraction = bar_length(metre=metre)
    span: Fraction = bar * bars
    assert first < bar, (
        f"the tune's first note attacks at {first}, a bar or more in: a pick-up is padded into the source's FIRST "
        f"bar, so the tune proper starts on the second bar's downbeat. Remove the leading silence")
    pickup: int = sum(1 for o in line.onsets if o < bar)
    assert pickup < len(line.onsets) and line.onsets[pickup] == bar, (
        f"the tune's pick-up runs to {line.onsets[pickup] if pickup < len(line.onsets) else 'its end'} without "
        f"attacking the downbeat at {bar}: a pick-up leads INTO a downbeat note. Untie the note over the bar line")
    lead: Fraction = bar - first
    body_end: Fraction = line.releases[-1] - bar
    assert body_end <= span - lead, (
        f"the tune sounds to {body_end} of its {bars}-bar frame, past {span - lead}, where its {lead} pick-up must "
        f"sound for the next statement. End the last note earlier, or pass the tune its true bar count")
    # The body moves back a bar; the pick-up, which sounds before the first downbeat, moves to the frame's end.
    def moved(t: Fraction, *, is_pickup: bool) -> Fraction:
        return t - bar + (span if is_pickup else 0)
    order: list[int] = list(range(pickup, len(line.onsets))) + list(range(pickup))
    return ImportedLine(
        pitches=tuple(line.pitches[i] for i in order),
        onsets=tuple(moved(line.onsets[i], is_pickup=i < pickup) for i in order),
        releases=tuple(moved(line.releases[i], is_pickup=i < pickup) for i in order),
        metre=line.metre), pickup


def read_tune(*, name: str, metre: tuple[int, int], bars: int) -> Tune:
    """The tune *name*, read in the key its source declares, as a frozen line over a *bars*-bar *metre* frame,
    spelled in the accidental-free key of its mode (a library subject's convention)."""
    path: Path = tune_path(name)
    key: str | None = tune_key(path)
    assert key is not None, (
        f"tune {name!r}: {path} declares no key signature, so its notes cannot be read as degrees -- export it "
        f"with the key it is written in")
    parse_key(key)
    line: ImportedLine = read_line(path)
    imported_metre = tune_metre(path, line.metre)
    assert imported_metre is None or imported_metre == metre, (
        f"tune {name!r} is written in {imported_metre}, the brief asks {metre[0]}/{metre[1]}; "
        f"set the brief's `metre` to the tune's own")
    line, pickup = rotated(line=line, metre=metre, bars=bars)
    durations: tuple[Fraction, ...] = durations_on_grid(line=line, metre=metre, bars=bars)
    read: DiatonicLine = read_degrees(pitches=line.pitches, key=key)
    return Tune(subject=Subject(
        degrees=read.degrees, pitch_levels=read.pitch_levels, durations=durations, alteration=read.alteration,
        zones=subject_zones(len(durations), head_notes=None), gesture=f"tune({name})", home_key=canonical_key(key),
        metre=metre), pickup=pickup)
