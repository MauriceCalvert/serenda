---
id: 0306
slug: idiom-axis-is-inert-on-device-schedule
severity: high
disposition: open
scope: src/common, src/brief, data/taxonomy, src/device_schedule
rules: [L021, A003, D003]
blocked_by: []
---

# `idiom:` is a label with no engine on device_schedule — the genre declares arpeggios and the piece has none

The operator's report, verbatim: *"prelude.yaml declares idiom: broken_chord but the generated
preludes don't seem to have broken chords."* He is right, and the axis is not merely
mis-tuned — on the `device_schedule` Form **nothing reads it at all**.

L021 forbids a silent no-op that quietly produces something other than what was asked for.
This is that, on the one axis whose name is musician-facing.

## Repro

```bash
python tools/compose.py --genre prelude --home-key C --seed 1001 --out output/x
grep -c "F.arpeggio" output/x/prelude_C_1001.trace     # 0
grep "^idiom" output/x/prelude_C_1001.brief            # idiom: broken_chord
```

Zero arpeggio bars in a piece whose resolved brief, engraved header and running text all say
`broken_chord`. Verified on `e8290ee5`.

The complete set of live readers of `brief.idiom`:

| site | what it does with it |
|---|---|
| `annotation/build_header.py:84` | prints it in the score header |
| `annotation/build_running.py:142` | running-text prose |
| `grammar/figures/ritornello/ritornello_model.py:127` | a DIFFERENT Form |
| `brief_resolver.py:55` | `CONTINUOUS_FLOW_IDIOMS` membership |

Nothing in `device_schedule/`, `gait/`, `surface/`, `planner/` or `realizer/` reads it. The
first two PRINT it, which is why this is also D003: the trace and header assert a surface the
notes do not have.

## Root cause

`IDIOM_FIGURE_FAMILY` was excised at T10 (`constants_taxonomy.py:79`) when the figuration Form
dissolved, and the surface passed to the device ISA. `legality.yaml` records the consequence as
though it were a design: *"The device ISA owns the surface (figure families per device), so the
idiom is a brief default only."* A "brief default only" is a value nothing consumes.

The naming collision hides it. `broken_chord` is BOTH an idiom (dead) and a runner primitive
(`base_recipes.yaml` `F.arpeggio: {realize: broken_chord}`, live, mined at 93 pieces / 2,310
runs). The genre YAML sets the dead one.

## Why it is filed rather than fixed in flight

Every candidate fix changes what existing genres render, so it needs its own audition. The
device_schedule Form's `legal_idioms` are `[broken_chord, scalar, dialogue]` and **none of the
three is consumed** — so this is not one broken value, it is the whole axis on this Form.

## The precedent that already settled the principle

T1 pulled `fortspinnung` out of every `legal_idioms` roster and wrote the reason into
`legality.yaml`: *"an idiom whose engine is gone renders as the shared figure path — silently
different music."* That is exactly the state `broken_chord`, `scalar` and `dialogue` are in on
`device_schedule` now. The discipline exists; it was not applied here.

## Fix sketch — three routes, and they are not exclusive

**A. Make the axis honest (correctness, do first).** Apply T1's own rule: an idiom with no
consumer leaves the roster. Taken literally this empties `device_schedule.legal_idioms`, and
the resolver then leaves idiom unset, as it already does for the `assembly` container Form.

  **Coupling that must be handled first, or this breaks a ruling:** `broken_chord` is in
  `CONTINUOUS_FLOW_IDIOMS`, which is what currently defaults `continuous_flow` True for the
  prelude (#0289). Removing it flips that to False and the interior-cadence loop stamps PACs
  back into the prelude — which the operator ruled against by ear. So the genre files must
  carry `continuous_flow: true` EXPLICITLY before the roster is touched. `prelude.yaml` does
  not today; the deleted `prelude_fortspinnung.yaml` did.

**B. Give it a consumer on the surface (the feature).** The idiom biases which figure a span
gets. Blocked by a structural fact, not by effort: every spin device pins
`expands: {F.subject: 100}`, and `expands` is *descriptive* for spin, not consulted — only the
pedal and close policies draw. So a bias has nothing to bias until either the device walk is
biased instead (cheap, coarse: tip the Markov walk toward `D.pedal`, the one arpeggio-bearing
device) or spin spans realise per-bar figures in the VM — which is `vm_migration.md` §5.6 fork
**(b)**, examined and refused twice, most recently 2026-08-07.

**C. Let the idiom select the GRAMMAR, not the surface.** `idiom: broken_chord` names a slice
whose mined figures really are arpeggios. This is the honest reading of "surface manner" now
that the ISA owns per-span figures, and it needs no renderer change — only a slice. Note the
corpus constraint: within the Bach preludes only BWV 846/846a are pedal-dominant (2 of 96, and
they are one piece), so the slice must come from a wider repertoire or the option is authored
and declared.

**Restoring `prelude_arch` gives `broken_chord` a real consumer on its own Form** and is the
cheapest route to the axis meaning something somewhere. It does not fix this finding, which is
about `device_schedule`.

Recommended order: A (stop the lie), then C (make it mean something), and B only if the ear
asks for it after both.
