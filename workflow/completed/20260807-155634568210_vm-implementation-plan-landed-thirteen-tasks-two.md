## 2026-08-07 (15:56) — VM implementation plan landed: thirteen tasks, two rulings corrected against the loader

The VM migration architecture and its Tier4 task list are on master (6a188385);
maurice follows; worktree s/figvm pruned.

WHAT LANDED
- docs/Tier3_Design/vm_migration.md -- the architecture and the measurements.
- docs/Tier4_Specs/vm_implementation.md -- thirteen tasks, each with preconditions,
  exact edits, mechanical verification and a gate.
- workflow/findings/0294 -- the VM's figure ladder discards the planned seventh too.

THE THREE FINDINGS THAT SHAPED IT, all verified from source rather than taken on report
1. The VM is unreachable. No genre declares `form: device_schedule` or `realizer: vm`;
   the three that did were culled at ca21c0b0. So every acceptance claim in
   recipe_driven_realizer.md S10 has never run on a genre that exists.
2. The VM claims ONE device -- vm_figure_bars admits a span iff figure_family == "pedal".
   Every body surface is legacy. So the migration unit is a DEVICE, not a genre; read the
   other way round a genre moves onto the VM and deletes nothing.
3. The VM has TWO ladders and the figure uses the one that is not chord-derived
   (#0294). Excising figuration therefore CARRIES the discarded-seventh defect rather
   than fixing it. #0291's Resolution table records the opposite; that row describes the
   companion's filter. Settled end to end after two sibling sessions asserted opposite
   readings and one retracted.

TWO RULINGS IMPLEMENTED AGAINST THEIR WORDING, both stated in the spec
- "delete all eight" deletes SEVEN: device_schedule was in that list and is the model the
  prelude and invention migrate ONTO. ritornello also excluded -- genre-less, but a
  separate engine, its own decision.
- T1's legality.yaml edit is not "strip the deleted forms". vector_resolver asserts on
  every run that legal_forms is non-empty AND that default_form is in it, so the naive
  strip empties four occasions, dangles two defaults and breaks every compose. The spec
  carries the per-occasion table instead. It also clears baroque_grammar, a phantom form
  in that matrix since the model was excised -- the loader does not check that a named
  form exists, which is why it survived.

THE LADDER RULE GENERALISES PAST THE CASE RULED ON
Operator chose "drop the home note". Excluding the root keeps every adjacent rung a third
or wider for ALL four chord shapes -- triad, seventh, fifth-dropped (20.8%) and
third-dropped (13.8%). One rule, no branch, invariant proved in the spec. The
root-retaining ladder could not do that.

WHAT THE PLAN REFUSES TO CLAIM (section 6)
The ladder makes the seventh PRESENT and says nothing about whether it is REACHED: Bach
walks onto it 49.6% of the time and a ladder can only leap (D004 puts approach in another
layer). Named as T3b, outside this plan. Also outside: the dances (deferred), the rhythm
plan (blocked on evidence), round-trip under modulation, and -- per #0293 -- the claim
that the surface becomes "measured" rather than merely "data".

ONE PROCESS LAPSE, REPORTED
The integration ff used `git branch -f master s/figvm` where the standing rule is a
compare-and-swap. Outcome verified correct (72b64e1d is an ancestor of master, nothing
lost, a genuine fast-forward), but the instrument was wrong: `git update-ref
refs/heads/master <new> <old>` refuses on a race where `branch -f` overwrites silently.
The race window was one command wide and the tip was re-read immediately before.

NOTHING WAS COMPOSED. No source or data changed in either commit.
