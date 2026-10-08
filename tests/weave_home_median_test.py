"""Tests for R16's home median (weave/weave_home_median.py; plan_fidelity_spec.md S27), and his "b1" (2026-10-08,
docs/Tier3_Design/toccata/toccata_implement.md D1): a WALKED body is judged outside its planned episodes; a marched
body whole, as before.

The fixture is one tenor (part 2, home centre 56, window 51-61) over five bars: bars 1 and 5 at home (G3, 55), bars
2-4 an episode lifted to F4 (65). Marched, the high episode carries the median out and R16 refuses. Walked, the
episode is not counted and the body is at home. Each property ships the case it must REJECT: a walked body whose
NON-episode bars leave home is still refused -- the exemption covers the episodes and nothing else.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_part_homes import PartHome, PartHomes
from weave.weave_home_median import body_outliers, home_outliers

_BAR: Fraction = Fraction(1)
_TENOR: PartHomes = PartHomes(homes=(PartHome(part=2, centre=56, half_width=5),))


@dataclass(frozen=True)
class _Sounded:
    """The fields R16 reads of a sounding note (`weave_home_median._Sounding`)."""
    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


@dataclass(frozen=True)
class _Episode:
    """The fields `weave_walk_frame.episode_window` reads of an `EpisodeSpec`."""
    start_bar: int
    bars: int
    start_offset: Fraction = Fraction(0)


@dataclass(frozen=True)
class _Plan:
    """The fields `body_outliers` reads of a `FormalPlan`."""
    episodes: tuple[_Episode, ...]
    episode_idiom: str
    body_bars: int


def _bars(*pitches: int) -> list[_Sounded]:
    """One half note pair a bar, at *pitches* bar by bar, in part 2."""
    return [_Sounded(pitch=p, onset=Fraction(b) + Fraction(h, 2), duration=Fraction(1, 2), voice=2)
            for b, p in enumerate(pitches) for h in (0, 1)]


_LIFTED: list[_Sounded] = _bars(55, 65, 65, 65, 55)    # the episode, bars 2-4, sits high: the median is 65
_EPISODE: tuple[_Episode, ...] = (_Episode(start_bar=2, bars=3),)


def check_a_marched_body_is_judged_whole() -> None:
    plan = _Plan(episodes=_EPISODE, episode_idiom="", body_bars=5)
    found = body_outliers(notes=_LIFTED, plan=plan, homes=_TENOR, bar=_BAR)
    assert found == home_outliers(notes=_LIFTED, homes=_TENOR, end=5 * _BAR)
    assert found and found[0][0] == 2, f"the lifted episode must carry a marched tenor out of its window: {found}"


def check_a_walked_body_is_judged_outside_its_episodes() -> None:
    plan = _Plan(episodes=_EPISODE, episode_idiom="wtc4", body_bars=5)
    assert body_outliers(notes=_LIFTED, plan=plan, homes=_TENOR, bar=_BAR) == ()


def check_a_walked_body_whose_entries_leave_home_is_still_refused() -> None:
    """REJECT: the exemption is the episodes'; bars 1 and 5 high are judged and refused."""
    plan = _Plan(episodes=_EPISODE, episode_idiom="wtc4", body_bars=5)
    found = body_outliers(notes=_bars(65, 55, 55, 55, 65), plan=plan, homes=_TENOR, bar=_BAR)
    assert found and found[0][1] > 61, found


def check_an_exempt_span_is_half_open() -> None:
    """A note attacking at a span's start is exempt; one at its end is counted."""
    notes = [_Sounded(pitch=70, onset=Fraction(1), duration=Fraction(1), voice=2),
             _Sounded(pitch=40, onset=Fraction(2), duration=Fraction(1), voice=2)]
    found = home_outliers(notes=notes, homes=_TENOR, end=Fraction(3), exempt=((Fraction(1), Fraction(2)),))
    assert found == ((2, 40.0, (51, 61)),), found
