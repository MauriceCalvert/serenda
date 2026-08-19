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


def write_entry(*, result: DcpSubjectResult, path: Path) -> None:
    """Build a CatalogueEntry from a DcpSubjectResult and write the lean file.
    The inversion-stretto offsets are (re)derived here -- cheap, and not worth
    persisting on the result. The harmonic skeleton is the REAL one the unit solved
    over (result.skeleton), never the writer's per-bar heuristic annotation."""
    from subject_generator.subject_dcp_stretto_offsets import viable_inversion_stretto_offsets
    from theory.harmony import melodic_inversion
    pair = result.pair
    brief = result.brief
    cert = result.certification
    inv_degrees, _ = melodic_inversion(
        degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
        opening_degree=pair.subject_degrees[0],
    )
    inv_stretto = viable_inversion_stretto_offsets(
        subject_degrees=pair.subject_degrees,
        subject_durations=list(pair.subject_durations),
        inversion_degrees=inv_degrees, metre=pair.metre, key=pair.home_key,
    )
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
    """One survivor's catalogue output: audition .mid/.note, the LEAN catalogue
    .yaml (primary material + verdicts; the derived cell/chaining/vertical tables
    are rebuilt at instantiation, not stored), and the DCP verdict .stats.txt."""
    write_mid(pair=result.pair, brief=result.brief,
              path=out / f"{stem}.mid", tempo_bpm=tempo)
    write_note(pair=result.pair, brief=result.brief, path=out / f"{stem}.note")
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
        prefix: str = "prize" if result.is_prize else "dcp"
        stem: str = f"{prefix}_{result.pair.home_key}_{result.seed}_{i:02d}"
        _write_survivor(result=result, stem=stem, out=out, tempo=tempo)
        stems.append(stem)
    return stems
