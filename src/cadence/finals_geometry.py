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
But a sampled pitch is NOT a note: a note held across k attacks is sampled k times, and emitting one
note per sample re-articulates Bach's held tonic as k repeated attacks (finding #0352 -- 29% of the
library's two-voice strata attacks were such fabricated re-attacks). So a stratum carries the sounding
note's IDENTITY, and consecutive samples of the SAME note become ONE held note (`strata_from_window`).
Identity, not pitch equality, is the test: two genuinely re-attacked notes of the same pitch are two
notes and stay two, so Bach's own repeated notes survive.
These functions are numeric-type-agnostic: the miner feeds floats, the draw feeds Fractions.
"""

# A vertical is (onset, span, sounding pitches top->bottom); a line is (onset, span, midi) per attack.


def verticals(window: list) -> list:
    """The per-attack sounding verticals of a closing ``window`` of (onset, duration, midi).

    One entry per distinct attack: ``(onset, span, pitches)`` where ``span`` runs to the next
    attack (the last to the window end) and ``pitches`` is every sounding pitch, sorted high->low.
    This is the STORED artefact shape -- `identified_verticals` with the note identities projected
    away. Reducing it to strata is lossy (a held note is indistinguishable from a re-attacked one),
    so the reduction reads the window itself: `strata_from_window`, never this.
    """
    return [(onset, span, tuple(midi for midi, _note_id in pitched))
            for onset, span, pitched in identified_verticals(window)]


def voice_lines(window_rows: list) -> tuple:
    """The TRUE voices of a closing window, one line per actuator, register-sorted top -> bottom.

    ``window_rows`` are (actuator, onset, duration, midi) already clipped to the window. Each
    actuator is one produced voice (`tActuator`), so grouping by actuator gives Bach's actual lines
    -- coherent, each within a singable ambit -- where the strata reduction (`strata_from_window`) jumps
    between voices wherever they cross or one rests. The lines are sorted by median pitch, highest
    first, so line 0 is the top voice; each line keeps its notes' REAL durations (a gap between two
    notes is that voice resting). This is the source of a three-or-more-voice retrieved close; the
    two-voice draw keeps the outer strata frame (`strata_from_window`)."""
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


def identified_verticals(window: list) -> list:
    """``verticals`` with each sounding pitch paired to the IDENTITY of the note sounding it.

    One entry per distinct attack: ``(onset, span, ((midi, note_id), ...))`` sorted high -> low,
    where ``note_id`` is the note's index in ``window``. Two voices sounding the same pitch keep
    distinct ids, and the sort breaks that tie on the id, so the reduction is deterministic (A005).
    ``verticals`` is this with the identities projected away.
    """
    onsets: list = sorted({o for o, _d, _m in window})
    end = max(o + d for o, d, _m in window)
    out: list = []
    for i, t in enumerate(onsets):
        sounding: list = sorted(
            ((m, j) for j, (o, d, m) in enumerate(window) if o <= t < o + d),
            key=lambda pair: (-pair[0], pair[1]))
        assert sounding, f"no note sounding at attack {t}"
        nxt = onsets[i + 1] if i + 1 < len(onsets) else end
        out.append((t, nxt - t, tuple(sounding)))
    return out


def strata_from_window(window: list, n: int) -> tuple:
    """Reduce a closing ``window`` of (onset, duration, midi) to ``n`` voice-strata, top -> bottom.

    Each attack contributes one sample to every line, from the identified verticals; where a vertical
    is shorter than ``n`` -- a voice momentarily resting at the cadence -- the missing lower strata
    take the bottom sounding pitch (a momentary doubling at that attack, never a dropped line).

    Consecutive samples of the SAME NOTE are then ONE note whose span is their total: a note Bach
    holds through four attacks is one held note, not four re-attacks (#0352). Because the test is the
    note's identity and not its pitch, a pitch genuinely struck twice stays two notes -- so this
    restores the holds without rewriting Bach's own repeated notes.
    """
    assert n >= 1, f"a reduction needs at least one line, got {n}"
    lines: list[list] = [[] for _ in range(n)]
    sounding_id: list = [None] * n
    for onset, span, pitched in identified_verticals(window):
        k: int = len(pitched)
        idx: tuple[int, ...] = (
            _strata_indices(k, n) if k >= n else tuple(min(j, k - 1) for j in range(n)))
        for line_i, p_i in enumerate(idx):
            midi, note_id = pitched[p_i]
            held: bool = bool(lines[line_i]) and sounding_id[line_i] == note_id
            if held:
                prev_onset, prev_span, prev_midi = lines[line_i][-1]
                lines[line_i][-1] = (prev_onset, prev_span + span, prev_midi)
            else:
                lines[line_i].append((onset, span, midi))
            sounding_id[line_i] = note_id
    return tuple(tuple(line) for line in lines)
