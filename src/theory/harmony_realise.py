"""Realise degree/pitch-level voices into tied MIDI note statements."""

from fractions import Fraction

from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)


def tie_suspensions(notes: list, metre: tuple[int, int]) -> list:
    """Merge contiguous equal-pitch pairs whose second note attacks on a
    strong beat into one held note (a suspension tie).

    Single source of truth for the suspension tie (#0037, A007): the
    solver (#0037) emits a suspension as a re-articulated equal-pitch
    repeat -- the prep struck on a weak beat, the held note re-struck on
    the strong beat. Realised as two attacks, R015 reads it as an
    unprepared dissonance (the held note ATTACKS, it does not sustain).
    Merging the pair into one sustained note is what makes
    piece_checker._dissonance_justified see a suspension (cur.onset <
    position, resolving down by step). Every realiser that can carry a
    suspension -- the statement realiser (the CS gate), the episode,
    entry, and exordium renderers, and the cadence renderer (on the
    soprano line its suspension splice writes, #0361) -- routes through
    THIS function so the gate verdict and the rendered surface agree. A
    material with no equal-pitch strong-beat repeat (every non-suspension
    line) is returned unchanged, so the merge is byte-identical off the
    suspension path.

    The held note keeps every field it carries (its local key, its
    ornament sign) and only lengthens. A re-struck note that itself
    carries an ornament sign is refused: tying it away would silently
    drop the sign (#0361 -- the cadence renderer is the first caller
    whose notes can be signed at tie time)."""
    from dataclasses import replace
    from theory.metre import is_strong_beat_onset

    by_voice: dict[int, list] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    merged: list = []
    for _voice, vnotes in sorted(by_voice.items()):
        vnotes.sort(key=lambda n: n.onset)
        out: list = []
        for n in vnotes:
            if (
                out
                and out[-1].pitch == n.pitch
                and out[-1].onset + out[-1].duration == n.onset
                and is_strong_beat_onset(onset=n.onset, metre=metre)
            ):
                assert n.ornament is None, (
                    f"tie_suspensions: the re-struck pitch {n.pitch} at onset {n.onset} "
                    f"(voice {n.voice}) carries the ornament sign {n.ornament!r}; tying it "
                    f"into the held note would silently drop the sign -- sign the held note "
                    f"or the resolution instead"
                )
                out[-1] = replace(out[-1], duration=out[-1].duration + n.duration)
            else:
                out.append(n)
        merged.extend(out)
    merged.sort(key=lambda n: (n.onset, n.voice))
    return merged


def realise_statement_voices(
    voices: list[tuple],
    key: str,
    metre: tuple[int, int] = (4, 4),
):
    """Realise voices into the canonical statement alignment in *key*.

    Each voice is (degrees, durations, pitch_levels, anchor_octave) with an OPTIONAL fifth
    element `alterations: list[int] | None` -- a per-note chromatic delta in semitones (the
    solver's raised leading tone is +1 on a minor degree 7). When present it is added to the
    diatonic MIDI, so the realised surface SOUNDS what the solver wrote rather than the natural
    minor the scale spells. A FOUR-tuple (or a five-tuple whose alterations is None) is
    byte-identical to before, so every caller that carries no alteration -- the compose
    renderers, the major and 1-bar frames -- is unaffected.

    The realised MIDI uses the voice's OWN explicit pitch-level contour (octave-invariant under
    whole-octave anchoring, so every interval the D013 walk judges is preserved). All voices
    start at onset 0. Single source of truth for the pair gate (generate.statement_pair_faults)
    and the CS selection filter (countersubject) -- both feed the result to
    checker.piece_checker.check_piece, the realised-pitch authority.

    Suspension repeats are tied here (#0037) so the CS gate judges the same sustained surface
    the renderers ship; *metre* drives the strong-beat test (the realised voices share the
    pair's metre). Off the suspension path no equal-pitch strong-beat repeat exists, so the tie
    is byte-identical."""
    from common.domain import Note
    notes: list = []
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for voice, vt in enumerate(voices):
        degrees, durations, pls, anchor_oct = vt[0], vt[1], vt[2], vt[3]
        alterations: list[int] | None = vt[4] if len(vt) > 4 else None
        base_pos: int = anchor_oct * 7 + (degrees[0] - 1)
        onset: Fraction = Fraction(0)
        for i, (degree, dur, pl) in enumerate(zip(degrees, durations, pls)):
            pos: int = base_pos + pl - pls[0]
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            if alterations is not None:
                midi += alterations[i]
            notes.append(Note(
                pitch=midi, onset=onset, duration=dur, voice=voice, degree=degree,
            ))
            onset += dur
    return tie_suspensions(notes=notes, metre=metre)
