"""Statement-gate realisation and hard-fault detection for the piece-clean
pair gate (v1_3_plan item 11, ruling B).

The canonical (upper = subject oct 5, lower = cs oct 4) statement realiser and
the octave-invariant / crossing fault detectors the pair gate and CS selection
share, plus the public ``statement_pair_faults`` authority that composes them.
Relocated here from ``subject_generator.generate`` (retirement Phase 2) so the
DCP path (``subject_dcp_search``, ``subject_dcp_certify``) names the gate without
importing the OLD generator; the OLD ``generate`` facade re-imports these names so
every existing caller resolves them unchanged.
"""

from fractions import Fraction
from common.constants_piece import FULL_MIDI_RANGE, PAIR_GATE_HARD_KINDS
from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
)
from counterpoint.false_relation import leading_note_relations, simultaneous_false_relations
from theory.metre import beat_length


# The hard faults the statement walk rejects on: the shared DCP pair gate
# (common.constants_piece.PAIR_GATE_HARD_KINDS) -- the two-voice piece error standard PLUS
# the unconditional unprepared_dissonance. Aligned to the piece standard (2026-08-21, was the
# narrow parallels + unprepared pair) so an exposed 2nd over a sustain -- the struck m2 the
# ear rejects -- fails here, and shared with counterpoint.certify via common.
# A crossed minor 2nd is judged SEPARATELY below (mode-dependent, home key alone, #0067).

# The two-voice combination is register-ABSTRACT (invertibility is register-invariant), so
# the register-absolute `range` kind is suppressed here by the unbounded compass; the seat
# gate keeps `range` because it judges concrete seated MIDI (certify_slice).
_UNBOUNDED_RANGE: dict[int, tuple[int, int]] = dict.fromkeys((0, 1), FULL_MIDI_RANGE)


def realise_statement_notes(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    key: str,
    metre: tuple[int, int],
    subject_alteration: list[int] | None = None,
    cs_alteration: list[int] | None = None,
) -> list:
    """Realise the canonical (upper = subject oct 5, lower = cs oct 4)
    statement in *key*. The ONE realiser the gate and CS selection both use,
    so they cannot drift on the anchor -- load-bearing because crossing is
    octave-sensitive (parallels are not). The optional per-voice alterations
    (the solver's raised leading tone) SOUND in the realised surface; None on both
    (the compose CS-selection caller) is byte-identical to before."""
    from theory.harmony import realise_statement_voices
    return realise_statement_voices(
        voices=[
            (list(subject_degrees), list(subject_durations), list(subject_pitch_levels), 5,
             subject_alteration),
            (list(cs_degrees), list(cs_durations), list(cs_pitch_levels), 4, cs_alteration),
        ],
        key=key,
        metre=metre,
    )


def _crossed_minor_seconds(notes: list) -> list:
    """Vertical minor 2nds (a semitone) where the lower-role voice (1, the
    countersubject) crosses ABOVE the upper-role voice (0, the subject) --
    the harsh 'wrong-side' semitone the ear flags (#0067, seed 44 bar 2.5).

    The discriminator the ear uses, confirmed across the M0 batch: an
    UNCROSSED minor 2nd (subject above CS) and a CROSSED MAJOR 2nd (seeds
    13/3331, liked) are both tolerated; only the crossed semitone offends.
    check_piece misses it because the notes are stepwise (no leap isolation,
    so the #0062 detector is silent), which is why this lives in the gate.

    Sampled at every onset -- the sounding sonority changes only at attacks --
    so a clash where one voice sustains under the other's attack is caught.
    Returns a PieceFault per offending offset so the gate and its rejection
    log treat it like any other intrinsic statement fault."""
    from checker.piece_checker import PieceFault
    hits: list = []
    for t in sorted({n.onset for n in notes}):
        sounding: dict = {}
        for n in notes:
            if n.onset <= t < n.onset + n.duration:
                sounding[n.voice] = n
        upper = sounding.get(0)
        lower = sounding.get(1)
        if upper is None or lower is None:
            continue
        if lower.pitch > upper.pitch and (lower.pitch - upper.pitch) % 12 == 1:  # lawcheck: L028 pitch-interval-class wrap (semitone within the octave) is an identity, not a clock
            hits.append(PieceFault(
                kind="crossed_minor_second",
                onset=t,
                voices=(0, 1),
                detail=(
                    f"crossed minor 2nd: countersubject (v1, {lower.pitch}) a "
                    f"semitone ABOVE the subject (v0, {upper.pitch}) -- the harsh "
                    f"'wrong-side' clash the ear flags (#0067)"
                ),
            ))
    return hits


def _statement_hard_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    key: str,
    metre: tuple[int, int],
    subject_alteration: list[int] | None = None,
    cs_alteration: list[int] | None = None,
) -> list:
    """Octave-invariant hard faults (parallels, unprepared dissonances) in the
    canonical statement in *key*, realised with the pair's alterations (the raised
    leading tone SOUNDS). Raw-list core shared by the pair object wrapper and the
    multi-key authority; no alteration is byte-identical to before."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    notes = realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=key, metre=metre,
        subject_alteration=subject_alteration, cs_alteration=cs_alteration,
    )
    return [f for f in check_piece(notes=notes, metre=metre, voice_ranges=_UNBOUNDED_RANGE, pairs=PAIR_DEFAULT)
            if f.kind in PAIR_GATE_HARD_KINDS]


def statement_beat_octaves(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> int:
    """How many beat octaves (W4's `beat_octaves`: an octave class on two consecutive beats while a
    voice moves) the pair's canonical home-key statement sounds.

    The subject solver's legal set forbids the class (`counterpoint.law_beat_octaves`, fingerprints
    W4), but a LINE frame's countersubject is CONSTRUCTED (`counterpoint.cs_build_*`), never solved,
    so that law never reaches it; the sweep refuses the pair here instead, at the gate the
    construction already answers to. It is kept OUT of `PAIR_GATE_HARD_KINDS`, which the weave and
    canon gates share and the W4 ruling leaves unchanged."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    from checker.piece_checker_beat_octaves import KIND as BEAT_OCTAVES_KIND
    notes = realise_statement_notes(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels,
        key=brief.home_key, metre=pair.metre,
        subject_alteration=pair.subject_alteration, cs_alteration=pair.cs1_alteration,
    )
    return sum(1 for f in check_piece(notes=notes, metre=pair.metre, voice_ranges=_UNBOUNDED_RANGE,
                                  pairs=PAIR_DEFAULT)
               if f.kind == BEAT_OCTAVES_KIND)


def _pair_statement_faults(
    pair: GeneratedSubjectPair,
    key: str,
) -> list:
    """Hard faults intrinsic to the pair in its canonical statement
    alignment in *key* (subject above CS). Parallels found here are
    octave-invariant. Thin pair wrapper over _statement_hard_faults."""
    return _statement_hard_faults(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels,
        key=key, metre=pair.metre,
        subject_alteration=pair.subject_alteration, cs_alteration=pair.cs1_alteration,
    )


def pair_gate_keys(brief: ResolvedBrief) -> list[str]:
    """One representative key per mode the journey visits -- interval
    classes are transposition-invariant, so only the mode matters."""
    keys: list[str] = []
    modes_seen: set[str] = set()
    for key in [brief.home_key] + brief.subject_key_path:
        mode: str = "minor" if key.endswith("m") else "major"
        if mode not in modes_seen:
            modes_seen.add(mode)
            keys.append(key)
    return keys


# The hard rhythmic-motion floor a promoted countersubject must clear: at least this many
# attacks PER BAR. Each duration is one onset (the representation carries no ties), so the
# onset count is len(durations). Two per bar is the minimum that is not a drone; the
# rhythm-life SCORE (subject_dcp_rhythm_life) still ranks livelier CSs above the floor, so
# raising this only tightens the baseline -- re-sweep after any change. Shared by the CS1 gate
# (subject_dcp_search) and the CS2 triple gate (subject_dcp_triple_gate), design S8.
MIN_CS_ONSETS_PER_BAR: int = 2


def cs_meets_onsets_per_bar(
    *, durations: list, metre: tuple[int, int], bars: int, close_onset: Fraction,
) -> bool:
    """True iff the CS attacks at least MIN_CS_ONSETS_PER_BAR times in EVERY bar of the
    subject's span. A PER-BAR floor, not a total: a line that front-loads all its motion into
    bar 2 (one note in bar 1, five in bar 2) totals enough but leaves bar 1 a drone -- the
    per-bar test refuses it, where the old `len(durations) >= floor * bars` total let it pass.
    A bar with no onset at all fails too. Each duration is one onset (no ties). A bar starting at
    or after *close_onset* -- the subject's last onset -- is THE CLOSE, where the countersubject
    holds its last note with the subject's by construction (countersubject_close.md), and is not
    judged: a subject whose last note fills a bar would otherwise refuse every countersubject."""
    from theory.metre import bar_length, build_onset_list
    bl = bar_length(metre=metre)
    per_bar: list[int] = [0] * bars
    for onset in build_onset_list(durations=list(durations)):
        b: int = int(onset // bl)
        if 0 <= b < bars:
            per_bar[b] += 1
    return all(count >= MIN_CS_ONSETS_PER_BAR for b, count in enumerate(per_bar) if b * bl < close_onset)


def statement_pair_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    brief: ResolvedBrief,
    metre: tuple[int, int],
    subject_alteration: list[int] | None = None,
    cs_alteration: list[int] | None = None,
) -> list:
    """THE single authority for the hard faults the pair gate flags on an
    (upper = subject, lower = cs1) statement: D013 parallels + unprepared
    dissonances in EVERY journey-mode key, plus a HOME-key crossed minor 2nd
    (#0067) and a HOME-key simultaneous false relation (#0463).

    The sweep's pair gate (subject_dcp_search._statement_clean) and the triple's CS2
    gate (subject_dcp_triple_gate._cs2_statement_clean) both call this, so the two
    gates cannot drift -- the drift between a gate and a selection that once omitted
    the crossing and used a wider anchor is what dropped gesture heads to enumerated
    fallback (#0028). The optional alterations SOUND the solver's raised leading tone
    in the realised statement (the DCP sweep passes them)."""
    faults: list = []
    for key in pair_gate_keys(brief=brief):
        faults.extend(_statement_hard_faults(
            subject_degrees=subject_degrees, subject_durations=subject_durations,
            subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
            cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
            key=key, metre=metre,
            subject_alteration=subject_alteration, cs_alteration=cs_alteration,
        ))
    # The crossing is mode-dependent, so it is judged in the HOME key alone --
    # the key the audition plays and the ear ruled on (#0067). UNCONDITIONAL
    # since the knob diet (2026-07-21, hardened from the reject_crossed_minor_second
    # flag): the crossed minor 2nd -- the lower-role voice a semitone ABOVE the
    # subject -- is the seed-44 clash the operator's ear rejected (verdict
    # 2026-06-20). A crossed MAJOR 2nd (seeds 13/3331) and an uncrossed minor 2nd
    # (subject above CS) are both tolerated; only the crossed semitone offends.
    home_notes: list = realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=brief.home_key, metre=metre,
        subject_alteration=subject_alteration, cs_alteration=cs_alteration,
    )
    faults.extend(_crossed_minor_seconds(notes=home_notes))
    # A letter sounding in two spellings at once (#0463): the stored alterations are the minor
    # home key's, so it is judged there too; a major pair carries none and cannot sound one. And the
    # raised leading note against its natural within a beat, resolving or not (M3c.3 (A): Bach 15 in 19 movements).
    faults.extend(simultaneous_false_relations(home_notes))
    faults.extend(leading_note_relations(home_notes, beat_length(metre=metre)))
    return faults
