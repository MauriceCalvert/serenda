# Completed

## 2026-06-20 15:46 — M0 sixth listening RATIFIED (OD-1 = PASS); all three seeds

Re-cut Full/{13,42,3331} at the ship config (humanised `harpsichord/baroque`
default, tempo 96, `gesture_pool_bias 0.5`) into `output/lab/run-m0`
(gitignored). All three checker-clean (0 errors). Wrote the Bob→Chaz
checkpoint and put it under the operator's ears.

- **13, 3331:** sound fine.
- **42:** "slightly less, can't say why." Asked Bob. Bob localized it to 42's
  **back third** — the D-minor episode/stretto carries the grit (two
  unprepared strong-beat seconds + chromatic crowding), and the climax
  descends straight into that dark detour with no transitional bar. Also:
  **42 shares 3331's exact 3-bar opening** (both seeded by the
  `rhythmic_syncopated` head — a property of the wide-open `full` *test*
  affect, which admits all 23 heads; would not survive a real rhetorical
  brief). Bob ranked **13 ≈ 3331 > 42**, all three perceptually clean enough
  to ratify.
- **Operator verdict: RATIFY.** Seed 42 accepted WITH its residual
  #0062/#0063 grit as tolerable colour — **relaxing** the prior M0's
  "42 not Bob-clean until #0062 lands" bar. #0062 (medium) and #0063 (low)
  remain open as Phase-B-flavoured polish, no longer M0 blockers.

**Build/topology note (RESOLVED by merge below).** The M0 batch ran on
master (`efa80db`), which lacked Phase A (A1/A2) and the #0066 fix. Those
were not lost — they were committed on a divergent code line
(`claude/elastic-rubin-8abdcd`, off common base `f6e22c6`) that was never
merged to master. Investigated at operator request and **reconciled** (see
the merge commit and the #0066/A2/A1 entries below): the two lines were
almost perfectly disjoint (one trivial `completed.md` conflict). The M0
audition is unaffected — #0066's fix is byte-identical on the Full corpus
and A1/A2 are bit-identical refactors, re-verified post-merge against
`run-m0`.

**Strategic turning point (operator, this session).** The system has crossed
into the *checker-clean / subtle-flaw* regime — no errors, only flaws the
ear catches faintly but can't name. The operator flagged that he is "starting
to be incapable of faulting" the output. Recorded as the acceptance-
methodology pivot; see memory `serenda-acceptance-instrument-turning-point`.
The ordering of Phase B is now open (pull the measurement instrument forward
vs proceed B1-first) — pending operator decision.

## 2026-06-20 14:52 — #0064 parked (superseded): notation output is off-plan and the writer it fixes is unbuilt

Operator asked to "do finding 64." Diagnosed the premise as nonexistent:
#0064 fixes a voice→`<part>` mapping in `musicxml_writer`, but there is
**no `musicxml_writer.py`** — `src/` holds only `driver.py` / `tracer.py`
+ packages; `docs/Tier4_Specs/musicxml_writer.md` is a spec for an unbuilt
module, and the driver emits `.note` / `.mid` / `.trace` / `.humanise.json`
only. The finding itself admits "no seeded repro." It is also off the v1.6
plan (ear-driven musical quality, not notation). The genuinely novel core —
the format-agnostic `staff_layout` resolver — is buildable and falsifiably
testable standalone, but only *after* the writer exists to carry its tags.

Operator ruling (AskUserQuestion): **don't build — stay on plan.**

- `#0064` disposition `open` → **`superseded`**; added a `## Status` block
  recording the unbuilt-writer prerequisite and pointing at the parked
  todo entry. Design body preserved verbatim as the pickup record.
- `workflow/todo.md` → new **"Future: notation output — MusicXML /
  LilyPond"** item, ordered writer-first (build `musicxml_writer` from spec
  → #0064 `staff_layout` resolver → #0065 tempo term → `lilypond_writer`),
  acceptance by falsifiable layout tests not score reading.
- `validate.py` OK (67 valid); `todo.cmd` now 6 ready / 61 closed — #0064
  no longer presents as a ready "fix the writer" task.

**Sibling flagged, not actioned:** #0065 (affect-sourced tempo term *for
score output*) is the identical off-plan/notation case and is still READY.
Recommend the same parked treatment; left for an operator call since the
ruling named only #0064.

Docs-only change (workflow markdown); no code touched.

## 2026-06-20 12:44 — #0066 closed: ceiling-aware episode uncross shift

The #0060 follower-uncross octave shift (`episode_renderer.
_uncrossed_opening_knots`) ignored the tessitura/compass ceiling, so
uncrossing a crossed rep seed could push the upper voice off the top of
the instrument (the reported A6=93 over an F1-F6 harpsichord — a hard
range error).

Fix: a candidate octave shift is accepted only when EVERY shifted knot's
realised pitch stays inside the follower's tessitura band
`[planning_low(), planning_high()]` — the band #0018 reserves so the
figuration the joint solve lays over the knots keeps headroom on the
instrument (the A6 was a *figure* ~7 semitones above knots that were
themselves under the hard ceiling, so a knot-vs-hard-range check would
have missed it). When no shift both uncrosses AND stays in band, the seed
is left crossed (shift 0) and the soft crossing cost (#0059) absorbs it —
a logged crossing warning is strictly less bad than an off-instrument
note. Leader-down (Direction #1's preferred alternative) was not taken:
the leader is the already-solo-solved, seam-connected pinned voice, so
re-pitching it here is non-local; declining the shift satisfies the
requirement without relocating the breach.

Verification:
- Full shipping corpus Full/{13,42,3331}: **byte-identical** (its uncross
  shifts never breach the tessitura → no-op).
- `invention`/Freude 30-seed sweep: pre-fix carries hard range errors off
  the harpsichord (pitch 93/91/90 — incl. the reported A6); post-fix
  **zero range errors**, ceiling-block fires on 8 real pieces; net hard
  errors on the ceiling-block seeds 8 → 3 (seeds 7/13/16 cleared).
- Honest caveat: one marginal non-corpus piece (seed 18) trades its
  declined shift for a parallel exposed elsewhere (1 → 2) — a #0058-class
  seam interaction, logged as a todo watch item, not a corpus regression.
- Falsifiable fixtures in `CheckUncrossedOpeningKnots`: a breaching +14 is
  refused (pre-#0066 took it); an in-ceiling +7 is still taken (no #0060
  regression). Suite 581 green; validate.py OK.

**Bob (perceptual):** On the handful of pieces this touched, the upper
voice no longer leaps up off the top of the keyboard and squeaks an A6
that the harpsichord cannot play; the line stays inside its singing range.
Where the only way up and over the other voice would have left the
instrument, the two voices briefly cross instead — a momentary tangle of
who-is-on-top, which is a far gentler blemish than a note that simply is
not there. On the three reference pieces nothing changed at all; they
sound note-for-note as before.

**Chaz (architectural):** `_uncrossed_opening_knots` now consults
`Instrument.planning_high/low()` for the follower before committing an
octave shift, via a `diatonic_pos_to_midi` realisation of each shifted
knot; an out-of-band shift is rejected and the function returns the
unshifted knots (shift 0), routing the crossed seed to the existing #0059
soft cost. The ceiling that #0018 wired into four planner consumers is now
on this renderer code path too. Deterministic and upstream of the solve
(A005/D008); the call site gains `Instrument`, `root_pc`, `scale`, and the
tessitura bounds from `scoring.assignments[follower_voice]`.

## 2026-06-20 11:48 — v1.6 Phase A2: humanisation declarative flag-table (narrow, no behaviour change)

Operator-ruled scope: **narrow extraction**, not the literal "rewrite
every model." On inspection the full rewrite realises the exact harm the
plan warned of — the articulation gate chain is non-commutative
(`min`/`*`/`max`, order load-bearing) and rubato / envelope / motor /
contour / metric are continuous scalar formulas, not the flag-dispatch
A001 governs. Forcing them into a YAML op-DSL would lose profile.py's
typed defaults and add a faulty-data surface for a worse tuning dial.

Lifted only the genuinely additive boolean-flag contributions into one
shared declarative applicator:

- `humanisation/analysis.py`: `FlagContribution` (frozen: `applies`
  predicate + `amount`) and `sum_flag_contributions(ctx, rules)` — adds
  every amount whose predicate holds, left-to-right over firing rules
  (byte-matches the if-chain it replaces).
- `timing.py` `_agogic_offsets`: the four agogic flags (downbeat, phrase
  peak, syncopation, melodic peak/leap) → `_agogic_rules`.
- `dynamics.py` `_balance_offsets`: melody / thematic → `_balance_rules`.
- `dynamics.py` `_tension_offsets`: the two flag arms (resolution drop,
  prepared-dissonance boost) → `_tension_flag_rules`; the continuous
  `tension * boost` term stays an inline scalar formula.
- Left untouched (correctly): rubato, envelope, motor, contour, metric,
  melodic-lead (has a `*=` factor), and the whole articulation gate chain.

Every coefficient stays a typed profile field / constant, addressed by the
same single intensity dial (applied once, downstream — the rewrite does
not move where intensity acts). **Byte-identical render** on
Full/{13,42,3331}: .mid, .humanise.json, .note, .trace all 12/12 diff
clean vs the f6e22c6 baseline → determinism (A005) preserved. New
falsifiable unit test `check_flag_contributions_add_only_when_predicate_
holds`. Suite 578 → 579 green; validate.py OK.

**Bob (perceptual):** Nothing to assess — the render is byte-identical to
the f6e22c6 baseline, same .mid down to the last tick. The correct outcome
for a no-behaviour-change refactor.

**Chaz (architectural):** A001/A007 on the additive humanisation models.
Three hand-rolled `if cond: total += k` accumulation chains (agogic,
balance, tension flags) now share one applicator over a `FlagContribution`
data tuple; the continuous and non-commutative models are deliberately not
forced through it, because pure-addition order-independence is the
precondition the applicator assumes and they do not meet it. No coefficient
left the typed profile/constant layer, so the single-intensity-dial tuning
surface is unchanged.

## 2026-06-20 11:33 — v1.6 Phase A1: the Strasheela context applicator (no behaviour change)

Delivered §2 of `docs/Tier3_Design/strasheela.md` (deferred "until the
findings queue is drained" — condition met). The three checker vertical
walks that each re-stated the same common-offset iteration collapse into
one applicator; each rule shrinks to its body.

- New in `src/checker/piece_checker.py`: `VerticalPair` (frozen record of
  one common-offset vertical), `for_simultaneous_pairs(by_voice, rule,
  pair_selector)` (the `(context-selector, rule)` interface — which voice
  pairs, which common offsets, what is sounding, higher-voice-canonical-
  first de-dup, all in ONE place), `_verticals_for_pair` (the single
  common-offset walk), `_pair_parallels_from_verticals`, and the pair
  selectors `_all_voice_pairs` / `_adjacent_voice_pairs`.
- Migrated `_check_voice_crossing` (fold with run state),
  `_check_spacing` (per-offset, adjacent pairs only), and
  `_check_parallel_perfects` (consecutive-vertical) to the applicator.
  `find_pair_parallels` — the at-source generator authority — now shares
  `_verticals_for_pair`, so checker and generator cannot drift to
  attack-only sampling independently.
- **Bit-for-bit identical** on Full/{13,42,3331}: `.note` (generation),
  `.trace` (checker output), and `.mid` (humanised render) all diff clean
  against a pre-refactor baseline cut at f6e22c6.
- Falsifiable fixture (strasheela.md §6.4): `check_applicator_visits_
  sustain_masked_offset` pins the applicator visiting the offset where
  only one voice attacks; proven to bite by mutating `_pair_common_offsets`
  to intersection sampling (the new fixture + both existing sustain-masked
  guards failed, then reverted). Plus `check_applicator_dedups_voice_
  pairs_canonical_first`. Suite 576 → 578 green; validate.py OK.
- Docs: strasheela.md status flipped to delivered; piece_checker.md
  "Common offsets (D013)" gains a one-line pointer to the applicator.
  (The design note's suggested pointer target was subject_architecture.md,
  but that doc covers subject-zone generation, not the piece checker's
  vertical walks — the faithful home is the piece_checker spec.)

**Bob (perceptual):** Nothing to assess. The rendered output is
byte-identical to the f6e22c6 baseline on all three corpus pieces — same
notes, same faults, same .mid. A refactor the ear cannot detect is the
correct outcome here; there is no new sound to judge.

**Chaz (architectural):** A007/D013 consolidation. The common-offset
context selection had three independent restatements (`piece_checker.py`
voice-crossing, spacing, parallel-perfect sites); it now has one,
`for_simultaneous_pairs`, with `_verticals_for_pair` as the single
sustain-aware sampling locus shared with the `find_pair_parallels`
at-source authority. No solver change, no new vertical rule, no lift of
Strasheela's dataflow-suspended simultaneity (§3 — CP-SAT has no
analogue). The next vertical rule reuses the applicator instead of
pasting the walk a fourth time.

## 2026-06-20 — #0067 closed: default armed after operator audition; lab moved to worktree

Operator auditioned the seed-44 pair both ways in the lab (saved
`full-C-44-0` flag 0 vs `full-C-44-1` flag 1): verdict *"-1 sounds
better, no clang."* Seed 42 saved both ways was identical (no crossed
minor 2nd → the fix is a no-op there), confirming it is targeted.

Asked whether a CS-solve fix would be more canonical; ruled **no** — the
statement walk is the single authority for intrinsic pair faults and
works by reject-and-retry (prevention, not a downstream fix, D008); the
crossing is a property of the fixed-anchor statement the audition plays,
not an intrinsic CS defect, so a CS constraint would bake a judging-frame
convention into the model and tighten the deliberately-free weak-beat
space. Kept the gate.

- `reject_crossed_minor_second` default 0 → **1** (sg_tunables.yaml);
  #0067 flipped to `implemented` with a Resolution.
- check_piece-side detector (D010 completeness, so composed pieces are
  guarded too) filed as a loose item in todo.md — no piece repro yet.

Lab plumbing (this session): the lab now runs from the worktree
(`great-engelbart-296aff`). Two fixes were needed — the worktree branch
was fast-forwarded to carry the work (it had been committed to maurice
by mistake), and a directory **junction** `fluidsynth/` → the main
checkout's was added so HQ render works (the folder is gitignored, so a
worktree lacks it; without it the soundfont dropdown locks to "FluidR3
(browser)" and playback falls to the broken browser path).

