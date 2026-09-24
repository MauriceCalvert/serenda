"""Classify the span chain's motivated register moves (register_authority_specs.md S4.3 /
S12.1 paper design A).

Pure, plan-side, RNG-free. Reads only existing spec fields + the grid (no new fields, design
S4.2). Emits ONE RegisterEvent per motivated move -- entry, sequence_walk, exchange, gather;
`continuation` is the stationary default (a boundary with no event, typed continuation by the
ledger), so it is never emitted here. Genre-branched: figuration genres populate `figurations`
and leave entries/episodes empty; imitative genres the reverse (verified). Carriage is
(material_before, material_after) per voice: only `exchange` permutes (before != after); every
other kind carries the same material through the event (the KIND, not the carriage, marks a new
statement -- domain_register.RegisterEvent asserts this).
"""
from fractions import Fraction

from common.constants import CLOSE_LEAD_IN_BARS
from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, HarmonicGrid, Scoring)
from common.domain_register import RegisterEvent
from common.voice_layout import VoiceLayout, from_scoring
from register.span_frame import span_roles

_ROSALIA_KINDS: frozenset[str] = frozenset({"descend", "ascend"})


def classify_events(*, figurations: list[FigurationSpec], entries: list[EntrySpec],
                    episodes: list[EpisodeSpec], grid: HarmonicGrid, scoring: Scoring,
                    total_bars: int, bar_length: Fraction) -> tuple[RegisterEvent, ...]:
    body = (_figuration_events(figurations=figurations, scoring=scoring, bar_length=bar_length)
            if figurations
            else _imitative_events(entries=entries, episodes=episodes, scoring=scoring,
                                   bar_length=bar_length))
    gather = _gather_events(grid=grid, total_bars=total_bars, bar_length=bar_length)
    return tuple(sorted(body + gather, key=lambda e: e.onset))


def _figuration_events(*, figurations: list[FigurationSpec], scoring: Scoring,
                       bar_length: Fraction) -> list[RegisterEvent]:
    layout = from_scoring(scoring=scoring)
    by_start = {fg.start_bar: fg for fg in figurations}
    out: list[RegisterEvent] = []
    for fg in figurations:                                   # A1: a rosalia span walks
        if fg.spun_develop in _ROSALIA_KINDS:
            roles = span_roles(spec=fg, layout=layout)
            mat = f"fig:{fg.figure_family or 'figure'}"
            out.append(RegisterEvent(kind="sequence_walk", onset=(fg.start_bar - 1) * bar_length,
                                     carriage={roles.fig_voice: (mat, mat)}))
    for incoming in _carrier_changes(figurations=figurations, by_start=by_start, layout=layout):
        roles = span_roles(spec=incoming, layout=layout)     # A2: carrier swap = an entry
        mat = f"fig:{incoming.figure_family or 'figure'}"
        out.append(RegisterEvent(kind="entry", onset=(incoming.start_bar - 1) * bar_length,
                                 carriage={roles.fig_voice: (mat, mat)}))
    return out


def _carrier_changes(*, figurations: list[FigurationSpec], by_start: dict[int, FigurationSpec],
                     layout: VoiceLayout) -> list[FigurationSpec]:
    """Each span whose figure rides another voice than the ADJACENT span before it: the walk voice changes
    hands there, so the voice now scripted enters (the ledger's entry seam; `_reentry` reads it). Every
    adjacent pair counts -- a spun span into a pedal as much as a spun swap (S1.0 C28): the seam GESTURE
    (`span_frame.handover_bars`) is a spun->spun question, but which voice the script seats is not, and a
    bass-led turn into a soprano-led pedal otherwise read as a re-entry after tacet."""
    return [fg for fg in sorted(figurations, key=lambda f: f.start_bar)
            if (prev := _span_ending_at(by_start=by_start, bar=fg.start_bar - 1)) is not None
            and span_roles(spec=prev, layout=layout).fig_voice != span_roles(spec=fg, layout=layout).fig_voice]


def _span_ending_at(*, by_start: dict[int, FigurationSpec], bar: int) -> FigurationSpec | None:
    """The span whose last bar is *bar*, or None (the piece's first span, or a gap such as a cadence)."""
    return next((fg for fg in by_start.values() if fg.start_bar + fg.bars - 1 == bar), None)


def _imitative_events(*, entries: list[EntrySpec], episodes: list[EpisodeSpec],
                      scoring: Scoring, bar_length: Fraction) -> list[RegisterEvent]:
    voices = sorted(scoring.assignments)
    out: list[RegisterEvent] = []
    for entry in entries:                                    # A3: every entry is an entry
        onset = (entry.bar - 1) * bar_length + (entry.delay or Fraction(0))
        out.append(RegisterEvent(kind="entry", onset=onset,
                                 carriage={entry.lead_voice: ("subject", "subject")}))
    for episode in episodes:
        follower = next(v for v in voices if v != episode.lead_voice)
        base = (episode.start_bar - 1) * bar_length
        if episode.exchange_at is None:                      # A4: a rep-wise walk
            out.append(RegisterEvent(kind="sequence_walk", onset=base,
                                     carriage={episode.lead_voice: ("epi_lead", "epi_lead"),
                                               follower: ("epi_follow", "epi_follow")}))
        else:                                                # A5: an exchange = the permutation
            rep = Fraction(episode.bars, episode.repetition_count)
            onset = base + episode.exchange_at * rep * bar_length
            out.append(RegisterEvent(kind="exchange", onset=onset,
                                     carriage={episode.lead_voice: ("epi_lead", "epi_follow"),
                                               follower: ("epi_follow", "epi_lead")}))
    return out


def _gather_events(*, grid: HarmonicGrid, total_bars: int,
                   bar_length: Fraction) -> list[RegisterEvent]:
    lead_in = (total_bars - CLOSE_LEAD_IN_BARS) * bar_length  # A6: the close's dominant prep
    for slot in grid.slots:
        if slot.is_dominant_prep and slot.start >= lead_in:
            return [RegisterEvent(kind="gather", onset=slot.start, carriage={})]
    return []
