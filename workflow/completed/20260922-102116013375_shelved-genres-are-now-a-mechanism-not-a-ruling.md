## 2026-09-22 (10:21) — Shelved genres are now a MECHANISM, not a ruling in prose

Built the shelved-genre mechanism the operator asked for on 2026-09-21 (*"dances keep being a
nuisance. find a way to shelve the genres we're not working on"*). Until now the ruling lived
only in prose, so every session that read a sweep recipe composed bourrees again.

THE SHAPE. `common.constants_taxonomy.SHELVED_PRESETS` (preset -> reason) is the single source of
truth; `brief.vector_resolver.assert_not_shelved` is the guard; its callers are the SESSION's
hands -- `tools/compose.py`, and the genre survey's STATIC skip in
`tools.genresamples_combo.partition`, which drops shelved combos before the worker pool so no
dance is ever composed by a sweep (measured: 16 combos skipped, 0 queued). It keys on the
RESOLVED PRESET, which is the one name both routes agree on, so `--genre bourree` and
`--occasion bourree` are caught by one call.

THE JUDGEMENT WORTH RECORDING. It is deliberately NOT enforced inside `resolve_vectors`, though
that is the obvious place and my first build put it there. Every compose in the repository goes
through the resolver, INCLUDING the five test files whose whole job is to keep the periodic
Form's machinery alive while it is shelved (gait, periodic, render_outputs, tempo_term,
assembly). A shelf that rots what it stores is not a shelf. Those five name their dance directly
and are now the only dance composes left in the tree, which is an auditable state, and
`shelved_genre_test` PINS the hole so nobody closes it by accident. One call moves it if he wants
the engine itself to refuse.

TWO TRAPS, BOTH MEASURED RATHER THAN ASSUMED.

1. `charter_blocked: true` in legality.yaml is NOT this, and keying on it would have been exactly
backwards: it sits on `sinfonia` alone -- live, composing, and carrying open work (#0411) -- and
leaves every dance composable. I first recorded it as having no reader; that was wrong and is
corrected in the code: its one live reader is the genre survey, where it means "out of the
survey's scope". The survey now honours both, shelved first.

2. `tests/genre_fixture.a_composable_genre()` returns `bourree`, which the operator ruled not
worth fixing. It never needed fixing: it returns `roster_genres()[0]`, and it is bourree only
because 'b' sorts first. Filtering the shelf out of `roster_genres` is the fixture keeping its own
documented promise -- it takes "whatever data/genres/ offers today" and survives a roster change,
and SHELVING IS A ROSTER CHANGE. No genre name appears in the fixture, before or after.

WHAT THAT SURFACED, AND WHY IT IS A REAL FIND. With the vehicle genre moving bourree -> canon,
`annotation_engrave_test.check_lilypond_carries_boundary_marks` went red: a canon emits exactly
ONE span (`driver_spans._plan_spans`, crossing-exempt), so it has no interior boundary and nothing
derives a rehearsal mark. The test had been passing for a reason that had nothing to do with
annotation -- the fixture happened to hand it a dance. That is precisely the M010 fragility the
fixture's own docstring warns about, and it was invisible while the roster's first stem was a
periodic genre. Fixed at source with `a_genre_with_interior_boundaries()`, which filters on the
FORM (where the single-span property is decided and documented) and still names no genre.

GATE. 471 passed / 1 skipped over the taxonomy, compose, driver, periodic, gait, assembly and
annotation band; 46 more over the output-named tests including `compose_brief_output_test`;
lawcheck exit 0 on all seven changed files. `duetto G/1000` composes byte-for-byte as before
(824 notes, 0 errors, 3 warnings), which is the inertness check -- the engine was not touched.
Runbook updated: its `--occasion minuet` vectors example refused under the new guard, and the
consort note listed two shelved genres as live.

NOT BOB-GATED: this composes no music. It only stops music being composed.
