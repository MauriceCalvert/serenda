"""Where the seed-indexed library walk begins (`subject_source_walk.walk_start`, his "spread them", 2026-10-06):
a THREE-LINE (woven) draw starts at the seed's golden-ratio stride, so neighbouring seeds begin far apart; a two-line
draw starts at the seed itself.

Must-reject first (E007): a two-line draw is never spread -- every invention / duetto keeps its subject."""
from dataclasses import replace

from common.testing.dto_builders import a_brief
from subject_source_walk import walk_start as _walk_start

_POOL: int = 391          # the 4-4 1-bar 3v frame's committed rows (driver_weave's measured pool)


def check_a_two_line_draw_starts_at_its_seed() -> None:
    for seed in range(1, 12):
        assert _walk_start(brief=a_brief(seed=seed, voice_count=2), n=_POOL) == seed


def check_neighbouring_woven_seeds_start_far_apart() -> None:
    starts = [_walk_start(brief=a_brief(seed=seed, voice_count=3, thematic_voices=3), n=_POOL) for seed in range(1, 9)]
    gaps = [min(abs(a - b), _POOL - abs(a - b)) for a, b in zip(starts, starts[1:])]
    assert min(gaps) >= _POOL // 4, (starts, gaps)
    assert len(set(starts)) == len(starts)


def check_a_four_part_draw_spreads_as_the_three_line_frame_does() -> None:
    three = a_brief(seed=5, voice_count=3, thematic_voices=3)
    assert _walk_start(brief=replace(three, voice_count=4, thematic_voices=4), n=_POOL) == _walk_start(brief=three,
                                                                                                         n=_POOL)


def check_a_one_row_pool_starts_at_its_only_row() -> None:
    assert _walk_start(brief=a_brief(seed=7, voice_count=3, thematic_voices=3), n=1) == 0
