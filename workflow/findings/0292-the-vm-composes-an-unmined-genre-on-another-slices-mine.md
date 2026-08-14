---
id: 0292
slug: the-vm-composes-an-unmined-genre-on-another-slices-mine
severity: high
disposition: implemented
scope: src/composition_model/device_schedule_vm_route.py, src/device_schedule/grammar_attribution.py
rules: [L021, D010, E007]
blocked_by: []
---

# The VM composes an unmined genre on another slice's mine, and calls it mined

**Operator ruling 2026-08-07: the VM must REFUSE to compose if the requested genre has not
been mined.** It currently composes anyway, on somebody else's numbers.

## The mechanism

`device_schedule_vm_route._overlay_path` decides which mined overlay conditions a slice's
figures. Its own docstring states the fallback:

> *"a slice that has been figure-mined states the overlay in its own grammar and it wins; a
> slice that has not keeps the shared `figure_recipes.yaml` and composes exactly as before.
> The shared file is **NOT authored** — it is the wtc_prelude workset's mine — so this is not
> base-vs-override but this-slice's-measurement vs another-slice's."*

and then:

> *"A slice with no grammar file at all (schedule_type "") also takes the shared file."*

So an unmined genre does not fail. It silently borrows the WTC preludes' measured note-value
mix, contour and run-lengths, and emits a piece whose figures are conditioned on music it is
not. Nothing in the output says so.

**This is L021 exactly** — a degrading fallback that silently produces worse output instead of
throwing at source. It is also D010 inverted: the guard exists but permits the case rather than
detecting it.

## The half-guard that already exists proves the hazard is understood

`grammar_load.parse_schedule_grammar` rejects an unknown top-level key with this reason:

> *"A misspelled `figures:` is the one that bites silently — the realizer would fall back to the
> shared (other-slice) `figure_recipes.yaml` and this grammar would look mined when it is not,
> exactly the span_bars typo hazard one span up."*

That guard catches a **typo in a grammar that exists**. It cannot catch the larger case: a
genre with **no grammar at all**, which takes the same silent path with no misspelling to
detect. The hazard was named and then only half-closed.

## Why it matters more now than when it was written

The whole argument for migrating off the legacy `figuration` engine is that the VM makes the
figure's shape *mined* rather than an authored constant — `FIGURATION_CHORD_TONE_LADDER` and a
stamped rhythm template become `currency` / `contour` / `notes_per_run` distributions. That
argument is worth nothing if an unmined genre quietly renders on another slice's distributions:
the piece then looks data-driven and is not, which is strictly worse than the honest constant
it replaced, because the constant never claimed to be measured.

Five of the seven genres have no mined grammar today (`preludes` and `inventions` are the two
that do). So the fallback is the majority case, not an edge.

## Repro

```
grep -n "schedule_type" src/composition_model/device_schedule_vm_route.py
```

Read `_overlay_path`: with `schedule_type == ""` it returns `_FIGURE_RECIPES_PATH` — the shared
wtc_prelude mine — for any genre. Compose any non-device_schedule genre with
`brief.realizer == 'vm'` and the spans that are VM-eligible resolve against prelude numbers with
no diagnostic.

## Resolution shape

The fix is a refusal, not a better default (L021: throw at source, name what failed and the
fix). Three things to settle first:

1. **What counts as "mined" for this genre?** A grammar file that names a `figures:` overlay is
   the obvious criterion, but a grammar naming an overlay that is itself stale (the live
   `figure_recipes.yaml` predates the corpus rebuild) is no better. The criterion probably has
   to reach the overlay's provenance stamp, not just its presence.
2. **Where does the refusal fire?** At brief resolution is kindest — the operator learns before
   a compose runs rather than mid-render. `_overlay_path` is where the knowledge lives.
   The two may need to be different sites.
3. **What is the escape hatch for development?** There must be a way to compose an unmined
   genre deliberately while a slice is being brought up — an explicit flag that STATES it is
   using another slice's numbers, which is the opposite of today's silence. An escape hatch that
   is silent is the current defect wearing a flag.

**Do not implement by widening the `grammar_load` typo guard.** That guard is about a
malformed grammar; this is about an absent one, and folding them together would make a
missing-genre error read as a syntax error.

## Related

- **The "build vm and excise figuration" ruling (operator, 2026-08-07)** makes this MORE urgent,
  not less. While the legacy engine renders all seven genres, an unmined genre at least had a
  working route; once figuration is excised the VM is the only route, and a genre with no mine
  either refuses honestly or renders on another slice's numbers. There is no third option.
- **#0291** (`wontfix`, archived under the same ruling) — its Resolution records that
  `data/mined/preludes/figure_recipes.yaml` already carries a mined `contour:
  {arch: 50, up: 27, down: 23}` over 1,985 arpeggio cells "that nobody consulted". So the
  failure this finding describes is not hypothetical scarcity: a real mine exists and the route
  to it is what is unreliable.
- **#0268** — the mine carries no distinctiveness label, so even a correctly-attributed overlay
  reports frequency rather than characteristicness.

## Resolution — landed at T5 (`vm_implementation.md`), confirmed 2026-08-14

All three questions are answered in `device_schedule.grammar_attribution` + the VM route:

1. **Mined-ness is ATTRIBUTION, not age.** An overlay is mined for this genre iff its promoted
   provenance names `slice.name == brief.schedule_type` AND `slice.genre == brief.genre`
   (`describes(...)`). Promotion copies the `slice`/`corpus` blocks into the grammar as DATA, since
   the realizer may not import `analysis/` (A009).
2. **Two refusal sites.** Brief resolution raises a configuration error naming the genre file and the
   available slices; `_mined_recipes` asserts a data error at `_overlay_path` — unreachable if the
   first holds, which is what makes it the right assert (D010).
3. **The escape hatch names the lender:** `--borrow-mine <slice>`, recorded in the trace and the piece
   header, and NOT settable from a genre YAML. The `grammar_load` typo guard was NOT widened.

Exercised by T11: the invention on the VM passed the attribution gate on its own `inventions` slice
(`meta: {slice: inventions, genre: invention}`). Reject fixtures ship in
`tests/device_schedule_recipes_test.py` / the attribution tests. **Note:** the two carried reds in
`tests/device_schedule_figure_overlay_test.py` call `_mined_recipes`'s pre-#0292 signature and are the
one loose end — a test that never adopted the attributed signature, not a gate failure.
