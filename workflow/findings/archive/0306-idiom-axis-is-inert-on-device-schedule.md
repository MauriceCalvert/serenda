---
id: 0306
slug: idiom-axis-is-inert-on-device-schedule
severity: high
disposition: implemented
scope: src/brief, data/taxonomy, data/genres, docs/Tier1_Normative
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

## Resolution

**Route A, 2026-08-16.** `device_schedule` admits no idiom. `legality.yaml` carries
`legal_idioms: []` for it beside `assembly`, `prelude.yaml` and `invention.yaml` no longer
declare one, and the two Forms that never dispatched on the axis now say so in the one place
that is authoritative about it.

The fix sketch was one step short, and the missing step was found by prediction, not by a
failed run. Emptying the roster alone breaks the **invention**: `_resolve_idiom` folded three
sources into one `explicit` value and then asserted it was absent, but the third source is the
occasion's `default_idiom`, which is **Form-blind** — `invention` inherits `dialogue` for its
imitative Form and is legal on `device_schedule` too, so the assert would have fired on a
genre that had asked for nothing. So the resolver now separates the two:

- a **request** — the brief's `--idiom`, or the genre preset file's `idiom:` key — names the
  idiom for *this piece*, and on a Form that admits none it is refused with a message naming
  the Form, the offending value and the roster to fix;
- an **inherited occasion default** is not a request, is not applicable there, and drops.

That distinction is the whole of the code change; it is also what makes the empty roster a
usable state rather than a trap for the next Form that reaches it.

`continuous_flow: true` went into `prelude.yaml` **explicitly, first**, exactly as the sketch's
coupling warning required. It had been riding on `broken_chord`'s membership of
`CONTINUOUS_FLOW_IDIOMS`; without the explicit key, removing the idiom would have flipped the
prelude to `False` and let the cadence loop stamp interior PACs back into a running surface the
operator ruled against by ear (#0289). `invention.yaml` and `canon.yaml` already pinned it, so
`prelude.yaml` was the only genre exposed. `CONTINUOUS_FLOW_IDIOMS` itself is untouched and
still correct for the Forms that do take an idiom.

### Confirmed, one compose each, all five predictions

| predicted | observed |
|---|---|
| notes unchanged — nothing on this Form reads the axis | `grep -i idiom` over the `.trace` returns **nothing**; prelude 45 bars / 833 notes / 8 errors, invention 36 bars / 533 notes / 12 errors, all `chord_not_stated` + `unrooted_arrival`, the VM's standing profile |
| brief resolves to no idiom | `idiom: null` in both `.brief` files |
| `continuous_flow` stays True | `continuous_flow: true` in both |
| running text unchanged | the ISA stamps `spun_dialogue` / `spun_parallel` / `spun_gesture`, never `broken_chord`, so `build_running` already emitted its first `Idiom` mark at bar 1 and still does |
| header `Idiom` becomes `-` | `build_header.py:84` already had the `None -> "-"` fallback for `assembly`; no code change needed |
| a request now throws | `--genre prelude --idiom broken_chord` refuses, naming the Form and the roster |

**Chaz:** the axis leaves no architectural trace on this Form — the trace file never mentions
it — which is the finding's premise confirmed from the output side rather than the source side.
**Bob has nothing to judge:** no note moved, so there is no perceptual change to audition.
Tests: `tests/vector_resolver_idiom_test.py`, five checks, two of them must-reject fixtures
(a brief request and a preset-file request) plus the counter-fixture that the inherited default
still applies on the Form that does take one.

### The M008 split the commit gate forced

`vector_resolver.py` was already at **93** statements against M008's cap of 80, grandfathered by
the lawcheck baseline; this change's `+1` exceeded the recorded magnitude and the hook refused
the commit. Correctly — the cure is at source, not a bypass. The module held two ideas, and the
seam is exactly where the finding's work landed: *what the matrix says* versus *what a given
brief resolves to against it*. `Legality`, `load_legality` and `_validate_matrix` moved to
`src/brief/legality_matrix.py`; `vector_resolver.py` keeps `ResolvedVectors`, `_load_preset`,
`resolve_vectors` and `_resolve_idiom`. **47 statements each** — the evenness is evidence the
seam was real and not a convenience cut. `tools/genresamples.py`, `tools/genresamples_combo.py`
and the new test import from the new home rather than through a re-export, so there is one home
per L002. Confirmed by re-running the same compose: 45 bars / 833 notes / 8 errors and identical
metrics, and the survey tool collapses `device_schedule` from six combos to two with
`idiom=None`, through the empty-roster branch `valid_combos` already had.

### What this does NOT close

The operator's complaint had two halves. The **lie** is closed: no genre now declares a surface
its notes do not have. The **want** — a prelude that actually arpeggiates — is not, and route A
was never going to deliver it. That is route C (idiom selects the mined grammar slice, needing a
slice from a wider repertoire, since only BWV 846/846a are pedal-dominant among 96 Bach
preludes) or the `prelude_arch` restoration, whose PEDAL phase is arpeggios over a held bass and
which is in flight in its own session. Route B remains refused on the structural ground recorded
above. If the ear wants route C tracked in the queue on its own, it needs its own finding —
this one is about the axis, and the axis is honest now.
