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

from figuration.fortspinnung.engine_library import RegisterProfile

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
    spans: Sequence[Fraction], suspends: Sequence[str | None] | None = None,
    floors: Sequence[int] | None = None,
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
    return, the rule's own shape).

    ``suspends`` (#0121 Engine 3) marks the SUSPENSION CHAIN: an "anchor"
    step takes the chord's THIRD (nearest the thread); a "hold" step KEEPS
    the previous inner tone -- which on a descending-fifths pair is exactly
    the new chord's seventh (prepared), later falling by step to the next
    anchor's third: the chained 7ths of the Corelli/846 idiom, R015-clean by
    construction. The drone ledger outranks the chain (a blocked hold falls
    to the nearest legal tone and the chain re-anchors); so does the bass --
    when the zigzagging root window climbs over the chain tone, the hold is
    geometrically impossible and the chain re-anchors (an OPPORTUNISTIC
    chain, not a guaranteed one).

    ``floors`` (per-chord figure floors, ``arch_anchor(i) - ladder_half``)
    tighten the worst-case global cap to the EXACT no-crossing bound: the
    register arch only ever raises the figure, so mid-piece the inner band
    widens -- which is precisely where suspended legs live."""
    assert len(chords) == len(spans), f"{len(chords)} chords vs {len(spans)} spans"
    assert suspends is None or len(suspends) == len(chords), "one suspend mark per chord"
    assert floors is None or len(floors) == len(chords), "one figure floor per chord"
    out: list[Spread] = []
    prev1: int | None = None
    runs: dict[int, Fraction] = {}   # contiguous sounding time per FLOOR pitch (p0/p1)
    for j, ((pcs, bass_pc), span) in enumerate(zip(chords, spans)):
        assert pcs and all(0 <= pc < 12 for pc in pcs), f"bad chord pcs {pcs!r}"
        assert bass_pc % 12 in pcs, f"bass pc {bass_pc} is not a member of {sorted(pcs)}"
        floor: int = (reg.soprano_anchor - reg.ladder_half) if floors is None else floors[j]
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
        mark = None if suspends is None else suspends[j]
        p1: int = _inner_tone(ok, target, mark, prev1, bass_pc)
        uppers = [p for p in range(p1 + 1, p1 + _UPPER_SEARCH_SEMITONES) if p % 12 in pcs][:3]
        assert len(uppers) == 3, f"chord {sorted(pcs)} yields no 3-tone stack above {p1}"
        out.append(Spread(p0, p1, *uppers))
        runs = {p: runs.get(p, Fraction(0)) + span for p in (p0, p1)}
        prev1 = p1
    return tuple(out)


def _inner_tone(
    ok: list[int], target: int, mark: str | None, prev1: int | None, bass_pc: int,
) -> int:
    """The inner tone among the drone-legal candidates ``ok``: a "hold" keeps
    ``prev1`` (the prepared suspension) when it is legal and chordal; an
    "anchor" prefers the chord's THIRD (3-4 semitones over the root) nearest
    the thread; otherwise -- and whenever the chain's premise fails -- the
    nearest tone (ties downward, the plain voice-led floor)."""
    if mark == "hold" and prev1 is not None and prev1 in ok:
        return prev1
    pool = ok
    if mark == "anchor":
        thirds = [p for p in ok if (p - bass_pc) % 12 in (3, 4)]
        pool = thirds if thirds else ok   # drone-blocked third: the chain re-anchors
    return min(pool, key=lambda p: (abs(p - target), p))
