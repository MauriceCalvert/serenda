# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Render a DCP manifest row to audition files WITHOUT re-solving.

The manifest is the sweep's durable record; since it carries the realisable lines
(degrees + pitch levels + alterations + head length), the harmonic skeleton and the
sweep frame, any row -- including one from a killed or in-flight run -- reconstructs
its GeneratedSubjectPair (and, when the row carries the skeleton, the whole
DcpSubjectResult) directly and rebuilds the full demo family (.mid/.note/.pdf/.yaml)
through the standard writers. Before these fields existed, rendering one row meant
deterministically re-solving its whole unit (~200 optimisation solves); a manifest
predating the realisable lines is REFUSED with the fix named, never guessed at
(degrees wrap mod 7, so a contour cannot be recovered from them). A manifest that
predates the skeleton field only (older, but with the realisable lines) still renders
.mid/.note/.pdf; the .yaml is skipped with a warning, since it cannot be rebuilt
losslessly without the real solved skeleton.

The heavy imports (subject_dcp_search / _output, which drag the solver) are function-
scoped: subject_source_dcp imports THIS module for pair_from_survivor on the compose
path and must not pull the solver in transitively.
"""

import dataclasses
import logging
from fractions import Fraction
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.answer import derive_answer_type, generate_answer
from counterpoint.answer_transposition import answer_alterations
from counterpoint.pair_export import subject_zones

from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_frame import frame_invertible
from midi.subject_writer_midi import write_mid, write_note

_logger: logging.Logger = logging.getLogger(__name__)

_REQUIRED: tuple[str, ...] = (
    "seed", "home_mode", "subject_degrees", "subject_durations",
    "subject_pitch_levels", "cs_degrees", "cs_durations", "cs_pitch_levels",
    "kopfmotiv_notes",
)


def pair_from_survivor(
    row: dict, frame: dict,
) -> tuple[GeneratedSubjectPair, ResolvedBrief]:
    """A survivor's manifest row + the manifest's frame header, back to the pair and
    the genre-free brief the sweep rendered with."""
    missing: list[str] = [k for k in _REQUIRED if k not in row]
    assert not missing, (
        f"manifest row (seed {row.get('seed')}) lacks {missing}: the manifest "
        f"predates the realisable-row fields. Re-run the sweep, or reproduce the "
        f"unit deterministically to render this row."
    )
    assert frame and all(k in frame for k in ("metre", "bars", "harmonic_rhythm")), (
        "manifest carries no `frame:` header (metre/bars/harmonic_rhythm), so the "
        "sweep context cannot be rebuilt -- re-run the sweep with the current writer"
    )
    subj_deg: list[int] = [int(d) for d in row["subject_degrees"]]
    subj_dur: list[Fraction] = [Fraction(s) for s in row["subject_durations"]]
    subj_pl: list[int] = [int(p) for p in row["subject_pitch_levels"]]
    # The opening degree IS the subject's first degree (a subject opens on its unit's swept
    # degree); thread it into the rebuilt brief so brief.opening_degree matches the drawn
    # subject (the .yaml regeneration reads it) rather than the sweep default.
    opening: int = 5 if subj_deg[0] == 5 else 1
    # The subject is keyless -- the row records its MODE; build_search_brief spells that
    # mode in its accidental-free canonical key (C major / A minor) for rendering the demo.
    brief: ResolvedBrief = build_search_brief(
        mode=str(row["home_mode"]),
        seed=int(row["seed"]), length_bars=int(frame["bars"]),
        metre=tuple(frame["metre"]), harmonic_rhythm=str(frame["harmonic_rhythm"]),
        opening_degree=opening,
        # A line frame's rows re-gate and re-rank as a line frame (sg_engaging_subjects_solution.md 4.6).
        invertible=frame_invertible(frame),
    )
    home_key: str = brief.home_key
    # The answer type is DERIVED from the subject on the compose path (tonal when the head holds a
    # structural degree 5, counterpoint.answer.tonal_notes; else real). The HEAD is the row's kopfmotiv -- the SAME head
    # pair_export used, so the rendered answer matches the certified one (stage D).
    head_len: int = int(row["kopfmotiv_notes"])
    answer_type: str = derive_answer_type(
        subject_degrees=subj_deg, subject_pitch_levels=subj_pl, head_len=head_len)
    answer_deg, answer_dur = generate_answer(
        subject_degrees=subj_deg, subject_durations=subj_dur,
        subject_pitch_levels=subj_pl, answer_type=answer_type, head_len=head_len,
    )
    # DCP counterpoint certifications (absent on a pre-certification manifest -> empty).
    invertible_at: tuple[int, ...] = tuple(int(d) for d in (row.get("invertible_at") or []))
    inversion_shifts: tuple[tuple[int, int], ...] = tuple(
        (int(s["distance"]), int(s["diatonic_shift"]))
        for s in (row.get("inversion_shifts") or [])
    )
    assert {d for d, _ in inversion_shifts} == set(invertible_at), (
        f"manifest row (seed {row.get('seed')}) certifies invertible_at "
        f"{sorted(invertible_at)} but its inversion_shifts cover distances "
        f"{sorted(d for d, _ in inversion_shifts)} -- every certified distance needs "
        f"its diatonic exchange shift. Re-mine and re-promote the frame."
    )
    stretto_offsets: tuple[tuple[Fraction, float, float], ...] = tuple(
        (Fraction(so["offset"]), float(so["overlap"]), float(so["quality"]))
        for so in (row.get("stretto_offsets") or [])
    )
    # The mirror stretto (subject vs its own melodic inversion) -- verbatim parallel to the
    # direct stretto above; the grail manifest rows carry the same (offset, overlap, quality)
    # triple. Empty when the row certifies no mirror stretto (duetto_genre.md Device A).
    inversion_stretto_offsets: tuple[tuple[Fraction, float, float], ...] = tuple(
        (Fraction(so["offset"]), float(so["overlap"]), float(so["quality"]))
        for so in (row.get("inversion_stretto_offsets") or [])
    )
    # CS2 (the third invertible line, design S8) is present only on a triple row; a
    # 2-voice row has no cs2_* keys and the fields stay None (byte-identical to before).
    has_cs2: bool = row.get("cs2_degrees") is not None
    cs2_deg: list[int] | None = [int(d) for d in row["cs2_degrees"]] if has_cs2 else None
    cs2_dur: list[Fraction] | None = (
        [Fraction(s) for s in row["cs2_durations"]] if has_cs2 else None)
    cs2_pl: list[int] | None = [int(p) for p in row["cs2_pitch_levels"]] if has_cs2 else None
    # A composed (complex-product) row carries its subject's construction recipe; a row of a frame the
    # retired joint solve built has none.
    gesture: object = row.get("gesture")
    assert gesture is None or isinstance(gesture, str), (
        f"manifest row (seed {row.get('seed')}) gesture must be a string, got {gesture!r}")
    pair = GeneratedSubjectPair(
        subject_degrees=subj_deg, subject_durations=subj_dur,
        answer_degrees=answer_deg, answer_durations=answer_dur, answer_type=answer_type,
        cs1_degrees=[int(d) for d in row["cs_degrees"]],
        cs1_durations=[Fraction(s) for s in row["cs_durations"]],
        cs2_degrees=cs2_deg, cs2_durations=cs2_dur,
        subject_pitch_levels=subj_pl,
        cs1_pitch_levels=[int(p) for p in row["cs_pitch_levels"]],
        cs2_pitch_levels=cs2_pl,
        # The composer's own split when the row carries it, the proportional heuristic when
        # it does not -- a manifest written before `fortspinnung_notes` existed renders
        # byte-for-byte as it did (#0496).
        zones=subject_zones(len(subj_deg), head_notes=int(row["kopfmotiv_notes"]),
                            spin_notes=(int(row["fortspinnung_notes"])
                                        if "fortspinnung_notes" in row else None)),
        home_key=home_key, metre=tuple(frame["metre"]), gesture=gesture,
        cs1_transform="counterpoint_solver",
        cs2_transform="counterpoint_solver" if has_cs2 else None,
        subject_alteration=row.get("subject_alteration"),
        # The answer sounds an EXACT transposition of the subject (#0436), its accidentals included.
        answer_alteration=answer_alterations(
            subject_degrees=subj_deg, subject_pitch_levels=subj_pl,
            subject_alteration=row.get("subject_alteration"), answer_type=answer_type,
            head_len=head_len, key=home_key),
        cs1_alteration=row.get("cs_alteration"),
        cs2_alteration=row.get("cs2_alteration") if has_cs2 else None,
        invertible_at=invertible_at,
        inversion_shifts=inversion_shifts,
        stretto_offsets=stretto_offsets,
        inversion_stretto_offsets=inversion_stretto_offsets,
    )
    # The second-entry verdict (stage D) is RECOMPUTED from the concrete pitches, never read off
    # the row's `answer_clean` stamp. It is a pure function of the row, and the stamp is a cache
    # that goes stale the moment the answer transform moves: the 2026-09-21 flattening clause
    # (#0510) changed the answer of 163 committed rows, and 8 of them are stamped clean while
    # their transported countersubject now carries a hard fault against the answer they actually
    # sound. One truthful path, 1.8 ms a row, and no frame owes a re-sweep for it.
    # Lazy import: counterpoint.certify reaches the piece checker, and this module is a leaf.
    from counterpoint.certify import answer_profile
    return dataclasses.replace(pair, answer_clean=answer_profile(pair)), brief


def result_from_survivor(*, row: dict, frame: dict):
    """A survivor's manifest row + frame header back to the DcpSubjectResult the
    catalogue writer (subject_dcp_output.write_entry) consumes, so the lean .yaml
    regenerates from the manifest ALONE -- losslessly, since the row now carries the
    harmonic skeleton, the two stretto richnesses and the head interest. The stretto
    OffsetResults keep only (offset, quality): the consonant/total counts and the
    dissonance cost are solve-time detail no output file reads, and the sweep records
    only VIABLE offsets, so `viable` is True by construction.

    Heavy imports are function-scoped (see the module docstring)."""
    from subject_generator.subject_dcp_search import DcpSubjectResult
    from subject_generator.subject_dcp_certify import DcpCertification
    from subject_generator.subject_dcp_stretto import OffsetResult
    assert "harmonic_skeleton" in row, (
        f"manifest row (seed {row.get('seed')}) lacks harmonic_skeleton: the manifest "
        f"predates the lossless-render fields, so the .yaml's real solved skeleton "
        f"cannot be recovered. Re-run the sweep, or read the committed per-subject "
        f".yaml directly."
    )
    pair, brief = pair_from_survivor(row=row, frame=frame)

    def _offsets(key: str) -> tuple[OffsetResult, ...]:
        return tuple(
            OffsetResult(
                offset=Fraction(str(o["offset"])), viable=True,
                consonant_count=0, total_count=0, dissonance_cost=0,
                quality=Fraction(str(o["quality"])),
            )
            for o in (row.get(key) or [])
        )

    return DcpSubjectResult(
        pair=pair, brief=brief, seed=int(row["seed"]),
        certification=DcpCertification.from_pair(pair),
        stretto_offsets=_offsets("stretto_offsets"),
        richness=float(row.get("stretto_richness", 0.0)),
        inversion_stretto_offsets=_offsets("inversion_stretto_offsets"),
        inversion_richness=float(row.get("inversion_richness", 0.0)),
        cs_dovetail=int(row.get("cs_dovetail", 0)),
        cs_rhythm_changes=int(row.get("cs_rhythm_changes", 0)),
        cs2_dovetail=int(row.get("cs2_dovetail", 0)),
        cs2_rhythm_changes=int(row.get("cs2_rhythm_changes", 0)),
        skeleton=tuple(row["harmonic_skeleton"]),
    )


def render_survivor(
    *, row: dict, frame: dict, out_dir: Path, stem: str, tempo: int,
) -> list[Path]:
    """Write the row's demo family (.mid / .note / .pdf / .yaml) under *out_dir*;
    return the paths written. The .pdf is omitted when LilyPond is absent
    (best-effort); the .yaml -- the same lean CatalogueEntry the sweep writes -- is
    omitted (with a warning) only for a legacy row that predates the harmonic_skeleton
    field, which cannot be rebuilt losslessly."""
    from output.subject_demo_musicxml import write_demo_musicxml
    from output.subject_demo_pdf import write_demo_pdf
    from subject_generator.subject_dcp_output import write_entry
    has_skeleton: bool = "harmonic_skeleton" in row
    if has_skeleton:
        result = result_from_survivor(row=row, frame=frame)
        pair, brief = result.pair, result.brief
    else:
        pair, brief = pair_from_survivor(row=row, frame=frame)
        _logger.warning(
            "row seed %s predates harmonic_skeleton: rendering .mid/.note/.pdf but "
            "skipping the .yaml (re-run the sweep for a lossless manifest)",
            row.get("seed"),
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    mid: Path = out_dir / f"{stem}.mid"
    note: Path = out_dir / f"{stem}.note"
    write_mid(pair=pair, brief=brief, path=mid, tempo_bpm=tempo)
    write_note(pair=pair, brief=brief, path=note)
    # The demo engraver (output.subject_demo_pdf) is 2-voice; a triple (design S8) renders
    # its .mid/.note/.yaml but skips the .pdf until the engraver is n-voice (a follow-up).
    if pair.cs2_degrees is None:
        pdf: Path | None = write_demo_pdf(
            pair=pair, brief=brief, pdf_path=out_dir / f"{stem}.pdf", stem=stem)
    else:
        pdf = None
        _logger.warning("triple row %s: skipping .pdf (the demo engraver is 2-voice)", stem)
    xml: Path = write_demo_musicxml(
        pair=pair, brief=brief, path=out_dir / f"{stem}.musicxml", stem=stem,
        harmony=tuple(row.get("harmonic_skeleton") or ()), faults=row.get("faults"))
    written: list[Path] = [mid, note, xml] + ([pdf] if pdf is not None else [])
    if has_skeleton:
        yaml_path: Path = out_dir / f"{stem}.yaml"
        write_entry(result=result, path=yaml_path)
        written.append(yaml_path)
    return written
