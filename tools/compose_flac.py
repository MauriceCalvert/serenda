"""The --render step of tools/compose.py: each composed seed's .human.mid voiced to a FLAC.

A plain compose writes the score and the performance MIDI, never audio (runbook S1). --render
adds the audition .flac beside them, through the edge --publish already renders with
(publisher.render.render_flac -> tools/reaper_render.py): the piece's consort, Werckmeister III
tuned into each voice's patch and certified before REAPER runs (#0469; the consort's temperament
certificate, #0412), A4=415 from each fx_source, the shared reverb room unless --no-reverb, LUFS-I
normalised. Each voice passes the render gate on its own dialect (publisher.render_dialect): a cc
voice must carry its curve, a velocity voice needs no waiver, and none is ever passed.

The renders run ONE AT A TIME in the parent, after the parallel compose batch has finished:
REAPER is single-instance, so seeds cannot render concurrently (the constraint that runs the
allgenres survey on one worker). Split from compose_run.py, which sits at its M008 cap.

Also the up-front refusal of a --video this run cannot honour: the score video is a member of the
PUBLISHED bundle, synced to the bundle's own FLAC, so it exists only beside --publish.
"""

import logging
from pathlib import Path

from compose_run import _SeedResult
from publisher.render import render_flac

_logger: logging.Logger = logging.getLogger("compose")


def assert_render_request(*, render: bool, publish: bool, mechanical: bool,
                         assembly: bool) -> None:
    """Refuse a --render this run cannot honour, BEFORE anything is composed -- a refusal
    after a long batch would waste it. Each refusal names the fix."""
    if not render:
        return
    assert not publish, (
        "--render beside --publish: publish already renders the .flac into its bundle; "
        "drop --render"
    )
    assert not mechanical, (
        "--render beside --mechanical: the render plays the humanised performance "
        "(.human.mid), which --mechanical does not write, and rendering the mechanical .mid "
        "is forbidden (runbook S3); drop one of the two"
    )
    assert not assembly, (
        "--render is not yet supported for an assembly (suite/partita); compose the "
        "movements, then render each .human.mid with tools/reaper_render.py"
    )


def assert_video_request(*, video: bool, publish: bool) -> None:
    """Refuse --video without --publish, BEFORE anything is composed: the score video is built
    from the published bundle's engraving and synced to its FLAC (publisher.score_video)."""
    assert publish or not video, (
        "--video without --publish: the score video is a member of the published bundle, synced to "
        "its .flac -- add --publish (or publish a composed folder with publish.cmd <folder> --video)"
    )


def _render_seed(result: _SeedResult, *, reverb: bool) -> Path:
    """Render one produced seed to <stem>.flac beside its .note and return the FLAC path.
    reaper_render leaves its REAPER project (<stem>.rpp) beside the FLAC: a build intermediate
    carrying absolute machine paths, never a deliverable (runbook S3), so it is removed here."""
    assert result.note_path is not None and result.human_mid_path is not None, (
        f"seed {result.seed}: compose wrote no .note / .human.mid to render"
    )
    assert result.consort is not None, (
        f"seed {result.seed}: the brief binds no consort, and there is no default-instrument "
        f"render (retired 2026-07-08) -- pass --consort <name> or bind one in the genre YAML"
    )
    if result.errors:
        _logger.warning(
            "seed %d carries %d checker error(s): rendering it for diagnosis (D015), NOT fit "
            "for audition (E010)", result.seed, result.errors)
    _logger.info("seed %d: rendering %s through consort %s", result.seed,
                 result.human_mid_path, result.consort)
    flac: Path = render_flac(
        human_mid=result.human_mid_path, out_flac=result.note_path.with_suffix(".flac"),
        consort=result.consort, consort_layout=result.consort_layout, reverb=reverb,
    )
    rpp: Path = flac.with_suffix(".rpp")
    assert rpp.exists(), (
        f"seed {result.seed}: reaper_render wrote no project at {rpp} -- its .rpp naming "
        f"changed; update this cleanup to match"
    )
    rpp.unlink()
    return flac


def render_batch(*, results: list[_SeedResult], reverb: bool) -> None:
    """Render every PRODUCED seed, in seed order, one at a time. A seed whose compose failed
    has no piece and is skipped -- the dashboard already names it. A render failure throws:
    the operator asked for the FLAC, so a missing one is never a silent row."""
    for result in (r for r in results if r.ok):
        flac: Path = _render_seed(result, reverb=reverb)
        _logger.info("seed %d: rendered %s", result.seed, flac)
