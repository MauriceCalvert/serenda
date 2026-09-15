"""Search-manifest YAML for the DCP subject sweep (tools/dcp_subject_search.py).

One file summarising the whole sweep: the criteria, the capability tallies and
the ranked survivors, each labelled with which of the octave/tenth/twelfth it
is invertible at and its viable stretto offsets (offset, overlap fraction,
quality). Hand-emitted lines in the compact style of subject_writer_yaml;
ASCII, LF. The per-subject .mid/.note/.pdf/.yaml alongside are written
by the subject_writer family -- this manifest is the sweep-level index and the
durable record (a killed run keeps every survivor found so far), and it is a
LOSSLESS render source: every row carries the realisable lines, the harmonic
skeleton and the header sweep frame, so tools/dcp_render_entry.py rebuilds the
full demo family (.mid/.note/.pdf/.yaml) from any row without re-solving (the
gap that made rendering a killed run's prizes an hour of deterministic
re-solves, 2026-08-18).
"""
from pathlib import Path

from subject_generator.subject_dcp_frame import frame_invertible
from subject_generator.subject_dcp_provenance import emit_subject_source
from subject_generator.subject_dcp_report_survivor import emit_survivor
from subject_generator.subject_dcp_search import DcpSubjectResult

# The header's criterion and row-order comments, one pair per frame kind: an INVERTIBLE frame, and a LINE
# frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6).
_CRITERION_INVERTIBLE: str = (
    "# Criterion (OR): a subject is kept if it is invertible in double\n"
    "#   counterpoint at AT LEAST ONE of the octave (8), tenth (10) or\n"
    "#   twelfth (12) -- 'invertible_at' lists which, by interval name\n"
    "#   (8/10/12). Certified on the realised derivative combinations\n"
    "#   (subject_dcp_certify), not the mod-7 proxy. Stretto offsets are\n"
    "#   viable per subject_stretto (quality >= 0.6, overlap >= 50%). Each row\n"
    "#   carries BOTH 'stretto_offsets' (vs a delayed copy of itself) and\n"
    "#   'inversion_stretto_offsets' (the MIRROR stretto: vs its melodic inversion).")
_CRITERION_LINE: str = (
    "# Criterion (LINE frame, invertible: false): a subject is kept with a\n"
    "#   countersubject chosen for its line that inverts at the\n"
    "#   OCTAVE (the exposition sounds it above the answer); 'invertible_at' lists\n"
    "#   every distance it certifies, by interval name (8/10/12), on the realised\n"
    "#   derivative combinations. Stretto offsets are viable per subject_stretto\n"
    "#   (quality >= 0.6, overlap >= 50%). Each row carries BOTH 'stretto_offsets'\n"
    "#   (vs a delayed copy of itself) and 'inversion_stretto_offsets' (the MIRROR\n"
    "#   stretto: vs its melodic inversion).")
_ORDER_INVERTIBLE: str = (
    "# Rows group by intricacy RUNG -- grail (10th & 12th invertible AND strettable vs\n"
    "#   BOTH self and inversion), tour_de_force, rich, ordinary -- and inside a rung\n"
    "#   alternate over the subject's HEAD CLASS at the Bach class shares, so the listed\n"
    "#   top keeps the class mix; inside a class they alternate over NOTE COUNT at the\n"
    "#   survivors' own shares, so it keeps the composed density; within one count, JOINT\n"
    "#   stretto quality (the weaker of the two richnesses), then capability, CS life and\n"
    "#   stretto order the rows.\n"
    "# 'subject_source' names the composer that built the rows (product joint|complex).\n"
    "# 'prize_count' = GRAIL stratum = tenth AND twelfth AND self-stretto AND "
    "mirror-stretto (octave is a measured capability, not a requirement).")
_ORDER_LINE: str = (
    "# Rows: ONE countersubject per subject, the first drawn (a line frame's countersubject is\n"
    "#   chosen by the composer that constructs it, never by the rank). No rung: rows\n"
    "#   alternate over the subject's HEAD CLASS at the Bach\n"
    "#   class shares, inside a class over NOTE COUNT at the survivors' own shares, and\n"
    "#   within one count keep sweep order (seed, mode, opening degree).\n"
    "# 'subject_source' names the composer that built the rows (product joint|complex).\n"
    "# 'prize_count' = GRAIL stratum = tenth AND twelfth AND self-stretto AND "
    "mirror-stretto, measured on a line frame and never selected for.")


def _count_at(results: list[DcpSubjectResult], distance: int) -> int:
    return sum(
        1 for r in results if distance in r.certification.certified_distances
    )


def _emit_header(
    *, lines: list[str], results: list[DcpSubjectResult],
    completed_units: list[tuple[str, int, int]],
    failed_units: list[tuple[str, int, int]],
    pairs_collected: int, listed: int,
    skeletons_enumerated: int | None,
    frame: dict | None,
    subject_source: dict[str, str],
) -> None:
    """Criteria comment, the subject-source stamp, plus the capability tallies over ALL survivors. The
    criterion and the row order are stated for the frame the rows belong to: invertible, or a LINE frame
    (`invertible: false`, sg_engaging_subjects_solution.md 4.6)."""
    _w = lines.append
    invertible: bool = frame_invertible(frame) if frame is not None else True
    _w("# DCP subject search manifest -- generated by tools/dcp_subject_search.py\n"
       "# Rows are RENDERABLE (pitch levels + alterations + the frame header):\n"
       "#   tools/dcp_render_entry.py renders any row to .mid/.note, no re-solve.")
    _w(_CRITERION_INVERTIBLE if invertible else _CRITERION_LINE)
    _w("# 'inversion_shifts' gives, per certified distance, the diatonic shift\n"
       "#   (distance + minimal whole octaves) to transpose the CS above the\n"
       "#   subject for a genuine exchange -- the concrete deployment transform;\n"
       "#   a whole octave (7 steps) may be added freely to re-seat for register.")
    _w(_ORDER_INVERTIBLE if invertible else _ORDER_LINE)
    if frame is not None:
        # voice_count keys the frame folder (subject_dcp_frame.frame_dirname): a 3-voice
        # sinfonia manifest (design S8) promotes into its own `_3v` subfolder, and a line
        # frame into its `_line` one. Emitted so the promoter/reader recover both; a 2-voice
        # invertible sweep records the defaults explicitly.
        _w(f"frame: {{metre: {list(frame['metre'])}, bars: {frame['bars']}, "
           f"harmonic_rhythm: {frame['harmonic_rhythm']}, "
           f"voice_count: {frame.get('voice_count', 2)}, invertible: {str(invertible).lower()}}}")
    emit_subject_source(lines=lines, source=subject_source)
    if skeletons_enumerated is not None:
        _w(f"skeletons_enumerated: {skeletons_enumerated}")
    # The units actually SEARCHED (completed), each once as [mode, opening_degree, seed], and
    # any that CRASHED -- both sorted so the header is byte-identical however the process pool
    # completed them (A005). This replaces the former `searched_seeds`, which wrote the PLANNED
    # seed list: it repeated every seed once per (mode, opening_degree) and named units that a
    # killed or crashed run never reached. `failed_units` is [] on a clean run; a non-empty list
    # means the run exited non-zero (subject_dcp_run/_layered), so the manifest is partial.
    _w(f"searched_units: {[list(u) for u in sorted(completed_units)]}")
    _w(f"failed_units: {[list(u) for u in sorted(failed_units)]}")
    _w(f"pairs_collected: {pairs_collected}")
    _w(f"invertible_subjects: {len(results)}")
    _w(f"invertible_octave: {_count_at(results, 7)}")
    _w(f"invertible_tenth: {_count_at(results, 9)}")
    _w(f"invertible_twelfth: {_count_at(results, 11)}")
    _w(f"invertible_all_three: "
       f"{sum(1 for r in results if len(r.certification.certified_distances) == 3)}")
    _w(f"with_stretto: {sum(1 for r in results if r.stretto_offsets)}")
    _w(f"with_inversion_stretto: {sum(1 for r in results if r.inversion_stretto_offsets)}")
    _w(f"prize_count: {sum(1 for r in results if r.is_prize)}")
    _w(f"listed_in_manifest: {listed}")


def _emit_prizes(
    *, lines: list[str], results: list[DcpSubjectResult], stems: list[str],
) -> None:
    """The PRIZE span: every {tenth & twelfth} (10 & 12) AND stretto survivor,
    listed in full at the top of the manifest so the rarest finds are never buried
    below the ranked body (they also appear, ranked, in `subjects:`). The octave is
    NOT required (settled 2026-08-19): the tenth and twelfth are the valuable, voice-
    generating invertibilities; a pair that also inverts at the octave is not
    disqualified, merely not required to."""
    _w = lines.append
    prizes: list[tuple[DcpSubjectResult, str]] = [
        (r, s) for r, s in zip(results, stems) if r.is_prize
    ]
    if not prizes:
        _w("prizes: []  # GRAIL: 10th & 12th AND self- AND mirror-stretto -- none found")
        return
    _w("prizes:  # GRAIL: 10th & 12th invertible AND strettable vs self AND inversion "
       "-- the rarest; head classes then note counts alternated, joint quality within a count; "
       "always rendered")
    for result, stem in prizes:
        emit_survivor(lines=lines, result=result, stem=stem)


def write_dcp_manifest(
    *,
    results: list[DcpSubjectResult],
    stems: list[str],
    completed_units: list[tuple[str, int, int]],
    pairs_collected: int,
    path: Path,
    subject_source: dict[str, str],
    failed_units: list[tuple[str, int, int]] = (),
    skeletons_enumerated: int | None = None,
    list_limit: int = 0,
    frame: dict | None = None,
    include_prizes: bool = True,
) -> None:
    """Write the sweep manifest. *results* are the ranked survivors and
    *stems* the parallel file stems ("" for one beyond the write cap). Under
    the OR criterion octave-only survivors are plentiful, so *list_limit*
    (0 = all) caps how many ranked entries are written out in full; the
    capability tallies always cover every survivor. *frame* is the sweep's
    {metre, bars, harmonic_rhythm} -- recorded so a row can be rendered/rebuilt
    from the manifest alone (the render tool refuses a frame-less manifest).
    *completed_units* / *failed_units* are the (mode, opening_degree, seed) units that
    were searched vs crashed -- recorded in the header (sorted) as the TRUTHFUL record
    of what the run reached, replacing the former planned seed list.
    *subject_source* is the stamp naming the composer that built the rows
    (subject_dcp_provenance) -- required, so no sweep writes an unstamped manifest.
    *include_prizes* (default True) emits the full prize span above `subjects:` -- the
    curated subject_prizes.yaml the sweep writes needs it; passing False writes only the
    `subjects:` span (for a caller whose subjects span already carries every prize)."""
    assert len(results) == len(stems), (
        f"results ({len(results)}) and stems ({len(stems)}) must be parallel; "
        f"pass one stem per survivor (empty string for unwritten ones)"
    )
    listed: int = len(results) if list_limit <= 0 else min(list_limit, len(results))
    lines: list[str] = []
    _emit_header(
        lines=lines, results=results,
        completed_units=list(completed_units), failed_units=list(failed_units),
        pairs_collected=pairs_collected, listed=listed,
        skeletons_enumerated=skeletons_enumerated, frame=frame,
        subject_source=subject_source,
    )
    if include_prizes:
        _emit_prizes(lines=lines, results=results, stems=stems)
    lines.append("subjects: []" if not results else "subjects:")
    for result, stem in list(zip(results, stems))[:listed]:
        emit_survivor(lines=lines, result=result, stem=stem)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")
