# Reaching readiness for 3–4 voices — campaign instructions

Status: **RATIFIED** — operator approval 2026-08-28. Drafted the same day on operator
request from the standing readiness record; this document operationalizes that record and
overrules nothing. The authority chain it answers to, in precedence order:

- `docs/Tier3_Design/register_authority.md` **§6.8** (the standing readiness record —
  "a 3-4-voice campaign starts from it, normative changes first") and **§6.9** (ensembles,
  obbligato, the build/mine inversion)
- `docs/Tier3_Design/planner_authority_rejected.md` — nothing listed there may be
  re-proposed without **new evidence, not a new argument**
- `workflow/findings/archive/0151-sinfonia-3voice-readiness-gated-on-2voice-character.md` —
  the architectural record of the first 3-voice failure and the definition of "ready"
- `c45aacb3:docs/Tier3_Design/three_voice_texture.md` (git history only) — the excision
  record every future campaign must read first
- `workflow/way_of_working.md` governs every session below (analysis-first,
  predict-before-run, one confirming compose, stop on surprise)

Some citations below have no repo hit and live only in the session-memory directory
(`C:\Users\Momo\.claude\projects\D--projects-Barok-barok-source-serenda\memory\`): the
whole-24 baseline verdict (`register-owed-ears-whole24-verdict.md`), the tenth-doubling
memo (`tenth-doubling-3voice-onramp.md`), the acceptance-instrument turning point
(`serenda-acceptance-instrument-turning-point.md`), and `task_803900f8`. Grep that
directory before declaring a reference dead.

> **AMENDED 2026-09-28 — the PARTS ruling (operator).** *"n-voice is not just keyboards. in a
> 4-recorder consort, each recorder gets a crack of the whip as the piece evolves and voice-crossing is
> not only permitted but often desirable."* The N-voice core is rebuilt around PARTS
> (`docs/Tier3_Design/nvoice_parts.md`, which now carries this campaign's direction): a voice is a part
> bound to an actuator (an instrument, or one hand), never its register rank; roles rotate over every
> part; crossing is kept strict only within one body, and between separate players it is texture. The
> perceptual target §1.1 is amended to match. The same day's rulings, recorded where they bind:
> - **R1.4 is SUPERSEDED** by formations as data on one path; the first formation built on the core is
>   the **trio sonata** (two identical trebles and a bass, three players).
> - **R3.6 is ANSWERED:** other composers' ensemble data is **evidence only**, never pooled into a
>   mined value.
> - **An organ's manuals are separate players**, and identical instruments are separate bodies
>   (R4.1's `body:` override is therefore required, not optional).
> - The recorder-consort **soprano ban is lifted, permanently** (`data/consorts/recorder_trio.yaml`).
> - **Figure memory** (Bob's first-ranked S1.6 fault) is **built inside the new core**, as its own
>   note-moving stage.
> - **A3b** (the swell's second running voice) stays paused until the core exists.
> - The S2 fates are agreed (`nvoice_parts.md`).
>
> Lines below that the ruling overtakes carry an `[amended 2026-09-28]` note; the rest of this record
> stands as history and as the authority for what it does not touch.

---

## 0 · What READY means

From #0151 §Acceptance, extended by §6.8. READY = all of:

1. A `voice_count: 3` genre **composes end-to-end** — no crash, no silent 2-voice section
   (today's post-excision exordium recipes name only voices 0/1, so a 3-voice plan
   silently renders a 2-voice exposition — #0151 repro 2).
2. **Checker-clean across a multi-seed sweep** (`error_count` 0, E010). Single-seed checks
   hid #0100 the first time; a sweep is mandatory.
3. The **N-voice rule content exists** (R2) and the **mined substrate exists** (R3) — no
   authored constant standing in for an unmined distribution without a named D018 debt entry.
4. The **operator's ear accepts the texture as directed conversation, not noodling** — at
   set level (whole-sweep audition), not per-piece cherry-picks. This is the bar #0107 and
   #0113 failed. The engineering gates and the musical gate are separable; readiness
   requires both.

**4 voices** is a second pass of R5/R6 after 3 passes: per §6.9, quatuor = trio + one more
pair class; the register shapes don't move; the solver rebuild and data dominate. *[amended
2026-09-28: under the parts core N = 2, 3 and 4 are one path, each formation data — not passes
stacked on a three-voice build; `nvoice_parts.md`.]*

## The two laws over everything

1. **Perceptual target in WORDS before machinery** (operator, 2026-06-28, after the third
   straight 3-voice failure). No trial-and-error on auditions; the ear is the only oracle
   and it already said no twice. Either build to a ratified worded target, or act as a
   precise implementer of small operator-directed moves.
2. **New evidence, not a new argument** (`planner_authority_rejected.md` charter). The
   decisive fact of the first failure: adding the third voice made the output **worse, not
   richer** — voice count *amplifies* per-line deficiency (#0151). Both solver shapes were
   built (layered B through T1b sub-step 3, and the joint-3 co-optimise A, which produced
   the shipped clean output); the ear refused the **result** either way. The open question
   is the inner voice's **material**, not the solver machinery (§6.8(iii): "a real inner
   line vs a stacked fill … is the genuine open question and is *material* work").

---

## R0 · Close the two-voice base (precondition, not part of the campaign)

The operator's standing rule: "nail counterpoint + a living CS before multiplying voices"
(2026-07-20, tenth-doubling memo). #0151: the deficiency that killed 3-voice was a
**per-line** deficiency the 2-voice base had not cleared. The base must be ruled solid
before anything below starts.

- **R0.1 — Register campaign body (OPERATOR DECISION, not session work).** S3–S8
  (= Direction C) must be re-scoped **and re-approved** against the §13.7 ruling, or
  formally closed (`register_authority_specs.md` §13.13: it "remains the campaign's
  untouched body"). Note the dependency: obbligato — the cheapest 3-voice entry — "rides
  S8's continuo frame work" (§6.9). An N-voice campaign started before S8 either builds
  that frame work inside itself or picks a different entry.
  **Re-scope APPROVED 2026-08-28** (operator chose re-scope over close, then approved it at Gate
  R1a): the contract-level restatement of S3–S8 under §13.7's authority/trajectory split is
  `register_authority_specs.md` **§13.14 — APPROVED**. S3/S4 lose their figure-side scope; S6/S7/S8
  survive as walk/support-voice work. The S3–S8 register body is now cleared to build under §13.14's
  scope. (The obbligato/S8 dependency is moot for the chosen keyboard-sinfonia entry — R1.4(b).)
- **R0.2 — Drain the register-layer defects** (DONE 2026-08-28), because they sit in exactly
  the code a third voice extends: #0340 (canon compose crash — FIXED), #0338's owed fixtures
  (the S2 walk_targets stamp/read seam + the ladder per-rung and DP/apex coverage — all landed),
  #0342 (the ladder's rung-firing trace + the window/reach_bounds/regime/canon riders — all landed;
  the untargeted-rung re-scope moved to `workflow/todo.md`), and #0341 (the floor_exception trace
  stamp + the recorded S1 apex/climax-block limitation — landed). The register-layer findings queue
  is empty; every fix is byte-inert on the live path (prelude + invention composes byte-identical).
- **R0.3 — Set-level re-audit.** The damning whole-24 verdict (2026-08-27) was the S0
  *baseline*; S2/S5 answered parts of it; no post-campaign set-level re-validation exists.
  Run one whole-set audition; the operator rules the base SOLID or names what is not.
  **HELD 2026-08-28 pending checker recalibration.** The re-audit set was composed
  (`d:\downloads\serenda\baseline-reaudit`, 29 pieces), but the operator observed the checker's
  ERROR bar is stricter than Bach: measured over the 14 real 2-part inventions it fires 31 errors
  (`parallel_perfect` 16, `voice_crossing` 10, `voice_unison` 5). So `error_count = 0` is not a
  meaningful base-solidity signal until the checker matches Bach's tolerance. Operator ruling: hold
  R0.3 until the recalibration lands (`checker_bach_calibration.md`, PROPOSED; ties to R2.6), then
  re-audit. (The 24-st `physical_leap` ceiling was originally corpus-VALID and kept; it has since
  been excised entirely — operator ruling 2026-08-31 — so leaps are now bounded only stylistically
  at generation.)
  **PASSED 2026-08-28.** The recalibration landed @4d762670 (parallel/crossing/unison demoted to
  warnings; the cadence miner self-validates, #0343; 537 clean finals), the base was regenerated
  (`baseline-reaudit`, 28/29 error-clean), and the **operator APPROVED the whole-set audition** —
  the 2-voice base is the REFERENCE for the N-voice campaign. R0.3 is met.
- **R0.4 — Rule the parked residuals**: the hollow close (the A-residual); the Bb_22
  texture-collapse class (`task_803900f8`) — now ROOT-CAUSED and filed as finding **#0344**
  (2026-08-28): `D.solo` keeps the body cell but the pre-close/solo region carries HALF the
  harmonic-slot rate, so the same spin cell realises 3 crotchets/bar instead of 6 eighths, and the
  by-design bass-drop leaves a bare slow solo — the fix is ear-gated (its own session, matching
  task_803900f8), scoped to the solo device's figure RATE without perturbing the S13.7 figure proof;
  #0333's marching-descend-at-swap sub-case is **RESOLVED + archived** (both parts ear-approved
  2026-08-26, Bb/15 b9→10 81→69, `findings/archive/0333-carrier-swap-register-seam.md`), leaving only
  its separately observed b22→23 pre-cadence tight spacing, which the operator **ACCEPTED as-is**.
  Fix or explicitly accept — the goal is a *stable reference base*, not perfection ("perfection is
  not reachable", operator 2026-08-26).
- **R0.5 — Verify the law gates.** Confirm the project-wide M006 sweep is still green —
  the #0304 basename renames landed @d4b59a4b (2026-08-22) — and delete the stale
  `workflow/todo.md` entry still describing it as red. File a finding only if a NEW
  collision has appeared.

**EXIT:** an operator statement on record that the 2-voice base is the reference.

---

## R1 · The autopsy and the perceptual target (paper, plus one sanctioned mining pull-forward)

The FIRST act of any N-voice campaign, mandated by `planner_authority_rejected.md` §4.

- **R1.1 — Read the record**: `c45aacb3:docs/Tier3_Design/three_voice_texture.md`
  (TV-1/2/3 rulings, the T1b build notes, the G1–G3 gap statement); #0151 in full
  (including "What is actually READY" — most plumbing never lost 3-voice capability); the
  excision delta (`d1a9280`) if implementation detail is needed; the memory lessons
  (`musical-life-and-no-automated-oracle`).
  **DONE (record read + verified, 2026-08-28):** the excised record and #0151 were read in full
  and cross-checked against this charter. Confirmed consistent — R5.1 ("what survives": the frozen
  multi-voice context fold, T1b sub-step 2, byte-identical + `CheckFrozenMultiVoiceContext` green;
  oriented interval classes; merged-attack grid; outer-pair carries the skeleton), R5.2 ("what was
  refused": reactive middle as material G1; density-thinning #0107; function-role labels #0113; the
  ~2,700-line rebuild on spec) and the Forbidden-routes list all match the excised record's TV
  rulings, T1b sub-steps 1–3, and the G1/G2/G3 gap statement. **One staleness in the record, already
  handled here:** #0151's "subject+cs2 generation works end-to-end today (seed 42)" predates the
  2026-08-19 subject-generator retirement — R2.8(a)/R5.3 already record that the generation-side cs2
  proof died with it (nothing ships cs2 today), so the charter is current and #0151 is the stale
  (archived) source. The reading's real output — the worded perceptual target — is R1.2, below, and
  is the operator's to author (his ear defines it); this step only confirms the autopsy foundation.
- **R1.2 — Write the perceptual-target document, in words**: who leads, for how long,
  where each voice sits, what shapes each phrase, what a hand-off sounds like. The
  already-ratified requirements seed it (operator, June 2026): **register separation**
  (lead on top, bass under, inner between, stable spacing — never pull a follower into
  the lead's register; *[amended 2026-09-28: within one body only — between separate players
  crossing is texture]*); **role stability** (one voice leads a recognizable line over a
  span; a hand-off is a deliberate audible event, not a per-phrase hop); **prominence
  hierarchy** (the lead genuinely stands out, supports recede); **call-and-response in
  time and register**, not interleaved in the same bars. Density is a refuted proxy;
  per-voice labels and grids are refuted mechanisms.
  **APPROVED 2026-08-28 = `docs/Tier3_Design/nvoice_perceptual_target.md` (operator ratified at Gate
  R1a).** It operationalizes the four ratified requirements + the R1.1 autopsy into an ear-testable,
  entry-agnostic target. **⚠ OPERATOR RULING ON APPROVAL: the `[proposed]` operationalizations in
  §1 (the four requirements) and §2 (direction) are of the UTMOST importance — very hard to
  implement faithfully, and WITHOUT THEM WE FAIL.** They are the load-bearing definition of success;
  every downstream stage is measured against §1/§2 and the R6 ear-gate IS §1/§2. Read them before
  every stage. (This document does NOT settle the inner-voice MATERIAL — R1.3, still owed via R3.5.)
- **R1.3 — The distinguishing statement** (the rejected-file's explicit demand): what is
  the inner voice's MATERIAL, and what distinguishes it from the stacked fill the ear
  refused? The refused fill's recorded flaws: reactive connective tissue, strong-beat
  dissonances the solver priced but did not veto, no role, no direction. An argument is
  not admissible; a measurement is — and the admissible measurement is R3.5's
  inner-voice mining, which needs R3.1's harness work. **This is R1's one sanctioned
  build pull-forward** (see the two-gate exit below).
  **RESOLVED at Gate R1b (operator, 2026-08-29): the inner voice's material is a THIRD
  SUBJECT-BEARING IMITATIVE LINE.** It states the subject (R3.5 §2.5 measured it: 14/15 share the
  subject's opening interval-string, leading in 9/15), carries near-co-equal density at the surface
  currency, enters late by a fugal entry, and its register is stationary (§2.6). What distinguishes
  it from the ear-refused fill (TV-2/T1b) is exactly this: it is the SUBJECT, not a reactive middle.
  The finer split (subject vs countersubject vs free; prime/inverted/stretto) is still owed to R3.3's
  subject data, but the material's SHAPE is ruled.
- **R1.4 — Choose the entry texture** (operator decision) — **SUPERSEDED 2026-09-28** by the parts
  ruling: formations are data on one path, and the first formation built on the core is the trio
  sonata (`nvoice_parts.md`); the keyboard sinfonia and prelude continue as the keyboard formation.
  The record below is kept. **Was RESOLVED 2026-08-28: (b) KEYBOARD SINFONIA.** The operator chose the keyboard sinfonia at Gate R1a. So the campaign builds the
  three-voice keyboard sinfonia (15 sinfonias genre-addressable since #0252; 109 three- / 50
  four-actuator strictly-mono keyboard movements minable, R3.2). This commits the campaign to the
  two new planning dimensions the sinfonia needs — **voice→hand assignment (R4.2)** and **presence /
  TACET (R4.3)** — and to the **engraving ceiling (R4.6)** (staff_assign is N-capable to 2 native
  voices per staff; 3+ native to one staff throws — accept the ceiling by re-registration or
  schedule the S12 rung-4 polish, decide before the build hits the assert). Caveat carried
  (§6.8): the WTC-fugue keyboard idiom's packed inner voice is *permanently unmineable*, so the
  keyboard transfer of separately-mined homes is an authored, ear-gated decision. The options below
  are kept as the record of what was weighed; (b) is the chosen path.
  - **(a) Obbligato** (violin + RH + LH, the BWV 1014 model) — §6.9's "cheapest 3-voice
    entry point". The body-topology model fits it exactly (violin-vs-RH crossing free,
    RH-vs-LH strict, voice:actuator static so §6.8(iv)'s voice→hand dimension *vanishes*);
    minable today (44 preferred movements, 43 with tHarmony). Blockers: the scoring layer
    (R4.1) and the S8 dependency (R0.1).
  - **(b) Keyboard sinfonia** — the classical target (15 sinfonias, genre-addressable
    since #0252; 109 three- and 50 four-actuator strictly-mono keyboard movements minable).
    Needs both new planning dimensions (voice→hand, presence) and hits the engraving
    ceiling (R4.6). Caveat from §6.8: the WTC-fugue keyboard idiom's packed inner voice is
    *permanently unmineable* — the keyboard transfer of separately-mined homes is an
    authored, ear-gated decision.
  - **(c) Stepped consort trio** (three equal melody voices) — TV-3's preserved lessons:
    same-register forces cannot separate (the flute/oboe-d'amore/bassoon stepping record);
    same-family timbres blend even at zero errors (timbral-contrast memory). *[amended
    2026-09-28: the FIRST lesson was read off our engine's output, whose parts COLLIDED -- the record's
    own words: "flute and oboe collide in one register" (the flute + plain oboe + bassoon set, TV-3,
    2026-06-25); a second, separate instance is the current `recorder_trio` (the parts census: 19.5%
    unison against Bach's 6%). In Bach, same-register parts separate by material and rhythm. The SECOND lesson STANDS: it is the operator's ear on our own 0-error
    renders (`violin_cello` and the three-wind trio heard "mushy", confirmed "inherent to the
    pairing, not a composition fault"). Beside it, as NEW evidence and not a refutation, his ear on
    Bach renders heard same-family crossing clearly — two flutes, four violins (2026-09-28). So
    same-family followability stays his ear's, and the timbral-contrast lesson still bears on a
    same-family consort (two flutes, four recorders).]*
    Corpus-starved (telemann: 6 clean duo movements vs HULL_MIN_POPULATION=16; legacy DBs
    channel-lossy, unsegmented, harmony-free) — external data debt, needs R3.6.
  - **(d) Trio: 2 upper voices + continuo** (the trio-sonata shape) — §6.9's analysis:
    the sanctioned continuo texture is **NOT** the trio-sonata skeleton (its companion is
    subordinate by design); the reusable half is the bass layer (`root_bass_pulses` =
    §4.3's bass-function line in degenerate all-root form); the equal upper pair is an
    imitative pair reclassed **order-row-free** in the ledger (R5.4) plus the layered-bass
    variant of the solver rebuild. Two same instruments (2 violins) conflate to one body
    today — needs R4.1's per-voice `body:` override (data, not design). *[amended 2026-09-28:
    this is the formation built first.]*
  - Also rule the role of the **DCP-tenth doubling** (operator memo 2026-07-20: a
    certified, checker-clean mechanical third line, "make THIS the first move" when
    3-voice is wanted). It is a *display line*, not counterpoint; §6.9 (newer, in-repo)
    names obbligato the entry instead. If used at all, scope it as an early audible probe
    and say so.
- **R1.5 — Choose the carrying composition model** and state it: imitative (the
  fugue-native fit — §6.8: "entries ARE how a fugue asserts register" — but the imitative
  model is parked as spinning, ~3 subject entries in 35 bars, and un-parking it becomes
  campaign scope), or the device-schedule figure+ground engine with a composed inner line.
  The horizon on record is "strictly 2-voice **until fugues**" — yet no fugue genre or
  campaign document exists anywhere in `docs/`. If fugue is the destination, commission
  that design; if not, restate the horizon.
  **RESOLVED at Gate R1b (operator, 2026-08-29): the IMITATIVE / FUGUE-NATIVE model carries the
  sinfonia** (R3.5's finding — the inner voice is a subject-bearing imitative line — points here).
  This commits the campaign to **carrying the sinfonia on the imitative model**. Note the "parked as
  spinning, ~3 entries in 35 bars" premise above is now **MEASURED STALE** (see the R5 header's scope
  correction): the entry grid was already rebuilt to re-enter densely and a 2-voice invention places
  **13 entries in 35 bars** (Bach-dense), so **sparsity is not the blocker**. The two REAL R5
  dependencies are: (i) **R5.3's entry condition** — the subject generator was retired 2026-08-19, so
  nothing generates a subject+cs1+**cs2** triple today; a cs2 SOURCE must be re-established (contract
  per R2.8(a)); (ii) the excised **3-voice solver/realizer** (`solver_pair` is 2-voice; the layered
  inner voice was excised) restored with the inner material per R1.3. The fugue-horizon question
  (decision point #4) is thereby answered: the sinfonia IS the imitative destination, and the
  imitative model carries it — its design lives in R5, not a separate fugue doc.
- **R1.6 — The cheap experiment before any rebuild** (#0151's sequencing step 3, never
  executed): prove "conversation among simultaneous voices" reaches the ear with the
  cheapest possible probe — the continuo texture exercised from a roster genre (R4.4) or a
  2-voice call/response study **within the existing event vocabulary**. Guard: a
  dialogue/echo *event type* is §8-rejected (registral-dialogue) and enters only through
  M4's UNCLASSIFIED-residue gate — mined residue first, never an authored event. **If the
  probe cannot pass, STOP** — the rebuild is wasted.

**EXIT (two gates):**
1. *Gate R1a* — operator ratifies the perceptual target (R1.2) and the entry texture
   (R1.4). This unblocks R2, R3, and R4. **PASSED 2026-08-28:** perceptual target APPROVED
   (`nvoice_perceptual_target.md`; §1/§2 are the critical make-or-break core), entry texture =
   **keyboard sinfonia**. R2, R3, R4 are UNBLOCKED. (Gate R1b — R1.3 + R1.5 — **PASSED
   2026-08-29**, below.)
2. *Gate R1b* — operator ratifies the distinguishing statement (R1.3) and the carrying
   model (R1.5), **after** R3.5's inner-voice measurement reports. R5 stays blocked until
   this gate passes. **PASSED 2026-08-29** (operator, reading the R3.5 report — three rulings):
   **R1.3** = the inner voice's material is a **third subject-bearing imitative line**; **R1.5** =
   the **imitative / fugue-native model** (commits to un-parking it — the spinning fix + R5.3's cs2
   source are now R5 scope); **§1.3** (a make-or-break requirement) is read **DYNAMICALLY** for the
   sinfonia — leadership rotates with the entries (the subject-stating voice leads, the others
   recede, and which voice leads changes at each entry), not a fixed lead + permanent supports
   (recorded in `nvoice_perceptual_target.md` §1.3). **R5 IS NOW UNBLOCKED.**

---

## R2 · Normative layer (moves first — §6.8(i))

Tier-1 changes, outside any design doc's authority. Every change ships its fixtures; every
doc stating the old rule updates in the same commit (doc drift is a defect).

**Status (2026-08-28, `s/r2-normative`).** The paper/normative pass **LANDED**: **R2.1**
(`vocabulary.md` §4 split + generalised to pair(s); §6 note refreshed post-Gate-R1a), **R2.2**
(`axes.md` §6 re-pinned per-pair; §8 records the *stated* decision — `voice_count` stays a genre
scalar, not an axis; §1 drift), **R2.3/R2.4** (`laws.md` L004 rewritten to the shipped
per-pair-by-body-topology behaviour, R014 item 2 scoped shared-body, D011 → pair(s)), **R2.5**
(`definitions.md` Lead Voice → `0..N-1`/null grounded in §10; Voice Expansion arity-scoped; §10
Track-numbering generalised; `grammar.md` review-pass notes on `treatment_def`/`cadence_template`),
**R2.7** (`bob.md` Voice Density Check extended with a "Three or more voices" §1/§2 subsection, the
2-voice bullets kept byte-identical, density framed as symptom-not-rule). Doc-drift riders in the
same commit: `composition_rule_synthesis.md`, `canonical_corpus_spec.md` (pair → pair(s)); the
`driver_pipeline.py:78` docstring (an R2.8(c) sweep miss — dropped stale live "sinfonia"). **R2.6 is
SPEC-only** = `nvoice_checker_rules.md` (all four rules stated falsifiably; **build deferred** — see
that doc and the note below). Byte-inert on the live path (docs + one docstring). Deferred
housekeeping flagged, NOT folded in: the composition-guide `digests.json`/`composition_guide.html`
D011-gloss pluralisation (the generated HTML was already stale vs its digest — a `constants_phase_bank_arch`
rename and a `sub-1/8` figuration edit await a `build.py` rerun; regenerating pulls those two
unrelated changes, so it is its own housekeeping); `laws.md` E010 + `piece_checker.md` still list the
2026-08-28-demoted kinds as errors (recalibration doc-drift, operator-paused, not R2).

- **R2.1** `vocabulary.md` §4: split "Strictly 2 voices (soprano + bass)" into the
  *definition* of a voice and the *current-scope* statement; generalise "a voice is its
  role and its **pair**" (at N voices a voice has pair*s*, keyed by body topology).
- **R2.2** `axes.md` §6: re-pin the per-voice dimensions; decide explicitly whether
  voice_count becomes an axis or stays a genre scalar (today it is deliberately not an
  axis — §8's not-an-axis table doesn't even list it; that silence becomes a stated
  decision either way).
- **R2.3** L004/R014: per-pair crossing classes keyed by body topology (pair policy has
  been body-topology data since #0103 — distinct-body crossing idiomatic and auto-relaxed,
  shared-body strict). §6.8(i)'s warning: blanket strictness would mass-flag idiomatic
  inner-voice crossing.
- **R2.4** D011's "its pair" wording.
- **R2.5** `definitions.md` — the accepted-values doc has hard 2-voice encodings: the
  **Lead Voice** table is exactly {0 = upper leads, 1 = lower leads, null = both equal}
  (no encoding for an interior lead), and the **Voice Expansion** treatment vocabulary is
  worded for exactly two voices throughout ("Subject direct, CS in other voice", "Voices
  swap material at midpoint", soprano/bass-named treatments). Extend Lead Voice to
  0..N-1/null and re-word or arity-scope each treatment. Include a `grammar.md` review
  pass in the same commit (it is largely N-tolerant — voice-indexed maps,
  `voice_count: POS_INT` — but any 2-voice-shaped production gets caught here).
- **R2.6** Checker **rule content** — **SPEC LANDED 2026-08-28 = `nvoice_checker_rules.md`** (build
  deferred; see that doc for loci, classification, byte-inertness, and owed fixtures). The
  all-pairs applicator machinery is already N-voice, the *rules* are not. In brief: **(a)** the
  chord-context fourth is a byte-inert relaxation but has no generator to exercise it → its build is
  reconciled with the generator's fourth-handling at **R5**; **(b)** doubling and **(d)** hidden
  perfects add strictness (the latter active at 2 voices, softer than the just-demoted parallels) →
  deferred behind the operator-paused recalibration; **(c)** adjacent-pair spacing needs the
  operator **re-ruling** (decision #6) and a mined ceiling (R3.3/R3.5). The four sub-items:
  - **Chord context for the fourth**: a P4 over a lower third is consonant. The
    unconditional-dissonant fourth *produced part of the first failure's hollowness* — a
    technical over-constraint, not just a false positive (#0151).
  - **Doubling rules** (none exist today): doubled leading tone, doubled sensitive
    degrees.
  - **Spacing**: vertical spacing checking was *removed* by operator ruling on
    2-voice-ear grounds (`piece_checker_geometry.py`). Adjacent-pair spacing is a real
    3-voice fault class (the T1b record shows middle-voice spacing faults) — this needs an
    operator **re-ruling**, not a silent reinstatement. *[amended 2026-09-28: "adjacent" exists only
    WITHIN a body (`register_authority.md` §4.2); between separate players the refusals are fusion and
    collision, not spacing.]*
  - **Hidden octaves/fifths in the outer pair** (under-flagged today, no chord model).
- **R2.7** Bob's rubric (`workflow/bob.md`): the Voice Density Check is calibrated to the
  2-voice subject/CS texture — extend it for inner voices in the same change.
- **R2.8** Cleanups inherited from #0151, **re-verified 2026-08-28 against the
  post-retirement tree** (the 2026-08-19 subject-generator retirement changed their
  shape): (a) the #0076 cs2 guarantee now has **no owner** in the DCP/library world —
  `subject_library_cs2.py` only validates present-together consistency, and nothing
  generates or ships cs2 data — defining and guarding a cs2 contract there is R5.3's
  entry condition, named here because it is normative-shaped; (b) the
  voice_count↔inversion_distances binding #0151 asked for **already exists**
  (`imitative.py` raises unless `len == voice_count - 1`) — no work; (c) the surviving
  doc-drift spots — **FIXED 2026-08-28**: `cadence_render_pipeline.py` (no longer describes the
  deleted `layer_interior_voice` fill — now states the outer-pair-only reality + the R4.5 pointer),
  `imitative.py` (drops the excised `sinfonia` from the genre list, docstring + the interweave
  comment), and a third spot found in the same sweep — `episode/solver_path.py` (the
  `cadence_strong_consonance` docstring no longer names `layer_interior_voice` as a live caller; it
  now says the flag is dormant, re-arming with R4.5). Docstring-only, no behaviour change.
  **Corrected 2026-09-15:** the `imitative.py` item was overtaken — the sinfonia returned as an
  imitative genre (`data/genres/sinfonia.yaml`, added at `290e4fef`), so the docstring's "sinfonia
  excised" wording became drift in its turn; the docstring was corrected the same day.

**EXIT:** all listed rule changes landed with must-reject fixtures and same-commit doc
updates; the spacing re-ruling obtained. **Partial (2026-08-28):** the normative/paper pass
(R2.1–R2.5, R2.7) is landed; R2.6 is spec-landed with its builds gated (three on an operator ruling
or the paused recalibration, one — the fourth — on R5). EXIT is **not fully reached** — it awaits the
spacing re-ruling (decision #6), the recalibration un-pause, and the R2.6 builds. R2 has advanced as
far as it can before those operator/recalibration gates.

---

## R3 · Data (the mining campaign — §6.8(ii))

All mining reads **given (track,channel) streams**. Voice separation stays refused — its
entry condition (a measurement showing lines beat streams on a named axis, schema surface
in the same commit) is not this campaign's business. The refusal forbids *splitting*
interleaved keyboard streams, not *selecting* movements whose streams are already one
voice each (clarified 2026-08-27), which is exactly what R3.2 does.

- **R3.1 — Harness extensions** (`src/analysis`): a voice model besides `keyboard_2hand`
  (the consort/N-stream feature model currently **throws by design** — build it, never
  fall back); a minimum-actuator selection filter (only `--max-actuators` exists); feature
  extraction beyond the outer two streams (inner voices contribute nothing to the
  extracted features today — only an `unnamed_onsets` count records them); the small
  `selection.py` scoring selector (§6.9's "one tooling hole") plus the
  melody-actuator-only mono screen for obbligato (§6.9: the all-actuator screen wrongly
  drops chording keyboard actuators).
  **Code-grounded scoping (read 2026-08-28, so the build session starts warm):** the exact loci —
  (i) the "throws" is `analysis/features/features.py` `_split` -> `_HAND_SPLITTERS` (only
  `keyboard_2hand` -> `_treble_bass`; a `consort`/N-stream `voice_roles` has no splitter and the
  `assert fn` fires); a keyboard N-voice slice does NOT throw — `_treble_bass` already handles any
  `len(vs) >= 2`, picking highest/lowest-mean, so inner voices survive only as
  `Feat.unnamed_onsets = total - treble - bass`. (ii) The inner-voice characterisation is a bounded,
  ENTRY-AGNOSTIC add: the inner streams are `vs` minus the treble/bass pair; new `Feat` fields
  (feature_types.py) + one calc in feature_calc.py cover R3.5's rhythm-vs-outers (inner
  `running_share`/`fastest_currency`), register-band occupancy (inner range + mean vs the outer
  bands), and entry/exit tacet behaviour (per-bar inner-silence). (iii) DEFER inside this: the AR(1)
  stationarity (it belongs with R3.3's re-mine, a time-series measure) and the material-relation-to-
  subject (needs subject data, not a per-note feature). (iv) The `consort` splitter and the
  obbligato mono screen are ENTRY-DEPENDENT (Gate R1a picks the entry) — build them once the entry
  texture is chosen; the keyboard-inner characterisation above is not. **Do not build a fragment in
  isolation:** the inner-voice feature set jointly serves R1.3 (the distinguishing statement), R3.3
  (the re-mine) and R3.5 (the report), so design it once, as one R3 pass. **Running it (R3.5) needs
  `corpus/canonical.db`, which is main-checkout-only** (gitignored), so the measurement runs from the
  main checkout on integrated code, not a worktree.
- **R3.2 — Cut the slices**: keyboard N-voice (strictly one-voice-per-actuator screen —
  109 three- and 50 four-actuator keyboard-scored movements; the 15 sinfonias
  genre-addressable since #0252) and, if chosen at R1.4, obbligato (44 preferred, 43 with
  tHarmony). All clear `HULL_MIN_POPULATION = 16`. Log what every screen drops — silent
  truncation reads as coverage.
- **R3.3 — Re-mine M1'–M5'** over that population: joint **ordered** home distributions
  (§6.8: the 2-voice independence draw "inverts arithmetically once adjacent gaps compress
  to ~1–1.5σ"), inner-voice AR(1) validity, per-pair seam types, per-voice
  opening/gather dispositions.
- **R3.4 — Re-mine or extend every 2-voice-shaped substrate the composer reads**, per the
  entry genre's needs: peer_rhythm (mined over the two-actuator clavier corpus),
  close_shape (two-voice finals), the gesture grammar (a two-voice conversation model),
  device-ISA texture policy (two-voice busier-voice statistics), cadence retrieval (the
  two-voice-FIT filter). Each is slice-specific by design: a 3-voice genre mines its own
  numbers, it does not inherit the 2-voice ones.
- **R3.5 — The key mining question** (feeds Gate R1b; pulled forward with R3.1 as R1's
  one sanctioned build): what do Bach's inner voices DO — rhythm relative to the outers,
  stationarity, entry/exit (tacet) behaviour, register-band occupancy, material relation
  to the subject. This measurement IS the "new evidence" the rejected-file demands before
  the layered route may be re-proposed. Its acceptance form: a written report the
  operator reads at Gate R1b.
  **REPORT LANDED 2026-08-29 (first pass, over the 15 keyboard Sinfonias) =
  `nvoice_r3_5_inner_voice_measurement.md`.** Findings (each traced to a number from R3.1's
  `feature_calc_inner.py`): (1) **register separation is TESSITURA, not ambitus** — the
  treble>inner>bass central-band order holds 15/15 *[amended 2026-09-28: a ONE-BODY fact — the
  keyboard's voices invert 0.5% of the time, separate players 18-32% (the parts census)]*, yet the
  inner's 2-octave range overlaps each outer by ~15 st, so an N-voice model must separate by central band, never disjoint ambitus;
  (2) **the sinfonia inner voice does NOT statically recede** — ~28% of onsets at the same finest
  currency as the outers (a near-co-equal imitative line, not a thin fill), so §1.3's prominence
  hierarchy is **dynamic** (rotating with the imitative entries), not a fixed lead+supports;
  (3) **presence = a late fugal entry** (11/15 enter after bar 1, median bar 2) then continuous to
  the close (14/15). **R1.3 evidence:** the inner material the corpus shows is a *third
  subject-bearing imitative line*, NOT the reactive middle that was ear-refused (TV-2/T1b) — which
  points R1.5 at the imitative model. **Material relation now DIRECTLY MEASURED (§2.5 addendum,
  2026-08-29):** the inner voice shares the subject's opening interval-string with an outer voice in
  **14/15** (leading in 9/15) — so "subject-bearing" is a measurement, not only an inference. **AR(1)
  stationarity now MEASURED (§2.6, 2026-08-29):** the inner voice's register is stationary 15/15
  (AR(1)-about-centre φ median 0.68, slightly more persistent than the outers' ~0.54) → the register
  frame extends to the inner voice directly (R5.4). Four of R3.5's five inner-voice dimensions
  (register / prominence / presence / material-binary / stationarity) are now measured; **only owed to
  R3.3:** the finer material split (subject vs CS vs free; prime/inverted/stretto — needs subject data). The report frames R1.3/R1.5/the §1.3 dynamic
  reading as questions for the operator; it does not settle them. (Broader keyboard N-voice
  population — 109 three-actuator — awaits R3.2's one-voice-per-actuator screen; BWV 156 excluded
  no-metre, BWV 826 excluded as a Partita-sinfonia outlier.)
- **R3.6 — Ensemble corpus** (only if a consort entry is chosen): external data debt —
  new part-per-track imports; cross-composer pooling to reach n=16 collides with the
  slice-is-the-category discipline and **needs an operator ruling** (§6.9). **RULED 2026-09-28:
  other composers' data is EVIDENCE ONLY, never pooled into a mined value.** The parts census
  (`nvoice_parts.md`) reports each composer apart; below the floor a value is authored as a bound
  and judged by ear.

**EXIT:** the ratified entry texture's substrate set is mined, and the R3.5 report is
accepted at Gate R1b.

---

## R4 · Scoring & infrastructure (bounded engineering; parallel with R3)

- **R4.1 — Mixed keyboard+melody scoring builder** (the obbligato unblocker). **BUILT
  2026-09-15** (`consort_hand_binding.md`): the consort row's `actuator:` binds one keyboard
  hand per voice, `scoring_from_consort` scores a hand-bound consort voice by voice, and
  **per-voice humanisation** gives each voice its own profile (timbral contrast is the
  voice-clarity lever composition cannot supply: same-family consorts blend, the operator's
  standing observation); `flute_harpsichord` ships. **Still open:** the per-voice **`body:`
  override** in the consort row (two same instruments conflate to one body — data shape, not
  design). *[amended 2026-09-28: required by the parts ruling — a body is the performer,
  identical instruments are separate players, and an organ's manuals are separate players.]*
  *[K1 of the parts core: one builder, `scoring_from_formation`, scores every consort's formation
  binding, replacing `scoring_from_consort`; the formation states each part's body
  (`Instrument.body` = `keyboard`, `player_1`, ...), so identical instruments are separate bodies.]*
- **R4.2 — Per-bar voice→hand assignment** (keyboard N-voice only; **vanishes under an
  obbligato entry**): a register-coupled decision the RegisterScript is exactly the input
  for; hooks exist (`body_can_hold`, the OD-2 schedule binding; the `vertical_veto` wrapper had no
  production caller and was deleted at K1, `body_reach` absorbing the rest at K8);
  simultaneous hand-span exists nowhere in the tree and must (§6.8(iv)). *[2026-12-07: built since --
  a formation body's ruled `hand_span` (`keyboard_3`, `keyboard_4_hands`), read by
  `playability/playability_hand_reach.py` (the weave's veto, the close's seat and the checker's
  `hand_reach` warning, 2026-10-03).]*
- **R4.3 — The presence/TACET scheduler**: the plan-side owner that writes TACET into the
  script. The DP never invents rests; `apply_breaths` only shaves catch-breaths; the
  script's `{voice: … | TACET}` keying is already designed for it (§4.3). An owner must be
  named before any wind-consort campaign (§6.9).
- **R4.4 — Exercise the continuo path from a roster genre.** The one sanctioned 3-voice
  texture (`continuo_realize`, registered in the ACCOMPANY registry; `harpsichord3.yaml` /
  `harpsichord4.yaml` ship) is currently reachable from **no shipped genre** — every genre
  YAML is `voice_count: 2` with no surface block. Wiring it into one genre is the cheapest
  live end-to-end test of the N-voice outer ring (engrave, MIDI, mix, checker fan-out)
  before any solver work — and doubles as R1.6's probe.
  *[Corrected 2026-12-07: the three- and four-part keyboard bindings are layouts of
  `data/consorts/harpsichord.yaml` (`three_fixed`, `four_fixed`, `four_hands`, `four_duo`) since
  2026-11-22; ensembles bind a formation (`data/formations/`) through a consort (`data/consorts/`).
  Several shipped genres compose three or four parts (`sinfonia`, `trio`, `trio_sonata` 3; `fugue`,
  `intrada`, `voluntary` 4; `invention`, `capriccio` and `chromatic_fantasia` declare
  `voice_counts: [2, 3, 4]`). No genre file names `continuo_realize`.]*
- **R4.5 — Cadence renderer to N voices**: replace `assert len(spec.octaves) == 2` and
  the named soprano/bass template with indexed voices; add 3-voice cadence templates (the
  middle fills the triad / carries the suspension). (#0151 repro 1; T2 of the old plan.
  Repro 4 no longer reproduces: `harpsichord3.yaml` ships and the `consort_loader`
  validation is already N-general.) *[2026-12-07: that binding is now `harpsichord.yaml`'s
  `three_fixed` layout; the two-line assert stands at `cadence/cadence_render_pipeline.py:69`, a
  template being a two-line formula, `nvoice_parts.md` §7 branch 7.]*
- **R4.6 — The engraving ceiling** (keyboard entry only): `staff_assign.py` is N-capable
  to **2 native voices per staff** (#0064's register-based grand staff); 3+ voices native
  to one staff throw, with the S12 rung-4 escalation named in the assert. Accept the
  ceiling explicitly (re-register the piece) or schedule the S12 polish — decide before a
  keyboard-entry campaign discovers the assert mid-flight.

**EXIT:** the items the ratified entry texture requires have composed once end-to-end
(R4.4's continuo exercise counts as the proof vehicle).

---

## R5 · The solver rebuild (the one true rebuild — §6.8(iii))

Starts only after **Gate R1b** — **PASSED 2026-08-29, so R5 is UNBLOCKED.** The ruled model is
**imitative / fugue-native** (R1.5), the ruled inner material a **third subject-bearing imitative
line** (R1.3), and §1.3 prominence is **dynamic** (leadership rotates with entries).

**Scope correction (measured 2026-08-29): the "imitative model parked as spinning, ~3 entries in 35
bars" is STALE — entry sparsity is NOT an R5 blocker.** The development-entry grid was already
rebuilt to re-enter densely (`entry_planner_spans._append_development_entries`: one statement every
`entry_bars + MIN_EPISODE_BARS`, replacing the old per-cadence rule the code names as "the noodling
root, 3 entries in 32 bars"). A composed 2-voice invention now places **13 subject entries in 35
bars** (~1 per 2.7 bars, matching BWV 775/780's ~1/3 — trace-measured, seed 1000), and the grid is
voice_count-general (asserts {2,3}, loops over `range(voice_count)`), so it carries the sinfonia's 3
voices too. So the FIRST R5 moves are the two REAL blockers: **(a)** re-establish a cs2/subject
SOURCE — R5.3's entry condition; the subject generator was retired 2026-08-19, and the 3-voice
sinfonia needs a subject+cs1+**cs2** triple nothing generates today; **(b)** restore the excised
**3-voice solver/realizer** (`solver_pair` is 2-voice by name and type; the layered inner voice was
excised) — R5.3/R5.5, with the inner material per R1.3 (a subject-bearing imitative line). The dense
entry grid then drives dense 3-voice re-entry; sparsity was already solved. Sub-staged; every
sub-stage runs the pipeline, gates on the checker (E010), sweeps multiple seeds, then Bob → Chaz,
then the ear.

- **R5.1 — What SURVIVES the excision (use it, do not rewrite it):** the frozen
  multi-voice context fold in the episode solver — built, tested, two-voice
  byte-identical, with the singular-context blind-spot fixture green (T1b sub-step 2).
  **Since 2026-09-05 the fold is PITCH-CLASS ONLY**: the spacing cost, the HC2 spacing
  ceiling and the voice-crossing cost are measured against the ADJACENT neighbour on each
  side, per grid position (`solver_adjacency.adjacent_neighbours`, `episode_solver.md` §5.10a).
  Two-voice and middle-between-its-outers solves are still byte-identical — one neighbour
  per side is trivially adjacent — so R5.1 stands; a texture with two neighbours on one
  side is what changed. This is a GENERATOR measurement scope and is unrelated to (c)
  adjacent-pair spacing in `nvoice_checker_rules.md`, which is a CHECKER rule and stays
  un-reinstated pending the operator's re-ruling (decision #6);
  oriented interval classes (an outer voice a fifth *above* the middle reads as a fifth);
  the merged-attack-grid layering rationale (closes the realised-parallel leak); the
  outer-pair-carries-the-skeleton decision. Read the T1b build notes before writing any
  of this again.
- **R5.2 — What was REFUSED as built (not re-proposable without Gate R1b):** the reactive
  connective middle as the inner voice's *material*; density-thinning (#0107);
  per-voice function-role labels (#0113); rebuilding the ~2,700-line interior-voice
  orchestration on spec (#0151: "do not"). Layering as a *shape* is not banned — the
  material is the question.
- **R5.3 — The rebuild proper**: `solver_pair` (2-voice by name and type) becomes the
  outer-pair DP + layered inner voice(s), with the inner material per Gate R1b.
  Third-entry exposition planning (the old G2). **Entry condition — re-establish a cs2
  SOURCE first**: the `cs2_*` domain fields and their library validation survive the
  2026-08-19 subject-generator retirement, but the generation-side proof died with it —
  nothing generates a subject+cs1+cs2 triple today and no shipped subject data carries
  cs2. Author or mine library cs2 entries (contract per R2.8a), then restore the
  `three_part_exposition` recipe and wire cs2 into the entry chain.
  **BUILT 2026-08-29 (dep a, design `nvoice_cs2_source.md`):** the cs2 SOURCE is
  re-established on the counterpoint engine — the layered CS2 solver + triple certifier
  (sub-stages 1/2), and the pipeline (sub-stage 3) carries a `subject+cs1+cs2` triple
  through DCP search → certify-gate → manifest → promote → `DcpSubjectSource`. A covering
  sweep committed 183 admitted triples to `4-4_1bar_bar_3v`, `three_part_exposition.yaml`
  is restored, and the asserting #0076 guard drives the DcpSubjectSource draw. **Remaining
  for R5.3/dep b:** wire cs2 into the entry chain (the 3-voice realizer, the
  `three_part_exposition` render) — out of scope for the SOURCE.
- **R5.4 — Register authority per-voice**: the script's `{voice: …}` keying, the ledger's
  per-adjacent-pair rows, and the exchange-as-permutation event are N-ready by design
  (§6.8); the frame **draw** is "a 2-voice measurement behind one draw function" — swap
  in R3.3's mined N-voice frame. The figure/walk lanes (`register_targets` /
  `walk_targets`) become per-voice plans; the ROLE→VOICE trajectory re-keying (already in
  todo.md as its own ear-gated session) lands here at the latest. Under a trio entry
  (R1.4d), the equal upper pair's ledger reclass to **order-row-free** lands here too.
  *[amended 2026-09-28: order-row-free is now the rule for EVERY distinct-body pair
  (`register_authority.md` §4.2 as amended); the pair's rows are fusion and collision.]*
- **R5.5 — Realizer**: a third line producer where exactly two exist today
  (`runner_bar`/`holder_bar`; the singular `SecondVoice` callback; the binary `SpanRoles`
  binding; `span_frame.py`'s own comment — "what leaves the inner seat free" — becomes
  real work). *[amended 2026-09-29: the `SpanRoles` binding is retired (`nvoice_parts.md`
  K5): a span is read through its planned texture's runner, principal and side.]*
- **R5.6 — Four voices**: repeat R5.3–R5.5's pattern for the second inner line. Per §6.9
  nothing register-shaped moves; the solver and the data dominate.

---

## R6 · Acceptance (the gate that was never run)

- **The instrument**: ranking/A-B (system vs Bach, seed vs seed) — **proposed** at the
  v1.6 M0 inflection (2026-06-20: the inflection itself — checker saturated, operator
  "incapable of faulting" — is ratified; the instrument was recorded as a recommendation
  "pending operator ruling on order" and was never ruled on, never run). Its adoption is
  an operator decision (see the list below); if adopted, build and run it for the N-voice
  sweeps. `tools/bach_ruler.py` exists and is **triage/diagnostic only, never the gate**.
  The ear is the gate.
- **The bar**, verbatim from #0151: the operator's ear accepts the three-voice texture as
  *directed conversation rather than noodling*. Whole-set verdicts, not per-piece
  cherry-picks; multi-seed sweeps always.
- **The B→A gate survives** as the standing audition question: is the layered inner voice
  musically sufficient, or does the ear demand the joint co-optimise? Note the record cuts
  the uncomfortable way — the excised *clean* output came from the joint solve, and the
  ear refused it anyway. Budget for the answer being "neither solver — the material".

---

## Forbidden routes (standing; re-proposal needs NEW EVIDENCE)

- **Voice separation / phase 3** — built, measured, degraded gait, contour and imitation;
  entry condition is a measurement, landed with the schema in the same commit.
- **TV-2 / T1b as built** — the layered inner voice *without* Gate R1b's distinguishing
  statement.
- **Density-thinning (#0107) and function-role labels (#0113)** — both ear-rejected fixes
  of the first failure.
- **A voice-count gate on the final cadence menu** — refuted; the defect was template
  content.
- **`BaroqueGrammarModel` / corpus-learned structure** — ~2 years, ~12 failed
  architectures; excised.
- **Golden files / byte-identity guards** (E008).
- The **ten register routes** rejected at design (`planner_authority_rejected.md` §8) —
  including corridor clamps, whole-surface CP/SAT, tuned DP weights, hand-travel
  biomechanics, and the registral-dialogue event type — apply unchanged at N voices.
- **Labels, grids, density as voice-differentiation mechanisms** — refuted perceptually;
  differentiation comes from register separation (within one body), part identity (between
  players), role stability, prominence, and call-and-response.

## Operator decision points (in order of arrival)

1. **R0.1** — the fate of S3–S8: re-scope, or formally close — operator re-approval
   either way.
2. **R0.3/R0.4** — is the 2-voice base solid; fates of the parked residuals.
3. **Gate R1a** — perceptual target + entry texture (obbligato / keyboard sinfonia /
   stepped consort / trio-with-continuo), and the role (if any) of the DCP-tenth doubling.
   **Entry texture SUPERSEDED 2026-09-28** (formations as data; the trio sonata first).
4. **The fugue horizon** — "strictly 2-voice until fugues" is the recorded horizon and no
   fugue design exists; commission one or restate the horizon. **ANSWERED 2026-08-29 (with R1.5):
   the sinfonia IS the imitative destination; the imitative model carries it, designed in R5 — no
   separate fugue doc.**
5. **Gate R1b** — the distinguishing statement + carrying model, after R3.5 reports. **PASSED
   2026-08-29: R1.3 = subject-bearing imitative line, R1.5 = imitative model, §1.3 = dynamic.**
6. **R2.6** — the spacing re-ruling (spacing checking was removed by your own ruling). *[2026-09-28:
   scoped to pairs within one body by the parts ruling; still owed there.]*
7. **R3.6** — cross-composer pooling vs slice-is-the-category (only if a consort entry).
   **RULED 2026-09-28: evidence only, never pooled.**
8. **R6** — adopt (or not) the ranking/A-B acceptance instrument.

## Sequencing

```
R0  (close the 2-voice base; R0.1 is an operator decision)
 └─ R1  (autopsy + worded target)
     ├─ Gate R1a: target + entry ratified ──────────────┐
     │    ├─ R2  (normative)                            │
     │    ├─ R3  (mining; R3.1+R3.5 pulled forward ─────┤
     │    │       as R1's one sanctioned build)         │
     │    └─ R4  (scoring/infra; R4.4 hosts R1.6 probe) │
     └─ Gate R1b: distinguishing statement + model,  ◄──┘
          ratified AFTER the R3.5 report
         └─ R5  (solver rebuild, sub-staged, ear-gated)
             └─ R6  (acceptance; then the 4-voice pass)
```

Gates, not dates. R5 is blocked on Gate R1b absolutely (no solver machinery before the
ratified material statement). The obbligato entry rides S8's continuo frame work —
resolved inside R0.1. Every session works in an external worktree, runs the checkout's
own venv python, and asks before committing.

---

*Drafted 2026-08-28 from a six-agent evidence survey plus a four-lens adversarial
verification pass (rulings, citations, completeness, executability); all verifier
defects — including the staleness introduced by the 2026-08-19 subject-generator
retirement and the 2026-08-22 M006 fix — are incorporated above. Operator-ratified
2026-08-28.*
