"""LilyPond backend -- the finish (notation_output.md S6, S9).

Direct emission from the SAME (NotatedNote, LayoutTag) stream as the
MusicXML floor -- never via musicxml2ly, which fragments cross-staff beams
and normalises enharmonics. The score frame (version, header, \\global
spine) is ly_score_frame; per-voice music is ly_voice; this module owns the
staff/voice topology: PianoStaff with named staves for the keyboard, a
bracketed StaffGroup for a consort, and the per-note `\\voiceOne`/`\\voiceTwo`
spans on any staff two voices share -- native or cross-migrated (S3.3).
"""

from pathlib import Path

from annotation.model import Annotation
from common.constants import (NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_ONE_PER_VOICE,
                              NOTATION_POLICY_SINGLE_STAFF, NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER)
from output import annotation_ly
from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig, LayoutTag
from output.staff_clef import marked_clef
from output.ly_score_frame import MIDI_BLOCK, layout_block, file_preamble, global_spine
from output.ly_staves import filler_tokens, shared_voice_slots, staff_block
from output.ly_voice import voice_music
from output.staff_layout import body_runs, hidden_rest_indices, vacant_bars
from output.score_types import NotatedNote, ScoreHeader


def _opening_clefs(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    voices: list[int],
) -> tuple[dict[int, str], set[int]]:
    """one_per_voice: each part's opening clef (A1 marks it as clef_here on
    the first sounding note; the writer consumes it there)."""
    skip_clef: set[int] = set()
    clefs: dict[int, str] = {}
    for v in voices:
        first: int | None = next(
            (i for i, n in enumerate(notes)
             if n.voice == v and not n.is_rest), None,
        )
        clefs[v] = "treble"
        if first is not None and tags[first].clef_here is not None:
            clefs[v] = tags[first].clef_here
            skip_clef.add(first)
    return clefs, skip_clef


def write_lilypond(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    path: Path,
    homes: dict[int, int],
    annotation: Annotation | None = None,
    midi: bool = False,
) -> None:
    """Emit the ``.ly``. Each voice's LilyPond Voice lives on its *homes* staff -- A1's home, as the
    resolver returns it (S1.0 C23), never re-derived from the tags. When *annotation* is given (opt-in, annotation.md S2.1)
    three running channels are written in: the boundary rehearsal marks, the
    per-voice Thematic/Textural span analysis lyrics (the span sink re-homed to
    LilyPond 2026-07-10), and the piece-anchored key/chord bands (S5a). The
    ``.mxl`` stays the clean urtext the operator auditions (S5). *midi* adds a ``\\midi``
    block after the ``\\layout`` block (the score video's input; off for the PDF)."""
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    lines: list[str] = file_preamble(header) + score_lines(
        notes=notes, tags=tags, header=header, config=config, homes=homes, annotation=annotation, midi=midi)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def score_lines(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    homes: dict[int, int],
    annotation: Annotation | None = None,
    midi: bool = False,
    piece: str | None = None,
) -> list[str]:
    """One score's ``\\global`` spine and ``\\score`` block (``write_lilypond``, which puts the file preamble
    before it). *piece* names the movement: a ``\\header { piece = ... }`` inside the score, its heading in a
    book (``engrave_book.write_lilypond_book``)."""
    assert len(notes) == len(tags) and notes, "empty or mismatched stream"
    assert piece is None or '"' not in piece, f"a movement heading may not hold a quote: {piece!r}"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    grand: bool = config.policy == NOTATION_POLICY_GRAND_STAFF
    single: bool = config.policy == NOTATION_POLICY_SINGLE_STAFF
    shared: bool = grand or single  # both put >1 voice on a shared staff (S3.3)
    voices: list[int] = sorted(header.scoring.assignments)
    assert all(v in homes for v in voices), (
        f"voices {[v for v in voices if v not in homes]} have no home staff in {homes}: the resolver homes every "
        f"voice of the stream (staff_assign), and every scored voice is in it (rest_fill)")
    opening_clefs: dict[int, str] = {}
    skip_clef: set[int] = set()
    if config.policy == NOTATION_POLICY_ONE_PER_VOICE:
        opening_clefs, skip_clef = _opening_clefs(notes, tags, voices)
    if single:
        # A solo part's ONE clef rides on its first note (staff_assign): it becomes the staff's
        # clef below, and is skipped inline so the score does not print two clefs at the start.
        skip_clef = {i for i, t in enumerate(tags) if t.clef_here is not None}
    slots: dict[int, int] = (
        shared_voice_slots(notes, tags, sounding_only=single) if shared else {}
    )
    hide_rests: frozenset[int] = (
        hidden_rest_indices(notes, [t.staff_index for t in tags]) if single
        else frozenset()
    )
    music: dict[int, list[str]] = {
        v: voice_music(
            notes=notes, tags=tags,
            indices=[i for i, n in enumerate(notes) if n.voice == v],
            geometry=geometry, home_staff=homes[v], grand_staff=shared,
            skip_clef=skip_clef, slots=slots, hide_rests=hide_rests,
        )
        for v in voices
    }
    mark_tokens: dict[int, str] | None = (
        annotation_ly.mark_tokens(annotation) if annotation is not None else None
    )
    lines: list[str] = global_spine(header, geometry, mark_tokens)
    # The plan-header dashboard (Occasion/Form/Key/scores/provenance) is no longer
    # engraved: it duplicates the .trace verbatim (operator 2026-07-18). The score
    # keeps only the RUNNING analysis -- the tonal/rhetorical marks and the per-voice
    # device/passage spans (subject/answer/stretto/inversion/episode) under the staves.
    lines.extend(["", "\\score {"])
    lines.extend([f'  \\header {{ piece = "{piece}" }}'] if piece is not None else [])
    lines.extend(_score_body(
        config=config, notes=notes, tags=tags, geometry=geometry, music=music,
        homes=homes, voices=voices, opening_clefs=opening_clefs, annotation=annotation,
        runs=body_runs(header.scoring, voices),
    ))
    block: str = layout_block(mark_left=annotation is not None)
    lines.append("  " + block.replace("\n", "\n  "))
    lines.extend(["  " + MIDI_BLOCK] if midi else [])
    lines.append("}")
    return lines


def _score_body(
    *, config: LayoutConfig, notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    geometry: BarGeometry, music: dict[int, list[str]], homes: dict[int, int],
    voices: list[int], opening_clefs: dict[int, str], annotation: Annotation | None,
    runs: list[tuple[str | None, list[int]]],
) -> list[str]:
    """The staff topology inside ``\\score`` (split from write_lilypond, M008): a braced PianoStaff
    (grand_staff), ONE Staff carrying every voice in the clef its register chose (single_staff / solo
    -- the \\voiceOne/\\voiceTwo spans already ride in `music`, no PianoStaff/StaffGroup), or a bracketed
    StaffGroup of one Staff per voice (one_per_voice) -- with the staves of any voice run that
    shares ONE physical body braced into a PianoStaff inside it, so a flute over an obbligato
    harpsichord reads as a flute staff above a braced pair rather than three loose staves
    (#0401)."""
    if config.policy == NOTATION_POLICY_GRAND_STAFF:
        return _grand_body(notes, tags, geometry, music, homes, voices, annotation)
    if config.policy == NOTATION_POLICY_SINGLE_STAFF:
        # The staff's one clef is what the layout read off the part's register (staff_assign):
        # treble for a violin part, bass for a cello line. It was hard-coded treble until
        # 2026-09-18, which put a cello on permanent ledger lines.
        return staff_block("solo", [music[v] for v in voices],
                           marked_clef(tuple(t.clef_here for t in tags)))
    lines: list[str] = ["  \\new StaffGroup <<"]
    for body, run in runs:
        staves: list[str] = []
        for v in run:
            staves.extend(staff_block(f"p{v}", [music[v]], opening_clefs[v]))
        if body is None:
            lines.extend(staves)
            continue
        lines.append("    \\new PianoStaff <<")
        lines.extend(f"  {line}" for line in staves)
        lines.append("    >>")
    lines.append("  >>")
    return lines


def _grand_body(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    geometry: BarGeometry, music: dict[int, list[str]],
    homes: dict[int, int], voices: list[int],
    annotation: Annotation | None,
) -> list[str]:
    """The braced two-staff body: each staff's native voices plus the whole-bar
    filler for bars both voices migrated away from, and -- when annotating -- the
    per-staff analysis Lyrics contexts as siblings of the staves: the voice-anchored
    role spans (S5) and the piece-anchored key/chord bands (S5a)."""
    span_lines: dict[int, list[str]] = (
        annotation_ly.span_lyric_lines(annotation, homes, geometry)
        if annotation is not None else {1: [], 2: []}
    )
    # The journey rides above the treble and the chord grid below the bass, each
    # OUTSIDE its staff's role spans, so the reading order down the system is
    # journey -> music -> chords.
    band_lines: dict[int, list[str]] = (
        annotation_ly.band_lyric_lines(annotation)
        if annotation is not None else {1: [], 2: []}
    )
    # The artefact line names individual NOTES, so it rides nearest the staff -- innermost of
    # the three analysis channels on each side.
    artefact_lines: dict[int, list[str]] = (
        annotation_ly.artefact_lyric_lines(annotation, homes)
        if annotation is not None else {1: [], 2: []}
    )
    vacancies: dict[int, set[int]] = vacant_bars(notes, tags, geometry)
    lines: list[str] = ["  \\new PianoStaff <<"]
    for staff, name, clef in ((NOTATION_STAFF_UPPER, "up", "treble"), (NOTATION_STAFF_LOWER, "down", "bass")):
        blocks: list[list[str]] = [music[v] for v in voices if homes[v] == staff]
        vacant: set[int] = vacancies.get(staff, set())  # absent staff = never blank
        # A staff the tags use but no voice is homed on -- a voice's excursions landing on a staff with no
        # native, which a planned home allows (S1.0 C23) -- still exists: the filler spans the whole piece
        # (spacers, rests on its vacant bars) and carries the staff's clef, so the visitor's change of staff
        # finds it.
        hosted_nowhere: bool = not blocks and staff in vacancies
        filler: list[str] | None = (
            ([f'\\clef "{clef}"'] if hosted_nowhere else []) + filler_tokens(vacant, geometry)
            if vacant or hosted_nowhere else None
        )
        if blocks or filler is not None:
            lines.extend(staff_block(name, blocks, clef, filler))
        # Upper staff lines stack UPWARD from the staff, lower staff lines DOWNWARD, so the
        # nearest-the-staff channel is last above and first below.
        ordered: list[str] = (
            band_lines.get(staff, []) + span_lines.get(staff, []) + artefact_lines.get(staff, [])
            if staff == 1 else
            artefact_lines.get(staff, []) + span_lines.get(staff, []) + band_lines.get(staff, [])
        )
        lines.extend(f"    {line}" for line in ordered)
    lines.append("  >>")
    return lines
