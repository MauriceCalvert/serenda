"""HOW FAR APART a movement's entries sit, and what shape that spacing has.

The ruler W1's composed seeds are held to (D018: no PERIOD shared by every seed, which is a
claim about the DISTRIBUTION, not about whether Bach ever runs one -- BWV 773 runs ~2 bars
for eight of twelve gaps and that is a fact this module must be able to state).

The three classes are defined RELATIVE TO THE SUBJECT, not in absolute bars, because that is
the only definition that survives a metre change: a gap shorter than the subject means the
next entry begins before this one has finished, which is a stretto whatever the metre, and a
gap of twice the subject or more means the texture left the subject and came back. The
middle class is the LINK -- the ordinary one-after-another spacing that the ground is made
of. Nothing here decides anything: the bins are a report grid and the classes are a
vocabulary, both stated so W1's five-seed test and this measurement mean the same words.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.form.entry_population import Entry

# Bin edges in bars, half-open [lo, hi). A REPORT GRID -- it groups a distribution for a
# reader and decides nothing; the per-work lists beside it carry every gap unbinned.
_BIN_EDGES: tuple[Fraction, ...] = (
    Fraction(0), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3), Fraction(5),
    Fraction(8))
BINS: tuple[str, ...] = ("0-0.5", "0.5-1", "1-2", "2-3", "3-5", "5-8", "8+")
# A gap of twice the subject or more has left the subject behind and come back.
_STRETCH_MULTIPLE: int = 2
CLASSES: tuple[str, ...] = ("pile", "link", "stretch")


def _chosen(entries: tuple[Entry, ...], *, exact_only: bool) -> tuple[Entry, ...]:
    return tuple(e for e in entries if e.exact) if exact_only else entries


def gaps_whole_notes(*, entries: tuple[Entry, ...], exact_only: bool) -> tuple[Fraction, ...]:
    """Successive entry-to-entry distances in whole notes."""
    chosen = _chosen(entries, exact_only=exact_only)
    return tuple(b.off_lo - a.off_lo for a, b in zip(chosen, chosen[1:]))


def gaps_in_bars(*, entries: tuple[Entry, ...], bar_length: Fraction,
                 exact_only: bool) -> tuple[Fraction, ...]:
    """The same gaps in bars of the movement's OWN metre -- the only comparable unit."""
    assert bar_length > 0, f"bar length must be positive, got {bar_length}"
    return tuple(gap / bar_length
                 for gap in gaps_whole_notes(entries=entries, exact_only=exact_only))


def classify(*, gaps_whole_notes: tuple[Fraction, ...],
             subject_whole_notes: Fraction) -> tuple[str, ...]:
    """Each gap as `pile` (shorter than the subject), `stretch` (twice it or more) or `link`."""
    assert subject_whole_notes > 0, (
        f"a subject length must be positive to classify a gap against it, got "
        f"{subject_whole_notes}")
    return tuple("pile" if gap <= subject_whole_notes
                 else "stretch" if gap >= _STRETCH_MULTIPLE * subject_whole_notes
                 else "link"
                 for gap in gaps_whole_notes)


def histogram(*, gaps_bars: tuple[Fraction, ...]) -> dict[str, int]:
    """The gaps binned on the report grid. Every bin appears, zero included."""
    out: dict[str, int] = {name: 0 for name in BINS}
    for gap in gaps_bars:
        assert gap >= 0, f"a gap cannot be negative, got {gap}"
        inside = [i for i, lo in enumerate(_BIN_EDGES)
                  if gap >= lo and (i + 1 == len(_BIN_EDGES) or gap < _BIN_EDGES[i + 1])]
        out[BINS[inside[0]]] += 1
    return out


def bin_shares(*, gaps_bars: tuple[Fraction, ...]) -> dict[str, float]:
    """One work's histogram as shares of its own gaps -- what a per-work envelope pools."""
    counts: dict[str, int] = histogram(gaps_bars=gaps_bars)
    total: int = sum(counts.values())
    assert total, "a work with no gap has no bin shares; report it as absent, never as zeros"
    return {name: counts[name] / total for name in BINS}


def piles(*, entries: tuple[Entry, ...], subject_whole_notes: Fraction,
          exact_only: bool) -> tuple[tuple[int, Fraction, Fraction], ...]:
    """Maximal runs of two or more entries whose every successive gap is a `pile` gap:
    `(size, first offset, last offset)`."""
    chosen = _chosen(entries, exact_only=exact_only)
    classes = classify(
        gaps_whole_notes=gaps_whole_notes(entries=entries, exact_only=exact_only),
        subject_whole_notes=subject_whole_notes)
    out: list[tuple[int, Fraction, Fraction]] = []
    start: int = 0
    for index, name in enumerate([*classes, "link"]):
        if name == "pile":
            continue
        if index > start:
            out.append((index - start + 1, chosen[start].off_lo, chosen[index].off_lo))
        start = index + 1
    return tuple(out)
