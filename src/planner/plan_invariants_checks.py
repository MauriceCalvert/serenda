"""Private coverage/entry checks extracted from plan_invariants (M008 split).

These are the shared owner-map builders and assert-groups that the public
validators in plan_invariants call back into. They carry no new logic -- each
body is a verbatim move of a block that used to live inline in
validate_plan_invariants / validate_figuration_invariants, so the checks, their
order, and their raised messages are unchanged. The split exists only to keep
each function within the M008 statement cap; plan_invariants imports these back
so its public API (validate_plan_invariants, validate_figuration_invariants,
...) is untouched.
"""
from common.domain import CadenceSpec, EntrySpec, EpisodeSpec


def _entry_range(e: EntrySpec) -> range:
    return range(e.bar, e.bar + e.entry_bars)


def _episode_range(ep: EpisodeSpec) -> range:
    return range(ep.start_bar, ep.start_bar + ep.bars)


def _cadence_range(c: CadenceSpec) -> range:
    return range(c.bar - c.bars + 1, c.bar + 1)


def build_plan_owners(
    *,
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> dict[int, list[str]]:
    """Build the imitative coverage map: bar -> owning sections."""
    owners: dict[int, list[str]] = {b: [] for b in range(1, total_bars + 1)}
    for e in entries:
        for b in _entry_range(e):
            assert 1 <= b <= total_bars, f"entry bar {b} out of bounds"
            owners[b].append(f"Entry@{e.bar}")
    for ep in episodes:
        for b in _episode_range(ep):
            assert 1 <= b <= total_bars, f"episode bar {b} out of bounds"
            owners[b].append(f"Episode@{ep.start_bar}")
    for c in cadences:
        for b in _cadence_range(c):
            assert 1 <= b <= total_bars, f"cadence bar {b} out of bounds"
            owners[b].append(f"Cadence@{c.bar}")
    return owners


def assert_coverage(
    *,
    owners: dict[int, list[str]],
    gap_label: str,
    overlap_label: str,
) -> None:
    """Raise on any uncovered bar (gap) or multiply-owned bar (overlap).

    gap_label / overlap_label prefix the messages ("Coverage"/"Section" for the
    imitative plan, "Figuration coverage"/"Figuration section" for figuration),
    so the raised strings stay byte-identical to the two former inline blocks."""
    gaps: list[int] = [b for b, o in owners.items() if len(o) == 0]
    if gaps:
        raise ValueError(f"{gap_label} gaps at bars {gaps} (formal_plan.als NoGaps)")
    overlaps: list[str] = [
        f"bar {b}: {' + '.join(o)}" for b, o in owners.items() if len(o) > 1
    ]
    if overlaps:
        raise ValueError(
            f"{overlap_label} overlaps (formal_plan.als no_cross_overlap): "
            + "; ".join(overlaps)
        )


def assert_voice_coverage(
    *,
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    voice_count: int,
) -> None:
    """Voice coverage and lead-voice index validity (imitative plan only)."""
    leads: set[int] = {e.lead_voice for e in entries}
    for v in range(voice_count):
        if v not in leads:
            raise ValueError(
                f"voice {v} never leads an entry (formal_plan.als AllVoicesCovered)"
            )
    for e in entries:
        if not 0 <= e.lead_voice < voice_count:
            raise ValueError(f"entry lead_voice {e.lead_voice} out of range")
    for ep in episodes:
        if not 0 <= ep.lead_voice < voice_count:
            raise ValueError(f"episode lead_voice {ep.lead_voice} out of range")
    if len(entries) < voice_count:
        raise ValueError(
            f"{len(entries)} entries < {voice_count} voices "
            f"(formal_plan.als EntryCountAtLeastVoices)"
        )
