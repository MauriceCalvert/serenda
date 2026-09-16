# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The retrieval geometry of a Bach final's closing window: its voices, its strata, its landing voices.

`extract_bach_finals` stores each final's closing window two ways: the per-actuator VOICES
(`voice_lines`, one line per producer of sound) and the sounding VERTICALS (`verticals`: at every
distinct attack, the pitches actually SOUNDING, sorted top to bottom).

  * The STRATA (`strata_from_window`) keep, at each attack, the top and bottom sounding pitch (and
    evenly spaced inner ones for `n > 2`). The miner judges a final's outer-frame descriptors and its
    legality on the `n = 2` strata. A stratum is an envelope, not a voice: it jumps to another voice
    wherever the soprano rests or an inner voice crosses above it, and the join is a leap Bach never
    wrote (finding #0394).
  * The LANDING VOICES (`landing_voice_lines`) are what a TWO-voice close sounds (#0394): the voice
    that sounds the top of the final sonority and the voice that sounds its bottom, each read whole.
    Wherever the strata never change voice the two readings are identical.
  * A three-or-more-voice close reads the voices themselves (`cadence_retrieval_voices`).

Sampling the SOUNDING notes (not only those attacking) is what stops a voice that sustains while
another moves from being dropped into a false unison. But a sampled pitch is NOT a note: a note held
across k attacks is sampled k times, and emitting one note per sample re-articulates Bach's held tonic
as k repeated attacks (finding #0352 -- 29% of the library's two-voice strata attacks were such
fabricated re-attacks). So a stratum carries the sounding note's IDENTITY, and consecutive samples of
the SAME note become ONE held note (`strata_from_window`). Identity, not pitch equality, is the test:
two genuinely re-attacked notes of the same pitch are two notes and stay two, so Bach's own repeated
notes survive.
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
    notes is that voice resting). This is the source of every retrieved close: a three-or-more-voice
    close reduces these lines by register, a two-voice close reads its two landing voices from them
    (`landing_voice_lines`)."""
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


def landing_voice_lines(voices: list) -> tuple | None:
    """The TWO-voice close read from Bach's own voices (#0394): ``(soprano, bass)``, or None where one
    voice sounds the whole final sonority and there is no pair to read.

    ``voices`` are the window's per-actuator lines of (onset, duration, midi), as `voice_lines` stores
    them. The soprano is the voice sounding the TOP pitch at the window's last attack and the bass the
    voice sounding its BOTTOM -- the two notes the window-wide strata end on, so the stored
    `final_pc_hi` / `final_pc_lo` describe this reading too. Each is read as its OWN outer stratum: its
    top pitch per attack for the soprano, its bottom for the bass, so a keyboard hand's chord reduces
    inside the hand and a line never leaves the voice it is. Where the window-wide strata never change
    voice, this is exactly what they read."""
    window: list = [note for line in voices for note in line]
    owner: list[int] = [k for k, line in enumerate(voices) for _note in line]
    final: tuple = identified_verticals(window)[-1][2]
    soprano_voice: int = owner[final[0][1]]
    bass_voice: int = owner[final[-1][1]]
    if soprano_voice == bass_voice:
        return None
    soprano: tuple = strata_from_window(list(voices[soprano_voice]), 2)[0]
    bass: tuple = strata_from_window(list(voices[bass_voice]), 2)[1]
    return (soprano, bass)


def pair_distinctness(voices: list, lines: tuple) -> float:
    """The share of the window's attacks at which BOTH ``lines`` sound, on different pitches.

    The miner's `distinctness` asks the same question of the stored verticals ("a genuine multi-line
    clausula, not a monophonic slice"); this asks it of two lines drawn from the window's ``voices``,
    each sounding from its first onset to the window end as the two-voice frame renders it. For lines
    that are the window-wide strata it is the stored value; for landing voices it also sees a voice
    that is silent for most of the window, which the verticals (every voice) cannot."""
    window: list = [note for line in voices for note in line]
    attacks: list = [onset for onset, _span, _pitched in identified_verticals(window)]
    distinct: int = 0
    for t in attacks:
        upper: list[int] = [midi for onset, _d, midi in lines[0] if onset <= t]
        lower: list[int] = [midi for onset, _d, midi in lines[1] if onset <= t]
        distinct += bool(upper) and bool(lower) and upper[-1] != lower[-1]
    return distinct / len(attacks)
