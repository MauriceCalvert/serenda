# Duration convention: whole-note units.

"""The cantus variation Form's GIVEN TUNE when the brief names one (`tune:`, docs/Tier3_Design/partite_genre.md
S13): read from its source by the importer's own reader (`subject_import_tune`), cached by the tune, and its PICK-UP
-- how many of the rotated tune's last notes are the next statement's pick-up. A tune pinned as a library row
(`subject_stem`) has none: the fugal import refuses an anacrusis.
"""
from functools import lru_cache

from common.domain import ResolvedBrief
from subject_generator.subject_import_tune import Tune, read_tune


@lru_cache(maxsize=None)
def _read(*, name: str, metre: tuple[int, int], bars: int) -> Tune:
    return read_tune(name=name, metre=metre, bars=bars)


def given_tune(brief: ResolvedBrief) -> Tune:
    """The tune the brief names, over its own `metre` and `subject_length_bars`."""
    assert brief.tune is not None, "given_tune reads a brief that names a `tune`"
    return _read(name=brief.tune, metre=tuple(brief.metre), bars=brief.subject_length_bars)


def tune_pickup(brief: ResolvedBrief) -> int:
    """How many of the tune's last notes are the next statement's pick-up: 0 for a pinned row."""
    return 0 if brief.tune is None else given_tune(brief).pickup
