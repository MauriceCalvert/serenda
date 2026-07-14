## 2026-07-13 (12:45) — Grammar engine: step 9 B2 RoundedBinaryMinor built + auditioned (Am/1001 to Downloads)

Step 9 Stage B2 -- RoundedBinaryMinor -- BUILT and auditionable. The BaroqueGrammarModel now composes a two-reprise rounded-binary MINOR prelude that modulates home -> away -> home. Worktree serenda-wt/grammar-engine (branch s/grammar-engine), UNCOMMITTED (after the step-9 commit bfa3e02), awaiting operator ear-audition + approval.

Design set by workflow wf_3c5fcd01 (3 readers mapped the modulating-journey / key-relations / interior-cadence machinery + a synthesis). KEY SIMPLIFICATION vs the design: NO plan_spine override and NO double-draw -- deploy_sections draws the Plan ONCE off content_rng (A005 preserved) and builds BOTH the spans and the home->away->home key_journey from the SAME sized phases, so each span's from_key == key_at_bar(journey, start_bar) by construction (the crux). The base plan_spine's single final PAC (continuous_flow) is used; deploy_sections owns the modulating grid.

What landed:
- prelude_ids: RETRANS_BARS=2 (engine-only). prelude_tree._rb_inserts: the medial CLOSE bars_fixed=0 (elided, D017 -- the fix that stops it being a spin absorber); relaunch/reprise carry STATIONS_HEAD+soprano+HEAD_BARS; retrans STATIONS_SPIN+soprano+RETRANS_BARS; spinB STATIONS_SPIN+soprano (absorber).
- verb_bodies_material: register RESTATE + TRANSIT -> the SAME _spun_body (they spin the head cell over their stations). CLOSE(interior) stays None = elided.
- away_poles.py (NEW): away_poles_for(home,mode) via key_planner.relative/dominant -- minor home Am -> (C relative-major, Em minor-dominant); Cm -> (Eb, Gm).
- verb_deploy: deploy() returns (specs, journey); project_key_journey walks the sized phases, emits an anchor per key change, SKIPS 0-bar phases (the fix for the elided medial injecting a spurious home anchor mid-away-section).
- deploy_sections: draws with the concrete away pole; builds the modulating grid over the projected journey. tonicise_key_seams DELIBERATELY OFF -- it would re-key the seam bar and desync grid-key from the phase-span from_key (spans are phase-sized, not split at key boundaries), breaking the exact alignment; the modulation is a clean elided key-change instead.
- leaf routing: ResolvedBrief.grammar_node (default DEFAULT_GRAMMAR_NODE="prelude.through_composed", single source in domain_brief); read from the genre YAML `grammar_node:` in brief_resolver (via genre.merged, NOT touching brief_resolver_genre which is a pre-existing M008 overage -- flagged as a separate task). Model: leaf = grammar_node + .{minor|major}.
- data/genres/baroque_prelude_rounded.yaml (NEW): form baroque_grammar, grammar_node prelude.rounded_binary.

Verification: 68 baroque_grammar tests green (incl. the new tests/baroque_grammar_rounded_test.py: journey==[home,away,home], from_key==key_at_bar alignment for every span + a reject fixture, medial elided/8 spans, away-pole domain, TC single-key regression). ThroughComposed byte-anchor UNCHANGED (compose test green). lawcheck clean on all my changed files. compose --genre baroque_prelude_rounded --home-key Am --seed 1001 --bars 32 = 367 notes, 0 errors, 0 warnings; journey Am(1-4) -> C(5-16) -> Am(17-32).

Cell-density variety NOTE: ~half the Am seeds draw a SLOW minor cell (143 notes, 2/bar) and ~half a fast one (367 notes, 10/bar) -- the mined-draw variety (TRAIT_SPINNABLE only requires >=3 notes, not fast durations; a stronger spinnability trait is a later refinement). Seed 1001 draws a fast, dense cell.

BOB (perceptual, from the .note): the head (bars 1-4, Am) spins a busy characterful mined gesture (~10 notes/bar: leaps, a repeated-note turn); strain B (bars 5-16) lifts into C major (the relative major -- brighter); the retransition + recap (bars 17-22) return to Am with the head restated; the CARRIER-SWAP fires (bars 23-28: the running figure trades to the BASS voice, treble holds); a tonic pedal on A (bars 29-30); a Dm-E-Am close at bar 32. A complete, idiomatic rounded-binary minor prelude with a real relative-major excursion and a home recap.

CHAZ (architectural): the RB_MINOR leaf resolved + deployed to 8 spans (7 spun incl. the bass-led SWAP + 1 tonic pedal; medial + fin CLOSE -> None). Journey Am->C->Am projected from the sized phases; grid modulates at bars 5 and 17 exactly at the phase seams; from_key == grid key every bar (alignment exact, tonicise off). Away pole C = relative(Am). 0 errors.

AUDITION delivered to D:/Downloads: baroque_prelude_rounded_Am_1001.flac (harpsichord, VCSL Flemish Full, reverb, +11dB makeup), .mid (mechanical), .human.mid. Rendered via reaper_render --ensemble harpsichord --allow-flat-dynamics (plucked = velocity, no CC1). AWAITING operator ear.

Known refinements flagged (not blockers): Picardy third may not render (plan.picardy not threaded to build_cadence_spec); the retransition is a spun home span, not a sustained V pedal (a registry swap to the dominant-pedal body would give a real V dwell but trades the spin-reuse); the seam has no V->I preparation (tonicise off for alignment). Steps 10-12 (relational pools, Fugue/Toccata, Suite/Variation/Rondeau/Concerto/Cycle) remain.
