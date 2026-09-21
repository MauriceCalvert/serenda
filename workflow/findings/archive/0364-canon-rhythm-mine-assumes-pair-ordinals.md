---
id: 364
slug: canon-rhythm-mine-assumes-pair-ordinals
severity: medium
disposition: wontfix
scope: analysis.device.extract_canon_rhythm_io
rules: [A003, D018, L021]
blocked_by: []
---

## What is wrong

`extract_canon_rhythm_io.canonic_voices` decides which actuators carry the canon by **actuator
ordinal**, not by the notes:

```python
_PAIR_ORDINALS: tuple[int, int] = (1, 2)
_BASS_ORDINAL: int = 3
```

Ordinal is MIDI order, not register and not role — CLAUDE.md says so in as many words, and the
module's own docstring even invokes that rule for the *bass* ("which actuator is the free BASS is
ASSERTED by register, never assumed from its ordinal"). It then assumes exactly that for the
**pair**, which is the harder half: the bass can be checked by register, but which two voices are
in canon can only be established from the notes.

The only guard is that ordinal 3 sits below both others. That check passes on the movements where
the assumption is wrong, so the mine reports success while pooling the wrong voices.

## Repro

`tools/mine_canon_register.py` detects the canonic pair from the notes — a strict time lag between
two actuators, scored symmetrically over both voices' onsets, with the movement title as an
independent check. Over the same population the mine uses
(`genre = 'canon' AND actuators IN (2, 3)`), it finds the pair at ordinals other than `(1, 2)` in
several movements. The clearest is **movement 536 (BWV 1087/8)**:

```
536   1087/8   lag 1   scale 1   match 1.00   3>1   inverted  axis 126  share 1.00
```

The canonic pair is actuator ordinals **3 and 1**, at perfect onset match and perfect pitch
consistency (a strict mirror about a fixed axis). Ordinal **2** is therefore *not* canonic. The
mine puts ordinal 2 in the `canonic` pool and ordinal 3 in the `bass` pool — the reverse of the
truth for both. `data/mined/_corpus/canon_rhythm.yaml` shows ordinal 3 pooled as `bass` for 536
(`simple/bass/rest_per_voice` carries `[536, 3, 0.06383]`).

Movement 534 (BWV 1087/6) detects at `2>1`, and several two-actuator movements at `2>1` as well;
for a two-actuator movement the pair is both voices either way, so only the three-actuator cases
mis-pool.

## Why it matters

`canon_rhythm.yaml` is not a report — it is **live data the composer draws from**. Every canon
genre declares `subject_rhythm_source: canon`, and `counterpoint.gesture_rhythm` reads this table
to decide how a canon subject breathes: which values it attacks in, how long it holds, how often it
rests. A free bass and a canonic voice do not breathe alike — that asymmetry is the whole point of
splitting the table by role — so pooling one as the other contaminates both bands with the other's
behaviour, and every composed canon subject is drawn from the contaminated table.

## Fix (not started)

Detect the pair from the notes, as `tools/mine_canon_register.py` already does, and refuse a
movement whose pair cannot be detected rather than falling back to an ordinal guess (L021). The
detector is written and its falsifiability is established — it agrees with all fourteen movement
titles that name an interval or a motion — so the work is to lift it into
`analysis/device/` as the shared authority (A007: one definition, two readers), repoint
`canonic_voices` at it, and **re-mine**.

## Blast radius — this is why it is its own session

Re-mining `canon_rhythm.yaml` changes the rhythm table every canon genre draws from, so it changes
**every composed canon subject**, hence every canon. That is an ear-gated change of its own, and
folding it into any other canon work would make that work unreviewable. It must not be done as a
side-fix.

## Provenance

Found 2026-09-14 while measuring Bach's canonic register relationship for canon subject SELECTION
(`tools/mine_canon_register.py`). Not a defect in that measurement — which detects the pair rather
than assuming it — but in the older mine that shares its population.


## Resolution — WONTFIX: the canon genre is closed (operator, 2026-09-21)

No code. `wontfix` is terminal-by-decision, and the decision is the genre's.

The operator closed canons on **2026-09-14** -- *"approved, reluctantly, we've gone as far as
we can on canons"* -- after the Bob/Chaz checkpoint refused both sides of the subject-selection
A/B for reasons no canon lever reaches: no chromaticism, image and free bass entering together,
the appended close, the circling bass. Subject selection was not the binding constraint, and the
remaining constraints are the scope ruling's own deliberate cuts.

Open canon findings were kept in the queue after that ruling. On **2026-09-21** the operator
ruled they go to `wontfix`: with the genre closed they are not work any session will take, and
listing them told every session to act on a genre that is not being worked. Reopen only if the
operator reopens canons -- the defect each describes is still in the tree, and this file, kept
verbatim in archive/, is the record of it.

Scope note: this closes the canon GENRE findings only. The `corpus.canonical` findings (#0390,
#0405, #0471, #0473) are the canonical DB and are untouched, as is #0351 -- its scope is
`checker.repetition`, a false positive on any ground-bass opening, which every genre shares.
