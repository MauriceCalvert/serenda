"""Per-survivor output family for the DCP catalogue (tools/dcp_subject_search.py).

One survivor's files: the audition .mid/.note, the LEAN .yaml (subject_dcp_entry
-- primary material + verdicts; derived tables rebuilt at instantiation), and the
DCP-verdict .stats.txt. Split from subject_dcp_run under M008; the sweep
orchestration lives there and calls write_top_n.
"""
from pathlib import Path

from subject_generator.subject_dcp_entry import CatalogueEntry, format_entry
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stats import prepend_dcp_summary
from midi.subject_writer_midi import write_mid, write_note
from output.subject_demo_pdf import write_demo_pdf

# The two survivor stem prefixes write_top_n emits. The manifest
# (subject_dcp_frame.MANIFEST_NAME, "dcp_subjects.yaml") shares DCP_STEM_PREFIX, so a run
# OWNS exactly the files under these two globs -- survivor demos and the manifest alike.
PRIZE_STEM_PREFIX: str = "prize"
DCP_STEM_PREFIX: str = "dcp"


def clean_output_dir(out: Path) -> None:
    """Delete every file a prior sweep left in *out* -- both stem families and the
    manifest (which shares the dcp_ prefix). Called once before any write, so the
    directory reflects exactly the current sweep. Without it a SMALLER re-run leaves the
    previous run's higher-index files behind, and the directory misrepresents the result:
    the file count exceeds prize_count and orphaned rows read as current grails."""
    for prefix in (PRIZE_STEM_PREFIX, DCP_STEM_PREFIX):
        for path in out.glob(f"{prefix}_*"):
            if path.is_file():
                path.unlink()


def write_entry(*, result: DcpSubjectResult, path: Path) -> None:
    """Build a CatalogueEntry from a DcpSubjectResult and write the lean file.
    The mirror (inversion) stretto is READ off the result -- the sweep measures it
    once for the grail gate and rank (subject_dcp_search.evaluate_pair), so the lean
    entry and the manifest report the identical offsets. The harmonic skeleton is the
    REAL one the unit solved over (result.skeleton), never a per-bar heuristic."""
    pair = result.pair
    brief = result.brief
    cert = result.certification
    inv_stretto = result.inversion_stretto_offsets
    entry = CatalogueEntry(
        metre=pair.metre, bars=brief.subject_length_bars,
        harmonic_rhythm=brief.harmonic_rhythm, mode=brief.mode,
        home_key=pair.home_key, seed=result.seed,
        opening_degree=brief.opening_degree,
        subject_degrees=list(pair.subject_degrees),
        subject_durations=list(pair.subject_durations),
        subject_pitch_levels=list(pair.subject_pitch_levels),
        cs_degrees=list(pair.cs1_degrees),
        cs_durations=list(pair.cs1_durations),
        cs_pitch_levels=list(pair.cs1_pitch_levels),
        subject_alteration=pair.subject_alteration,
        cs_alteration=pair.cs1_alteration,
        kopfmotiv_notes=pair.zones.kopfmotiv_end,
        cs_rhythm_changes=result.cs_rhythm_changes,
        cs_dovetail=result.cs_dovetail,
        harmonic_skeleton=list(result.skeleton),
        certified_distances=cert.certified_distances,
        shift_by_distance={d: cert.shift_at(d) for d in cert.certified_distances},
        stretto_offsets=[
            (str(o.offset), float(o.quality))
            for o in sorted(result.stretto_offsets, key=lambda x: x.offset)
        ],
        inversion_stretto_offsets=[
            (str(o.offset), float(o.quality))
            for o in sorted(inv_stretto, key=lambda x: x.offset)
        ],
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_entry(entry), encoding="ascii")


def _write_survivor(
    *, result: DcpSubjectResult, stem: str, out: Path, tempo: int,
) -> None:
    """One survivor's catalogue output: the demonstration .mid/.note and .pdf (the
    default subject renderer, subject_demo), the LEAN catalogue .yaml (primary material
    + verdicts; the derived tables rebuilt at instantiation), and the DCP verdict
    .stats.txt."""
    write_mid(pair=result.pair, brief=result.brief,
              path=out / f"{stem}.mid", tempo_bpm=tempo)
    write_note(pair=result.pair, brief=result.brief, path=out / f"{stem}.note")
    # The engraved demonstration score; best-effort (skipped, .ly kept, if LilyPond is
    # absent) so a headless batch never fails for want of the engraver.
    write_demo_pdf(pair=result.pair, brief=result.brief,
                   pdf_path=out / f"{stem}.pdf", stem=stem)
    write_entry(result=result, path=out / f"{stem}.yaml")
    # The .stats.txt is the human DCP verdict alone (octave/tenth/twelfth + the
    # exchange shifts + valid strettos); prepend_dcp_summary writes it standalone
    # when there is no prior file.
    prepend_dcp_summary(result=result, stats_path=out / f"{stem}.stats.txt")


def write_top_n(
    *, ranked: list[DcpSubjectResult], n: int, out: Path, tempo: int,
) -> list[str]:
    """Write demo files for the top-*n* ranked survivors PLUS every prize
    ({tenth & twelfth} AND stretto) regardless of rank -- the rarest find is never
    left unrendered. Return the stem per survivor ("" for those neither in the top-n
    nor a prize). Prizes get a `prize_` stem so their files stand out."""
    stems: list[str] = []
    for i, result in enumerate(ranked):
        if i >= n and not result.is_prize:
            stems.append("")
            continue
        prefix: str = PRIZE_STEM_PREFIX if result.is_prize else DCP_STEM_PREFIX
        stem: str = f"{prefix}_{result.pair.home_key}_{result.seed}_{i:02d}"
        _write_survivor(result=result, stem=stem, out=out, tempo=tempo)
        stems.append(stem)
    return stems
