# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Diminish a realised fragment into a flowing figured line (design S16).

The D3 exchange seats a ~1-bar transposed fragment (a head/cell of the subject and its
countersubject). Its raw structural rhythm is sparse -- a few notes then a rest over the rep --
against a figured 16th surround, which the ear rejects. This DIMINISHES the fragment: the
structural pitches stay on their onsets (the motif's skeleton on the beat), and the gaps between
them and the tail out to the rep span are filled with stepwise passing/neighbour motion
(`diminish_walk`), so the line FLOWS and no rest survives. Durations per segment are DRAWN from the
corpus note-value mix restricted to the window (`duration_window`), stable-hash deterministic (the
executor's A005 draw, `common.hashdraw`) -- never an RNG. Both directions of the fault are covered
by the candidate set: a minimal tail-fill (interior untouched) and a spread of full diminutions
with directional terminal runs; the episode layer re-certifies each with `certify_slice` and ranks
by the taste objective.
"""
from __future__ import annotations

from fractions import Fraction

from common.hashdraw import weighted_choice
from counterpoint.certify_slice import SliceVoice
from counterpoint.diminish_walk import derived_degrees, running_walk, stepwise_walk
from counterpoint.duration_window import DurationWindow

# The terminal running fill's excursion band, in diatonic steps either side of the last structural
# anchor (a sixth). Keeps the figure born-in-compass (no wandering out of tessitura -> no
# physical_leap at the seam) and long enough that the reflected scale never loops a short cell
# (no literal_repeat) -- the range/repetition gate design S15(A) assigned to this integration step.
_EXCURSION: int = 4


def _draw_fill(budget: Fraction, window: DurationWindow, mix: dict[Fraction, float], token: str) -> list[Fraction]:
    """A duration sequence filling *budget* exactly, each value drawn from *mix* restricted to the
    window's legal set, stable-hash weighted per position. The grid unit is the smallest legal
    value and divides every on-grid budget, so at least one value always fits."""
    values: list[Fraction] = [d for d in window.legal_durations if d in mix]
    weights: list[float] = [mix[d] for d in values]
    assert values, f"window {list(window.legal_durations)} excludes the measured mix"
    assert budget >= 0 and (budget / window.unit).denominator == 1, f"budget {budget} off the {window.unit} grid"
    out: list[Fraction] = []
    remaining: Fraction = budget
    step: int = 0
    while remaining > 0:
        fits: list[int] = [i for i, v in enumerate(values) if v <= remaining]
        pick: Fraction = weighted_choice(
            f"{token}|{step}", [values[i] for i in fits], [weights[i] for i in fits],
        )
        out.append(pick)
        remaining -= pick
        step += 1
    return out


def _diminish_line(
    structural: SliceVoice, span: Fraction, window: DurationWindow,
    mix: dict[Fraction, float], token: str, *, interior_fill: bool, direction: int,
) -> SliceVoice:
    """One figured variant of *structural* filling *span*: structural pitches kept on their
    onsets; an interior gap filled by a stepwise walk toward the NEXT anchor (motif preserved);
    the tail out to *span* filled by a bounded running scale in *direction* (born-in-compass,
    non-looping)."""
    degs0, durs0, pls0, anchor = structural
    onsets: list[Fraction] = []
    acc: Fraction = Fraction(0)
    for d in durs0:
        onsets.append(acc)
        acc += d
    assert span >= acc, f"span {span} shorter than the fragment budget {acc}"
    m: int = len(durs0)
    durs: list[Fraction] = []
    pls: list[int] = []
    for i in range(m):
        terminal: bool = i + 1 == m
        seg_end: Fraction = span if terminal else onsets[i + 1]
        budget: Fraction = seg_end - onsets[i]
        if terminal:
            sub = _draw_fill(budget, window, mix, f"{token}|s{i}")
            seg = running_walk(pls0[i], len(sub), _EXCURSION, direction)
        elif interior_fill:
            sub = _draw_fill(budget, window, mix, f"{token}|s{i}")
            seg = stepwise_walk(pls0[i], pls0[i + 1], len(sub))
        else:
            sub, seg = [budget], [pls0[i]]        # keep the interior structural onset unsubdivided
        durs.extend(sub)
        pls.extend(seg)
    return (derived_degrees(degs0[0], pls0[0], pls), durs, pls, anchor)


def diminish_candidates(
    structural: SliceVoice, span: Fraction, window: DurationWindow,
    mix: dict[Fraction, float], token: str, count: int,
) -> list[SliceVoice]:
    """*count*+1 figured variants of *structural*: a minimal tail-fill (interior untouched, tail
    descending) plus *count* full diminutions alternating the tail run's direction. All fill
    *span* exactly -- no rest, and every tail run stays born-in-compass (design S16)."""
    out: list[SliceVoice] = [
        _diminish_line(structural, span, window, mix, f"{token}|t", interior_fill=False, direction=-1),
    ]
    for j in range(count):
        out.append(_diminish_line(
            structural, span, window, mix, f"{token}|d{j}",
            interior_fill=True, direction=1 if j % 2 else -1,  # lawcheck: L028 j is a plain loop index; its parity alternates the tail-run direction
        ))
    return out


def support_line(structural: SliceVoice, span: Fraction) -> SliceVoice:
    """The structural line as a SUPPORT under a running carrier (design S16.3, dovetail): its own
    pitches on their own onsets, the last note SUSTAINED to *span* -- a slow, stable line that
    adds NO fast figuration, so the carrier's passing tones always sound over a held note and two
    moving 16ths never collide. No rest (the tail is held, not silent)."""
    degs, durs, pls, anchor = structural
    total: Fraction = sum(durs, Fraction(0))
    assert span >= total, f"span {span} shorter than the fragment budget {total}"
    held: list[Fraction] = list(durs)
    if span > total:
        held[-1] = held[-1] + (span - total)
    return (list(degs), held, list(pls), anchor)


def dovetail_candidates(
    subject: SliceVoice, cs: SliceVoice, span: Fraction, window: DurationWindow,
    sub_mix: dict[Fraction, float], cs_mix: dict[Fraction, float], token: str, count: int,
) -> list[tuple[SliceVoice, SliceVoice]]:
    """Interlocked (subject, cs) pairs where ONE voice CARRIES a running diminution and the OTHER
    SUPPORTS its structural line, held (design S16.3). Because the support adds no fast onset, the
    two lines never both attack a 16th at once: every passing tone sounds over a held note, so the
    weak-beat two-voice collisions the checker's figuration exemption cannot see never form. The
    carrier role alternates across variants (subject runs / cs runs) and the carrier's rhythm draw
    varies per variant; the seat certification + objective pick the best."""
    sub_support: SliceVoice = support_line(subject, span)
    cs_support: SliceVoice = support_line(cs, span)
    pairs: list[tuple[SliceVoice, SliceVoice]] = []
    for j in range(count):
        direction: int = 1 if j % 2 else -1  # lawcheck: L028 j is a plain loop index; its parity alternates the carrier direction
        sub_carrier: SliceVoice = _diminish_line(
            subject, span, window, sub_mix, f"{token}|Sc{j}", interior_fill=True, direction=direction,
        )
        cs_carrier: SliceVoice = _diminish_line(
            cs, span, window, cs_mix, f"{token}|Cc{j}", interior_fill=True, direction=direction,
        )
        pairs.append((sub_carrier, cs_support))   # subject carries, CS supports
        pairs.append((sub_support, cs_carrier))   # CS carries, subject supports
    return pairs
