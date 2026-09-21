---
id: 381
slug: plan-root-pins-built-but-unwired
severity: low
disposition: implemented
scope: planner.root_pin, realizer.spun_support, realizer.spun_suspension, realizer.spun_leapbass, realizer.spun_peer
rules: [L017, A009]
blocked_by: []
---

## Problem

`planner.root_pin.plan_root_pins` (`src/planner/root_pin.py`) builds one `RootPin` per harmonic
slot, and its only caller is `tests/root_pin_test.py`. The realizer re-derives the same decision
inline, and `HarmonicSlot` carries no pin. One decision has **four** spellings in the executor and a
fifth, dead, in the planner (L017), and the planner's is the dead one.

## Repro — re-verified 2026-09-21, and it is WIDER than filed

```
git grep -n "plan_root_pins" -- src tests tools
git grep -n "state_root" -- src
```

`plan_root_pins`: zero production callers (only `tests/root_pin_test.py`, 5 call sites).

The inline homes, all of them:

| where | spelling | onset rule |
|---|---|---|
| `realizer/spun_support.py:190` | `state_root=(fig_is_upper and j == 0)` | the window's first strike |
| `realizer/spun_suspension.py:167` | `state_root=(fig_is_upper and j == 0)` | the window's first strike |
| `realizer/spun_leapbass.py:94` | `state_root=(req.fig_is_upper and j == 0)` | the bar's first beat |
| `realizer/spun_peer.py:245` | `if is_downbeat and fig_is_upper:` | `is_downbeat=(j == 0 and not change_pcs)` (`:336`) — the bar-starting window |

The first three all reach `spun_support._ranked_support_positions` (`:83`, `:127`), which adds the
stand-down clause the planner has no equivalent of: `owe_root = state_root and (fig_midi % 12) !=
(pos_midi(base_pos) % 12)` — the pin is not owed where the figure already sounds the root, or the
two voices collapse into a unison (#0325). `spun_parallel` has no root rule (a locked shadow) and
is not a home. **The filed scope named only `spun_support` and `spun_suspension`; `spun_leapbass`
and `spun_peer` are now in it.**

## Ruling (operator, 2026-09-15)

Wire it rather than retire it (survey tranche B, question 3). Unchanged; what is owed now is which
of the two wirings below.

## Why the effect looks landed while the object is dead

`root_pin.md` § *Build staging* marks Stage 2 ("the second voice honors the pin, family by family")
**landed** at commit `26352484`. It landed as the sort-key convention above, not as a read of
`RootPin`. `register_authority.md:1051-1053` already names this pattern: *landed-but-bypassed* —
the effect shipped while the designed object stayed dead. `src/planner/root_pin.py`'s module
docstring still claimed Stage 2 was ahead of it; corrected in this commit to state the real build
state, the L017 count and the A009 constraint below.

## The constraint that decides the direction (A009)

Consolidating the four inline homes into `planner/root_pin.py` and calling it from the realizer is
**illegal**, not merely undone: A009 is "layering is enforced by import direction — the executor
(renderers, checker) must not import the planner", and it is checked statically. So the only legal
wire is PLANNER -> a plan-carried object -> realizer: the planner emits pins, they ride the plan,
and the families read them instead of re-deriving. Nothing inside `planner/root_pin.py`,
`spun_support.py` or `spun_suspension.py` can do that on its own — the channel (the plan DTO, the
span renderer, `SecondVoiceRequest`) is the work, and there is no strictly additive, provably
note-identical slice of it that fits inside those three modules.

## Why its own session — and what has changed since filing

The filed reason was *"replacing the realizer's inline flag with the planner's pin moves which
voice states each root and on which onset: a surface change that needs the operator's ear, not a
byte-neutral wire."* **That is true of only one of the two wirings, and a design decision taken
since (2026-09-18) picked the other.** `prelude_voices.md` S1.0 records it verbatim:

> **#0381 choice, stated: wire `RootPin` now as a planner pin that carries HEAD's per-family onset
> rule** (peer: the bar-starting window; held and suspension: every window's first strike; leap: the
> bar's first beat). The four families read the pin instead of the inline `state_root` flag. It is
> note-identical by construction and gives one home (L017) [...]
>
> Wiring `plan_root_pins` AS BUILT would pin every slot onset, undo the B3 refit (f) and trip the
> note-identity stop, so its onset rule becomes family data first.

So the ear is owed by option (a) below and **not** by option (b). `register_authority_specs.md`
§13.14 (S6) still names the arrival pins as core §13.7 work of the register campaign, which has no
build outcome for S3-S8. `root_pin.md`'s Stage 5 (the checker throw) stays abandoned and
`chord_not_stated` remains a warning; nothing here revives it.

## What the operator must decide

**Which wiring gets built, because they cost differently and only one needs your ear.**

**(a) `plan_root_pins` AS BUILT** — every slot start pinned, always to the register-low voice,
with no "the figure already sounds the root" stand-down. This is the module's own stated policy.
It **moves notes**: it adds a root obligation at every mid-bar chord change the B3 refit
introduced, at every window strike past the first, and on bass-led bars where the families
currently owe nothing. Someone must build it before you can hear it, then you judge one
before/after pair — `prelude`, home key C, seed 1000 (`tools\compose.py --genre prelude
--home-key C --seed 1000`), the half-bar-clock piece the B3 refit changed and therefore where the
extra pins land thickest.

**(b) The S1.0 wiring** — the planner emits the pins at each family's own onset rule and the four
families read them. Note-identical by construction, so **no listen at all**; it discharges L017 and
kills the dead code. Its cost is that it is a line item inside `prelude_voices.md` S1.0, on the
`prelude-voices` branch, behind S0's N=2 census. Building it standalone here would duplicate that
work and collide with that branch.

**The question in one sentence: do we take (b) and let #0381 close when S1.0 lands, or do you want
to hear (a) first?** Nothing further can be done on this finding until that is answered — (a) is
ear-gated, and (b) belongs to another branch's build order.

Unblocks: the L017 duplication (four executor homes plus a dead planner one), the removal of
`plan_root_pins` from the dead-code list in `register_authority.md:1051`, and S2's claim order in
`prelude_voices.md`, which is specified to read these same pins and add no third home.

## Operator ruling 2026-09-21

**WIRE IT NOW.** The operator's 2026-09-15 ruling ("wire it rather than retire it") stands and is
re-affirmed; it was never carried out. The planner's root-pin decides which voice states each
chord's root and on which beat, and the realizer's own version is retired in the same change so
the decision has ONE home.

Scope for the code session: this moves notes -- invention and sinfonia surfaces shift slightly --
so it owes the standard gate (checker error-clean, then blind Bob) and ONE delivered render for
the operator's ear AFTER it is built. That ear check is a verification step, not a further
decision: do not come back for a ruling before building.

This ruling ANSWERS the A009 analysis above rather than ignoring it: the operator is ruling
that the CHANNEL is the work -- planner emits pins, they ride the plan, the families read them
-- not that a call-site edit will do. The finding was parked on him by a drain session at
`74f5cd44`; that park is superseded, because the question it was parked for is the question he
has now answered. `root_pin.md` Stage 5 (the checker throw) stays abandoned and
`chord_not_stated` remains a warning; that is not reopened here.

### Refined the same day, after the drain widened the repro

The question above was put to him as "wire / hold / retire" and he answered WIRE. The drain session
then showed (commit `74f5cd44`) that there are TWO wirings and they are not equivalent, so the
question was re-put at the right level and this is his answer:

**CARRY THE PER-FAMILY ONSET RULE AS PLANNER DATA. Note-identical by construction.**

Nothing sounds different, so no listen is owed -- which also means the "needs the ear, not a
byte-neutral wire" line in this finding's own body is true of the OTHER wiring, not of this one.
It is the shape `prelude_voices.md` S1.0 (2026-09-18) already picked.

Wiring `plan_root_pins` AS BUILT is NOT taken now: it pins every slot start and does move notes.
That remains a separate, later decision, and it is not reopened by this ruling.

So the deliverable is the consolidation: the root-statement decision stops having FIVE inline homes
in the executor (`spun_support:190`, `spun_suspension:167`, `spun_leapbass:94`, and `spun_peer:245`
spelling it a fourth way as `is_downbeat and fig_is_upper`) and becomes one planner-emitted fact
the families read. A009 stands: the executor must not import the planner, so the channel is
planner -> plan-carried object -> realizer. `root_pin.md` Stage 5 (the checker throw) stays
abandoned; `chord_not_stated` remains a warning.

**PROVE the note-identity** rather than asserting it: compose a spread of seeds across the affected
genres and show the output is unchanged. If any note moves, that is a surprise and a hard stop.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution

**IMPLEMENTED 2026-09-21** (`s/f0381-pin`). The operator's refined ruling was carried out
exactly: the per-family onset rule is now PLANNER DATA, the every-slot `plan_root_pins` policy
was NOT adopted, and Stage 5's checker throw stays abandoned.

**The five inline homes are gone.** All of them:

| was | now |
|---|---|
| `spun_support:190` `state_root=(fig_is_upper and j == 0)` | `owes_root(pin=root_pin, onset_index=j)` |
| `spun_suspension:167` same spelling | same call |
| `spun_leapbass:94` same spelling | same call |
| `spun_peer:245` `is_downbeat and fig_is_upper` (`is_downbeat=(j == 0 and not change_pcs)`) | the parameter is now `states_root`, handed the same `owes_root` answer; the `and fig_is_upper` is deleted |
| `planner/root_pin.py` — a dead `plan_root_pins` | still dead **by design** (it is the every-slot policy, which moves notes); the module's live export is now `stamp_root_pins` |

**The channel, which is what the ruling said was the work** — planner emits, the plan carries,
the families read, and A009 is respected because nothing in the executor imports the planner:

1. `RootPinRule(voice, windows)` (`common/domain_harmony.py`) with the closed value set
   `ROOT_PIN_WINDOW_{EVERY,BAR_START,NONE}` (`common/constants_figuration.py`).
2. `planner.root_pin.stamp_root_pins` owns the per-family table and is called from
   `formal_planner._finalize_plan` — the one point every model's spans arrive, so no
   composition model was touched.
3. `FigurationSpec.root_pin` carries it, the `peer_grammar` precedent exactly.
4. `realizer.spun_request.window_root_pin` is THE home in the executor: it answers "is this
   second voice the plan's root voice" (`rule.voice`, which is what `fig_is_upper` stood for)
   and "is this window pinned" (`rule.windows`, which is what the peer's `change_pcs` test
   said), and returns the window's `RootPin`. `owes_root` is THE home for the onset.
5. `render_spun_span` REFUSES a spun span the planner did not stamp. An absent rule would
   silently owe no root statement, which is a degrade dressed as a default (L030); a spun
   family added without a row in the table therefore fails on the first compose.

**NOTE-IDENTITY PROVEN, NOT ASSERTED.** 20 pieces composed before and after, lean recipe
(`--no-pdf --no-annotate --mechanical`): `prelude` C and Am seed 1000 plus C seeds 1001-1008,
`toccata_prelude` C and Am 1000, `prelude_arch` C and Am 1000, and `invention`, `sinfonia`,
`duetto` C and Am 1000 as non-spun controls (the imitative Form plans no figuration spans, so
they prove the new field and the planner chokepoint disturb nothing). The traces confirm all
five spun families were exercised — dialogue, gesture, parallel, suspension, leapbass; `prelude`
C/1004 alone carries four of them. **Every `.note` and every `.mid` is byte-identical.** So
there is nothing for Bob to hear, and no ear check is owed: the finding's own "needs the ear,
not a byte-neutral wire" line was true of the OTHER wiring, as the ruling says.

Tests: `tests/root_pin_test.py` gains the rule/stamp checks with their reject fixtures (an
unknown window rule, a rule naming no seated voice, a non-spun span left unstamped, an
unstamped spun span refused at render); `tests/spun_peer_test.py`'s voice test moved to
`window_root_pin`, where the voice decision now lives, and gained the mid-bar-window rule check.
264 targeted tests green; lawcheck 0 on every changed file (the five pre-existing L028 sites in
the two touched realizer modules were justified by those files' own convention in the same
commit).

Docs corrected in the same commits: `root_pin.md` Stage 2, `register_authority.md`'s
"currently dead code" claim and its landed-but-bypassed graveyard entry,
`register_authority_specs.md` S6 (twice), `prelude_voices.md` S1.0 and §4.8 (S1.0 now inherits
this rather than building it), and the `RootPin` docstring in `common/domain_harmony.py`.

**Deliberately NOT done, and not reopened:** wiring `plan_root_pins` as built (it pins every
slot start, moves notes, and is a separate decision the operator has not taken), and
`root_pin.md` Stage 5's checker throw — `chord_not_stated` remains a warning.
