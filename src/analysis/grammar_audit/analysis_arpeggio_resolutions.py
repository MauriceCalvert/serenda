"""Construct a descending arpeggio that resolves its last tone by semitone."""
from analysis.grammar_audit.analysis_melodic_paths import MelodicPath, SPACINGS, pitch_level
from analysis.grammar_audit.audit_cells import OCTAVE, TRIADS
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack
from theory.chord_spelling import quality_pcs

_DIMINISHED_SEVENTHS = tuple(quality_pcs(root_pc=root, quality="dim7") for root in range(OCTAVE))
_CHORDS = frozenset(TRIADS + _DIMINISHED_SEVENTHS)
_COUNTS = (4, 5)


def _resolve(events: tuple[Attack, ...]) -> SpanProof | None:
    first, arrival = events[0], events[-1]
    chord_pitches = tuple(event.pitch for event in events[:-1])
    step = events[1].at - first.at
    if step not in SPACINGS or any(event.at != first.at + i * step for i, event in enumerate(events)):
        return None
    chord = frozenset(pitch % OCTAVE for pitch in chord_pitches)
    if len(chord) != len(chord_pitches) or chord not in _CHORDS:
        return None
    if arrival.pitch != chord_pitches[-1] + 1 or arrival.pitch % OCTAVE in chord:
        return None
    profile = tuple(sorted(chord))
    levels = tuple(pitch_level(pitch, profile) for pitch in chord_pitches)
    if any(left - right != 1 for left, right in zip(levels, levels[1:])):
        return None
    broken = MelodicPath("arpeggio", first, profile, (step,) * (len(levels) - 1), (-1,) * (len(levels) - 1))
    expected = broken.render() + (Attack(first.part, first.at + len(levels) * step, chord_pitches[-1] + 1),)
    assert expected == events, "arpeggiated resolution differs from its source"
    return SpanProof("arpeggiated leading-tone resolution", expected)


def arpeggio_resolutions(line: tuple[Attack, ...]) -> tuple[SpanProof, ...]:
    return tuple(resolution for count in _COUNTS for start in range(len(line) - count + 1)
                 if (resolution := _resolve(line[start:start + count])) is not None)
