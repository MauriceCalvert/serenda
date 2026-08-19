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

from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
)
from theory.sg_constants import LINE_SPAN_SAFETY_CEILING


# The octave-invariant hard faults the statement walk always rejects on:
# parallels survive any octave anchoring, an unprepared dissonance is a
# clang at any transposition. A crossed minor 2nd is NOT here -- check_piece
# does not emit it (the clash is stepwise, so #0062's leap-isolation test
# never fires), and a crossing's quality (major vs minor 2nd) is mode-
# dependent, so unlike these it is NOT judged across every journey mode but
# in the home key alone (see _attempt_pair, #0067).
_PAIR_GATE_HARD_KINDS: tuple[str, ...] = (
    "parallel_perfect", "unprepared_dissonance",
)


def _realise_statement_notes(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    key: str,
    metre: tuple[int, int],
) -> list:
    """Realise the canonical (upper = subject oct 5, lower = cs oct 4)
    statement in *key*. The ONE realiser the gate and CS selection both use,
    so they cannot drift on the anchor -- load-bearing because crossing is
    octave-sensitive (parallels are not)."""
    from theory.harmony import realise_statement_voices
    return realise_statement_voices(
        voices=[
            (list(subject_degrees), list(subject_durations), list(subject_pitch_levels), 5),
            (list(cs_degrees), list(cs_durations), list(cs_pitch_levels), 4),
        ],
        key=key,
        metre=metre,
    )


def _realise_pair_statement(pair: GeneratedSubjectPair, key: str) -> list:
    """The pair's canonical statement alignment in *key* (subject above CS)."""
    return _realise_statement_notes(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        key=key,
        metre=pair.metre,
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
) -> list:
    """Octave-invariant hard faults (parallels, unprepared dissonances) in the
    canonical statement in *key*. Raw-list core shared by the pair object
    wrapper and the multi-key authority."""
    from checker.piece_checker import check_piece
    notes = _realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=key, metre=metre,
    )
    return [f for f in check_piece(notes=notes, metre=metre)
            if f.kind in _PAIR_GATE_HARD_KINDS]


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
    )


def _pair_gate_keys(brief: ResolvedBrief) -> list[str]:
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


# #0027 Move 4: the line-span constraint is now a RELAXABLE cost in the
# continuation / CS solve (LINE_SPAN_SOFT_TARGET, priced by
# LINE_SPAN_EXCESS_PENALTY), so the solve prefers a coupled line and only
# a sanctioned gesture that cannot be kept narrow widens the hand. The
# former hard reject at 13 is demoted to a high SAFETY CEILING that fires
# only on a genuinely unplayable span (a wider subject occupies most of a
# hand by itself: no octave anchoring can then keep the two voices both
# coupled, spacing <= 30, and uncrossed, L004). v1 texture calibration.
MAX_LINE_SPAN_DIATONIC: int = LINE_SPAN_SAFETY_CEILING


def statement_pair_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    brief: ResolvedBrief,
    metre: tuple[int, int],
) -> list:
    """THE single authority for the hard faults the pair gate flags on an
    (upper = subject, lower = cs1) statement: D013 parallels + unprepared
    dissonances in EVERY journey-mode key, plus a HOME-key crossed minor 2nd
    (#0067).

    Both the pair gate (_attempt_pair) and CS selection
    (countersubject._cs_realised_clean) call this, so the gate predicate and
    the predicate the CS solver optimises toward cannot drift -- the drift
    (selection omitting the crossing and using a wider anchor) is what dropped
    gesture heads to enumerated fallback (#0028)."""
    faults: list = []
    for key in _pair_gate_keys(brief=brief):
        faults.extend(_statement_hard_faults(
            subject_degrees=subject_degrees, subject_durations=subject_durations,
            subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
            cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
            key=key, metre=metre,
        ))
    # The crossing is mode-dependent, so it is judged in the HOME key alone --
    # the key the audition plays and the ear ruled on (#0067). UNCONDITIONAL
    # since the knob diet (2026-07-21, hardened from the reject_crossed_minor_second
    # flag): the crossed minor 2nd -- the lower-role voice a semitone ABOVE the
    # subject -- is the seed-44 clash the operator's ear rejected (verdict
    # 2026-06-20). A crossed MAJOR 2nd (seeds 13/3331) and an uncrossed minor 2nd
    # (subject above CS) are both tolerated; only the crossed semitone offends.
    faults.extend(_crossed_minor_seconds(notes=_realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=brief.home_key, metre=metre,
    )))
    return faults
