---
id: 0156
slug: voice-index-role-convention-scattered
severity: medium
disposition: implemented
scope: common ; figuration ; periodic ; episode ; cadence ; fortspinnung ; driver_scoring
rules: [A007]
blocked_by: []
---

# The voice-index → role convention is re-derived inconsistently across the codebase

"Which voice INDEX plays which ROLE" (figure/soprano/top, bass/bottom, inner/fill, lead,
follower) is computed ad-hoc in every subsystem, and the *same* expression means different
things — so a role added at a new voice_count silently lands on the wrong index. The bass
voice is variously `voice_count - 1` (driver_scoring, the SEAT truth), `1 - lead_voice`
(periodic — but there it really means register-bass), `1 - figure_voice` (figuration_checker
— but that names the WALK), `max(spec.octaves)` (cadence), and hardcoded `1`/`(2,3)`
(fortspinnung EMIT slots). Two `*_fill` functions (`vordersatz_fill`, `arpeggio_inner_fill`)
also hand-roll the identical seat/veto/omit loop (A007).

## Repro

`python tools/compose.py --genre wtc_prelude --home-key D --seed 1002` (a 3-voice held-inner
arpeggio) crashes with `FAILED: figuration bass rhythm stalled -- bars 1-3`. Root cause:
`figuration_checker.py:41` computes `bass_voice = 1 - figure_voice = 1` and inspects voice 1
— which at held_inner vc3 is the **held whole-note inner fill** (one note/bar → identical
across bars → a false "repeats one rhythm" stall) — while the renderer seated the actual
walking bass at voice 2. The checker and the renderer derive the seat by two different,
divergent formulas.

## Fix direction (designed, not built)

Full design + 19-step migration plan in **docs/Tier3_Design/voice_layout_unify.md**. In brief:
a canonical `common/voice_layout.py` (`VoiceLayout`: REGISTER layer, top=0/bass=n-1/inner) +
a `SpanRoles` (ROLE layer, replaces `_LineRoles`, keeps field names) + a `spin_frame()` EMIT
layer for fortspinnung's emit-index≠register convention; and ONE `inner_fill_core.
realise_inner_fill` that both fills call (injected seat/degrees/veto strategies). Most sites
are byte-identical at the shipping vc (2), because `1-lead`, `voice_count-1` and `1-figure`
all coincide there; the ONE behavioural change is step 6 (the checker fix) which flips
wtc_prelude from crash to render and MUST ship falsifiable fixtures both ways. Also FIXES
latent vc≥3 divergences in episode (`(vc-1)-lead` vs `pair_other`). Fortspinnung re-index
(step 19) is optional + audition-gated.

**Parked** (operator "hold, file as todo" 2026-07-11). The full-unify was the operator's
chosen scope; it is the unblock for the 846 held-inner-voice on the arpeggio prelude
(see workflow/todo.md).

## Skipped 2026-07-19 (overnight run) -- the standalone-checker exception does NOT isolate

Skipped (stays parked): the batch order allowed landing JUST the standalone checker-fix (the
`wtc_prelude D/1002` crash from `figuration_checker` seat divergence) in isolation WITH reject
fixtures. I evaluated it and it does NOT isolate cleanly, so it stays parked with the rest.

Why it does not isolate: the checker at `figuration_checker.py:40-41` derives `bass_voice = 1 -
figure_voice`, the 2-voice formula, and inspects the wrong voice at vc3 held-inner (voice 1 = the held
whole-note inner fill -> a false "repeats one rhythm" stall). The obvious L017 fix -- route the checker
through the renderer's own `figuration_span_frame._line_roles(spec)` -- does NOT work: `_line_roles`
ALSO computes `lower_voice = 1 - lead_voice` (line 58), the SAME 2-voice assumption, so it returns
voice 1 too. The renderer seats the actual walking bass at voice 2 via a DIFFERENT path
(`voice_count - 1`, the driver_scoring seat truth), which is exactly the scattered-convention divergence
this finding is about. A clean fix therefore needs the canonical `voice_count - 1` source -- i.e. the
parked `common/voice_layout.py` (step 6 of the 19-step migration). Patching the checker locally to
`voice_count - 1` would be a whack-a-mole divergence from the parked canonical source, and it targets an
out-of-scope config anyway: the STANDING rule (2026-07-17) is that everything we compose is STRICTLY
2-voice, so the vc3 held-inner wtc_prelude that crashes is not a current composition target (it is the
846 case the parked migration is meant to unblock). No reject-fixture-shippable isolated fix exists;
kept parked.

## Resolution (2026-08-01) -- unified, and PROVEN byte-neutral

The operator's 2026-07-11 park is superseded by the 2026-08-01 directive to drain the queue.
What made that safe is measurement, not permission: the migration changes **no note**, proven
rather than argued.

> **96 genre/seed pairs compared (all 48 presets x seeds 1000, 1001), 96 identical, 0 moved.**
> 93 composed and matched note-for-note across **25,859 notes**; the other 3 failed IDENTICALLY
> before and after with byte-identical messages (two `bwv1054` bar-band refusals, one
> `siciliano` seat-budget refusal -- pre-existing).

The baseline was captured to JSON from the clean tree BEFORE editing, then re-captured after, in
ONE checkout with one interpreter -- and compared as exact note lists (pitch, onset, duration,
voice, degree), never as fault counts. `git stash` was not used.

### What landed

`src/common/voice_layout.py` -- a frozen `VoiceLayout` that knows only REGISTER (top / bass /
inner / `other_outer` / `preferences`), plus the EMIT layer as a named `SpinFrame`. The ROLE
layer is built FROM it and kept distinct: `_LineRoles` becomes `SpanRoles`, and figure/walk now
read `layout.top` / `layout.bass` instead of `spec.lead_voice` / `1 - lead_voice`. Conflating the
two IS the defect, so they are two objects.

Every scattered spelling this finding names is routed onto it: `driver_scoring`'s seat truth,
`cadence`'s `min/max(spec.octaves)`, `episode`'s `(vc-1) - lead`, the `1 - mel_voice` sites in
gait/ground/melody, and `figuration_inner_fill`'s hardcoded `INNER_FILL_VOICE=1` /
`_BASS_VOICE=2`. The `replace(roles, walk_voice=_BASS_VOICE)` hack in `figuration_arpeggio`
DISSOLVED -- the frame already returns walk = bass at any voice count.

The A007 duplicate is unified too: `vordersatz_fill` and `arpeggio_inner_fill` now share one
`inner_fill_core.realise_inner_fill`.

### Corrections to this finding and its design doc

**The claimed latent vc>=3 episode bug does not exist.** `voice_layout_unify.md` asserts a
divergence between `episode_planner_octaves`' `(vc-1) - lead` and the renderer's `pair_other`.
For any DENSE layout those are the same formula -- `top + bass - v == 0 + (vc-1) - v` -- so they
could only differ on a sparse present-set. The unification is still worth having (one source, and
it now ASSERTS the lead is an outer voice rather than assuming it), but the payoff was
overstated.

`entry_planner_build.py:283-285` LOOKS like a duplicate of `other_outer` and is not: its lead may
be an INTERIOR voice, which `other_outer` asserts against by design. Routing it through would
turn a supported case into a crash. Left alone deliberately.

### Deliberately not landed

**Step 6** (the `figuration_checker` vc3 fix) and **step 19** (the fortspinnung re-index) are the
two behavioural changes in the plan, and the vc3 held-inner config is not a composition target
under the standing 2-voice rule. The canonical source they need now EXISTS, so step 6 is a
two-line change plus both-ways fixtures whenever the operator wants vc3. Step 7 is moot:
`wtc_prelude.yaml` already declares `voice_count: 2` and its comment is accurate.

### Falsifiability (E007)

18 new checks with 9 reject fixtures: `other_outer` on an inner voice, a descending / duplicate /
empty `present`, `spin_frame` on a 1-voice layout; and for the shared fill, a paralleling
candidate falling through, a unit with no clean candidate being OMITTED, a degree with no seat
skipped, a sibling never doubled in unison. 230 targeted checks green across figuration, cadence,
episode, gait, periodic and fortspinnung; lawcheck exit 0 over all 41 touched files.

Two PRE-EXISTING M008 breaches in files this touched (`figuration_suspension` at 81,
`figuration_walk._render_walk_span` at 31) were fixed with byte-neutral single-use-local inlines,
both covered by the sweep.
