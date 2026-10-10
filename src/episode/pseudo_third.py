# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Device D -- the pseudo-third voice (duetto_genre.md S3.3a).

Over a duetto 10th-exchange episode the subject (the upper/leader line) is doubled a diatonic
THIRD above, as an equal-duration chord member in its own voice -- Fux's "third part in thirds",
which invertible counterpoint at the tenth is precisely what licenses. The texture swells to
near-three-voice without a third actuator (`voice_count` stays 2): the double is a double-stop in
the leader's hand, engraved as a chord (output.chord_group) and read by the piece checker and the
artefact detector as its head -- the real subject line (theory.voice_line). The double is an
UNMARKED member (no `Note.grip`; G3d design S1.3): the line rule reads an unmarked group's LOWEST
member as its line, here the real subject note, and the tenth above as the rest of its sonority.

SPARING: only the exchanged reps (rep >= exchange_at), where the certified tenth is in play, then
the texture recedes to two lines. Cleanliness is CERTIFIED AT GENERATION (operator ruling
2026-08-23), the house certify-what-you-deploy stance (laws.md L030): a double is emitted only where
it (1) COINCIDES with a real attack in its own voice at that attack's duration, so it is a legal
equal-duration double-stop the checker collapses to its head (theory.voice_line.voice_lines), never
a stray note overlapping a sustained real note (D008); (2) does not overflow
the leader's compass; (3) forms no parallel perfect against a real voice; and (4) doubles a head reached and
left by step -- no double over a leap (operator ruling 2026-10-06, `_drop_leapt`). Where any fails, the
double is dropped -- the texture recedes to two lines. `find_pair_parallels` is the same at-source
parallel authority the other generators call, so the piece checker's LINE kinds (which read the
head) never have to police the double. Its SONORITY kinds do read it (G3d, `checker.piece_checker_sonority`:
range, warrant, struck second, envelope crossing and unison, cross relation, exposed second), and the
compose gate's per-part reach (`playability.playability_part_reach`) reports the tenth one hand strikes as a
`hand_reach` WARNING -- beyond the ruled span of 12, recorded with no finding (operator ruling R2, 2026-10-09,
duetto_genre.md S3.3a), as is gate (3), a veto of the WARNING kind `parallel_perfect` that predates the
2026-10-07 cost ruling. The two PART kinds are the exception (the parts core's K9d,
`checker.piece_checker_parts`): `part_fusion` and `part_collision` read each part by its TOP, as the
parts census does, so on a distinct-body duetto (duo_2, e.g. flute_cello) the double IS that part's
line for them, and a double in unison with the other part can be reported as a collision.

The coincidence gate (1) matters because the seeds are read off the RAW per-repetition grid while
the double rides the TIED surface (render_finalise ties suspensions before appending the double): a
tie can merge the real lower-line attack a double was seeded to shadow into the previous note,
deleting that onset from the real voice -- the double left there would then have no head to chord
with. `_bind_to_real_attacks` enforces (1) against the real notes.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.constants_piece import PIECE_STEP_MAX_SEMITONES
from common.domain import EpisodeSpec, HarmonicGrid, Note
from episode.render_grids_pitch import _pl_to_midi
from episode.render_raw_lines import episode_raw_lines, rep_base_pos
from episode.render_types import RepetitionResult
from theory.grid_harmony import spell_lines
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

# The added part is the LOWER voice doubled a diatonic TENTH above (Fux; duetto_genre.md S3.3a):
# an octave (7 diatonic steps) plus a third (2). The tenth -- not a bare third -- is the canonical
# choice for TWO reasons: it is the certified invertible interval itself (invertible-at-the-10th
# guarantees the lower voice transposed a tenth is consonant with the upper, so the double is clean
# by construction), and it lifts the doubling clear of the bass into audible register when the
# exchange has seated the lower line deep (a bare third there is inaudible -- operator 2026-08-24).
# Pitch, degree and chromatic spelling all fall out of the same _pl_to_midi + spell_lines the real
# line used, adding it to the line's own pitch_level.
DIATONIC_TENTH_STEPS: int = 9

# The double is a FAUXBOURDON (parallel thirds/sixths/tenths -- the "sweetness" figure,
# rhetoric/figurae.yaml), and parallel thirds must not run MORE THAN 3 beats (Kirnberger II.6, the
# `extended_parallel_thirds` cost). So the swell is a short burst at the 10th-exchange, then it
# recedes to two lines -- not a sustained third voice (which reads as a long parallel-thirds
# passage, un-Bachian). This is also exactly the design's "sparing ... then recede" (S3.3a).
MAX_FAUXBOURDON_BEATS: int = 3

# One attack of the doubled (lower) line: (onset, duration, pitch_level, base_pos, voice).
SubjectSeed = tuple[Fraction, Fraction, int, int, int]


def doubled_notes(
    *,
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int],
    harmonic_grid: HarmonicGrid,
    real_notes: list[Note],
    metre: tuple[int, int],
) -> list[Note]:
    """The clean pseudo-third chord members for one 10th-exchange episode (S3.3a).

    Empty unless the episode schedules the swell; empty too when every candidate is dropped -- so
    the caller appends nothing and the surface is byte-identical to the two-voice episode."""
    if not spec.pseudo_third_voice or spec.exchange_at is None:
        return []
    beat: Fraction = Fraction(1, metre[1])            # the denominator note is one beat
    seeds: list[SubjectSeed] = _fauxbourdon_seeds(
        results=results, spec=spec, key=key, leader_voices=leader_voices,
        episode_end=episode_end, max_span=MAX_FAUXBOURDON_BEATS * beat,
    )
    if not seeds:
        return []
    candidates: list[Note] = _candidates_from_seeds(
        seeds=seeds, key=key, harmonic_grid=harmonic_grid, register=spec.register,
    )
    bound: list[Note] = _bind_to_real_attacks(
        candidates=candidates, real_notes=real_notes,
    )
    return _drop_parallels(candidates=_drop_leapt(candidates=bound, real_notes=real_notes), real_notes=real_notes)


def _drop_leapt(*, candidates: list[Note], real_notes: list[Note]) -> list[Note]:
    """Keep only doubles whose HEAD -- the real note they double, in their own voice -- is reached AND left by at most
    a step (`PIECE_STEP_MAX_SEMITONES`; a voice's first or last note has no neighbour on that side): no double over a
    leap (operator ruling 2026-10-06, D/37 bar 35, fingerprints_w1_form.md S4.7c). A double rides a hand that also
    plays the line, so over a leaping line the hand would stretch a tenth while it jumps.

    `real_notes` is the post-tie two-voice surface, monophonic per voice, and every candidate is already bound to a
    real attack (`_bind_to_real_attacks`), so its head is the real note at its (voice, onset)."""
    line: dict[int, list[Note]] = {}
    for n in sorted(real_notes, key=lambda n: n.onset):
        line.setdefault(n.voice, []).append(n)
    at: dict[tuple[int, Fraction], int] = {(v, n.onset): i for v, notes in line.items() for i, n in enumerate(notes)}
    assert len(at) == len(real_notes), (
        "Device D's leap gate reads the real two-voice surface as one line per voice, but two real notes share a "
        "(voice, onset): the doubles were appended before the gate ran (render_finalise appends them after it)")

    def stepped(c: Note) -> bool:
        notes, i = line[c.voice], at[(c.voice, c.onset)]
        near = notes[max(i - 1, 0):i + 2]
        return all(abs(b.pitch - a.pitch) <= PIECE_STEP_MAX_SEMITONES for a, b in zip(near, near[1:]))
    return [c for c in candidates if stepped(c)]


def _bind_to_real_attacks(
    *, candidates: list[Note], real_notes: list[Note],
) -> list[Note]:
    """Keep only doubles that COINCIDE with a real attack in their own voice, adopting that real
    note's duration -- so every survivor is a legal equal-duration double-stop the checker collapses
    to its head (theory.voice_line.voice_lines), never a stray note overlapping a sustained real
    note (D008).

    A double is seeded from the RAW per-repetition grid but rides the TIED surface (render_finalise
    ties before appending it), so a tie that merged the real lower-line attack this double shadowed
    into the previous note leaves the double orphaned at an onset the real voice no longer attacks.
    Such an orphan is dropped -- the design's recede-to-two-lines where the swell cannot stay clean
    (S3.3a). `real_notes` is the post-tie two-voice surface (monophonic per voice), so `(voice,
    onset)` keys it uniquely."""
    head_dur: dict[tuple[int, Fraction], Fraction] = {
        (n.voice, n.onset): n.duration for n in real_notes
    }
    bound: list[Note] = []
    for c in candidates:
        dur: Fraction | None = head_dur.get((c.voice, c.onset))
        if dur is None:
            continue
        bound.append(c if c.duration == dur else replace(c, duration=dur))
    return bound


def _candidates_from_seeds(
    *,
    seeds: list[SubjectSeed],
    key: str,
    harmonic_grid: HarmonicGrid,
    register: dict[int, tuple[int, int]],
) -> list[Note]:
    """The double a diatonic third above each subject seed, spelled in-key, within compass.

    Certifies nothing against the other voices yet -- that is `_drop_parallels`. Split out so the
    third interval, its spelling, and the compass cap are testable without a full episode."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    natural_midis: list[int] = []
    onsets: list[Fraction] = []
    meta: list[tuple[Fraction, Fraction, int, int]] = []   # (onset, dur, degree, leader_voice)
    for onset, dur, pl, base_pos, voice in seeds:
        degree, _oct, midi = _pl_to_midi(
            pl=pl + DIATONIC_TENTH_STEPS, base_pos=base_pos,
            root_pc=root_pc, scale=scale,
        )
        natural_midis.append(midi)
        onsets.append(onset)
        meta.append((onset, dur, degree, voice))

    # Spell the double as its own line against the same grid, so its chromatic inflection tracks the
    # doubled line's (a parallel tenth preserves the raise/lower that line carries).
    (spelled,) = spell_lines(lines=[(natural_midis, onsets)], grid=harmonic_grid)

    return [
        Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=degree)
        for (onset, dur, degree, voice), pitch in zip(meta, spelled)
        # Compass cap: a double above the voice's own range would be unplayable -- recede here.
        if pitch <= register[voice][1]
    ]


def _fauxbourdon_seeds(
    *,
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    leader_voices: list[int],
    episode_end: Fraction,
    max_span: Fraction,
) -> list[SubjectSeed]:
    """Seeds for ONE short fauxbourdon burst on the LOWER-seated line, at the 10th-exchange.

    The burst begins at the exchange (the first note of rep >= exchange_at, where the certified tenth
    comes into play) and lasts at most `max_span` (3 beats, Kirnberger II.6), then the texture recedes
    to two lines. The lower voice is what a tenth-doubling adds a third part TO (Fux; S3.3a) -- NOT
    the leader, which the exchange may seat either high or low. Each line is read off the episode's raw
    lines (`render_raw_lines.episode_raw_lines`), exactly as render_finalise realises it: the opening as
    the register frame, R016 truncation at episode_end, the lower line sounded by the rep's follower (the
    planned pair's other member, `EpisodeSpec.pair_other`)."""
    lines = episode_raw_lines(results=results, spec=spec, key=key, episode_end=episode_end,
                              leader_voices=leader_voices)
    raw: list[SubjectSeed] = []
    for rep_idx, rep in enumerate(results):
        if rep_idx < spec.exchange_at:
            continue
        leader_voice: int = leader_voices[rep_idx]
        upper_base: int = rep_base_pos(open_degree=rep.upper_opening_degree, open_octave=rep.upper_opening_octave)
        lower_base: int = rep_base_pos(open_degree=rep.lower_opening_degree, open_octave=rep.lower_opening_octave)
        voice: int = spec.pair_other(leader_voice) if lower_base <= upper_base else leader_voice
        raw.extend((n.onset, n.duration, n.pl, n.base_pos, voice)
                   for n in lines.get(voice, []) if n.rep == rep_idx)
    if not raw:
        return []
    start: Fraction = raw[0][0]
    return [seed for seed in raw if seed[0] < start + max_span]


def _drop_parallels(
    *, candidates: list[Note], real_notes: list[Note],
) -> list[Note]:
    """Drop every double that forms a parallel perfect against a real voice, re-checking until the
    survivors are clean (each pass removes at least the flagged onsets, so it converges).

    The double against the subject it shadows is parallel THIRDS -- never a perfect class -- so that
    pair yields nothing; the real drops are against the other real voice (the bass)."""
    real_by_voice: dict[int, list[Note]] = {}
    for n in real_notes:
        real_by_voice.setdefault(n.voice, []).append(n)
    kept: list[Note] = list(candidates)
    while kept:
        bad_onsets: set[Fraction] = set()
        for voice_notes in real_by_voice.values():
            for fault in find_pair_parallels(kept, voice_notes):
                bad_onsets.add(fault.onset)
        if not bad_onsets:
            break
        kept = [c for c in kept if c.onset not in bad_onsets]
    return kept
