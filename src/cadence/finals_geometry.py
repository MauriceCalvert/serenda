# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Reduce a Bach final's closing window to N voice-strata -- the retrieval geometry.

`extract_bach_finals` stores each final's closing window as VERTICALS: at every distinct attack,
the pitches actually SOUNDING (attacked earlier and still held, or attacked now), sorted top to
bottom. The draw (`cadence_retrieval`) reduces those verticals to exactly `n` strata for the
piece's `voice_count`:

  * `n = 2` is the outer framework -- the top and bottom sounding pitch at each attack, which is
    exactly the retired `outer_lines`, so a two-voice draw is unchanged;
  * `n = 3` keeps a middle line (the sinfonia's inner voice), `n = 4` two, and so on.

Sampling the SOUNDING notes (not only those attacking) is what stops a voice that sustains while
another moves from being dropped into a false unison -- the same rule the two-voice extraction used.
These functions are numeric-type-agnostic: the miner feeds floats, the draw feeds Fractions.
"""

# A vertical is (onset, span, sounding pitches top->bottom); a line is (onset, span, midi) per attack.


def verticals(window: list) -> list:
    """The per-attack sounding verticals of a closing ``window`` of (onset, duration, midi).

    One entry per distinct attack: ``(onset, span, pitches)`` where ``span`` runs to the next
    attack (the last to the window end) and ``pitches`` is every sounding pitch, sorted high->low.
    """
    onsets: list = sorted({o for o, _d, _m in window})
    end = max(o + d for o, d, _m in window)
    out: list = []
    for i, t in enumerate(onsets):
        sounding: list = sorted((m for o, d, m in window if o <= t < o + d), reverse=True)
        assert sounding, f"no note sounding at attack {t}"
        nxt = onsets[i + 1] if i + 1 < len(onsets) else end
        out.append((t, nxt - t, tuple(sounding)))
    return out


def voice_lines(window_rows: list) -> tuple:
    """The TRUE voices of a closing window, one line per actuator, register-sorted top -> bottom.

    ``window_rows`` are (actuator, onset, duration, midi) already clipped to the window. Each
    actuator is one produced voice (`tActuator`), so grouping by actuator gives Bach's actual lines
    -- coherent, each within a singable ambit -- where the strata reduction (`strata_lines`) jumps
    between voices wherever they cross or one rests. The lines are sorted by median pitch, highest
    first, so line 0 is the top voice; each line keeps its notes' REAL durations (a gap between two
    notes is that voice resting). This is the source of a three-or-more-voice retrieved close; the
    two-voice draw keeps the outer strata frame (`strata_lines`)."""
    by_actuator: dict = {}
    for actuator, onset, dur, midi in window_rows:
        by_actuator.setdefault(actuator, []).append((onset, dur, midi))
    lines: list = []
    for notes in by_actuator.values():
        ordered = tuple(sorted(notes))
        pitches = sorted(m for _o, _d, m in ordered)
        median = pitches[len(pitches) // 2]
        lines.append((median, ordered))
    lines.sort(key=lambda ml: -ml[0])   # highest median first = the top voice
    return tuple(line for _median, line in lines)


def _strata_indices(k: int, n: int) -> tuple[int, ...]:
    """The ``n`` stratum indices into a ``k``-tall vertical, top (0) .. bottom (k-1): the extremes
    are always kept and the interior lines are evenly spaced. ``k >= n``."""
    assert k >= n >= 1, f"cannot take {n} strata from a {k}-tall vertical"
    if n == 1:
        return (0,)
    return tuple(round(j * (k - 1) / (n - 1)) for j in range(n))


def strata_lines(vert: list, n: int) -> tuple:
    """Reduce ``vert`` (per-attack verticals) to ``n`` lines, top -> bottom.

    Each attack contributes one (onset, span, midi) to every line. Where a vertical is shorter than
    ``n`` -- a voice momentarily resting at the cadence -- the missing lower strata take the bottom
    sounding pitch (a momentary doubling at that attack, never a dropped line). ``n = 2`` reproduces
    the retired ``outer_lines`` exactly (top = max, bottom = min sounding pitch at each attack)."""
    assert n >= 1, f"a reduction needs at least one line, got {n}"
    lines: list[list] = [[] for _ in range(n)]
    for onset, span, pitches in vert:
        k: int = len(pitches)
        idx: tuple[int, ...] = (
            _strata_indices(k, n) if k >= n else tuple(min(j, k - 1) for j in range(n)))
        for line_i, p_i in enumerate(idx):
            lines[line_i].append((onset, span, pitches[p_i]))
    return tuple(tuple(line) for line in lines)
