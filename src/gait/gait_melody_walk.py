"""The gait melody's pitch walk: the phrase arch, the anchor chord tone, and the
stepwise singable walk toward each anchor.

Extracted verbatim from ``gait_renderer`` (M008 size split). The walk opens each
bar on its anchor chord tone, takes the nearest chord tone on other strong
onsets and steps between on weak onsets -- stepwise, non-stalling, leaps capped
at a sixth. The bass (laid afterwards) is what keeps the vertical consonant and
parallel-clean. ``gait_renderer`` re-exports the public names.
"""

from fractions import Fraction

# Chord-tone diatonic offsets above a bar's root base: root, third, fifth, octave.
_CHORD_OFFSETS: tuple[int, ...] = (0, 2, 4, 7)
# A tune steps; it does not lurch. The melodic walk never leaps more than this
# many diatonic steps between adjacent notes (a sixth) -- singable by construction.
_MELODY_MAX_LEAP: int = 5


def _arch_offset(i: int, n: int, peak_fraction: Fraction, peak_steps: int) -> int:
    """The phrase arch: diatonic steps the bar-*i* (of *n*) melodic anchor sits
    above the register base -- rising to *peak_steps* near *peak_fraction* of the
    phrase, falling back toward the cadence. A tune rises and returns; it does
    not wander. The peak's height and placement are the seed-drawn variant's, so
    the melodic contour varies by seed."""
    if n <= 1:
        return 0
    peak: int = round((n - 1) * peak_fraction)
    if i <= peak:
        frac: Fraction = Fraction(i, peak) if peak > 0 else Fraction(0)
    else:
        frac = Fraction(n - 1 - i, n - 1 - peak)
    return round(peak_steps * frac)


def _nearest_chord_tone(base_pos: int, target_pos: int, pos_midi) -> int:
    """The chord tone (root/3rd/5th/octave, any octave) whose pitch is nearest
    *target_pos*'s pitch -- the bar's melodic anchor."""
    cands: set[int] = {
        base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-1, 0, 1)
    }
    target_m: int = pos_midi(target_pos)
    return min(cands, key=lambda p: abs(pos_midi(p) - target_m))


def _first_singable(
    cands: list[int],
    prev: int,
    inst_low: int,
    inst_high: int,
    allow_repeat: bool,
    pos_midi,
) -> int | None:
    """First candidate on the instrument, within a sixth of *prev* (singable),
    and (unless *allow_repeat*) not a re-strike of *prev* (non-stalling)."""
    for c in cands:
        m: int = pos_midi(c)
        if m < inst_low or m > inst_high:
            continue
        if abs(c - prev) > _MELODY_MAX_LEAP:
            continue
        if not allow_repeat and c == prev:
            continue
        return c
    return None


def _walk_melody_pitches(
    onsets: list[Fraction],
    is_strong: list[bool],
    anchor_pos: int,
    next_anchor_midi: int,
    chord_base_pos: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """The tune's pitch for each onset: the bar opens on its anchor chord tone;
    other STRONG onsets take the chord tone nearest a point between here and the
    next anchor; WEAK onsets step toward the next anchor (a passing/neighbour
    tone). Stepwise and non-stalling, leaps capped at a sixth -- singable. The
    bass (laid after) is what keeps the vertical consonant and parallel-clean.

    `pos_midi` and `chord_base_pos` are THIS bar's (diatonic to its grid slot's
    local key); `next_anchor_midi` is the next bar's anchor already resolved to a
    MIDI pitch in ITS key, so the aim survives a key change at the bar seam (a
    cadence's dominant prep re-keys the span's final bar -- a position cannot be
    interpreted across two keys, but a target pitch can)."""
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = next_anchor_midi
    for k in range(1, n):
        prev: int = positions[-1]
        prev_m: int = pos_midi(prev)
        if is_strong[k]:
            mid_target: float = (prev_m + nxt_m) / 2
            cands: list[int] = sorted(
                {chord_base_pos + o + 7 * oc
                 for o in _CHORD_OFFSETS for oc in (-1, 0, 1)},
                key=lambda p: abs(pos_midi(p) - mid_target),
            )
        else:
            step_target: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - step_target),
            )
        chosen: int | None = _first_singable(
            cands=cands, prev=prev, inst_low=inst_low, inst_high=inst_high,
            allow_repeat=False, pos_midi=pos_midi,
        )
        if chosen is None:
            chosen = _first_singable(
                cands=cands, prev=prev, inst_low=inst_low, inst_high=inst_high,
                allow_repeat=True, pos_midi=pos_midi,
            )
        positions.append(chosen if chosen is not None else prev)
    return positions


def _mel_pitch_just_before(
    mel_events: list[tuple[Fraction, Fraction, int, int]], when: Fraction,
) -> int | None:
    """The melody pitch sounding just before *when* -- the last event that
    attacks strictly earlier. This is the melody at the previous common-offset
    vertical against the held previous bass: the parallel check must use IT, not
    the melody at the previous bass's own onset, because a weak melody note can
    move under the sustained bass between two bass attacks (the case a
    strong-beat-only guard misses once bars carry different rhythmic cells).

    *mel_events* is the melody's accumulated (onset, dur, midi, degree) rows, in
    onset order -- the caller passes ``raw[mel_voice]``."""
    last: int | None = None
    for o, _d, midi, _g in mel_events:
        if o < when:
            last = midi
        else:
            break
    return last


def _mel_pitch_at(
    mel_bar: list[tuple[Fraction, Fraction, int, int]], when: Fraction,
) -> int:
    """The melody pitch sounding at *when* within a single bar's events: the last
    event whose onset is at or before *when* (the bar's first note before its
    onset). *mel_bar* is one bar's (onset, dur, midi, degree) rows in order."""
    cur: int = mel_bar[0][2]
    for onset, _d, midi, _g in mel_bar:
        if onset > when:
            break
        cur = midi
    return cur
