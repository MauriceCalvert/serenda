# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Check C2 stamp_chord_filled_by_type (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6): does an interior cadence's
CHORD SUPPORT fill the cadence type's chords in its key, in every part the stamp leaves free?

The record first, against the notes: every recorded support note sounds (or reaches what sounds through a recorded
edit chain), every note a free part attacks in the stamp's bars is a recorded support note, a part recorded resting
sounds nothing there and a silent free part is recorded resting -- a recorded support rest is SUPPORT_REST (pending
R7). Then the sound, against the CadenceSpec read through theory primitives (``cadence_reading.cadence_chords``):

- every support note attacking in the penultimate harmony's run is a tone of the type's chord before the arrival, and
  every one attacking at or after the arrival a tone of the chord at it (a support under an earlier, predominant bass
  is outside the type's chords and unread);
- at every time point of the V (the penultimate run for PAC/IAC/DC, the arrival on for HC/PHRYGIAN) the key's leading
  tone sounds in at most one part, and in one part somewhere;
- the resolution chord's third (either quality: C5 reads which) sounds at the arrival, for the types resolving off V.
  A missing third is THIRDLESS_I (pending R7) where the stamp records a support rest, else UNRECORDED (the record has
  no THIRDLESS_I field of its own).
"""
from fractions import Fraction

from checker.cadence_reading import Moments, bass_degree_pcs, cadence_chords, leading_pc, moments, note_breach
from checker.cadence_reading import resolution, sounding, where
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.domain import CadenceSpec, Note
from common.domain_deviation import Deviation
from common.domain_realisation_entry import StampRealisation
from theory.grid_harmony import dominant_triad_pcs

_THIRDS: tuple[int, int] = (3, 4)   # a minor and a major third above the chord's root, in semitones


def _record_breaches(inp: FidelityInput, c: CadenceSpec, row: StampRealisation, support: list[Note]
                     ) -> list[FidelityBreach | None]:
    """The recorded support and rests against the free parts' notes in the stamp's bars."""
    recorded = {(b.voice, b.onset): b for b in row.support}
    out: list[FidelityBreach | None] = [note_breach(inp, fact="C2", bar=c.bar, key=k, want=(b.pitch, b.duration),
                                                    sounding=[n for n in support if (n.voice, n.onset) == k],
                                                    thematic=False) for k, b in recorded.items()]
    out += [classify(fact="C2", bar=c.bar, part=n.voice, member=None, detail=f"{where(n.onset, inp.bar)}: a free "
                     f"part's note {n.pitch} that no support row records") for n in support
            if (n.voice, n.onset) not in recorded]
    free: list[int] = [v for v in range(inp.plan.voice_count) if v not in dict(row.seats)]
    for v in free + [v for v in row.rests if v not in free]:
        sounds: bool = any(n.voice == v for n in support)
        rested: bool = v in row.rests
        member: Deviation | None = Deviation.SUPPORT_REST if rested and not sounds and v in free else None
        silent: bool = not sounds and not any(b.voice == v for b in row.support)
        out += [classify(fact="C2", bar=c.bar, part=v, member=member, detail=(
            f"part {v} recorded {'resting' if rested else 'supporting'}; it {'sounds' if sounds else 'rests'} "
            f"under the stamp{'' if v in free else ', a stamp part'}"))] if rested or silent else []
    return out


def _tone_breaches(inp: FidelityInput, c: CadenceSpec, m: Moments, support: list[Note]) -> list[FidelityBreach | None]:
    pre, res = cadence_chords(c)
    out: list[FidelityBreach | None] = []
    for n in support:
        chord, name = (res, "resolution") if n.onset >= m.arrival else (pre, "penultimate") if (
            m.penult_start is not None and n.onset >= m.penult_start) else (None, "")
        out += [classify(fact="C2", bar=c.bar, part=n.voice, member=None, detail=(
            f"{where(n.onset, inp.bar)}: support {n.pitch} is no tone of the {c.cadence_type} {name} chord "
            f"{sorted(chord)} in {c.local_key}"))] if chord is not None and n.pitch % 12 not in chord else []  # lawcheck: L028 pc
    return out


def _leading_breaches(inp: FidelityInput, c: CadenceSpec, m: Moments, hi: Fraction) -> list[FidelityBreach | None]:
    v_pre: bool = cadence_chords(c)[0] == dominant_triad_pcs(c.local_key)
    lo, end = (m.penult_start, m.arrival) if v_pre else (m.arrival, hi)
    lo = m.arrival if lo is None else lo
    lt: int = leading_pc(c.local_key)
    points = sorted({lo} | {n.onset for n in inp.notes if lo <= n.onset < end}) if lo < end else []
    count = {t: sum(1 for n in sounding(inp.notes, t) if n.pitch % 12 == lt) for t in points}  # lawcheck: L028 pc
    twice = [t for t, k in count.items() if k > 1]
    return [classify(fact="C2", bar=c.bar, part=None, member=None, detail=(
        f"the V of the {c.cadence_type} in {c.local_key} sounds its leading tone "
        f"{'twice at ' + where(twice[0], inp.bar) if twice else 'nowhere'}"))] if twice or not any(count.values()) else []


def _third_breaches(inp: FidelityInput, c: CadenceSpec, m: Moments, row: StampRealisation) -> list[FidelityBreach | None]:
    if c.cadence_type not in ("PAC", "IAC", "DC"):
        return []
    root: int = bass_degree_pcs(c.local_key)["6" if c.cadence_type == "DC" else "1"]
    thirds: set[int] = {(root + s) % 12 for s in _THIRDS}  # lawcheck: L028 pitch class, one unit
    if any(n.pitch % 12 in thirds for n in resolution(inp.notes, m, c.bar * inp.bar)):  # lawcheck: L028 pc
        return []
    thirdless: bool = any(d.member == Deviation.THIRDLESS_I for d in row.deviations)
    return [classify(fact="C2", bar=c.bar, part=None, member=Deviation.THIRDLESS_I if thirdless else None,
                     detail=f"the {c.cadence_type}'s resolution at {where(m.arrival, inp.bar)} sounds no third")]


def stamp_chord_breaches(inp: FidelityInput, c: CadenceSpec, row: StampRealisation) -> list[FidelityBreach | None]:
    """Every C2 breach of the interior cadence *c* placed as *row* (module docstring)."""
    lo, hi = (c.bar - c.bars) * inp.bar, c.bar * inp.bar
    seats: dict[int, int] = dict(row.seats)
    support: list[Note] = [n for n in inp.notes if n.voice not in seats and lo <= n.onset < hi]
    m: Moments | None = moments(inp.notes, lo, hi)
    if m is None:
        return _record_breaches(inp, c, row, support) + [classify(
            fact="C2", bar=c.bar, part=None, member=None, detail=f"no bass is attacked in bars {c.bar - c.bars + 1}-{c.bar}")]
    return (_record_breaches(inp, c, row, support) + _tone_breaches(inp, c, m, support)
            + _leading_breaches(inp, c, m, hi) + _third_breaches(inp, c, m, row))
