# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The subject description a musician reads above the demonstration score.

The same facts the Composer's Subject tab shows in its right-hand pane (key, note count,
harmony, certified invertibility, certified strettos, recorded faults), set as short prose
for a professional musician: no seeds, no ids, no checker vocabulary. A pure function of the
`GeneratedSubjectPair` plus the few facts the pair does not carry (the harmonic skeleton and
the recorded faults, which live in the catalogue row).
"""
from fractions import Fraction
from math import floor
from typing import Sequence

from common.domain import GeneratedSubjectPair
from output.subject_demo_spell import mode_of

_INTERVAL_NAME: dict[int, str] = {8: "octave", 10: "tenth", 12: "twelfth", 15: "double octave"}
_COUNT_WORD: dict[int, str] = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven",
    8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}
_TONIC: dict[str, str] = {"major": "C major", "minor": "A minor"}


def _count(n: int) -> str:
    return _COUNT_WORD.get(n, str(n))


def _plural(n: int, noun: str) -> str:
    return f"{_count(n)} {noun}" + ("" if n == 1 else "s")


def _join(items: Sequence[str]) -> str:
    """'a', 'a and b', 'a, b and c'."""
    assert items, "nothing to join"
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def interval_name(size: int) -> str:
    return _INTERVAL_NAME.get(size, f"{size}th")


def delay_text(offset: Fraction, metre: tuple[int, int]) -> str:
    """A stretto delay as a player counts it: '1 bar', '2 beats', '1 bar and 2 beats'."""
    beats: Fraction = offset * metre[1]  # lawcheck: L028 whole notes x beats-per-whole = a beat count
    bars: int = floor(beats / metre[0])  # lawcheck: L028 beat count / beats per bar = whole bars
    rest: Fraction = beats - bars * metre[0]  # lawcheck: L028 beats left over after the whole bars
    parts: list[str] = []
    if bars:
        parts.append(_plural(bars, "bar"))
    if rest or not bars:
        parts.append(_plural(int(rest), "beat") if rest.denominator == 1
                     else f"{float(rest):.1f} beats")
    return " and ".join(parts)


def _stretto_list(rows: Sequence[tuple[Fraction, float, float]], metre: tuple[int, int]) -> str:
    return "; ".join(
        f"{delay_text(Fraction(off), metre)} (overlap {round(100 * ov)}%, quality {round(100 * q)}%)"
        for off, ov, q in sorted(rows, key=lambda r: r[0]))


def describe_subject(
    pair: GeneratedSubjectPair, *, bars: int | None = None,
    harmony: Sequence[str] = (), faults: Sequence[str] | None = None,
) -> list[str]:
    """The description as paragraphs (one string each). *bars* is the subject's length in bars
    when known; *harmony* the harmonic skeleton; *faults* the catalogue's recorded faults
    (None = not recorded, so nothing is claimed)."""
    mode: str = mode_of(pair.home_key)
    num, den = pair.metre
    notes: int = len(pair.subject_degrees)
    span: str = f"{_plural(bars, 'bar')} of " if bars else ""
    zones = pair.zones
    answer: str = "tonal (the dominant-tonic mutation of a fugal answer)" \
        if pair.answer_type == "tonal" else "real (an exact transposition)"
    paragraphs: list[str] = [
        f"Subject: {span}{num}/{den}, {_plural(notes, 'note')}, shown in {_TONIC[mode]} -- the "
        f"subject is stored by scale degree and may be transposed to any key. Its answer is "
        f"{answer}. The first {_plural(zones.kopfmotiv_end, 'note')} are the head "
        f"(Kopfmotiv), the next {zones.fortspinnung_end - zones.kopfmotiv_end} spin it out "
        f"(Fortspinnung) and the remaining {zones.kadenz_end - zones.fortspinnung_end} close "
        f"on the cadence."
        + (f" Harmonic outline: {' - '.join(harmony)}." if harmony else "")
    ]
    voices: str = "two countersubjects" if pair.cs2_degrees is not None else "one countersubject"
    if pair.invertible_at:
        names: list[str] = [interval_name(i) for i in sorted(pair.invertible_at)]
        paragraphs.append(
            f"Counterpoint: this frame carries {voices}. The countersubject is invertible at the "
            f"{_join(names)}: the voices may be exchanged, the countersubject lying above or "
            f"below the subject, and the result stays correct counterpoint.")
    else:
        paragraphs.append(f"Counterpoint: this frame carries {voices}; no invertible "
                          f"exchange is certified.")
    strettos: list[str] = []
    if pair.stretto_offsets:
        strettos.append("direct stretto (the subject answered by a delayed copy of itself) at "
                        + _stretto_list(pair.stretto_offsets, pair.metre))
    if pair.inversion_stretto_offsets:
        strettos.append("mirror stretto (the subject against its own inversion) at "
                        + _stretto_list(pair.inversion_stretto_offsets, pair.metre))
    paragraphs.append(
        ("Stretto, certified delays: " + "; and ".join(strettos) + ". Overlap is the share of "
         "the subject sounding against its entry; quality scores how well the two lines "
         "combine.") if strettos else "Stretto: none certified.")
    if faults is not None:
        paragraphs.append("Recorded faults: " + (", ".join(faults) if faults else "none") + ".")
    return paragraphs
