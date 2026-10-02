"""The development entries' leaders (`planner.entry_planner_spans.development_leads`): the lead schedule's, except
that each wave of the far-point pile opens on a voice other than the wave before it opened on (operator ruling
2026-10-02, duetto D/37 bar 22 = bar 18). Each rule with the fixture it must reject."""
from __future__ import annotations

from common.domain import LeadSchedule
from common.domain_development import EntryCause
from planner.entry_planner_spans import development_leads

_ALTERNATE = LeadSchedule(strategy="woven", order=(0, 1))


def _causes(*rows: tuple[int, str]) -> tuple[EntryCause, ...]:
    return tuple(EntryCause(bar=bar, cause=cause, block_index=0) for bar, cause in rows)


def _plain(causes: tuple[EntryCause, ...]) -> tuple[int, ...]:
    return tuple(_ALTERNATE.lead_for(i) for i in range(len(causes)))


def check_a_second_wave_repeating_the_first_openers_voice_flips() -> None:
    """D/37's far point: arrival 17, the first wave 18 and 19, the second wave's opener 22. The alternation gives 22
    the voice 18 opened on -- MUST REJECT it: 22 takes the other voice, everything else keeps the alternation."""
    causes = _causes((17, "arrival"), (18, "pile"), (19, "pile"), (22, "pile"))
    plain = _plain(causes)
    assert plain[3] == plain[1], "the fixture must be the repeating case"
    assert development_leads(causes=causes, lead_schedule=_ALTERNATE, entry_bars=1) == (
        plain[0], plain[1], plain[2], 1 - plain[3])


def check_waves_the_alternation_already_varies_are_untouched() -> None:
    """Duetto C/1001's far point: arrival 23, then one-cell waves 24, 27, 30 the alternation already varies.
    MUST REJECT flipping every later opener (the first build did: 27 then restated 24, Bob's bars 27-28)."""
    causes = _causes((23, "arrival"), (24, "pile"), (27, "pile"), (30, "pile"))
    assert development_leads(causes=causes, lead_schedule=_ALTERNATE, entry_bars=1) == _plain(causes)


def check_a_non_pile_gap_is_not_a_wave() -> None:
    """An arrival or trade entry after an episode keeps its leader: only the pile has waves."""
    causes = _causes((17, "arrival"), (22, "trade"), (25, "arrival"))
    assert development_leads(causes=causes, lead_schedule=_ALTERNATE, entry_bars=1) == _plain(causes)


def check_two_bar_subjects_measure_abutment_in_their_own_claim() -> None:
    """With a two-bar subject the cells of one wave abut two bars apart; the next wave opens after a gap."""
    two = _causes((10, "arrival"), (12, "pile"), (14, "pile"), (19, "pile"))
    plain = _plain(two)
    assert plain[3] == plain[1], "a two-cell wave: the alternation gives 19 the voice 12 opened on"
    assert development_leads(causes=two, lead_schedule=_ALTERNATE, entry_bars=2) == (*plain[:3], 1 - plain[3])
    three = _causes((10, "arrival"), (12, "pile"), (14, "pile"), (16, "pile"), (21, "pile"))
    plain = _plain(three)
    assert plain[4] != plain[1], "a three-cell wave: the alternation already varies 21 from 12"
    assert development_leads(causes=three, lead_schedule=_ALTERNATE, entry_bars=2) == plain
