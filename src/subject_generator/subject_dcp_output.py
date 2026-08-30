"""Per-survivor output family for the DCP catalogue (tools/dcp_subject_search.py).

One survivor's files: the audition .mid/.note, the demo .pdf, and the LEAN .yaml
(subject_dcp_entry -- primary material + verdicts; derived tables rebuilt at
instantiation). Split from subject_dcp_run under M008; the sweep orchestration
lives there and calls write_top_n. (The DCP-verdict .stats.txt was retired -- its
capability figures are the manifest row and the `_readme.csv` now.)
"""
import logging
from pathlib import Path

from subject_generator.subject_dcp_entry import CatalogueEntry
from subject_generator.subject_dcp_format import format_entry
from subject_generator.subject_dcp_search import DcpSubjectResult
from midi.subject_writer_midi import write_mid, write_note
from output.subject_demo_pdf import write_demo_pdf

_logger: logging.Logger = logging.getLogger(__name__)

# The two survivor stem prefixes write_top_n emits. Both manifests
# (subject_dcp_frame: "subject_prizes.yaml" / "subject_all.yaml") share SUBJECT_STEM_PREFIX,
# so a run OWNS exactly the files under these two globs -- survivor demos and manifests alike.
PRIZE_STEM_PREFIX: str = "prize"
SUBJECT_STEM_PREFIX: str = "subject"


def clean_output_dir(out: Path) -> None:
    """Delete every file a prior sweep left in *out* -- both stem families and both
    manifests (which share the subject_ prefix). Called once before any write, so the
    directory reflects exactly the current sweep. Without it a SMALLER re-run leaves the
    previous run's higher-index files behind, and the directory misrepresents the result:
    the file count exceeds prize_count and orphaned rows read as current grails."""
    for prefix in (PRIZE_STEM_PREFIX, SUBJECT_STEM_PREFIX):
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
    # A triple's invertibility verdict is the three pairs' profiles + the clean orderings
    # (the combinations), measured on the realised lines -- one source with the demo.
    triple_inv: list[tuple[str, list[int], dict[int, int]]] | None = None
    triple_orders: list[str] | None = None
    if pair.cs2_degrees is not None:
        from midi.triple_demo import PAIR_NAMES, order_label, triple_capabilities
        caps = triple_capabilities(pair=pair, key=pair.home_key, metre=tuple(pair.metre))
        triple_inv = [(PAIR_NAMES[k], list(v.distances), dict(v.shift_by_distance))
                      for k, v in caps.profiles.items()]
        triple_orders = [order_label(o) for o in caps.clean_orders]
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
        cs2_degrees=list(pair.cs2_degrees) if pair.cs2_degrees is not None else None,
        cs2_durations=list(pair.cs2_durations) if pair.cs2_durations is not None else None,
        cs2_pitch_levels=(
            list(pair.cs2_pitch_levels) if pair.cs2_pitch_levels is not None else None),
        cs2_alteration=(
            list(pair.cs2_alteration) if pair.cs2_alteration is not None else None),
        triple_invertibility=triple_inv,
        triple_clean_orders=triple_orders,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_entry(entry), encoding="ascii")


def _write_survivor(
    *, result: DcpSubjectResult, stem: str, out: Path, tempo: int,
) -> None:
    """One survivor's catalogue output: the demonstration .mid/.note and .pdf (the
    default subject renderer, subject_demo) and the LEAN catalogue .yaml (primary
    material + verdicts; the derived tables rebuilt at instantiation). The DCP
    capability verdict now lives in the manifest row and the `_readme.csv`; the
    former per-subject .stats.txt was redundant and was retired."""
    write_mid(pair=result.pair, brief=result.brief,
              path=out / f"{stem}.mid", tempo_bpm=tempo)
    write_note(pair=result.pair, brief=result.brief, path=out / f"{stem}.note")
    # The engraved demonstration score; best-effort (skipped, .ly kept, if LilyPond is
    # absent) so a headless batch never fails for want of the engraver. The demo engraver
    # (output.subject_demo_pdf -> build_demo, rest_fill voices=(0,1)) is 2-voice; a triple
    # (design S8) renders its .mid/.note/.yaml but skips the .pdf until the engraver is
    # n-voice (a follow-up) -- mirroring subject_dcp_render.render_survivor.
    if result.pair.cs2_degrees is None:
        write_demo_pdf(pair=result.pair, brief=result.brief,
                       pdf_path=out / f"{stem}.pdf", stem=stem)
    else:
        _logger.warning("triple row %s: skipping .pdf (the demo engraver is 2-voice)", stem)
    write_entry(result=result, path=out / f"{stem}.yaml")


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
        prefix: str = PRIZE_STEM_PREFIX if result.is_prize else SUBJECT_STEM_PREFIX
        stem: str = f"{prefix}_{result.pair.home_key}_{result.seed}_{i:02d}"
        _write_survivor(result=result, stem=stem, out=out, tempo=tempo)
        stems.append(stem)
    return stems
