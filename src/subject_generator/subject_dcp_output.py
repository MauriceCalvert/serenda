"""Per-survivor output family for the DCP catalogue (tools/dcp/dcp_subject_search.py).

One survivor's files: the audition .mid/.note, the demo .pdf, and the LEAN .yaml
(subject_dcp_entry -- primary material + verdicts; derived tables rebuilt at
instantiation). Split from subject_dcp_run under M008; the sweep orchestration
lives there and calls write_top_n. (The DCP-verdict .stats.txt was retired -- its
capability figures are the manifest row and the `_readme.csv` now.)
"""
import logging
from collections.abc import Sequence
from pathlib import Path

from subject_generator.subject_dcp_entry import CatalogueEntry
from subject_generator.subject_dcp_format import format_entry
from subject_generator.subject_dcp_search import DcpSubjectResult
from midi.subject_writer_midi import write_mid, write_note
from output.subject_demo_musicxml import write_demo_musicxml
from output.subject_demo_pdf import write_demo_pdf

_logger: logging.Logger = logging.getLogger(__name__)

# The two survivor stem prefixes write_top_n emits. The curated manifest
# (subject_dcp_frame: "subject_prizes.yaml") shares SUBJECT_STEM_PREFIX,
# so a run OWNS exactly the files under these two globs -- survivor demos and manifest alike.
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
        fortspinnung_notes=pair.zones.fortspinnung_end,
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
    # The annotated score a musician reads: every line named, the subject described on top.
    # Unlike the PDF it engraves a triple too.
    write_demo_musicxml(pair=result.pair, brief=result.brief, path=out / f"{stem}.musicxml",
                        stem=stem, harmony=result.skeleton)
    write_entry(result=result, path=out / f"{stem}.yaml")


def survivor_stem(*, result: DcpSubjectResult, rank: int) -> str:
    """A ranked survivor's NAME: `prize_`/`subject_` + its canonical key + seed + rank. A pure
    function of the survivor and its rank, so every row of a manifest is named whether or not its
    demo is rendered, the finalizer re-derives the same name from the manifest alone, and a piece
    can say which library subject it played (operator ruling 2026-09-15)."""
    prefix: str = PRIZE_STEM_PREFIX if result.is_prize else SUBJECT_STEM_PREFIX
    return f"{prefix}_{result.pair.home_key}_{result.seed}_{rank:02d}"


def rank_stems(ranked: Sequence[DcpSubjectResult]) -> list[str]:
    """Every ranked survivor's NAME at its rank (survivor_stem), parallel to *ranked*: the one naming a sweep's
    incremental rewrites (subject_dcp_run, subject_dcp_layered) and its final write (write_top_n) share, so a
    killed run's record and a completed run's name each row identically."""
    return [survivor_stem(result=result, rank=rank) for rank, result in enumerate(ranked)]


def write_top_n(
    *, ranked: list[DcpSubjectResult], n: int, out: Path, tempo: int,
    stems: list[str] | None = None, prizes_always: bool = True,
) -> list[str]:
    """NAME every ranked survivor (rank_stems) and write demo files for the top-*n* PLUS
    every prize ({tenth & twelfth} AND stretto) regardless of rank -- the rarest find is never
    left unrendered. Return the stem per survivor, parallel to *ranked*: every row is named,
    rendered or not (operator ruling 2026-09-15), so a name has demo files only when it is a
    prize or in the top-n. Prizes get a `prize_` stem so their files stand out.

    *stems* names the rows explicitly instead, for a caller whose rows are not a sweep's: the
    `.mid` import (subject_dcp_import_write) names its rows after the operator's own import, so a
    pinned stem says whose subject it is. None (the default) is the sweep's own naming.

    *prizes_always* False renders exactly the top-*n* and no more. The prize override exists so a
    RARE find is never buried; in an import every row is one subject with a different
    countersubject, so if that subject strettos then nearly every row is a prize, and the override
    would render the whole population instead of the shortlist asked for."""
    assert stems is None or len(stems) == len(ranked), (
        f"explicit stems ({len(stems or ())}) must be one per ranked survivor ({len(ranked)})")
    if stems is None:
        stems = rank_stems(ranked)
    for i, (result, stem) in enumerate(zip(ranked, stems)):
        if i >= n and not (prizes_always and result.is_prize):
            continue
        _write_survivor(result=result, stem=stem, out=out, tempo=tempo)
    return stems
