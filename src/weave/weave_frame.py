# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The frame-driven weave planner: realise a fully-specified plan into a woven surface.

A ``Frame`` is the settled plan of a woven piece -- an ordered tuple of transport OPS plus the
explicit register-graded breaths (the rest-pass clips) the plan commits to. A ``Statement`` op
seats a (base / sliced / inverted / transposed) complex line at a chosen octave and onset through
the verified ``realize_line`` placement primitive; a ``Tone`` op holds a named clausula/dwell
pitch; a ``Clip`` records the final duration of a note whose tail the register-grading shortened.
``realize_frame`` applies them deterministically -- no seat search, no gate feedback -- so a frame
is a pure, reproducible description of a piece (A005). This is the REPRODUCTION path of the design:
the Example-A/B/C frames (``weave_example_a`` etc.) realise note-for-note to the demonstrated weave,
while the derived-coordinate path (``weave_plan`` + the search machinery) generates fresh frames for
non-reference complexes. Both feed the same ``realize_line`` primitive; only the frame's provenance
differs.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import NATURAL_PC, NOTE_LETTERS
from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine, inverted, sliced
from weave.weave_note import Placed, surface_sorted
from weave.weave_place import realize_line

# A Tone names an ABSOLUTE spelled pitch, so its MIDI is key-independent:
# MIDI-octave-size*(octave+1) + the letter's natural pitch class + alteration (the SP.midi law).
_MIDI_OCTAVE: int = 12   # MIDI note numbers per octave (octave -1 begins at note 0)


@dataclass(frozen=True)
class Statement:
    """A transported line seated at ``seat_octave`` (the pl=0 reference octave, keyboard-octave
    units), transposed ``level`` diatonic steps, entering at ``onset`` in ``voice``. ``line`` is a
    resolver spec ('S', 'CS1[0:3]', 'Sinv4'); ``ficta`` are (note-index, +/-1) cadential colours;
    ``drop_head`` / ``drop_tail`` rest that many notes off the ends (a breath)."""
    voice: int
    line: str
    level: int
    seat_octave: int
    onset: Fraction
    ficta: tuple[tuple[int, int], ...] = ()
    drop_head: int = 0
    drop_tail: int = 0


@dataclass(frozen=True)
class Tone:
    """A held single pitch (a clausula or dwell tone) named absolutely (letter 0..6 = C..B, keyboard
    octave, alteration). Key-independent, so cadential ficta is just a nonzero ``alt``."""
    voice: int
    onset: Fraction
    duration: Fraction
    letter: int
    octave: int
    alt: int = 0


@dataclass(frozen=True)
class Clip:
    """The final duration of the note at ``(voice, onset)`` after register-graded fragmentation --
    a shortened tail (the woven breath). Applied after every op is placed."""
    voice: int
    onset: Fraction
    duration: Fraction


@dataclass(frozen=True)
class Frame:
    """A fully-specified woven plan: the ordered transport ops and the register-grading clips."""
    ops: tuple  # tuple[Statement | Tone, ...]
    clips: tuple[Clip, ...] = ()


def resolve_line(cx: WeaveComplex, spec: str) -> WeaveLine:
    """The complex line named by ``spec``: a base name ('S', 'CS1', ...), a contiguous slice
    ('S[3:8]'), or a diatonic inversion ('Sinv4'). Asserts the spec is one of those forms and names
    a real base line."""
    if "[" in spec:
        head, _, rest = spec.partition("[")
        assert rest.endswith("]"), f"bad slice spec {spec!r}"
        lo_s, sep, hi_s = rest[:-1].partition(":")
        assert sep == ":", f"bad slice spec {spec!r}"
        return sliced(resolve_line(cx, head), int(lo_s), int(hi_s))
    if "inv" in spec:
        head, _, axis_s = spec.partition("inv")
        return inverted(resolve_line(cx, head), int(axis_s))
    base = next((ln for ln in cx.lines if ln.name == spec), None)
    assert base is not None, f"no line named {spec!r} in complex ({cx.roles})"
    return base


def _tone_degree(cx: WeaveComplex, letter: int) -> int:
    """The diatonic scale degree of ``letter`` in ``cx``'s key (for the ``Note`` surface; cosmetic
    at the gate, which reads pitch, not this degree)."""
    assert cx.key[0] in NOTE_LETTERS, f"key {cx.key!r} does not open on a letter"
    return ((letter - NOTE_LETTERS.index(cx.key[0])) % 7) + 1  # lawcheck: L028 diatonic-degree wrap -- an identity, not a cross-unit clock (law text)


def _tone_placed(cx: WeaveComplex, op: Tone) -> Placed:
    assert 0 <= op.letter <= 6, f"letter {op.letter} out of range"
    octave_base: int = _MIDI_OCTAVE * (op.octave + 1)  # lawcheck: L028 pitch arithmetic (semitones/octave) -- not one of L028's five units
    pitch: int = octave_base + NATURAL_PC[NOTE_LETTERS[op.letter]] + op.alt
    return Placed(pitch=pitch, onset=op.onset, duration=op.duration, voice=op.voice,
                  degree=_tone_degree(cx, op.letter), role="tone", prov="tone",
                  local_key=cx.key)


def _reclipped(p: Placed, duration: Fraction) -> Placed:
    assert 0 < duration < p.duration, (
        f"clip at {p.onset} v{p.voice}: {duration} not a shortening of {p.duration}")
    return Placed(pitch=p.pitch, onset=p.onset, duration=duration, voice=p.voice,
                  degree=p.degree, role=p.role, prov=p.prov + "+clip",
                  local_key=p.local_key)


def _apply_clips(placed: list[Placed], clips: tuple[Clip, ...]) -> list[Placed]:
    clip_dur: dict[tuple[int, Fraction], Fraction] = {(c.voice, c.onset): c.duration for c in clips}
    assert len(clip_dur) == len(clips), "two clips target one note"
    seen: set[tuple[int, Fraction]] = set()
    out: list[Placed] = []
    for p in placed:
        target: tuple[int, Fraction] = (p.voice, p.onset)
        if target in clip_dur:
            out.append(_reclipped(p, clip_dur[target]))
            seen.add(target)
        else:
            out.append(p)
    assert seen == set(clip_dur), f"clip(s) targeting no placed note: {set(clip_dur) - seen}"
    return out


def realize_frame(*, cx: WeaveComplex, frame: Frame) -> list[Placed]:
    """Realise ``frame`` against ``cx`` into a canonically-ordered woven surface. Deterministic:
    each op maps to placed notes with no search and no gate feedback, then the clips shorten their
    tails. The result is exactly the piece the plan describes, byte-stable across runs (A005)."""
    assert not cx.pace, (
        f"a frame is authored note for note (Example A), and its Tones and clips name notes a paced part would "
        f"absorb: realise a paced complex ({cx.pace}) through the weaver, never a frame")
    placed: list[Placed] = []
    for op in frame.ops:
        if isinstance(op, Statement):
            line: WeaveLine = resolve_line(cx, op.line)
            placed += realize_line(
                line=line, key=cx.key, seat_octave=op.seat_octave, level=op.level,
                voice=op.voice, pace=cx.pace_for(op.voice, op.line), onset=op.onset, role=op.line,
                prov=f"{op.line}@{op.level:+d}", ficta=dict(op.ficta) or None,
                drop_head=op.drop_head, drop_tail=op.drop_tail)
            continue
        assert isinstance(op, Tone), f"unknown frame op {op!r}"
        placed.append(_tone_placed(cx, op))
    if frame.clips:
        placed = _apply_clips(placed, frame.clips)
    return surface_sorted(placed)
