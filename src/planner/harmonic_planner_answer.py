# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units

"""The harmony of an entry with KEY WINDOWS: the exposition's tonal answer (#0436), whose notes
answered at the fourth sound in the home key and the rest in the dominant. Split from
harmonic_planner_lines (M008)."""
from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair
from planner.harmonic_planner_lines import _best_fit_root
from planner.harmonic_planner_proto import Proto, _bar_window

# A note answered at the fourth, read in the home key: its subject degree lifted a fourth (three steps).
_FOURTH_LIFT: int = 3


def _entry_window_protos(
    bar: int,
    entry: EntrySpec,
    bl: Fraction,
    pair: GeneratedSubjectPair,
) -> list[Proto]:
    """One prototype per KEY WINDOW of the entry inside this bar (#0436): the exposition's tonal
    answer sounds its notes answered at the fourth in the home key and the rest in the dominant
    (`EntrySpec.key_windows`), and the checker reads each note's slot at its onset, so each window
    is its own slot. The root is the best fit of the answer's degrees, read in the window's key,
    at the window start and at the bar's strong beats inside it; the window's tonic when none."""
    bar_start, bar_end = _bar_window(bar=bar, bl=bl)
    entry_start: Fraction = (entry.bar - 1) * bl
    entry_end: Fraction = entry_start + entry.entry_bars * bl
    bounds: list[Fraction] = [entry_start + offset for offset, _ in entry.key_windows] + [entry_end]
    protos: list[Proto] = []
    for (_, key), lo, hi in zip(entry.key_windows, bounds, bounds[1:]):
        start, end = max(lo, bar_start), min(hi, bar_end)
        if start >= end:
            continue
        # A window in the home key answers at the fourth: the subject's degree + 3 in that key.
        lift: int = 0 if key == entry.local_key else _FOURTH_LIFT
        samples: list[Fraction] = [t for t in (start, bar_start, bar_start + bl / 2) if start <= t < end]
        degrees: list[int] = [((d - 1 + lift) % 7) + 1  # lawcheck: L028 diatonic-degree wrap (an identity)
                              for d in _sounding_degrees(pair=pair, offsets=[t - entry_start for t in samples])]
        root: int | None = _best_fit_root(degrees=degrees)
        protos.append(Proto(
            start=start, end=end, local_key=key, root_degree=root if root is not None else 1,
            force_dominant=False, secondary_target=None,
            numeral_override=None, is_dominant_prep=False,
        ))
    return protos


def _sounding_degrees(*, pair: GeneratedSubjectPair, offsets: list[Fraction]) -> list[int]:
    """The subject degree sounding at each offset from its start (offsets past its end are skipped)."""
    out: list[int] = []
    for offset in offsets:
        t: Fraction = Fraction(0)
        for d, dur in zip(pair.subject_degrees, pair.subject_durations):
            if t <= offset < t + dur:
                out.append(d)
                break
            t += dur
    return out
