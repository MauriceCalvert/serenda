"""DIRECTION planning for the gesture_stream model (finding #118) -- the Bach WTC
prelude's verified single tonic-anchored arc.

Build the piece's GestureStreamPlan in the planner (A005). The DIRECTION shape is no
longer a generic symmetric arch; it is the WTC prelude's architecture as mined in
``docs/Tier3_Design/wtc_prelude_analysis`` (form_dossier.md S1-S4). A WTC prelude is a
moto perpetuo whose contrast is carried by REGISTER and NOTE-CURRENCY inside a fixed
metre -- not by a rise-fall of density. Concretely, three decoupled shapes:

  - MELODY register climbs through the fortspinnung EXCURSION to a LATE apex near the
    dominant-preparation seam (~70%), then falls to the terminal cadence -- an
    asymmetric late-apex arch, not the mid-peak symmetric arch.
  - BASS register SINKS across the piece to a low pedal and HOLDS it -- the WTC
    "register-descent pedal-gathering" (846: bass reg-lo 59->36 to seat the pedals),
    not a symmetric arch that returns to the middle.
  - DENSITY is UNIFORM busy for the whole body and THINS only in the final phrase --
    the terminal cadence "by collapse/broadening" (846: 16->9->0.2 n/bar), the
    "master contrast law": fixed currency, broken once at the close. Decoupled from
    register on purpose -- the bass descends while the currency stays busy, thinning
    only at the very end.

The per-bar direction NEEDs (tonal from the register slope, density from the phrase
schedule) bias the frozen grammar's deployment (SUCCESSION, deploy); the realiser
(figuration_gesture) then replays the plan RNG-free.
"""

from fractions import Fraction

from common.domain import GestureStreamPlan, Scoring
from gesture_stream.deploy import deploy
from gesture_stream.grammar import load_grammar

# --- WTC single-arc stage schedule (fractions of the whole piece) ----------------
# The melody's register climax and the bass's pedal-settle both land at the excursion
# -> dominant-preparation seam; the density thins across the final phrase (the terminal
# cadence). Anchored to the 846 archetype: launch ~0-22%, sequential excursion ~22-65%,
# dominant pedal ~65-76%, tonic pedal + close ~76-100% (wtc_prelude_analysis/
# form_dossier.md S1).
_APEX_FRAC: Fraction = Fraction(7, 10)   # melody register peak / bass pedal-settle seam
# Fraction of a voice's band the register swings about its centre (the ear-approved
# figuration amplitude). The bass swings the full 2x -- from near the band top down to
# its low pedal.
_SWING_FRAC: Fraction = Fraction(1, 3)
# Turns-taking CONVERSATION (P4): the bass takes the figure at the last bar of each
# phrase while the melody holds -- the running figure trades hands, always oblique.
_PHRASE_BARS: int = 4


def _phrase_fraction(bar: int, n: int) -> Fraction:
    """Bar ``bar`` (0-based) as a fraction of the piece in [0, 1]. A single-bar piece
    sits at the middle (no arc to trace)."""
    return Fraction(bar, n - 1) if n > 1 else Fraction(1, 2)


def _late_arch_signals(n: int) -> list[Fraction]:
    """Melody register CONTOUR in [-1, +1]: climb -1 -> +1 over [0, apex] (launch +
    fortspinnung excursion), then fall +1 -> -1 over [apex, 1] (retransition + terminal
    cadence). The apex is LATE (``_APEX_FRAC``), not mid -- the WTC climax sits at the
    dominant-preparation seam, so the line spends most of the piece ASCENDING."""
    assert n >= 1, f"_late_arch_signals needs >= 1 bar, got {n}"
    out: list[Fraction] = []
    for bar in range(n):
        t: Fraction = _phrase_fraction(bar, n)
        if t <= _APEX_FRAC:
            out.append(-1 + 2 * (t / _APEX_FRAC))
        else:
            out.append(1 - 2 * ((t - _APEX_FRAC) / (1 - _APEX_FRAC)))
    return out


def _gather_signals(n: int) -> list[Fraction]:
    """Bass register CONTOUR in [-1, +1]: SINK +1 -> -1 over [0, apex] (the register-
    descent pedal-gathering), then HOLD the low pedal (-1) to the close. Monotone non-
    increasing -- a directed descent to a seated pedal, never an arch."""
    assert n >= 1, f"_gather_signals needs >= 1 bar, got {n}"
    out: list[Fraction] = []
    for bar in range(n):
        t: Fraction = _phrase_fraction(bar, n)
        out.append(1 - 2 * (t / _APEX_FRAC) if t <= _APEX_FRAC else Fraction(-1))
    return out


def _seat(lo: int, hi: int, signals: list[Fraction]) -> tuple[int, ...]:
    """Seat per-bar contour signals in [-1, +1] into MIDI register targets within
    [lo, hi]: a centre in the band, a swing of +-``amp`` about it, clamped so the full
    swing fits the band."""
    assert hi > lo, f"empty register band [{lo}, {hi}] -- fix the voice's planning range"
    band: int = hi - lo
    amp: int = max(1, round(band * _SWING_FRAC))
    centre: int = max(lo + amp, min(hi - amp, (lo + hi) // 2))
    return tuple(centre + round(amp * s) for s in signals)


def _needs(targets: tuple[int, ...]) -> list[int]:
    """Per-bar tonal DIRECTION need in {-1,+1} from the register trajectory: ASCEND up
    to the peak bar, DESCEND after it. Keyed on the peak POSITION, not the rounded per-
    bar slope, so a flat plateau at the top never yields need=0 -- a 0 there lets the
    count-dominant `repeat` verb fill the apex (the repeated-note bars the ear flagged).
    The melody is always going somewhere, so it never sits on `repeat`."""
    peak: int = max(range(len(targets)), key=lambda i: targets[i])
    return [1 if i <= peak else -1 for i in range(len(targets))]


def _density_needs(n: int) -> list[int]:
    """Per-bar rhythm DENSITY need in {-1,+1}: BUSY (+1) across the whole body, SPARSE
    (-1) only in the final phrase -- the WTC moto perpetuo's uniform note-currency
    broken once at the terminal cadence (the "master contrast law"; form_dossier.md
    S2/S4). Decoupled from register: the bass sinks to its pedal while the currency stays
    busy, thinning only at the close. Applied to BOTH voices, so the texture thins
    TOGETHER (the WTC homorhythm convergence into the cadence)."""
    assert n >= 1, f"_density_needs needs >= 1 bar, got {n}"
    thin_from: int = max(1, n - _PHRASE_BARS)
    return [-1 if bar >= thin_from else 1 for bar in range(n)]


def _lead_schedule(total_bars: int) -> tuple[bool, ...]:
    """Per-bar turns-taking: True where the BASS leads (figures) -- the last bar of each
    _PHRASE_BARS phrase, an answer rounding off the melody's phrase. Composed (V001), no
    RNG; the melody leads every other bar."""
    return tuple((bar + 1) % _PHRASE_BARS == 0 for bar in range(total_bars))


def _bands(scoring: Scoring, melody_voice: int) -> tuple[tuple[int, int], tuple[int, int]]:
    """The melody (upper-half) and bass (lower-half) register bands for the trajectory."""
    mel = scoring.assignments[melody_voice]
    bass = scoring.assignments[1 - melody_voice]
    mid: int = (mel.planning_low() + mel.planning_high()) // 2
    return ((mid, mel.planning_high()),
            (bass.planning_low(), (bass.planning_low() + bass.planning_high()) // 2))


def build_gesture_plan(
    *, grammar_path: str, scoring: Scoring, total_bars: int, melody_voice: int,
) -> GestureStreamPlan:
    """The piece's deployed gesture stream + per-bar register targets, shaped as the WTC
    prelude's single tonic-anchored arc (module docstring)."""
    (mel_lo, mel_hi), (bass_lo, bass_hi) = _bands(scoring, melody_voice)
    mel_targets: tuple[int, ...] = _seat(mel_lo, mel_hi, _late_arch_signals(total_bars))
    bass_targets: tuple[int, ...] = _seat(bass_lo, bass_hi, _gather_signals(total_bars))
    density: list[int] = _density_needs(total_bars)
    streams: dict = deploy(
        load_grammar(grammar_path), total_bars,
        needs={
            "melody": {"tonal": _needs(mel_targets), "rhythm": density},
            "bass": {"tonal": _needs(bass_targets), "rhythm": density}})
    return GestureStreamPlan(
        melody_tonal=tuple(streams["melody"]["tonal"]),
        melody_rhythm=tuple(streams["melody"]["rhythm"]),
        bass_tonal=tuple(streams["bass"]["tonal"]),
        bass_rhythm=tuple(streams["bass"]["rhythm"]),
        melody_targets=mel_targets, bass_targets=bass_targets,
        bass_leads=_lead_schedule(total_bars))
