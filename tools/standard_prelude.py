"""Prepare or publish the fixed two-part score used for ornament auditions."""

import argparse
import subprocess
import sys
import tempfile
from datetime import date
from fractions import Fraction
from pathlib import Path

import music21
import yaml
from midi_read import MidiRead, read_midi

from annotation.formation_line import formation_line_of_binding
from checker.audition_gate import assert_audition_clean
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece, report_faults
from checker.piece_checker_render import line
from common.constants import INSTRUMENTS_DIR, _ROOT
from common.note_event import NoteEvent
from exordium.exordium_buildmid import NOTE_WRITER
from mix.consort import load_consort
from output.pdf_compile import find_lilypond
from playability.playability_schema_loader import load_instrument_data
from publisher import flac_tags, naming, render
from publisher._paths import PUBLISH_DIR
from publisher.publish_mp3 import encode_mp3
from publisher.publish import PUBLISH_COMPOSER, allocate_bundle, rehome

_STEM = "standard_prelude"
_SCORE = _ROOT / "docs" / "Tier3_Design" / "ornament_audition" / f"{_STEM}.ly"
_CONSORT = "harpsichord"
_BARS = 16
_METRE = (3, 4)
_TEMPO = 80
_KEY = "C"
_INDEX = 16
_BUILD_TIMEOUT = 180
_BANDS = {0: (72, 79), 1: (53, 60)}


def _continuous_span(piece: MidiRead, voice: int) -> Fraction:
    start = end = longest = Fraction(0)
    for note in sorted((n for n in piece.notes if n.voice == voice), key=lambda n: n.onset):
        assert note.onset >= end, f"part {voice} has overlapping score notes"
        if note.onset > end:
            start = note.onset
        end = note.onset + note.duration
        longest = max(longest, end - start)
    return longest


def _instrument_parts(piece: MidiRead) -> dict[str, list[int]]:
    spans = {voice: _continuous_span(piece, voice) for voice in _BANDS}
    roles = {}
    for path in sorted(INSTRUMENTS_DIR.glob("*.yaml")):
        actuators = load_instrument_data(path)["actuators"]
        if any("harmonics_fundamental" in act for act in actuators):
            continue
        roles[path.stem] = [
            voice for voice, (low, high) in _BANDS.items()
            if any(act["range"][0] <= low and high <= act["range"][1]
                   and (not act.get("requires_rest") or spans[voice] <= Fraction(act["breath_unit"]))
                   for act in actuators)
        ]
        assert roles[path.stem], f"{path.stem} cannot take either standard prelude line"
    return roles


def _build(stem: Path) -> MidiRead:
    subprocess.run([str(find_lilypond()), "-dno-point-and-click", "-o", str(stem), str(_SCORE)],
                   check=True, timeout=_BUILD_TIMEOUT)
    piece = read_midi(stem.with_suffix(".mid"))
    assert (piece.home_key, piece.metre, piece.tempo_bpm) == (_KEY, _METRE, _TEMPO)
    assert max(n.onset + n.duration for n in piece.notes) == _BARS * Fraction(*_METRE)
    assert set(piece.base_velocity) == set(_BANDS)
    faults = check_piece(piece.notes, piece.metre, voice_ranges=_BANDS, pairs=PAIR_DEFAULT)
    names = PAIR_DEFAULT.names(present=set(_BANDS))
    report_faults(faults=faults, metre=piece.metre, names=names)
    assert_audition_clean(faults=faults, context=_STEM)
    roles = _instrument_parts(piece)
    events = [NoteEvent(n.onset, n.duration, n.pitch, n.voice, piece.base_velocity[n.voice]) for n in piece.notes]
    NOTE_WRITER.write_note(events, piece.metre, stem.with_suffix(".note"))
    binding, _mix = load_consort(_CONSORT, voice_count=len(_BANDS))
    formation = formation_line_of_binding(binding=binding, placeholders=frozenset())
    stem.with_suffix(".formation").write_text(formation + "\n", encoding="utf-8")
    stem.with_suffix(".trace").write_text(yaml.safe_dump({
        "bars": _BARS, "notes": len(events), "errors": 0, "warnings": len(faults),
        "part_tessituras": {voice: list(band) for voice, band in _BANDS.items()},
        "compatible_parts": roles,
        "warning_details": [line(fault=f, metre=piece.metre, names=names) for f in faults],
    }), encoding="utf-8")
    return piece


def _interchange(stem: Path) -> None:
    score = music21.converter.parse(str(stem.with_suffix(".mid")), quantizePost=False)
    score.metadata = music21.metadata.Metadata(title="Standard Prelude", composer=PUBLISH_COMPOSER)
    score.insert(0, music21.layout.StaffGroup(list(score.parts), symbol="brace"))
    score.write("mxl", fp=stem.with_suffix(".mxl"))


def _publish(stem: Path, publish_dir: Path) -> Path:
    assert not list(publish_dir.glob(f"{_INDEX:03d}_*")), f"publish slot {_INDEX} is taken in {publish_dir}"
    human_mid = stem.with_suffix(".human.mid")
    subprocess.run([sys.executable, str(_ROOT / "tools" / "humanise_midi.py"),
                    str(stem.with_suffix(".mid")), str(human_mid), "--consort", _CONSORT], check=True,
                   timeout=_BUILD_TIMEOUT)
    _interchange(stem)
    flac = render.render_flac(human_mid=human_mid, out_flac=stem.with_suffix(".flac"), consort=_CONSORT)
    flac_tags.write_vorbis_comments(flac, {"TITLE": "Standard Prelude in C Major",
        "COMPOSER": PUBLISH_COMPOSER, "ARTIST": PUBLISH_COMPOSER,
        "GENRE": "Prelude", "DATE": date.today().strftime("%Y/%m/%d")})
    stem.with_suffix(".brief").write_text(yaml.safe_dump({
        "genre": _STEM, "home_key": _KEY, "consort": _CONSORT, "bars": _BARS,
        "tempo_bpm": _TEMPO, "source_score": _SCORE.relative_to(_ROOT).as_posix(),
        "publisher": "tools/standard_prelude.py --publish",
    }), encoding="utf-8")
    encode_mp3(flac)
    _, bundle = allocate_bundle(lambda index: naming.piece_stem(
        index=index, genre=_STEM, home_key=_KEY, mode="major", consort=_CONSORT),
        publish_dir, index=_INDEX)
    rehome(stem.parent, bundle, _STEM, bundle.name)
    return bundle


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=_ROOT / "output" / "standard-prelude")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--publish-dir", type=Path, default=PUBLISH_DIR)
    args = parser.parse_args()
    if args.publish:
        with tempfile.TemporaryDirectory() as scratch:
            stem = Path(scratch) / _STEM
            _build(stem)
            print(_publish(stem, args.publish_dir))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    _build(args.out / _STEM)


if __name__ == "__main__":
    main()
