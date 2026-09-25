"""Classify the span chain's motivated register moves (register_authority_specs.md S4.3 /
S12.1 paper design A).

Pure, plan-side, RNG-free. Reads the spec fields + the grid (no new fields, design S4.2), and --
since prelude_voices.md S1.4 B2 -- each figuration span's planned texture (`planner.texture_plan`),
where a voice the adjacent span before seats T sounds again: that voice re-enters after its tacet
and gets an `entry` (A7), as the validator's `_reentry` requires. Emits ONE RegisterEvent per
motivated move -- entry, sequence_walk, exchange, gather;
`continuation` is the stationary default (a boundary with no event, typed continuation by the
ledger), so it is never emitted here. Genre-branched: figuration genres populate `figurations`
and leave entries/episodes empty; imitative genres the reverse (verified). Carriage is
(material_before, material_after) per voice: only `exchange` permutes (before != after); every
other kind carries the same material through the event (the KIND, not the carriage, marks a new
statement -- domain_register.RegisterEvent asserts this).
"""
from fractions import Fraction

from common.constants import CLOSE_LEAD_IN_BARS
from common.constants_texture import SEAT_CLASS_RUNNER, SEAT_ROLE_TACET
from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, HarmonicGrid, Scoring)
from common.domain_register import RegisterEvent
from common.voice_layout import VoiceLayout, from_scoring
from register.span_frame import carrier_changes, span_roles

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
    for start, voice, material in tacet_reentries(figurations=figurations):
        out.append(RegisterEvent(kind="entry", onset=(start - 1) * bar_length,   # A7: back from a tacet
                                 carriage={voice: (material, material)}))
    return out


def _carrier_changes(*, figurations: list[FigurationSpec], by_start: dict[int, FigurationSpec],
                     layout: VoiceLayout) -> list[FigurationSpec]:
    """Each span whose figure rides another voice than the ADJACENT span before it: the walk voice changes
    hands there, so the voice now scripted enters (the ledger's entry seam; `_reentry` reads it). Every
    adjacent pair counts -- a spun span into a pedal as much as a spun swap (S1.0 C28): the seam GESTURE
    (`span_frame.handover_bars`) is a spun->spun question, but which voice the script seats is not, and a
    bass-led turn into a soprano-led pedal otherwise read as a re-entry after tacet. The comparison itself is
    `span_frame.carrier_changes`, the one `handover_bars` reads (A007)."""
    return [fg for fg in sorted(figurations, key=lambda f: f.start_bar)
            if (prev := _span_ending_at(by_start=by_start, bar=fg.start_bar - 1)) is not None
            and carrier_changes(prev=prev, nxt=fg, layout=layout)]


def tacet_reentries(*, figurations: list[FigurationSpec]) -> list[tuple[int, int, str]]:
    """(start bar, voice, material) for each voice a span SOUNDS that the ADJACENT span before it seats T
    (prelude_voices.md S4.5 Events, S1.4 B2): the voice rested through a D.solo and re-enters here, so its
    script window follows a tacet (`_reentry` reads the entry, keyed by bar). One per re-entering voice; a
    voice the span seats T again rests on and does not re-enter. Never the RUNNER: a runner is never scripted,
    and a voice back from a tacet that takes the figure is a carrier change, whose entry `_carrier_changes`
    emits -- counting it here too would double it. (The S4.4 rule that a T seat is never the next runner, which
    made the exclusion vacuous, was withdrawn by the operator on 2026-09-24; the `preludes` grammar's prelude 1000
    in C hands the figure to its resting voice.) Across a gap (a cadence) there is no boundary to re-enter at.
    Public: the S1.4 dark reporter reads its boundaries here, never restated (A007)."""
    by_start = {fg.start_bar: fg for fg in figurations}
    out: list[tuple[int, int, str]] = []
    for fg in sorted(figurations, key=lambda f: f.start_bar):
        prev = _span_ending_at(by_start=by_start, bar=fg.start_bar - 1)
        if prev is None:
            continue
        assert prev.texture is not None and fg.texture is not None, (
            f"the span at bar {prev.start_bar if prev.texture is None else fg.start_bar} carries no planned texture: "
            f"a voice back from a tacet is read off adjacent spans' seats (prelude_voices.md S4.5, S1.4) -- every "
            f"span of a spun-path Form is stamped by planner.texture_plan before the register plan (L021)")
        out.extend((fg.start_bar, s.voice, s.material) for s in fg.texture.seats
                   if s.klass != SEAT_CLASS_RUNNER and s.role != SEAT_ROLE_TACET
                   and s.voice in prev.texture.tacet_voices)
    return out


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
