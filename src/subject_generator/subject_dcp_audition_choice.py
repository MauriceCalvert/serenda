"""Choose one audition combination from a subject's certified receipt.

The audition is the combination the catalogue records and the composer plays, so its order leads with HARMONY
(operator 2026-12-15): the fewest countersubject notes struck on a beat outside the skeleton's chord
(`subject_dcp_off_chord.row_off_chord`), then the audition's own qualities."""
from fractions import Fraction

from counterpoint.cs_motif_cells import has_melodic_echo
from counterpoint.subject_accent_preference import AccentCost, accent_cost
from midi.subject_demo import build_demo
from output.subject_demo_mx_layout import place_sections
from subject_generator.subject_dcp_audition_quality import biting_overlap, shape_cost
from subject_generator.subject_dcp_off_chord import row_off_chord
from subject_generator.subject_dcp_render import pair_from_survivor

_STRETTO_FIELDS: dict[str, str] = {
    "stretto": "stretto_offsets",
    "mirror-stretto": "inversion_stretto_offsets",
}
_EXCHANGE_INTERVALS: dict[str, int] = {"octave": 8, "tenth": 10, "twelfth": 12}
DEVICE_CHOICES: tuple[str, ...] = (*_STRETTO_FIELDS, *_EXCHANGE_INTERVALS)


def choose_audition(rows: list[dict], *, frame: dict, device: str | None) -> dict | None:
    """Select a matching take, with a stable tie-break independent of receipt order."""
    assert device is None or device in DEVICE_CHOICES, f"unknown audition device {device!r}"
    return min((row for row in rows if _matches(row, device)),
               key=lambda row: _audition_key(row, frame=frame, device=device), default=None)


def ordered_auditions(rows: list[dict], *, frame: dict, device: str | None) -> list[dict]:
    return sorted((row for row in rows if _matches(row, device)),
                  key=lambda row: _audition_key(row, frame=frame, device=device))


def _matches(row: dict, device: str | None) -> bool:
    if device in _STRETTO_FIELDS:
        return bool(row.get(_STRETTO_FIELDS[device]))
    if device in _EXCHANGE_INTERVALS:
        return _EXCHANGE_INTERVALS[device] in (row.get("invertible_at") or ())
    return True


def _audition_key(row: dict, *, frame: dict, device: str | None) -> tuple:
    return (row_off_chord(row, frame=frame), _device_missing(row, device), biting_overlap(row, frame), shape_cost(row),
            _voices_without_echo(row, frame),
            _device_key(row, frame=frame, device=device), -_device_count(row),
            _independence(row), row["stem"])


def _device_missing(row: dict, device: str | None) -> bool:
    return device is None and not _device_count(row)


def _device_count(row: dict) -> int:
    return len(row.get("invertible_at") or ()) + sum(bool(row.get(field)) for field in _STRETTO_FIELDS.values())


def _voices_without_echo(row: dict, frame: dict) -> int:
    return sum(not has_melodic_echo(
        durations=[Fraction(d) for d in row[f"{voice}_durations"]],
        levels=row[f"{voice}_pitch_levels"], metre=tuple(frame["metre"]))
        for voice in ("cs", "cs2") if row.get(f"{voice}_pitch_levels"))


def _device_key(row: dict, *, frame: dict, device: str | None) -> tuple:
    if device in _STRETTO_FIELDS:
        quality, overlap = max((entry["quality"], entry["overlap"]) for entry in row[_STRETTO_FIELDS[device]])
        return -quality, -overlap
    if device in _EXCHANGE_INTERVALS:
        costs = _exchange_costs(row, frame=frame, interval=_EXCHANGE_INTERVALS[device])
        return max(costs), min(costs)
    return ()


def _exchange_costs(row: dict, *, frame: dict, interval: int) -> tuple[AccentCost, AccentCost]:
    """Price the upright and exchange exactly where the demo seats and plays them."""
    pair, brief = pair_from_survivor(row=row, frame=frame)
    timeline = build_demo(pair, brief)
    prefixes = ("Upright ", f"Invertible @ {interval} ")
    costs = []
    for (_, label), section in zip(timeline.markers, place_sections(timeline), strict=True):
        if label.partition(". ")[2].startswith(prefixes):
            tones = [(ev.onset, ev.onset + ev.duration, ev.pitch)
                     for line in section.lines.values() for ev in line]
            costs.append(accent_cost(tones, metre=timeline.metre))
    assert len(costs) == len(prefixes), f"{row['stem']} has no audible upright and {interval} exchange"
    return costs[0], costs[1]


def _independence(row: dict) -> tuple[Fraction, Fraction]:
    """Compare rhythmic interlock and change rates, accounting for denser lines."""
    subject = len(row["subject_durations"])
    cs1 = len(row["cs_durations"])
    cs2 = len(row.get("cs2_durations") or ())
    interlock = row.get("cs_dovetail", 0) + row.get("cs2_dovetail", 0)
    changes = row.get("cs_rhythm_changes", 0) + row.get("cs2_rhythm_changes", 0)
    return (Fraction(-interlock, subject + cs1 + cs2),
            Fraction(-changes, max(1, cs1 - 1) + (cs2 - 1 if cs2 > 0 else 0)))
