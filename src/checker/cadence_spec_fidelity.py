# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Check C5 cadence_spec_sounds (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6): does each planned cadence SOUND its
CadenceSpec -- its type, key, suspension and third -- read from the spec through theory primitives, never from the
cadence stage's rendering? It is the CONTENT check behind the survival checks C1 and C3.

**Which onsets** (``cadence_reading.moments``, over the FINAL notes in the cadence's bars
[(bar - bars) * bar_length, bar * bar_length)): the BASS is the lowest note sounding at a time point, the SOPRANO the
highest; the ARRIVAL is the last onset in those bars at which the bass is attacked, and the PENULTIMATE HARMONY is the
bass attacked before it. The ARRIVAL SONORITY is every note sounding at the arrival's instant.

| type | what must sound |
|---|---|
| PAC | penultimate bass 5, arrival bass 1; soprano at the arrival on 1; the sonority holds the tonic's third of ``third_quality`` (else of the key's mode) and not the other |
| IAC | bass 5 -> 1; soprano on 3 or 5 |
| HC | arrival bass 5; the sonority holds the leading tone |
| DC | bass 5 -> 6; the sonority is tones of vi (VI in minor) |
| PHRYGIAN | bass b6 -> 5 down a semitone; the sonority is tones of V |
| ``suspension`` 4-3 / 7-6 / 9-8 | a note above a bass attack before the arrival, at that interval (compound allowed; the ninth compound), held from earlier or re-struck from the same pitch in its part, whose next note in its part is a step down inside the cadence |
| the final (bar > body_bars) | ``local_key`` == ``home_key`` |

A missing third at an interior stamp recording a support rest is THIRDLESS_I (pending R7); every other breach is
UNRECORDED -- no deviation member excuses a cadence of the wrong content.
"""
from fractions import Fraction

from checker.cadence_reading import Moments, bass_degree_pcs, moments, resolution, sounding, with_mode, where
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.domain import CadenceSpec, Note
from common.domain_deviation import Deviation
from theory.grid_harmony import dominant_triad_pcs, triad_pcs
from theory.harmony_scale import parse_key, scale_pcs

# The suspension's dissonance above the bass, as semitones mod 12, and the least compound size (the ninth only).
_SUSPENSION: dict[str, tuple[frozenset[int], int]] = {
    "4-3": (frozenset({5}), 0), "7-6": (frozenset({10, 11}), 0), "9-8": (frozenset({1, 2}), 13)}
Fault = tuple[str, bool]   # what was measured, and whether it is the tonic's missing third (THIRDLESS_I's reading)
_STEP_DOWN: frozenset[int] = frozenset({1, 2})
_SEMITONE: int = 1
_BASS: dict[str, tuple[str | None, str]] = {"PAC": ("5", "1"), "IAC": ("5", "1"), "HC": (None, "5"),
                                            "DC": ("5", "6"), "PHRYGIAN": ("b6", "5")}


def _bass_faults(c: CadenceSpec, m: Moments) -> list[Fault]:
    want_pre, want_at = _BASS[c.cadence_type]
    pcs: dict[str, int] = bass_degree_pcs(c.local_key)
    pre: int | None = None if m.penult is None else m.penult.pitch % 12  # lawcheck: L028 pc
    at: int = m.arrival_bass.pitch % 12  # lawcheck: L028 pc
    out: list[Fault] = [(f"penultimate bass pc {pre}, not {want_pre}", False)] if (
        want_pre is not None and pre != pcs[want_pre]) else []
    out += [(f"arrival bass pc {at}, not {want_at}", False)] if at != pcs[want_at] else []
    semitone: bool = m.penult is not None and m.penult.pitch - m.arrival_bass.pitch == _SEMITONE
    return out + ([("the bass does not fall a semitone onto 5", False)]
                  if c.cadence_type == "PHRYGIAN" and not semitone else [])


def _third(key: str, quality: str) -> int:
    """The pitch class of the tonic triad's third of *quality* on *key*'s root."""
    root, mode = parse_key(key=key)
    (third,) = triad_pcs(with_mode(key, quality), 1).difference({root, scale_pcs(root, mode)[4]})
    return third


def _sonority_faults(c: CadenceSpec, at: set[int], top: int) -> list[Fault]:
    root, mode = parse_key(key=c.local_key)
    scale: tuple[int, ...] = scale_pcs(root, mode)
    quality: str = c.third_quality or mode
    right, wrong = _third(c.local_key, quality), _third(c.local_key, "minor" if quality == "major" else "major")
    rules: dict[str, list[Fault]] = {
        "PAC": ([(f"soprano pc {top} is not 1", False)] if top != root else [])
               + ([(f"the tonic's {quality} third {right} is missing", True)] if right not in at else [])
               + ([(f"the tonic's other third {wrong} sounds", False)] if wrong in at else []),
        "IAC": [(f"soprano pc {top} is neither 3 nor 5", False)] if top not in (scale[2], scale[4]) else [],
        "HC": [(f"the leading tone {scale[6]} is missing", False)] if scale[6] not in at else [],
        "DC": [(f"pcs {sorted(at)} are not all of vi {sorted(triad_pcs(c.local_key, 6))}", False)]
              if not at <= triad_pcs(c.local_key, 6) else [],
        "PHRYGIAN": [(f"pcs {sorted(at)} are not all of V", False)] if not at <= dominant_triad_pcs(c.local_key) else []}
    return rules[c.cadence_type]


def _suspended(notes: list[Note], c: CadenceSpec, m: Moments, lo: Fraction, hi: Fraction) -> bool:
    """Whether the spec's suspension sounds over a bass attack in [lo, arrival) (module docstring)."""
    classes, least = _SUSPENSION[c.suspension]
    for t in sorted({n.onset for n in notes if lo <= n.onset < m.arrival}):
        here: list[Note] = sounding(notes, t)
        bass: Note = min(here, key=lambda n: n.pitch)
        if bass.onset != t:
            continue
        for n in (n for n in here if (n.pitch - bass.pitch) % 12 in classes and n.pitch - bass.pitch >= least):  # lawcheck: L028 pc
            line: list[Note] = sorted((x for x in notes if x.voice == n.voice), key=lambda x: x.onset)
            i: int = line.index(n)
            held: bool = n.onset < t or (i > 0 and line[i - 1].pitch == n.pitch and line[i - 1].onset
                                         + line[i - 1].duration == n.onset)
            if held and i + 1 < len(line) and line[i + 1].onset < hi and n.pitch - line[i + 1].pitch in _STEP_DOWN:
                return True
    return False


def _cadence_breaches(inp: FidelityInput, c: CadenceSpec, home_key: str) -> list[FidelityBreach | None]:
    lo, hi = (c.bar - c.bars) * inp.bar, c.bar * inp.bar
    m: Moments | None = moments(inp.notes, lo, hi)
    final: bool = c.bar > inp.plan.body_bars
    faults: list[Fault] = [(f"the final is in {c.local_key}, the home key is {home_key}", False)] if (
        final and c.local_key != home_key) else []
    if m is None:
        faults.append((f"no bass is attacked in bars {c.bar - c.bars + 1}-{c.bar}", False))
    else:
        here: list[Note] = resolution(inp.notes, m, hi)
        last: Fraction = max(n.onset for n in here)
        top: Note = max(sounding(here, last), key=lambda n: n.pitch)   # the soprano's final note
        at: set[int] = {n.pitch % 12 for n in here}  # lawcheck: L028 pc
        faults += _bass_faults(c, m) + _sonority_faults(c, at, top.pitch % 12)  # lawcheck: L028 pc
        faults += [(f"no {c.suspension} suspension sounds before the arrival", False)] if (
            c.suspension is not None and not _suspended(list(inp.notes), c, m, lo, hi)) else []
    rested: bool = any(r.bar == c.bar and any(d.member == Deviation.THIRDLESS_I for d in r.deviations)
                       for r in inp.record.stamps)
    return [classify(fact="C5", bar=c.bar, part=None, detail=f"{c.cadence_type} in {c.local_key}"
                     f"{'' if m is None else ' arriving ' + where(m.arrival, inp.bar)}: {text}",
                     member=Deviation.THIRDLESS_I if rested and thirdless else None) for text, thirdless in faults]


def cadence_spec_breaches(inp: FidelityInput, home_key: str) -> list[FidelityBreach]:
    """Every C5 breach of *inp*: each planned cadence against its CadenceSpec (module docstring)."""
    return [b for c in inp.plan.cadences for b in _cadence_breaches(inp, c, home_key) if b is not None]
