"""Accompaniment engines beyond the vertical broken chord (finding #0121,
Engines 1-2). The classic intensities all arpeggiate the CURRENT chord in
place; these give the low voice a horizontal LINE, a re-articulated PULSE,
or a living ornamented drone -- the 926 palette the Tier-1 texture map
selects from.

- ``walking``: a directed continuo line. Three notes per chord depart the
  chord's bass seat and step diatonically toward the NEXT chord's bass,
  arriving within a step (the caller threads ``next_bass_pc`` and the
  previous walk's end for continuity). A two-rung move must land on a chord
  tone (a consonant skip, R014); single-step moves may pass through
  non-chord tones (R015 by construction); the LAST note is forced onto a
  chord tone so the cross-chord departure is always consonant.
- ``pulse``: the held pitch re-struck three times per chord -- a drum-bass
  drive. Composes with the pedal-octave rock and the voiced dyad.
- ``ornament``: a written lower mordent at the attack (main, step below,
  main) then a sustain -- the 926 resting-voice "living drone". Composes
  with the voiced dyad.

Pure and deterministic (A005); every mode leaves the classic
held/sparse/broken/running outputs byte-untouched (dispatch only).
"""

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair

from figuration.fortspinnung.answer import lead_sampler
from figuration.fortspinnung.bass import distribute, render_bass
from figuration.fortspinnung.bass_ornament import render_ornament
from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.grain import SIXTEENTH
from figuration.fortspinnung.scale import scale_pcs
from figuration.fortspinnung.voicing import Spread

MODES: tuple[str, ...] = ("walking", "pulse", "ornament")
_WALK_NOTES: int = 4               # seat + three moves: fifths-gaps walk in steps
_PULSE_NOTES: int = 3              # the drum-bass re-strike (8th-ish grid)


def _ladder(key_pc: int, mode: str, reg: RegisterProfile,
            extra_pcs: frozenset[int] = frozenset()) -> list[int]:
    """The walk's diatonic rungs: the arpeggiated-bass register, capped
    STRICTLY below the running figure's floor (soprano_anchor - ladder_half,
    the same geometric law as the voicing spine's inner tone and the pedal
    rock) so the walking line can never cross the lead. ``extra_pcs`` are chord
    tones the engine visits that the key scale omits -- notably the natural-minor
    bVII root (G under an A harmonic-minor scale, #0126): they earn a rung so a
    seat sounds the ACTUAL chord root rather than a substituted scale tone. A
    diatonic engine passes only scale tones, so its ladder is unchanged (the
    default forms stay byte-identical)."""
    tones = set(scale_pcs(key_pc, mode)) | extra_pcs
    top: int = min(reg.bass_anchor + reg.ladder_half,
                   reg.soprano_anchor - reg.ladder_half - 1)
    return [m for m in range(reg.bass_anchor - reg.ladder_half, top + 1)
            if m % 12 in tones]


def _seat(lad: list[int], pc: int, target: int, veto=None) -> int:
    """The ladder index of chord-tone ``pc`` nearest ``target``. With ``veto`` (a
    predicate on the seat midi that is True when the seat completes a parallel
    perfect against the lead across the chord seam, #0122), the nearest rung that
    CLEARS the veto wins; if every rung of the pc parallels, the nearest stands
    (D012 fallback -- the seat must sound the bass pc). ``veto`` None (or all-
    paralleling) reproduces the bare nearest-target seat exactly."""
    rungs = [k for k, m in enumerate(lad) if m % 12 == pc]
    assert rungs, f"bass pc {pc} has no rung on the ladder {lad[:2]}..{lad[-1:]}"
    ordered = sorted(rungs, key=lambda k: (abs(lad[k] - target), k))
    if veto is not None:
        clean = [k for k in ordered if not veto(lad[k])]
        if clean:
            return clean[0]
    return ordered[0]


def _walk_indices(
    lad: list[int], pcs: frozenset[int], i0: int, i1: int,
    leads: list[tuple[int, int]],
) -> list[int]:
    """``_WALK_NOTES`` ladder indices from ``i0`` stepping toward ``i1``:
    greedy moves of at most two rungs (a two-rung move only onto a chord
    tone -- a consonant skip; single steps may pass through non-chord tones,
    R015), a neighbour turn when already at the target, and the LAST note
    forced onto the chord tone nearest the target so the cross-chord
    departure is always consonant. ``leads`` gives, per walk note, the lead
    pitches sounding at the previous and current walk onsets: a candidate
    forming a parallel perfect against the lead is deferred to the next-best
    legal move (D013, the same veto the dialogue answer obeys; if every
    candidate parallels, the preferred one stands -- D012 error class)."""
    def clean(cur: int, cand: int, k: int) -> bool:
        prev_lead, lead_now = leads[k]
        return not is_parallel_perfect_pair(prev_lead, lad[cur], lead_now, lad[cand])

    out = [i0]
    for k in range(1, _WALK_NOTES - 1):
        gap = i1 - out[-1]
        left = _WALK_NOTES - 1 - k                    # moves remaining after this one
        move = 0 if gap == 0 else max(-2, min(2, round(gap / (left + 1))))
        if move == 0:
            move = -1 if out[-1] > 0 else 1           # neighbour turn on a static bass
        cands: list[int] = []
        for m in (move, (1 if move > 0 else -1), -1 if move > 0 else 1):
            j = max(0, min(len(lad) - 1, out[-1] + m))
            if j != out[-1] and (abs(j - out[-1]) < 2 or lad[j] % 12 in pcs):
                cands.append(j)
        assert cands, f"no legal walk move from ladder index {out[-1]}"
        out.append(next((j for j in cands if clean(out[-1], j, k)), cands[0]))
    last = [k for k in range(len(lad)) if abs(k - out[-1]) <= 2 and lad[k] % 12 in pcs]
    assert last, f"no chord tone within two rungs of ladder index {out[-1]}"
    out.append(min(last, key=lambda k: (
        0 if clean(out[-1], k, _WALK_NOTES - 1) else 1, abs(k - i1), abs(k - out[-1]), k)))
    return out


def render_accompaniment(
    *, intensity: str, pcs: frozenset[int], root_pc: int, reg: RegisterProfile,
    onset: Fraction, span: Fraction, key_pc: int, mode: str,
    next_bass_pc: int | None, prev_walk: int | None,
    lead_mids: list[int] | None = None, lead_durs: list[Fraction] | None = None,
    pin_pc: int | None = None, pin_from: int | None = None,
    held_octave: int = 0, spread: Spread | None = None,
    prev_bass: int | None = None, prev_lead: int | None = None,
) -> tuple[list[PeriodEvent], int | None]:
    """The low voice under one chord: the #0121 engines, or the classic
    ``render_bass`` for every other intensity (byte-identical dispatch).
    ``lead_mids``/``lead_durs`` (the running figure over this chord) feed the
    walking engine's D013 parallel-perfect veto. Returns ``(events,
    walk_end)`` -- the walking line's last pitch, threaded by the caller into
    the next chord's seat (None for non-walking modes)."""
    if intensity not in MODES:
        # The arpeggiated intensities voice-lead against the lead too (the broken
        # bass and the figure both ride the chord's tones -- a bare descent
        # parallels the soprano, #0122 class): thread the running figure and the
        # chord seam so render_bass can veto the same way the walking engine does.
        return render_bass(intensity=intensity, pcs=pcs, root_pc=root_pc, reg=reg,
                           onset=onset, span=span, pin_pc=pin_pc, pin_from=pin_from,
                           held_octave=held_octave, spread=spread,
                           lead_mids=lead_mids, lead_durs=lead_durs,
                           prev_bass=prev_bass, prev_lead=prev_lead), None
    pc: int = root_pc if pin_pc is None else pin_pc
    if intensity == "walking":
        assert lead_mids and lead_durs, "the walking engine needs the lead line (D013 veto)"
        # The ladder must carry every pc this walk seats or lands on: the chord's
        # own tones, the seat pc, and the next chord's root -- so a non-scale
        # chord root (natural-minor bVII, #0126) earns a rung instead of asserting.
        seats = set(pcs) | {pc}
        if next_bass_pc is not None:
            seats.add(next_bass_pc)
        lad = _ladder(key_pc, mode, reg, extra_pcs=frozenset(seats))
        # The seat is the first note of the chord: veto it against the previous
        # chord's closing vertical (prev_lead over prev_bass) moving into
        # (this chord's opening lead over the seat), so the walk's OPENING cannot
        # complete a parallel perfect the way its interior moves already cannot
        # (#0122). prev_bass is the true prior bass pitch for any preceding engine.
        def _seat_parallels(m: int) -> bool:
            if prev_lead is None or prev_bass is None:
                return False
            return is_parallel_perfect_pair(prev_lead, prev_bass, lead_mids[0], m)

        i0 = _seat(lad, pc, reg.bass_anchor if prev_walk is None else prev_walk,
                   veto=_seat_parallels)
        i1 = _seat(lad, pc if next_bass_pc is None else next_bass_pc, lad[i0])
        tiles = _tiles(onset, distribute(span, _WALK_NOTES))
        at = lead_sampler(lead_mids, lead_durs, onset)
        # D013 pairs at common offsets: the lead sounding ONE SIXTEENTH before
        # each walk attack vs. at it (answer.py's convention -- the SAME package
        # grain, so it reads the hoisted name rather than re-declaring it, #0198).
        leads = [(at(max(onset, tiles[k][0] - SIXTEENTH)), at(tiles[k][0]))
                 for k in range(_WALK_NOTES)]
        idxs = _walk_indices(lad, pcs, i0, i1, leads)
        events = [PeriodEvent(t, d, lad[k], 1) for k, (t, d) in zip(idxs, tiles)]
        return events, lad[idxs[-1]]
    low: int = pc + reg.bass_base + held_octave
    if intensity == "ornament":
        # The written lower mordent + sustain, with the entry octave AND the
        # mordent each vetoed against parallel perfects with the lead (D013,
        # #0122/#0131): the root enters at the chord tone that clears the
        # chord-boundary parallel, and a paralleling mordent holds instead.
        return render_ornament(low, key_pc, mode, onset, span, pcs, reg,
                               prev_bass, prev_lead, lead_mids, lead_durs, spread), None
    events = [PeriodEvent(t, d, low, 1)   # pulse: the held pitch re-struck per chord
              for t, d in _tiles(onset, distribute(span, _PULSE_NOTES))]
    if spread is not None and spread.p1 > low:  # the dyad's inner tone survives
        events.append(PeriodEvent(onset, span, spread.p1, 1))
    return events, None


def _tiles(onset: Fraction, durs: list[Fraction]) -> list[tuple[Fraction, Fraction]]:
    out: list[tuple[Fraction, Fraction]] = []
    t = onset
    for d in durs:
        out.append((t, d))
        t += d
    return out
