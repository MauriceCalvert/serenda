"""The stretto certifier's FOLLOWER-ONSET gate, restated over bare (onset, end) spans so
the corpus and the subject library can be judged by the same rule.

`subject_generator.subject_dcp_stretto._follower_onsets_aligned` answers one bit -- aligned
or not -- over `VoiceEvent`s the corpus cannot supply (it has no diatonic degree). This
states the same walk as a NAMED verdict over spans, so a mine can ask Bach's own lines the
question the gate asks a swept subject, and a probe can count which clause refuses.

The three refusals are not equivalent:

* `straddle` -- a follower note that is still sounding when the leader next attacks. That is
  SYNCOPATION, and it is the one shape a lower-voice suspension needs: the suspended note
  must outlast the other voice's attack or there is nothing held over.
* `first_off_grid` -- the follower's first overlapping onset is not a leader onset at all.

A follower onset past the leader's LAST onset is NOT a refusal (operator ruling 2026-09-21:
`algorithmic_fingerprints.md` section 4 W7, 'The fact (R6)'): no leader attack remains there
to be straddled, so the straddle rule is vacuously satisfied. The gate refused it until that ruling, because its
lookahead returned nothing, and that branch alone refused 60.9% of the 1-bar frame's candidate
delays and 30.3% of the 2-bar frame's -- a pure length artefact, since the leader's final note
is a larger share of a short subject. `note_placements` still COUNTS those notes under
`past_last_onset`, because where a follower's notes fall is a descriptive fact worth
censusing; it is simply not a verdict.

`align_verdict` is equivalent to the gate's own boolean by construction; the equivalence is
asserted, over the gate itself, by `tools/research/probe_stretto_gate.py --verify`.
"""
from fractions import Fraction

# The verdicts, aligned first. A caller tallying refusals iterates REFUSALS; one testing
# admission compares against ALIGNED, so neither spells a string literal of its own.
ALIGNED: str = "aligned"
REFUSALS: tuple[str, ...] = ("first_off_grid", "straddle")
# Where a follower note may sit without earning a verdict. Counted by `note_placements`,
# never returned by `align_verdict`.
PLACEMENTS: tuple[str, ...] = ("on_grid", "nested", "straddle", "past_last_onset")


def align_verdict(
    *, leader: list[tuple[Fraction, Fraction]], follower: list[tuple[Fraction, Fraction]],
) -> str:
    """`ALIGNED`, or the first refusal the follower earns against the leader's onset grid.

    Both lines are `[(onset, end), ...]` in time order. Only the follower's notes that begin
    before the leader's last note ends are judged: past that the two no longer overlap and
    the gate stops looking."""
    assert leader, "an empty leader has no onset grid to align against"
    assert follower, "an empty follower cannot be aligned"
    grid: list[Fraction] = sorted({onset for onset, _end in leader})
    on_grid: frozenset[Fraction] = frozenset(grid)
    leader_end: Fraction = leader[-1][1]
    first: bool = True
    for onset, end in follower:
        if onset >= leader_end:
            break
        if onset in on_grid:
            first = False
            continue
        if first:
            return REFUSALS[0]
        nxt: Fraction | None = next((o for o in grid if o > onset), None)
        if nxt is None:
            continue  # past the leader's last onset: no attack left to straddle
        if end > nxt:
            return REFUSALS[1]
    return ALIGNED


def note_placements(
    *, leader: list[tuple[Fraction, Fraction]], follower: list[tuple[Fraction, Fraction]],
) -> dict[str, int]:
    """How each overlapping FOLLOWER note sits against the leader's grid, counted rather
    than short-circuited: `on_grid`, `nested` (off-grid and finished by the leader's next
    attack), `straddle`, `past_last_onset`. `align_verdict` refuses on the first of the
    last two; this says how much of the line is of each kind, which is what a corpus census
    needs -- a texture whose notes straddle routinely is one the gate cannot certify."""
    assert leader, "an empty leader has no onset grid to align against"
    grid: list[Fraction] = sorted({onset for onset, _end in leader})
    on_grid: frozenset[Fraction] = frozenset(grid)
    leader_end: Fraction = leader[-1][1]
    out: dict[str, int] = {name: 0 for name in PLACEMENTS}
    for onset, end in follower:
        if onset >= leader_end:
            break
        if onset in on_grid:
            out["on_grid"] += 1
            continue
        nxt: Fraction | None = next((o for o in grid if o > onset), None)
        if nxt is None:
            out["past_last_onset"] += 1
            continue
        out["straddle" if end > nxt else "nested"] += 1
    return out
