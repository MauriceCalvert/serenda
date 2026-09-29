# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Entry attestation -- does a planned entry SOUND the line the plan owes it?

Two questions, one concern (#0500). Both REPORT; neither gates.

1. **Can it?** `span_shortfalls` reads the PLAN alone. An entry's granted window is
   `entry_bars * bar_length`, and a DELAY-bearing entry owes `delay + subject_span`, because
   the follower starts a delay in and still owes the whole subject. It is not granted that:
   `entry_bars` is `ceil(subject_span / bar_length)` with no delay term
   (`planner.entry_planner_spans._entry_bars`, stated in `domain_plan.EntrySpec`), and the
   renderer emits the follower against the LEADER's end
   (`entry.entry_renderer_treatments._emit_stretto`), dropping every note past it. Exact,
   deterministic, needs no notes.

2. **Did it?** `missing_onsets` reads the NOTES: every onset a subject-carrying entry line owes
   must carry a note in that voice.

Modelled on `canon.canon_invariant.canon_breaches` -- the one place in this engine that already
holds derived material to its model note for note, so that "a comes that deviates by a single
note fails in both directions at once". The imitative entry path had no equivalent:
`checker.device_attest` is its only planned-device-vs-notes check, its sole call site
(`publisher.publish`) is gated on the `duetto:` device-schedule block, which only
`data/genres/duetto.yaml` and `data/genres/invention.yaml` declare, and where it does run
it compares the follower's FIRST onset to the delay and nothing else -- so a two-note stump
attests as a held stretto.

DELIBERATE SCOPE, so the instrument never cries wolf:

- **Onsets, never pitch.** A tonal answer mutates the head's degrees, an inversion mirrors them,
  a key window re-spells them; pitch identity needs the transposition math and is its own rule.
- **Onsets, never duration.** `playability.breath.apply_breaths` legitimately shortens a note to
  open a rest on a breathing consort (a keyboard piece is returned byte-identical, a wind one is
  not), and `_emit_line` truncates a straddling note rather than dropping it.
- **An owed onset another line happens to fill in the same voice counts as SOUNDED**, so a count
  here can UNDER-report and never over-report. The direction is chosen deliberately: a gate that
  over-reports gets ignored.
- **`fragmentation` is excluded** -- it lays repeated HEAD cells by design (treatments.yaml), a
  different owed line that needs its own rule.
- **The WOVEN surface is excluded.** The premise here -- that an entry sounds `subject_durations`
  verbatim -- is `entry.entry_renderer`'s emission contract, read and verified. The N-voice weave
  (`weave.weave_realizer_wiring`) does not use that renderer: it lays ONE continuous body, and it
  MERGES owed attacks (sinfonia C/1002 bar 1 sounds the subject's two pairs of semiquavers as
  quavers), so an onset rule reports it wholesale and says nothing true. Attesting the weave needs
  its own contract read first; the observation is #0501, not a breach here.

Engine-free (A009): reads `Note` primitives, the plan's entries and the pair's durations.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan, GeneratedSubjectPair, Note

# The treatments whose subject-carrying lines are `pair.subject_durations` laid WHOLE, so the owed
# rhythm is the subject's own (entry_renderer_treatments / entry_renderer_mirror).
_WHOLE_SUBJECT: frozenset[str] = frozenset({"statement", "inversion", "stretto", "mirror_stretto"})


@dataclass(frozen=True)
class EntryBreach:
    """One entry line that does not sound what the plan owes it."""
    bar: int
    treatment: str
    voice: int
    role: str          # "leader" | "follower"
    owed: int
    sounded: int
    detail: str


def _line_onsets(*, start: Fraction, durations: list[Fraction]) -> list[Fraction]:
    """The onset of each note of a line laid from *start*, exact Fractions, no tolerance."""
    onsets: list[Fraction] = []
    onset: Fraction = start
    for dur in durations:
        onsets.append(onset)
        onset += dur
    return onsets


def _follower_voice(spec: EntrySpec) -> int | None:
    """The part the PLAN seated the delayed copy in -- the entry's seated COMPANION: the one
    `spec.octaves` key that is not the lead, in insertion order (the plan seats the lead, then its
    companion; nvoice_parts.md S10.6 item 122), never guessed from whichever voice happens to sound
    (`device_attest_recover` reads the same seated companion, and only asks whether it sounds)."""
    others: list[int] = [v for v in spec.octaves if v != spec.lead_voice]
    assert len(others) <= 1, (
        f"entry at bar {spec.bar}: the plan seats at most one companion beside lead {spec.lead_voice}, "
        f"got {others}")
    return others[0] if others else None


def _entry_lines(
    *, spec: EntrySpec, pair: GeneratedSubjectPair, bar_length: Fraction,
) -> list[tuple[str, int, Fraction]]:
    """The (role, voice, line start) of every subject-carrying line this entry owes: its lead, and
    for a delay-bearing treatment the follower a delay later. Empty for a treatment outside
    `_WHOLE_SUBJECT`.

    The line starts where the entry is ENTERED, not where its bar begins: an entry the one before
    it overhangs into is entered `start_offset` late (#0526) and its whole line slides with it.
    Reading the claimed bar instead reports every slid entry as missing the notes it does sound,
    a quarter of a bar away -- which is what this half did until the field existed."""
    if spec.treatment not in _WHOLE_SUBJECT:
        return []
    start: Fraction = (spec.bar - 1) * bar_length + spec.start_offset
    lines: list[tuple[str, int, Fraction]] = [("leader", spec.lead_voice, start)]
    follower: int | None = _follower_voice(spec)
    if spec.delay is not None and follower is not None:
        lines.append(("follower", follower, start + spec.delay))
    return lines


def span_shortfalls(
    *, plan: FormalPlan, pair: GeneratedSubjectPair,
) -> list[EntryBreach]:
    """Every entry whose granted window CANNOT hold the line it owes -- the plan-only half, exact
    and independent of what was rendered. A delay-bearing entry owes `delay + subject_span` and is
    granted `entry_bars * bar_length` PLUS its `overhang` -- the time past its claimed bars that
    a delayed entry legitimately sounds into the next span, which that span carries as its own
    `start_offset` (#0500). Before that existed the overhang was always zero and every delayed
    entry breached here; the shortfall is what the renderer must drop.

    Both terms are measured from the entry's CLAIMED bar, which is why the entry's own
    `start_offset` (#0526) appears in what it owes: an entry entered late still has to finish
    inside the window its bars plus its overhang describe, and the slide is time already spent."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    assert span > 0, "a subject that sounds no time cannot be attested"
    out: list[EntryBreach] = []
    for e in plan.entries:
        if e.treatment not in _WHOLE_SUBJECT or e.delay is None:
            continue
        granted: Fraction = e.entry_bars * plan.bar_length + e.overhang
        owed: Fraction = e.start_offset + e.delay + span
        if owed <= granted:
            continue
        lost: list[Fraction] = [
            o for o in _line_onsets(
                start=e.start_offset + e.delay, durations=list(pair.subject_durations))
            if o >= granted
        ]
        follower: int | None = _follower_voice(e)
        out.append(EntryBreach(
            bar=e.bar, treatment=e.treatment,
            voice=e.lead_voice if follower is None else follower,
            role="follower", owed=len(pair.subject_durations),
            sounded=len(pair.subject_durations) - len(lost),
            detail=(
                f"the window cannot hold the line: the entry is granted {e.entry_bars} bar(s) "
                f"plus an overhang of {e.overhang} ({granted}) and owes "
                f"{e.start_offset} + {e.delay} + {span} = {owed}. The follower's last "
                f"{len(lost)} of {len(pair.subject_durations)} notes start at or past the "
                f"granted end and are dropped (entry_renderer_treatments._emit_line, R016)."
            ),
        ))
    return out


def missing_onsets(
    *, plan: FormalPlan, pair: GeneratedSubjectPair, notes: list[Note],
) -> list[EntryBreach]:
    """Every subject-carrying entry line with an owed onset that nothing sounds in that voice --
    the note-reading half. Under-reports by construction (see the module docstring), so a breach
    here is a fact, not an inference."""
    durations: list[Fraction] = list(pair.subject_durations)
    by_voice: dict[int, set[Fraction]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, set()).add(n.onset)
    out: list[EntryBreach] = []
    for e in plan.entries:
        for role, voice, start in _entry_lines(spec=e, pair=pair, bar_length=plan.bar_length):
            owed: list[Fraction] = _line_onsets(start=start, durations=durations)
            sounded: set[Fraction] = by_voice.get(voice, set())
            absent: list[Fraction] = [o for o in owed if o not in sounded]
            if not absent:
                continue
            out.append(EntryBreach(
                bar=e.bar, treatment=e.treatment, voice=voice, role=role,
                owed=len(owed), sounded=len(owed) - len(absent),
                detail=(
                    f"voice {voice} sounds {len(owed) - len(absent)} of the {len(owed)} notes this "
                    f"{e.treatment} {role} owes from {start}; nothing sounds at "
                    f"{[str(o) for o in absent[:6]]}"
                    f"{' ...' if len(absent) > 6 else ''}"
                ),
            ))
    return out


def attest_entries(
    *, plan: FormalPlan, pair: GeneratedSubjectPair | None, notes: list[Note],
    woven: bool = False,
) -> list[str]:
    """Both halves as trace/log lines, most structural first. Empty when every planned entry both
    CAN and DOES sound its line. A Form that states no subject (`pair is None`) owes nothing, and
    a WOVEN surface is not attested at all (module docstring: its realiser has a different
    emission contract, so this rule would report it wholesale and say nothing true)."""
    if pair is None or not plan.entries or woven:
        return []
    return [
        f"L2a Entry attest: bar {b.bar} {b.treatment} {b.role} v{b.voice} "
        f"{b.sounded}/{b.owed} notes -- {b.detail}"
        for b in (span_shortfalls(plan=plan, pair=pair)
                  + missing_onsets(plan=plan, pair=pair, notes=notes))
    ]
