"""The chord-voicing spine (bach_prelude_grammar.md Step 0 / rule R1).

Bare-root emission is replaced by a voiced 5-pitch spread ``p0<p1<p2<p3<p4``
per chord, voice-led across the whole plan: ``p0`` is the bass -- the pinned
or root pitch class in the held-bass register, exactly where the S1 held note
sits (byte-compatible); ``p1`` is the STRUCTURAL inner tone -- the nearest
chord tone to its predecessor, strictly below the running figure's floor
(soprano_anchor - ladder_half; the register law that also directs the pedal
rock), which on the descending-fifths wheel yields the common-tone-or-step
walking line the grammar calls the latent bass; ``p2..p4`` are the compact
stack of chord tones above ``p1`` -- the Tier-2 figure model's declared tone
supply, computed and tested but not yet sounded (refinement deferred to the
metric-slot figuration grammar). Consumption today: the held floor sounds
(p0, p1) as the 846 sustained dyad (bass.render_bass); cross-bar suspensions
remain a later consumer (grammar R2). Pure and deterministic (A005/A008).
"""

from fractions import Fraction
from typing import NamedTuple, Sequence

from figuration.fortspinnung.engine import RegisterProfile

_UPPER_SEARCH_SEMITONES: int = 37  # 3 octaves: always holds 3 tones of any chord
_BAR_WHOLE: Fraction = Fraction(1)  # the harpsichord drone grain (one 4/4 bar)


class Spread(NamedTuple):
    """One chord's voiced 5-pitch spread, ascending: bass, structural inner
    tone, and the three-tone upper stack (the future figure supply)."""

    p0: int
    p1: int
    p2: int
    p3: int
    p4: int


def voice_spreads(
    *, chords: Sequence[tuple[frozenset[int], int]], reg: RegisterProfile,
    spans: Sequence[Fraction],
) -> tuple[Spread, ...]:
    """The voice-led spread stream for ``chords`` (each ``(pcs, bass_pc)``
    with ``bass_pc`` the pinned-or-root pitch class; ``spans`` each chord's
    whole-note duration). ``p1`` threads across the WHOLE stream -- also
    through chords whose spread goes unsounded -- so every re-entry of the
    voiced floor is voice-led, seeded at the arpeggiated-bass anchor and
    thereafter pulled to the nearest chord tone (ties resolve downward) --
    EXCEPT where keeping a common tone would let the inner pitch sound a
    full bar (the harpsichord drone rule): there it steps to the nearest
    DIFFERENT chord tone instead, free to return next chord (move and
    return, the rule's own shape)."""
    assert len(chords) == len(spans), f"{len(chords)} chords vs {len(spans)} spans"
    floor: int = reg.soprano_anchor - reg.ladder_half
    out: list[Spread] = []
    prev1: int | None = None
    runs: dict[int, Fraction] = {}   # contiguous sounding time per FLOOR pitch (p0/p1)
    for j, ((pcs, bass_pc), span) in enumerate(zip(chords, spans)):
        assert pcs and all(0 <= pc < 12 for pc in pcs), f"bad chord pcs {pcs!r}"
        assert bass_pc % 12 in pcs, f"bass pc {bass_pc} is not a member of {sorted(pcs)}"
        p0: int = bass_pc + reg.bass_base
        nxt0: int | None = chords[j + 1][1] + reg.bass_base if j + 1 < len(chords) else None
        cands = [p for p in range(p0 + 1, floor) if p % 12 in pcs]
        assert cands, (
            f"no chord tone fits between the bass {p0} and the figure floor "
            f"{floor} for pcs {sorted(pcs)} -- widen the gap between bass_base "
            f"and soprano_anchor - ladder_half in the register profile"
        )
        # The harpsichord drone rule reaches the floor's EVERY pitch: an inner
        # tone may not extend any contiguous same-pitch run (its own, or the
        # bass's -- backward, and one chord forward) to a full bar.
        ok = [p for p in cands
              if runs.get(p, Fraction(0)) + span < _BAR_WHOLE
              and not (p == nxt0 and j + 2 <= len(chords)
                       and span + spans[j + 1] >= _BAR_WHOLE)]
        assert ok, (
            f"every tone under the figure floor {floor} for chord {sorted(pcs)} "
            f"would drone a full bar -- widen the register gap"
        )
        target: int = reg.bass_anchor if prev1 is None else prev1
        p1: int = min(ok, key=lambda p: (abs(p - target), p))
        uppers = [p for p in range(p1 + 1, p1 + _UPPER_SEARCH_SEMITONES) if p % 12 in pcs][:3]
        assert len(uppers) == 3, f"chord {sorted(pcs)} yields no 3-tone stack above {p1}"
        out.append(Spread(p0, p1, *uppers))
        runs = {p: runs.get(p, Fraction(0)) + span for p in (p0, p1)}
        prev1 = p1
    return tuple(out)
