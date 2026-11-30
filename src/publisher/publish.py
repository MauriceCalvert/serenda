"""Publish one piece: compose it, then bundle every artifact under
``publish/NNN_Title_Key_Mode/``.

The bundle carries the generator output verbatim (``.note``, ``.formation``,
``.mid``, ``.human.mid``, ``.trace``; the ``.formation`` is the piece's FORMATION
line, which ``tools/bob_sheet.py`` gives Bob beside a published multi-part piece;
``.lines`` where the piece writes one -- the line note of each same-track chord whose
line is not its lowest, ``output.note_lines``, which ``tools/check_piece_cli.py`` reads
beside the ``.note``), the resolved ``.brief``, the Werckmeister-III /
A4=415 FLAC master (the audition condition, at 0.4 humanisation), an MP3 copy, the
engraved compressed ``.mxl``, and a branded LilyPond ``.pdf`` ("Serenda",
Roman-month date). The ``.ly`` is compiled but not kept; ``--no-pdf`` skips the
PDF (the ``.mxl`` and timeline still ship). The replay ``.humanise.json`` is not
bundled (operator 2026-07-09). Publishing by default includes ``<stem>.mp4``: the engraved
score scrolling under a cursor synced to the ``.flac`` (``publisher.score_video``); when
asked for, a video failure refuses the whole publish like a PDF failure.

Composition is the engine's; everything else here is edge IO (A008).
"""

import dataclasses
import logging
import shutil
import tempfile
from collections.abc import Callable
from datetime import date
from pathlib import Path

from checker.audition_gate import assert_audition_clean, error_faults
from common.constants import HUMANISATION_DEFAULT_STYLE
from common.domain import ResolvedBrief
from driver import ComposeResult, compose
from driver_pipeline import output_stem
from output.engrave_book import MOVEMENT_MXL
from publisher import flac_tags, naming, render, score_pdf
from publisher._paths import PUBLISH_DIR
from publisher.publish_mp3 import encode_mp3
from publisher.render_progress import RenderStage

_logger: logging.Logger = logging.getLogger("publisher")

# The audition listening condition (memory: 2026-07-05), fixed for every published
# render: Werckmeister III / A4=415 at 0.4 humanisation. The SFZ timbre and the A4=415
# reference pitch live in the consort's Sforzando fx_source projects (reaper.yaml); the
# temperament from reaper.yaml `tuning` is tuned by the REAPER render into each voice's patch
# (#0366, #0469). Neither is applied here (the default-instrument render was retired
# 2026-07-08).
PUBLISH_HUMANISATION: float = 0.4
PUBLISH_COMPOSER: str = "S\u00e9renda"   # the acute-e escape keeps source ASCII (L019)

# The DELIVERABLE suffixes of a published bundle -- a declared allow-list, not a
# glob. The staging dir also holds build intermediates (the REAPER `.rpp`, which
# carries ABSOLUTE machine paths to the fx_source project and reverb IR and is
# meaningless off this machine); an allow-list keeps every such intermediate --
# present or future -- out of the bundle by construction (finding 0303). Kept in
# sync with this module's docstring; the runbook's publish section mirrors it. `.mp4` is
# staged only by a video-enabled publish, `.lines` only by a piece whose chord's line note
# is not its lowest member (G3d design S7.1). A multi-movement WORK (`publisher.publish_work`) ships one
# MusicXML a movement, `.m1.mxl` .. (`output.engrave_book`), in place of the one `.mxl`.
MAX_MOVEMENTS: int = 9                     # the movements a published work may carry
_BUNDLE_SUFFIXES: frozenset[str] = frozenset({
    ".brief", ".note", ".formation", ".lines", ".mid", ".human.mid", ".trace", ".flac", ".mp3", ".mxl", ".pdf",
    ".mp4",
} | {MOVEMENT_MXL.format(k=k) for k in range(1, MAX_MOVEMENTS + 1)})


@dataclasses.dataclass(frozen=True)
class Published:
    """What a publish produced: the bundle folder and the piece's fault counts."""

    folder: Path
    errors: int
    warnings: int


def rehome(staging: Path, bundle: Path, trace_name: str, stem: str) -> None:
    """Move every DELIVERABLE ``{trace_name}.*`` artifact compose wrote into
    ``bundle``, renamed to the publish ``stem`` (e.g. prelude_C_42.human.mid ->
    001_Prelude_C_Major.human.mid). A build intermediate whose suffix is not in
    ``_BUNDLE_SUFFIXES`` (the REAPER ``.rpp``) is left behind in staging."""
    moved: int = 0
    for artifact in sorted(staging.iterdir()):
        assert artifact.name.startswith(trace_name), (
            f"unexpected file in staging: {artifact.name} (not {trace_name}.*)"
        )
        suffix: str = artifact.name[len(trace_name):]   # ".note", ".human.mid", ...
        if suffix not in _BUNDLE_SUFFIXES:
            continue                                     # build intermediate, not a deliverable
        # shutil.move (not Path.replace): staging is the system temp dir, which
        # may sit on a different drive than the publish tree.
        shutil.move(str(artifact), str(bundle / f"{stem}{suffix}"))
        moved += 1
    assert moved > 0, f"compose wrote no artifacts to {staging}"


def _allocate_bundle(
    brief: ResolvedBrief, publish_dir: Path, index: int | None = None,
) -> tuple[int, Path]:
    """Reserve a piece's ``NNN_..._Consort`` folder (``allocate_bundle``)."""
    return allocate_bundle(lambda idx: naming.piece_stem(
        index=idx, genre=brief.genre, home_key=brief.home_key, mode=brief.mode,
        consort=brief.consort, title=brief.title), publish_dir, index=index)


def allocate_bundle(
    stem_at: Callable[[int], str], publish_dir: Path, index: int | None = None,
) -> tuple[int, Path]:
    """Reserve the folder ``stem_at(index)`` names. Default: the next free index,
    skipping any that already exist (publishing is sequential, so this is not a
    concurrency guard -- just tolerance of a folder left by a hand-run). An
    explicit ``index`` publishes into that exact slot and REFUSES to overwrite a
    folder already there (the caller picked the number on purpose)."""
    auto: bool = index is None
    idx: int = naming.next_index(publish_dir) if auto else index
    while True:
        stem: str = stem_at(idx)
        bundle: Path = publish_dir / stem
        if not bundle.exists():
            bundle.mkdir(parents=True)
            return idx, bundle
        assert auto, (
            f"publish index {idx} is taken ({bundle.name} exists); pick another "
            f"--index or remove that bundle"
        )
        idx += 1


def _finish_media(
    *, result: ComposeResult, brief: ResolvedBrief, staging: Path, trace_name: str,
    published_on: date, pdf: bool, annotate: bool, video: bool,
    on_stage: Callable[[RenderStage], None] | None,
) -> None:
    """Tag and encode the audio, then write the score and optional video in staging."""
    flac_tags.write_vorbis_comments(staging / f"{trace_name}.flac", {
        "TITLE": naming.piece_title(
            genre=brief.genre, home_key=brief.home_key, mode=brief.mode,
            title=brief.title),
        "COMPOSER": PUBLISH_COMPOSER,
        "ARTIST": PUBLISH_COMPOSER,
        "GENRE": brief.genre.capitalize(),
        "DATE": published_on.strftime("%Y/%m/%d"),
    })
    encode_mp3(staging / f"{trace_name}.flac")
    if on_stage is not None:
        on_stage("engraving")
    score_pdf.engrave_pdf(                        # branded PDF (+ .mxl), .ly not kept
        result=result,
        out_pdf=staging / f"{trace_name}.pdf",
        out_mxl=staging / f"{trace_name}.mxl",
        composer=PUBLISH_COMPOSER,
        composed_on=naming.roman_date(published_on),
        pdf=pdf,
        annotate=annotate,
    )
    if video:                                     # opt-in score video, synced to the FLAC
        if on_stage is not None:
            on_stage("video")
        # A publish without video does not load the score video toolchain.
        from publisher import score_video
        score_video.render_video(
            result=result, staging=staging, trace_name=trace_name,
            composer=PUBLISH_COMPOSER, composed_on=naming.roman_date(published_on),
            annotate=annotate,
        )


def publish_piece(
    brief_dict: dict,
    *,
    seed: int,
    tempo: int | None = None,
    bars: int | None = None,
    reverb: bool = True,
    pdf: bool = True,
    annotate: bool = False,
    index: int | None = None,
    humanise_profile: str = HUMANISATION_DEFAULT_STYLE,
    publish_dir: Path = PUBLISH_DIR,
    when: date | None = None,
    video: bool = True,
    on_stage: Callable[[RenderStage], None] | None = None,
) -> Published:
    """Compose ``brief_dict`` at ``seed`` and publish the bundle. ``reverb`` on
    (default) renders the FLAC through the shared convolution room; ``reverb=False``
    publishes a dry render. ``pdf`` on (default) engraves the branded LilyPond PDF;
    ``pdf=False`` (``--no-pdf``) skips it (the ``.mxl`` still ships). ``annotate`` off
    (default) engraves a clean urtext PDF -- a publication carries no analysis marks;
    ``annotate=True`` (``--annotate``) makes the published PDF self-describing.
    ``index`` picks the bundle's ordinal slot (default: the next free one).
    ``video`` (default on) adds ``<stem>.mp4``, the PDF's score scrolling under a
    cursor synced to the ``.flac`` (``publisher.score_video``); a video failure refuses the
    publish and writes no bundle, never a bundle without the video it was asked for.

    ``humanise_profile`` is the PERFORMANCE style, and it shapes the bundled ``.human.mid``
    and ``.flac`` only -- never the engraved surface, so the published ``.note`` is
    byte-identical whatever it is. Each voice's MIDI dialect is its patch's, declared by its
    consort instrument mix (``target:``), so a sustained consort's bundle carries its dynamic
    curve and switch keys with no flag, and the render never lifts reaper_render's render
    gate. (The ``target`` parameter, #0488's wiring of an operator-chosen dialect, was retired
    2026-09-29: the Philharmonia cello landing, phase B.)
    Returns the folder and fault counts."""
    piece_brief: dict = dict(brief_dict)
    piece_brief["seed"] = seed
    # The published render is fixed at 0.4 humanisation (the audition
    # condition); this only shapes the .human.mid, never the engraved surface.
    piece_brief["humanisation_intensity"] = PUBLISH_HUMANISATION
    published_on: date = when if when is not None else date.today()

    # Build EVERY artifact in a staging dir first, under compose's own stem
    # (`driver_pipeline.output_stem`, the one statement of it);
    # only once all of them succeed do we allocate the publish/ folder and move
    # them in (renamed). An edge step that throws (a missing consort, silent
    # render, LilyPond failure) therefore leaves NO half-written bundle behind.
    with tempfile.TemporaryDirectory() as staging_dir:
        staging: Path = Path(staging_dir)
        if on_stage is not None:
            on_stage("composing")
        result: ComposeResult = compose(
            brief_dict=piece_brief,
            output_dir=staging,
            tempo_bpm=tempo,
            total_bars=bars,
            humanise_profile=humanise_profile,
            notation=False,          # the publisher engraves branded itself
        )
        assert result.brief is not None, "compose did not surface the resolved brief"
        brief = result.brief
        trace_name: str = output_stem(brief=brief)

        # E010: a piece with errors is not fit for audition. Publish is the audition
        # deliverable, so gate BEFORE the expensive FLAC/PDF render and the bundle --
        # an error-carrying piece is refused here, not rendered and shipped. (A
        # diagnostic compose to --out still renders the faulty surface, D015.)
        assert_audition_clean(faults=result.faults, context=f"{trace_name} (seed {seed})")

        # The DEVICE ATTESTATION (duetto_genre.md S4.2): a schedule-scoped gate that recovers
        # each scheduled grail device from the notes and REFUSES -- before the render, exactly like
        # E010 -- a piece whose scheduled device did not sound. It fires only when the brief carries
        # a device schedule: the duetto, and the INVENTION since the operator's 2026-09-22 ruling
        # re-opening exchange and mirror stretto there (#0496 axis 1). No other genre's publish is
        # touched. It owes the devices the brief schedules
        # AND the played subject certifies (#0370), so it reads the pair that played. The pseudo-third
        # voice and implied polyphony are UNATTESTED and do not trigger it (operator 2026-09-15, #0370:
        # no falsifiable surface criterion; Device D recedes to two lines by design).
        assert brief is not None
        if brief.deploy_exchange or brief.deploy_mirror_stretto:
            from checker.device_attest import attest_devices
            attestation = attest_devices(
                brief=brief, plan=result.plan, notes=result.notes, pair=result.pair)
            assert attestation.holds, (
                f"{trace_name} (seed {seed}): the device attestation REFUSES -- a scheduled "
                f"grail device did not sound in the notes: "
                f"{[f'{v.device}: {v.reason}' for v in attestation.failures]} (duetto_genre.md "
                f"S4.2). The device was scheduled but its signature is absent -- fix the seat or the "
                f"draw; a piece whose scheduled device is silent is not fit for audition."
            )

        # The resolved `.brief` is already in staging: compose writes it at the subject draw and
        # again after the body (driver_outputs._write_brief), so rehome bundles it like the .note.
        staged_flac: Path = staging / f"{trace_name}.flac"
        assert brief.consort is not None, (
            f"publishing renders through the consort's Sforzando fx_sources "
            f"(reaper.yaml); genre {brief.genre!r} binds no consort, and there is "
            f"no default-instrument render (retired 2026-07-08) -- bind "
            f"an consort to publish this piece"
        )
        render.render_flac(                # Werckmeister III (tuned patch) / A4=415 (fx_source)
            human_mid=staging / f"{trace_name}.human.mid",
            out_flac=staged_flac, consort=brief.consort, consort_layout=brief.consort_layout, reverb=reverb,
        )
        _finish_media(
            result=result, brief=brief, staging=staging, trace_name=trace_name,
            published_on=published_on, pdf=pdf, annotate=annotate, video=video, on_stage=on_stage,
        )

        if on_stage is not None:
            on_stage("bundling")
        _idx, bundle = _allocate_bundle(brief, publish_dir, index=index)
        rehome(staging, bundle, trace_name, bundle.name)

    errors: int = len(error_faults(faults=result.faults))   # 0 by the E010 gate above
    warnings: int = len(result.faults) - errors
    _logger.info(
        "published %s: %d bars, %d notes, %d error(s), %d warning(s)",
        bundle.name, result.plan.total_bars, len(result.notes), errors, warnings,
    )
    return Published(folder=bundle, errors=errors, warnings=warnings)
