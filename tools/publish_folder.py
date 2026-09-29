r"""Publish a piece already composed to a folder: re-compose it from its own ``.brief`` through the
publish procedure (runbook section 4) and bundle it under ``publish/NNN_Title_Key_Mode_Consort/``.

    .venv\Scripts\python.exe tools\publish_folder.py d:\downloads\serenda\duetto
    publish.cmd d:\downloads\serenda\duetto

The folder must hold exactly one ``<stem>.human.mid`` with its ``<stem>.brief`` and ``<stem>.note``
beside it -- what a compose to ``--out`` writes. The piece is re-composed from the brief's own
inputs (genre, home key, seed, affect, consort, title, subject pin, realizer, intricacy, borrowed
mine, bar count) with every publish gate: E010, the duetto device attestation, the clean urtext
score, the tagged FLAC through the consort with reverb.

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
from publisher.publish import Published, publish_piece

_HUMAN_MID: str = ".human.mid"
# The brief keys a compose's inline flags set (compose_brief_args.brief_dict_from_args), passed
# back as they were resolved. None or empty means the flag was not given. `subject_library` is one of
# them (`--subject-library`): without it a stem pinned from the imported library re-composes against the
# committed one, which refuses the pin (published 003 is such a piece).
#
# Plus `metre`, which no flag sets and the SEED draws (#0478). A drawing genre re-draws it from the
# palette, so a published piece reproduced only while that palette was unchanged -- and it changed
# on 2026-09-17, when the prelude's close filter unlocked 2/2 and 9/8. Passing the recorded metre
# pins it (`brief_resolver_metre.resolve_metre`), so a re-publish reproduces the piece it published
# rather than relying on a draw, and a metre the genre can no longer render refuses by name instead
# of failing the byte-identity check below with a different piece in hand.
_PASSED_KEYS: tuple[str, ...] = (
    "genre", "home_key", "affect", "consort", "title", "subject_stem", "subject_library", "realizer",
    "intricacy", "borrow_mine", "metre",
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


def _brief_dict(brief_path: Path) -> tuple[dict, int, int | None]:
    """The compose inputs recorded in a resolved ``.brief``: the brief mapping, the seed, the bars."""
    loaded: object = yaml.safe_load(brief_path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), f"{brief_path} is not a YAML mapping, so it is no brief"
    missing: list[str] = [k for k in ("genre", "home_key", "seed") if loaded.get(k) is None]
    assert not missing, f"{brief_path} names no {missing}; a resolved brief always does"
    seed: object = loaded["seed"]
    bars: object = loaded.get("schedule_bars")
    assert isinstance(seed, int) and (bars is None or isinstance(bars, int)), (
        f"{brief_path}: seed {seed!r} and schedule_bars {bars!r} must be integers")
    brief: dict = {k: loaded[k] for k in _PASSED_KEYS if loaded.get(k) not in (None, "")}
    return brief, seed, bars


def publish_folder(folder: Path, *, humanise: str = HUMANISATION_DEFAULT_STYLE,
                   target: str | None = None) -> int:
    """Re-compose the folder's piece through publish_piece and bundle it. ``humanise`` and
    ``target`` are the PERFORMANCE pair (#0488): a ``.brief`` records neither -- they live
    past the engraved surface -- so a sustained consort's folder must be re-stated here, or
    the bundle ships a flat reading of a piece auditioned through a cc target. Neither
    touches the notes, so the byte-identity check below holds either way."""
    brief_path, note = _piece(folder)
    brief, seed, bars = _brief_dict(brief_path)
    logger.info("publishing %s: %s seed %d (humanise %s, target %s)",
                folder, brief, seed, humanise, target or "none")
    published: Published = publish_piece(
        brief_dict=brief, seed=seed, bars=bars, humanise_profile=humanise, target=target)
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
    parser.add_argument("--target", type=str, default=None, metavar="NAME",
                        help="render-engine target (data/humanisation/targets/<name>.yaml). A "
                             "SUSTAINED consort needs its cc-mode target (vpo, vpo_ks, sine) or "
                             "the bundled .flac is dead-flat; a plucked one needs none")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    return publish_folder(args.folder, humanise=args.humanise, target=args.target)


if __name__ == "__main__":
    sys.exit(main())
