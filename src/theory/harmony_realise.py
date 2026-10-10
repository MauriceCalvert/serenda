"""Realise degree/pitch-level voices into tied MIDI note statements."""

from fractions import Fraction

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES
from theory.harmony_scale import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)


# A suspension is a DISSONANCE: the diatonic interval classes that are not (unison, 3rd, 5th,
# 6th) -- the project's one consonance set, so this cannot drift from the laws that price it.
_DIATONIC: int = 7
# "Resolves DOWN by step": a diatonic second below, which is one or two semitones.
_STEP_SEMITONES: frozenset[int] = frozenset({1, 2})


def _sounding_against(*, notes: list, voice: int, when: Fraction) -> list:
    """Every OTHER voice's note sounding at *when* (onset inclusive, release exclusive)."""
    return [n for n in notes
            if n.voice != voice and n.onset <= when < n.onset + n.duration]


def _resolves_down_by_step(*, later: list, held) -> bool:
    """Does the held note move straight down by a step when it ends? A suspension resolves; a
    repeated note that leaps away, holds on, or rises is not one."""
    nxt = [n for n in later if n.onset == held.onset + held.duration]
    return bool(nxt) and 0 < held.pitch - nxt[0].pitch <= max(_STEP_SEMITONES)


def _is_suspension(*, notes: list, voice: int, prep, restruck) -> bool:
    """Is this re-articulated pair a real suspension? It must be DISSONANT where it is held --
    that is what distinguishes a suspension from an ordinary repeated note, and it is the whole
    reason the tie exists -- and it must RESOLVE DOWN BY STEP.

    Everything needed is already in *notes*: the function receives every voice. The old test
    looked only at the pair's own silhouette (equal pitch, contiguous, strong beat), which is the
    silhouette of any repeated note, and so rewrote 17% of the committed library's subjects."""
    under: list = _sounding_against(notes=notes, voice=voice, when=restruck.onset)
    dissonant: bool = any(
        (restruck.degree - other.degree) % _DIATONIC not in CONSONANT_INTERVAL_CLASSES  # lawcheck: L028 degree difference mod 7 -> interval class (an identity, same unit)
        for other in under)
    later: list = [n for n in notes if n.voice == voice and n.onset > restruck.onset]
    return bool(under) and dissonant and _resolves_down_by_step(later=later, held=restruck)


def tie_suspensions(notes: list, metre: tuple[int, int],
                    voices: frozenset[int] | None = None,
                    boundaries: frozenset[Fraction] = frozenset()) -> list:
    """Merge a re-articulated SUSPENSION into the one held note it was meant to be.

    Single source of truth for the suspension tie (#0037, A007). The solver decides a suspension
    with full harmonic context -- consonant at the prep, dissonant where it is held, resolving
    down by step -- and then EMITS it as a re-articulated equal-pitch repeat, because the attack
    pattern is drawn and pinned before pitch is solved, so the solve cannot remove an attack. The
    intent is therefore not carried, and this function reconstructs it.

    It reconstructs it by testing what a suspension IS, not what one looks like. A dissonance
    where the note is held, and a resolution down by step. #0037 shipped the silhouette test
    instead -- equal pitch, contiguous, second on a strong beat -- and claimed "off the
    suspension path no equal-pitch strong-beat repeat exists, so the merge is byte-identical".
    That is false and was never checked: 455 of the committed library's 2662 rows (17%) hold a
    SUBJECT of exactly that shape, plus 157 countersubjects, and every one of them was being
    silently rewritten at render -- a certified subject sounding as something else, with its note
    count changed and no warning. An ordinary repeated note is now left alone.

    *voices* restricts WHICH voices may be merged; every note is still read for the harmonic
    test. The two are different questions -- who the caller means to tie, and whether what it
    points at is a suspension -- and conflating them is what the cadence renderer had to work
    around: it passed the soprano ALONE so the old shape test could not reach the template basses,
    which "re-strike their dominant on strong beats by design". Passing a single voice also hides
    the harmony, and nothing sounding under a line means nothing on it can be a suspension. None
    (the default) makes every voice eligible.

    *boundaries* are the onsets of the plan's spans inside the caller's window (R016). A note
    struck ON one stays struck: tying it into the note before would carry that note across the
    boundary, out of the span that owns it. Only the exordium renders more than one span at once
    -- the subject's entry and the answer's -- so only it passes any; every other renderer ties
    inside its own span. Without it, a subject ending on the pitch the countersubject opens on
    (duetto Am/1013: A5 over the answer's E3, falling to G5) was held over the answer's barline.

    The held note keeps every field it carries (its local key, its ornament sign) and only
    lengthens. A re-struck note that itself carries an ornament sign is refused: tying it away
    would silently drop the sign (#0361). A merge where either note's onset strikes a GRIP
    (`Note.grip`, G3d) is refused too: a grip tone and its line note are struck and released
    together, so no tie may lengthen one member of the group."""
    from dataclasses import replace
    from theory.metre import is_strong_beat_onset

    by_voice: dict[int, list] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    merged: list = []
    for voice, vnotes in sorted(by_voice.items()):
        vnotes.sort(key=lambda n: n.onset)
        out: list = []
        eligible: bool = voices is None or voice in voices
        for n in vnotes:
            if (
                eligible
                and out
                and out[-1].pitch == n.pitch
                and out[-1].onset + out[-1].duration == n.onset
                and n.onset not in boundaries
                and is_strong_beat_onset(onset=n.onset, metre=metre)
                and _is_suspension(notes=notes, voice=voice, prep=out[-1], restruck=n)
            ):
                assert n.ornament is None, (
                    f"tie_suspensions: the re-struck pitch {n.pitch} at onset {n.onset} "
                    f"(voice {n.voice}) carries the ornament sign {n.ornament!r}; tying it "
                    f"into the held note would silently drop the sign -- sign the held note "
                    f"or the resolution instead"
                )
                assert not any(m.grip for m in vnotes if m.onset in (out[-1].onset, n.onset)), (
                    f"tie_suspensions: voice {voice} would tie pitch {n.pitch} at onset {n.onset} into the note at "
                    f"{out[-1].onset}, and a grip is struck at one of the two -- a grip tone is struck and released "
                    f"WITH its line note (G3d lockstep), so the merge would split its group into unequal lengths or "
                    f"tie a grip tone as a line; a grip is minted after every suspension tie, never before one"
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
