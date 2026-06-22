# Prelude probe — the smallest non-imitative genre, and the decisive test of #0070

*Design note, opened 2026-06-22. Status: PROPOSAL, awaiting operator
ruling. The first instance of the genre-pluralism thesis
([genre_pluralism.md](genre_pluralism.md), the `figuration` model), which
formalises [genre_phases.md](../../genre_phases.md) and the per-genre
template structure of [templates/imitative.md](templates/imitative.md).*

---

## 1. Why this exists

The engine has exactly one formal grammar. `formal_planner.plan()` is
monolithically subject-imitative: entries → episodes → cadences → arc,
validated by invariants that are imitative *by definition* — every voice
leads an entry, `entries >= voice_count`, stretto-iff-delay, last-cadence
PAC ([formal_planner.py](../../src/planner/formal_planner.py)). The
`genre` field only varies bar geometry (`GENRE_DEFAULT_BARS` /
`GENRE_BARS_RANGE`); `invention`, `fugue_2`, `full` are the same machine
at three lengths. So whatever subject the planner is handed, the **form**
is fixed before the subject is consulted. Every output is an invention of
one flavour or another.

The architecture already anticipates the cure but never built it: the
genre YAML declares `composition_model: imitative`
([full.genre.yaml](../../data/genres/full.genre.yaml)) — a template
selector with exactly one value today. A second value is the whole move.

This note specifies the **smallest** second value: a prelude — an
all-figuration piece, no subject statements. It is chosen because it does
two jobs at once.

## 2. What the probe is for

**(a) It is a genuinely non-invention genre.** A prelude is figuration
spun over a harmonic frame, not a subject answered and developed. If it
works, the engine can produce a piece whose *form* is not imitative — the
first time.

**(b) It is the decisive adjudicator of [#0070](../../workflow/findings/0070-episode-figuration-head-agnostic-so-distinctive-heads-are-inaudible.md).**
#0070's thesis is that the audible character lives in the episode
figuration, and that figuration is head-blind, so distinctive heads are
inaudible. In an invention the figuration occupies only the episode
interims; in a prelude it is **100 % of the surface**. So a prelude
maximally exposes whether figure-idiom drives perceived character. If a
prelude built on a chromatic figure family sounds different from one built
on an arpeggio family, figure-idiom drives character and the #0070 fix is
worth doing. If they still sound the same, the lever is elsewhere
(harmonic rhythm, register, the solve) and #0070 is mis-aimed. Either way
the blandness debate is settled by ear, for the cost of the smallest new
genre.

## 3. Staging — change one thing at a time

[genre_phases.md](../../genre_phases.md) law: never add a new form and a
new idiom in the same step, because a failure with two causes cannot be
diagnosed. So the probe is two gates.

### Probe 1 — *form only*: "does all-figuration sound like a different genre?"

Suppress entries. Run the existing episode engine across the whole span,
ending in the existing final PAC. Same brief and seed as a known
invention (e.g. Full/3331). Reuse the existing generic figure pool — **no
new figures, no idiom tags.** Audition the invention against the
figuration-piece.

This isolates one variable: form. It changes nothing about the figure
vocabulary. If even this does not read as a distinct genre (a moto-
perpetuo figuration piece vs. a subject-and-answer invention), the prelude
direction is in trouble and Probe 2 does not fire.

**Probe 1 must be a *fair* form-test, which forbids the obvious
shortcut.** The episode harmonic grid derives each bar's root from the
subject-fragment transposition sequence, and #0061 shows that sequence is
a predictable ascending `+1`. A piece that is *only* episodes back to back
is therefore #0061 at full length — a harmonically aimless moto perpetuo
that would sound like an invention with the tunes deleted, not a prelude.
If Probe 1 rendered that and the operator heard "not a distinct genre,"
the verdict would be a false negative: the form was fine, the harmony
killed it. A probe that can return a false negative is worse than no
probe. So Probe 1 pays for a real prelude harmonic backbone and a real
prelude texture (§4) — that is the cost of fairness, not scope creep.

What Probe 1 actually requires (the structural change, see §4): a
genre-scoped template path in the planner + driver, a progression-driven
harmonic spine, and a figure/bass texture. Nothing about #0070.

### Probe 2 — *idiom only*: "does figure-idiom drive character?" (the #0070 test)

Gated on Probe 1 reading as a distinct genre. Hold form constant (the
Probe-1 prelude) and vary **only** the figure family: render one prelude
locked to a chromatic family and one locked to an arpeggio family, same
brief. Audition the pair.

What Probe 2 requires that Probe 1 does not (see §5): a figure-family
descriptor on the figure pool, at least one chromatic exemplar (the
current pool has none), and a deterministic lock knob. This is most of the
#0070 fix — which is the point: Probe 2 *is* the #0070 experiment, run in
the setting that exposes it most sharply.

## 4. Probe 1 — concrete architecture

Most of the realisation spine is genre-agnostic and reused untouched: the
cadence stamps, chromatic spelling, humanisation, and the figure-
realisation core of the episode renderer (which already takes chord-tone
context from the harmonic grid). What changes is the *generative grammar*
and two things the fairness argument (§3) forces into Probe 1: the
harmonic spine and the voice texture.

1. **Template selector.** Read `composition_model` from the genre YAML
   (the field already exists). `imitative` → today's path. Add
   `figuration` → the prelude path. Ship `data/genres/prelude.genre.yaml`
   with `composition_model: figuration`, two voices, a metre, and a key
   journey.

2. **Genre-scoped invariants.** `validate_plan_invariants` currently
   asserts the imitative set unconditionally (every voice leads an entry,
   `entries >= voice_count`, stretto-iff-delay). These are false for a
   prelude by design. Make the invariant *set* a function of
   `composition_model`: the figuration model keeps coverage / non-overlap
   / last-cadence-PAC and drops the entry-coverage family. This is the
   load-bearing structural change, and it is the smallest possible
   instance of genre pluralism — exactly what `templates/imitative.md`
   foreshadows by being named a *template*.

3. **Figuration plan builder.** A new sibling to the imitative skeleton:
   episodes cover every non-cadence bar from bar 1; intermediate cadences
   at key-journey arrivals; a final PAC. The pair is still generated — it
   is the figure *seed* (the episode skeleton already derives from a
   subject fragment, cf. #0061), but it is never *stated*.

4. **Harmonic spine — progression-driven (the fairness fix).** Do *not*
   reuse `_episode_bar_proto`'s sequence harmony, which derives each bar's
   root from the subject-fragment transposition and would replay #0061 at
   full length ([harmonic_planner.py](../../src/planner/harmonic_planner.py),
   §3 fairness argument). Instead the figuration model builds its grid from
   a **progression**: a chord per bar (or half-bar) following the key
   journey I → … → V → … → I, the figure realising each chord — the WTC I
   C-major model. This is *simpler* than the imitative grid, and the
   episode renderer already consumes chord-tone context from the grid, so
   the realisation side largely exists; the new code is a figuration-model
   proto-builder that emits the progression. Where the progression itself
   comes from (a fixed cadential skeleton vs. a small seeded chord-loop) is
   PD-5.

5. **Texture — figure over bass, not co-equal counterpoint.** The joint
   pair-solve (#0057) produces two co-equal contrapuntal voices, which is
   precisely the invention-episode texture; rendered as a whole piece it
   would sound like an invention with the tunes removed, not a prelude. A
   prelude's identity lives in the figure/accompaniment split: figuration
   in the upper voice (RH, voice 0), a supporting harmonic bass in the
   lower (LH, voice 1) — the register roles the harpsichord scoring
   already assigns. This **consciously bends** the genre_phases "hold
   texture constant" law: it is still two voices, but the voice
   *relationship* changes from co-equal to lead/support. The bend is
   deliberate and flagged (PD-6) because the prelude's sound may be
   inseparable from it — holding texture fully constant risks a false
   negative for the same reason the harmony shortcut does.

6. **Driver branch.** `compose()` hardcodes exordium-exposition + entry
   rendering + cadences + episodes
   ([driver.py](../../src/driver.py)). For `composition_model ==
   "figuration"`, skip the exordium / exposition / entry rendering and
   render the figuration body + cadences only.

## 5. Probe 2 — concrete architecture (the #0070 test)

1. **Figure-family descriptor.** Tag every figure in the episode pool
   with an idiom family (scalar / triadic / chromatic / rhythmic) — the
   descriptor #0070 names as "the load-bearing unknown," the same key the
   mined habitat and curated heads already carry as `archetype`.

2. **A chromatic exemplar.** The current pool (`upper_neighbor_down`,
   `lower_neighbor_up`, `mordent_static`, `filled_third_*`,
   `broken_chord_sixth_*`, `bass_filled_third_down`) has scalar and
   triadic families but **no chromatic figure**. Add at least one, so the
   chromatic-vs-arpeggio contrast is real and not scalar-vs-triadic.

3. **Deterministic family lock.** A planner-seeded (or brief-field)
   figure-family selector that filters the episode pool to one family.
   A005: the choice is made in the planner and replayed in the executor —
   never an RNG call in realisation.

## 6. What the goal requires that the obvious approaches do not address

- **"Suppress entries" alone is not the probe.** With the generic
  head-blind pool, an all-figuration piece reproduces OD-2 blandness in a
  new shape rather than adjudicating it — two preludes would sound the
  same for the same reason two inventions do. The decisive question needs
  the figure-family lock (Probe 2). Probe 1 only answers the *prior*
  question (is the form audibly different at all).

- **A genre is a form, not a vocabulary or a bar count.** Adding figures
  (the Andante Phase-D lift) or a `genre` flag yields a richer or longer
  invention, never a prelude. The deliverable is a second
  `composition_model`, which means genre-scoped *invariants* — the
  planner's validated assumptions stop being universal. That is structural
  and is the real cost.

- **It must not relearn structure**
  ([corpus-learning-postmortem]). The prelude's form is a hand-designed
  constraint set, the way invention was. The figure-family coupling is a
  deterministic steer at realisation, not a learned sampler.

- **A probe that can return a false negative is worse than no probe.**
  The cheap Probe 1 (suppress entries, reuse the episode sequence-harmony
  and the co-equal pair texture) would render an aimless moto perpetuo in
  invention-episode clothing, and a "not a distinct genre" verdict on it
  would condemn the form for the harmony's and texture's sins. So Probe 1
  must buy a progression harmonic spine (§4.4) and a figure/bass texture
  (§4.5) — not scope creep but the minimum for the form-test to be
  honest. The thing held constant must be the thing under test (form), and
  *only* that.

- **Determinism (A005).** Every new choice (the progression source, the
  family lock, any plan-side draw) is made in the planner and replayed in
  the executor. The realisation layer stays RNG-free.

## 7. Acceptance — by ear only

The operator judges by audition; no score or tuple inspection
([operator-cannot-read-music]).

- **Probe 1 passes** iff the figuration prelude reads as a *different
  genre* from the same-brief invention — not merely different notes.
- **Probe 2 passes** iff a chromatic-family prelude and an arpeggio-family
  prelude, same brief, sound *different in character*. A pass ratifies the
  #0070 fix as worth building; a fail re-aims #0070.

Each probe ships under the wire-but-zeroed / lab-audition discipline of
the current cycle: a new figure or genre is auditioned before any default
moves, and an operator ear verdict — not a green checker — closes it.

## 8. Open operator decisions

- **PD-1 — Probe 1 go/no-go.** Build the genre-scoped template path and
  the `figuration` model? This is the irreversible structural step
  (genre-scoped invariants); everything else follows from it.
- **PD-2 — opening.** *Ruled 2026-06-22: open cold on figuration* — no
  subject statement anywhere, figuration from bar 1, the purest form-only
  isolation.
- **PD-3 — Probe 2 trigger.** Fire the idiom test only on a Probe-1 "yes,
  distinct genre" verdict; otherwise re-aim #0070 without it. *Ruled
  2026-06-22: Probe 1 PASSED by operator audition (`prelude_C_3331` "wildly
  different" to `full_C_3331`, faultless). Probe 2 FIRES.*
- **PD-4 — cycle placement.** Treat genre pluralism as the v1.7 thesis
  with this probe as its M0, or slot Probe 1 into the current cycle ahead
  of the remaining #0070/#0061/#0058 queue?
- **PD-5 — progression source (§4.4).** Where does the prelude's chord
  progression come from? A fixed cadential skeleton (I–ii–V–I expanded to
  length, deterministic, no new vocabulary) is the safe default; a small
  seeded chord-loop gives more variety but is more design. The probe only
  needs *a* credible progression — recommend the fixed skeleton for Probe
  1, defer the loop. *Ruled 2026-06-22 (post-probe): the Probe-1 placeholder
  was `FIGURATION_PROGRESSION_DEGREES = (1,4,5,1)` cycled one chord per bar.
  It passed the form-test but the operator's ear later judged it "a series
  of arpeggios, not a prelude" — a four-chord loop is not a progression. The
  real source is now a **through-composed functional progression**: a
  tonic-anchored DESCENDING CIRCLE OF FIFTHS (the WTC backbone), span-length
  adaptive, in the shared `planner/progression_planner.py`
  (`plan_figuration_progression`), carried per span on `FigurationSpec.progression`.
  This is the through-composed harmonic engine; the minuet/periodic and the
  future ground models reuse it. See completed.md 2026-06-22 (19:00).*
- **PD-6 — texture bend (§4.5).** Accept the figure-over-bass texture for
  the prelude (bending genre_phases' hold-texture-constant law), or insist
  on co-equal two-voice counterpoint to keep the texture axis frozen and
  risk the prelude sounding like an invention episode? Recommend accepting
  the bend: the prelude's identity may be inseparable from the figure/bass
  split, and the bend is small (still two voices) and explicit.

## 9. Gate on #0070 (recorded 2026-06-22)

**#0070 is gated on this probe and must NOT be implemented/closed until
Probe 2 returns its verdict.** The #0070 finding file is deliberately left
untouched (no `blocked_by` edit) per operator instruction; this section is
the authoritative record of the gate.

> **Probe 1 PASSED (operator audition, 2026-06-22).** The all-figuration
> prelude reads as a distinct genre from the same-brief invention, so the
> form gate is cleared and **Probe 2 fires**. #0070 stays gated on *Probe 2's*
> verdict (the figure-idiom test below), not Probe 1's.
>
> **Probe 2 PASSED (operator audition, 2026-06-22).** A chromatic-family
> prelude and an arpeggio-family prelude, same brief, sound different in
> character ("anna magdalena would love it"). **Figure-idiom drives character
> → #0070 is RATIFIED and unblocked: finish it** (the head→family figure
> steer). The figure-family descriptor, a chromatic exemplar, the
> deterministic lock, and the L010 figural-chromatic warrant are built.

Rationale: #0070's acceptance is by ear (a chromatic head and a triadic
head must sound *different in character*), and whether figure-idiom is even
audible is the exact hypothesis Probe 2 tests — in the setting that exposes
it most sharply (figuration = 100 % of the surface) and which builds most
of #0070's own machinery (figure-family descriptor + chromatic exemplar +
lock). Closing #0070 directly in the invention, where figuration is only
the episode interims, would bet the work on an untested lever in the
weakest test setting, risking an inert-wiring false close — forbidden by
[serenda-queue-drain-acceptance-bar].

- Probe 2 says figure-idiom drives character → **finish #0070** with
  confidence (the head→family steer). ← **RULED 2026-06-22: this branch.**
- Probe 2 says it does not → **re-aim #0070** (the lever is harmonic
  rhythm / register / the solve, not figure family).

### Outcome of the "finish #0070" branch (2026-06-22): re-aimed by ear

The head→episode figure steer was built end to end and auditioned. The
operator's ear ruled it does **not** make a chromatic-head invention sound
different in character from a triadic-head one, so #0070 is **wontfix
(re-aimed)** — see its `## Resolution`. The decisive finding: Probe 2's result
("figure-idiom drives character") holds **only in the figure-over-bass texture
of the prelude**, where the held bass keeps the chromatic line clean by
construction. It does NOT transplant to the invention's co-equal episode
counterpoint, where a chromatic passing/neighbour either leaps or clashes
(both voices move). So audible per-piece chromatic character is a property of
the **figuration `composition_model`** (this probe's own deliverable), not of
invention episodes. The blandness of inventions is a genre-pluralism question,
not an episode-figuration one. All experimental episode-chromatic code was
reverted; the finding records why so it is not rebuilt.

Queue note: `todo.cmd` will no longer list #0070 as READY (now `wontfix`).
This gate and its outcome live here and in `workflow/completed.md`.

---

*Related:* [genre_phases.md](../../genre_phases.md) (the climb this is the
first non-imitative rung of), [templates/imitative.md](templates/imitative.md)
(the template structure this gives a second member), #0070 (the finding
this adjudicates), #0061 (episode-sequence monotony, the sibling surface
item a prelude inherits and must answer).
