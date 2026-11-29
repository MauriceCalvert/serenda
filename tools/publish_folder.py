r"""Publish a piece or complete assembly already composed to a folder: re-compose it from its own ``.brief`` through the
publish procedure (runbook section 4) and bundle it under ``publish/NNN_Title_Key_Mode_Consort/``.

    .venv\Scripts\python.exe tools\publish_folder.py d:\downloads\serenda\duetto
    publish.cmd d:\downloads\serenda\duetto
    publish.cmd d:\downloads\serenda\duetto --video     (adds the score video, <stem>.mp4)

The folder must hold exactly one ``<stem>.human.mid`` with its ``<stem>.brief`` and ``<stem>.note``
beside it -- what a compose to ``--out`` writes. The piece is re-composed from the brief's own
inputs (genre, home key, seed, affect, consort, title, subject pin and library, realizer, intricacy,
borrowed mine, metre, subject length, bar count) with every publish gate: E010, the duetto device
attestation, the clean urtext score, the tagged FLAC through the consort with reverb.

Composition is deterministic, so the publish compose reproduces the folder's notes. That is
checked, not assumed: after publishing, the bundle's ``.note`` must equal the folder's byte for
byte, and a mismatch exits 1 naming both files (a compose flag the brief does not record, or an
engine change since the folder was written). The ``.human.mid`` is re-humanised at the publish
condition (0.4), so it and the FLAC may differ in timing detail from the folder's.
"""
import argparse
import logging
import sys
from pathlib import Path

import yaml

from common.constants import HUMANISATION_DEFAULT_STYLE
from common.formation_binding import default_humanise_profile
from publisher.render_progress import RenderStage, progress_enabled, render_progress_line
from publisher.publish import Published, publish_piece
from retired_target import add_retired_target

_HUMAN_MID: str = ".human.mid"
# The brief keys a compose's inline flags set (compose_brief_args.brief_dict_from_args), passed
# back as they were resolved. None or empty means the flag was not given. `subject_library` is one of
# them (`--subject-library`): without it a stem pinned from the imported library re-composes against the
# committed one, which refuses the pin (published 003 is such a piece).
# A tune-led Form reads its named tune directly from the brief.
#
# Plus `metre`, which no flag sets and the SEED draws (#0478). A drawing genre re-draws it from the
# palette, so a published piece reproduced only while that palette was unchanged -- and it changed
# on 2026-09-17, when the prelude's close filter unlocked 2/2 and 9/8. Passing the recorded metre
# pins it (`brief_resolver_metre.resolve_metre`), so a re-publish reproduces the piece it published
# rather than relying on a draw, and a metre the genre can no longer render refuses by name instead
# of failing the byte-identity check below with a different piece in hand.
#
# Plus `subject_length_bars`, for the same two reasons: no flag sets it, the invention's SEED draws it
# (#0468, `brief_resolver_subject_length`), and a brief may STATE it -- an imported subject in its own
# frame must (runbook 6b). Dropped, published 003 (a 4-bar imported subject in 3/4) re-drew one bar and
# refused its own pin: no subject library for frame 3-4_1bar. Passed back, an imitative Form pins the
# recorded length; a Form that states no subject records its inert 1, which round-trips.
_PASSED_KEYS: tuple[str, ...] = (
    "genre", "home_key", "affect", "consort", "consort_layout", "title", "tune", "subject_stem", "subject_library", "realizer",
    "intricacy", "borrow_mine", "metre", "subject_length_bars", "variant", "ornamentation", "duration_seconds", "playback_tempo_bpm",
)
logger: logging.Logger = logging.getLogger("publish_folder")


def _piece(folder: Path) -> tuple[Path, Path]:
    """The folder's one ``.human.mid`` stem's ``.brief`` and ``.note``."""
    assert folder.is_dir(), f"{folder} is not a folder"
    human: list[Path] = sorted(folder.glob(f"*{_HUMAN_MID}"))
    assert len(human) == 1, (
        f"{folder} holds {len(human)} .human.mid files ({[p.name for p in human]}); publish.cmd "
        f"publishes one piece, so point it at a folder holding exactly one")
    stem: str = human[0].name[:-len(_HUMAN_MID)]
    brief, note = folder / f"{stem}.brief", folder / f"{stem}.note"
    missing: list[str] = [p.name for p in (brief, note) if not p.is_file()]
    assert not missing, (
        f"{folder} has {human[0].name} but not {missing}: the piece is re-composed from its "
        f".brief and checked against its .note, both of which a compose to --out writes")
    return brief, note


def _brief_dict(brief_path: Path, *, pin_drawn: bool = False) -> tuple[dict, int, int | None]:
    """The compose inputs recorded in a resolved ``.brief``: the brief mapping, the seed, the bars."""
    loaded: object = yaml.safe_load(brief_path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), f"{brief_path} is not a YAML mapping, so it is no brief"
    missing: list[str] = [k for k in ("genre", "home_key", "seed") if loaded.get(k) is None]
    assert not missing, f"{brief_path} names no {missing}; a resolved brief always does"
    seed: object = loaded["seed"]
    bars: object = None if loaded.get("duration_seconds") else loaded.get("schedule_bars")
    assert isinstance(seed, int) and (bars is None or isinstance(bars, int)), (
        f"{brief_path}: seed {seed!r} and schedule_bars {bars!r} must be integers")
    brief: dict = {k: loaded[k] for k in _PASSED_KEYS if loaded.get(k) not in (None, "")}
    if pin_drawn and (drawn := loaded.get("drawn_subject")) and "subject_stem" not in brief:
        brief["subject_stem"] = drawn
    return brief, seed, bars


def _report_stage(stage: RenderStage) -> None:
    print(render_progress_line(stage=stage), flush=True)


def publish_folder(folder: Path, *, humanise: str = HUMANISATION_DEFAULT_STYLE,
                   video: bool = True) -> int:
    """Re-compose the folder's piece through publish_piece and bundle it. ``humanise`` is the
    PERFORMANCE style (#0488): a ``.brief`` does not record it -- it lives past the engraved
    surface -- so a folder humanised in another style must re-state it here. Each voice's MIDI
    dialect needs no re-stating: it is the consort mix's (`target:`), carried by the brief's
    consort. Neither touches the notes, so the byte-identity check below holds either way.
    ``video`` defaults to true and adds the bundle's score video (``<stem>.mp4``), as on compose."""
    if any(folder.glob("*.assembly")):
        from publish_assembly_folder import publish_assembly_folder
        bundle = publish_assembly_folder(folder, humanise=humanise, video=video,
                                         on_stage=_report_stage if progress_enabled() else None)
        logger.info("published %s", bundle)
        return 0
    brief_path, note = _piece(folder)
    brief, seed, bars = _brief_dict(brief_path)
    logger.info("publishing %s: %s seed %d (humanise %s, video %s)", folder, brief, seed, humanise, video)
    published: Published = publish_piece(
        brief_dict=brief, seed=seed, bars=bars, humanise_profile=humanise, video=video,
        on_stage=_report_stage if progress_enabled() else None)
    bundled: list[Path] = sorted(published.folder.glob("*.note"))
    assert len(bundled) == 1, f"the bundle {published.folder} holds {len(bundled)} .note files"
    if bundled[0].read_bytes() != note.read_bytes():
        logger.error(
            "published %s, but its notes DIFFER from the folder's: %s != %s. The .brief does not "
            "reproduce the piece (a compose flag it does not record, or an engine change since); "
            "the bundle is NOT the piece in %s -- delete it", published.folder, bundled[0], note,
            folder)
        return 1
    logger.info("published %s (%d error(s), %d warning(s)); notes identical to %s",
                published.folder, published.errors, published.warnings, note)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path,
                        help="the folder holding the composed piece's .human.mid, .brief and .note")
    parser.add_argument("--humanise", type=str, default=default_humanise_profile(),
                        metavar="INSTRUMENT/STYLE",
                        help=f"humanisation profile for the bundled performance (default "
                             f"{default_humanise_profile()}, built from the default binding's rows. With "
                             f"a consort only its STYLE is read, the instrument being each part's consort "
                             f"row profile; with none an explicit INSTRUMENT/STYLE is taken verbatim); the "
                             f".note stays mechanical")
    parser.add_argument("--video", action=argparse.BooleanOptionalAction, default=True,
                        help="also bundle <stem>.mp4, the engraved score scrolling under a cursor synced "
                             "to the .flac (publisher/score_video.py); a video failure refuses the publish")
    add_retired_target(parser)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    return publish_folder(args.folder, humanise=args.humanise, video=args.video)


if __name__ == "__main__":
    sys.exit(main())
