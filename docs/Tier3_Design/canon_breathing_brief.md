# The canon does not breathe — a problem brief

**Status: SUPERSEDED for direction by `canon_breathing_solution.md`, which was built 2026-09-05;
KEPT as the failure log.** Every approach recorded in §4 was tried and measured to fail and must not
be re-proposed — that is what this document is for now. The solution took none of them: it built the
three pieces of specified design that had never been built (the canon genres drawing a COMPOSED
subject that can hold and rest; the inferred harmonic grid at the beat with the free bass solved and
SPELLED against it; Fortspinnung as a cell family). §4's escape hatch — *decline a raise the pair
contradicts at that instant* — was built as a rule of construction for the journey's applied
dominants, measured to fire nowhere on a pair that sounds the whole key, and dropped with the journey
by operator ruling 2026-09-05 (`canon_breathing_solution.md`, "Scope ruling"). The journey itself
returned on 2026-11-24: both accompanied variants of `data/genres/canon.yaml` plan a key arch, with
the chord inferred on either side of each seam (`canon_engine.md` status header and §11.14). The
genre names below predate the 2026-11-20 consolidation into `canon.yaml` (mapping in
`canon_engine.md`).

**Status when written: OPEN PROBLEM. Nothing here is built.** Written 2026-09-04 after an attempt that produced
measurable improvement on paper and was thrown away, because it never cleared the ear and because
the way it was arrived at was whack-a-mole. This document is the handover: the problem, the
evidence, the arithmetic that constrains any solution, and **every approach that was tried and
measured to fail**, so none of them is proposed again.

Read `canon_engine.md` §11.9 for the corpus measurement this rests on, §11.3 and §11.7 for the two
prior diagnoses, and finding #0349 for the history. Read `workflow/way_of_working.md` before
touching anything: the previous attempt failed by ignoring it.

---

## 1 · The problem, in one paragraph

The engine composes a three-voice accompanied canon: a strict canonic PAIR (voice 1 states the
subject, voice 0 is its exact image a fixed interval and lag away) over a composed FREE BASS. It is
counterpoint-clean — zero checker errors on every canon genre — and it is inert. Bob, reading the
notes blind:

> A strict, well-made piece of machinery driving fourteen bars of music that goes nowhere. … Then
> nothing happens for fourteen bars. Three lines, all moving, all the time, in the same short
> values, with not one rest and not one long note between them. No one ever stops to let anyone
> else speak. … **Not fit to audition: fix the material, not the machinery.**

His root cause, and it is arithmetic once stated: **the drawn subject is unbroken figuration — no
rests, no long notes — and under a strict canon that is not a stylistic choice but a guarantee.**
The comes must be continuous because the dux is. Every consequence follows mechanically from that
one property: identical density in every bar, no rest anywhere, no register event, no apex, no
internal punctuation, and a pitch collection frozen white-note. Rests, held notes, a real climax and
an accidental placed **in the dux** would arrive in the comes a lag later and produce alternation,
punctuation, a summit and a modulation *for free, from the same machinery*.

**The canon engine is not the defect. The subject fed into it is.**

---

## 2 · What the corpus says (measured, `canonical.db`, 897 bars)

Nine Goldberg canons (BWV 988 var. 3, 6, 9, 12, 15, 18, 21, 24, 27) and four Art of Fugue canons.
Pair identified by lag+shift alignment; in every accompanied movement the pair is actuator ordinals
1–2 and the free bass ordinal 3 (it aligns to nothing, max f 0.25). Full tables in `canon_engine.md`
§2.1 and §11.9. The four facts that matter here:

1. **A saturated pair is normal.** Bach's accompanied canonic pairs sound all seven scale degrees in
   **39.7 %** of bars (per movement 0.194–**0.929**); unaccompanied pairs in **71.8 %**. Ours reads
   0.562. *This is in band.* The previous session's blocker — "thin the pair before the bass can
   tonicise" — is **refuted**, and the statistic is largely a proxy for note density.
2. **He thins at the BEAT, not the bar.** On-beat non-chord-tone fraction: 0.379 at the bar window,
   **0.177 at the beat**. 82–94 % of his pair's metrically strong notes are chord tones of one
   triad; the off-beat surface ranges freely (0.421). Every canon genre declares
   `harmonic_rhythm: bar`.
3. **The free bass is where we are actually out of band**, on four axes at 3.2–4.7 sd:

   | free bass, 16-bar window | Bach | ours |
   |---|---|---|
   | on-beat notes that are chord tones (bar window) | 0.692 (0.567–0.858) | **0.372** |
   | chromatic pitch classes per bar | 0.466 (floor **0.156**; none reads zero) | **0.000** |
   | distinct pitches | 12–25 (mean 18) | **6** |
   | MIDI span | 20–36 st (mean 27) | **9 st** |
   | share of notes in its 3 commonest pitches | 0.26–0.51 | **0.82** |

   85 % of his free bass's semitone-resolving chromatics resolve *upward* — leading-tone behaviour —
   and 26.5 % are the major third of a non-tonic major/dominant slot.
4. **Bach's canons breathe.** This has not been measured with the same rigour as the above and
   **should be, first**: rest density, longest note value, and the distribution of note values per
   voice over the same thirteen movements. Bob's complaint is that ours has none of any of them;
   the corpus number that makes it falsifiable does not exist yet. `canon_metrics.py` is where it
   belongs.

---

## 3 · The arithmetic any solution is bound by

Three constraints, all derived rather than asserted. A proposal that violates one is wrong before it
is coded.

**(a) A constraint on the generator is a constraint on every image, through the map.** The solver
composes ONE line and mints the rest (D008). So any cost term saying *the generator should prefer X*
silently says *and its images should prefer the map of X*. Where the map is a plain small
transposition that is harmless. Where it is a mirror (`canon_contrary`), or the identity at the
octave (`canon_engine`), the preferred candidates become systematically gate-illegal, and the
forward-checking DFS backtracks instead of composing. **Every failed approach in §4 is this fact
arriving from a different direction.** The escape, where one exists, is to put the decision in the
FREE BASS, which is composed last against a fixed pair and is the only voice with the whole texture
in view.

**(b) A strict pair cannot carry a time-varying accidental.** Voice `v` sounds generator time
`u − d_v` at real time `u`. Two image voices therefore agree on an alteration schedule `A` at every
instant **iff `A(u) = A(u − Δ)` for the lag difference `Δ`** — iff `A` is periodic in the lag, i.e.
a fixed colour, not a journey. This is why the pair reads 0.000 chromatic pitch classes per bar and
why §11.3's `key_plan: journey` died at the seam. It is a consequence of the f = 1.00 lock, not of
canon: Bach's imperfect-interval locks run f 0.69–0.93 and Goldberg 27 is a bare 2-voice canon that
modulates to D. **Whether the lock may give is an open operator ruling** (§11.3) and is the one
change that would lift this constraint.

**(c) At the octave or unison the pair is ONE pitch-class set**, so it cannot dodge any degree at
all: whatever the lead sounds, the image sounds the same classes a lag later, and under a plan
periodic in the lag, under the same chord. Anything that asks such a pair to prefer or avoid
particular degrees is self-defeating. `canon_engine` (octave) and any unison canon are in this
class; `canon_contrary` (mirror) is a milder version of the same.

---

## 4 · What was tried, and how each one failed

All measured on `canon_third_accompanied` / `canon_engine` / `canon_contrary` /
`canon_fifth_accompanied` at C, seed 1000. **Do not re-propose these.**

| # | Approach | Result |
|---|---|---|
| 1 | **On-beat chord-tone cost over all image voices** (prefer the slot's chord) | `canon_contrary` 79 s → **past 15 min**. Constraint (a): asking a mirror image to state the same triad as its model asks the map to preserve the triad, which an inversion does for one degree of three. |
| 2 | Same, narrowed to the **lead voice only** | Fixed the contrary canon; `canon_engine` (octave) still went from **37 nodes to past the whole node budget** on an 8-bar body. Constraint (c). |
| 3 | Same, gated to **canons with a free voice and no octave collapse** | Composes. This is the only version that survived, and it is a preference on two genres out of eight. |
| 4 | **Forbidding the pair the natural form of a degree the bass will raise** (a veto, to stop the false relation) | `canon_engine` 26 s → **past 800 s**. Constraint (c) again — a one-pitch-class-set pair cannot dodge a degree. |
| 5 | Same as a **cost** heavy enough to matter (w = 10, above every other term combined) | `canon_fifth_accompanied` 28 s → **past 800 s**. Same cause; making it soft does not help when the ordering is anti-correlated with legality. |
| 6 | **Fortspinnung: re-state the previous span's cell at a new pitch level**, drawn on a third of spans | At weight 0.5 `canon_contrary` 79 s → **past 8 min**; costs `canon_third_accompanied` nothing and buys it one recurring shape. Constraint (a): re-stating a cell makes the image re-state it, and under a mirror a repeated shape against its own inversion is systematically illegal. |
| 7 | Drawing that flag **on the span schedule's existing RNG stream** | Shifted every family and length draw after it, silently re-tiling every canon: a 12-bar octave solve went **68 nodes → past the budget**, and the operator's effect became indistinguishable from a different body. Any new draw needs its own stream. |
| 8 | **`leading_tone_bonus` on the bass solve** at −40, to reach the applied dominant's raised third | **Byte-identical output.** The note lay outside the bass's pitch range. A reward is worth nothing outside the range that admits the note it rewards. |
| 9 | Using **`theory.grid_harmony.chord_degrees_in_frame`** as the chord-tone target | No effect. That reader also admits a degree a semitone *below* a chord tone (so the emission layer can raise it), which makes degree 7 a "chord tone" of a plain tonic and admits **four of the seven degrees** — the bass could sound most of the scale for free. |
| 10 | **Memoising the grid slot lookup** on the `HarmonicGrid` (`lru_cache`) | Slower than the linear scan it replaced: hashing a frozen dataclass of slots of frozensets costs more than walking 16 slots. |

**Two things did work**, and are recorded so the next attempt can start from them rather than
rediscover them:

- **The free bass was pitch-caged.** Its solve took `pl_low = min(figure targets) − 2`,
  `pl_high = max(…) + 2` — a *hard* pitch bound derived from a *soft* pull, so the free voice could
  never go anywhere the motivic statement did not already go. That, not the harmonic plan, is Bob's
  *"the bass is a pump"*. Replacing the collar with the bass's own compass-clamped range took it
  from 6 distinct pitches / 9 semitones to 12 / 18. `canon_bass.solve_free_bass`.
- **The false relation belongs to the bass.** It is composed LAST against a fixed pair, so it alone
  can see the whole texture; declining a raise the pair is contradicting at that instant prevents
  the fault exactly, constrains nothing, perturbs no search — and costs only an accidental the bass
  does not get to spell (chromatic content halved, 0.143 → 0.071, and zero sounded false relations).
  This is constraint (a)'s escape hatch and is likely the shape of any future fix.

---

## 5 · The open problem, stated

**Make the canon breathe.** Concretely, and in the order the evidence supports:

1. **Measure Bach's canons for rest density, longest note value and note-value distribution** per
   voice, over the thirteen movements §2 names. Bob's verdict is qualitative; this makes it a band.
   Add it to `canon_metrics.py`. *Do this first — nothing below should be designed without it.*
2. **The subject is the lever, not the canon.** The cell vocabulary is slices of the drawn subject
   (`canon_vocab.cell_vocabulary`), so it carries a rest or a long note only if the subject does.
   The subject generator is the `sg` composer (`docs/Tier3_Design/sg_engaging_subjects_solution.md`,
   sessions 1–3 landed). The question to answer is whether a canon-admissible subject can be
   *composed* with rests and long values, and what that costs the derivation invariant and the draw
   (`canon_admit.refusal`). §11.5 already tried and measured a surface knob — `max_fast_run`, a cap
   on consecutive fast notes — **and recorded it as insufficient**: it can break a fast run with a
   longer note but cannot introduce silence.
3. **The free bass's remaining register.** Even un-caged it reads 18 semitones against Bach's 20–36.
   What holds it now is the spacing cost keeping it 7–14 DIATONIC STEPS (one to two octaves, not
   semitones) under a pair that is itself compressed into ~14 semitones by the register arch
   (`_DUX_ARCH_SPAN` = 7, `w_arch`) that §11.2 added to stop a shrill-follower drift. **Widening that
   arch is the knob §11.7 forbids** — it re-opens a fault the operator has already heard — so this is
   a texture/register-budget ruling, not a tuning job. *(SUPERSEDED 2026-09-05: the spacing cost is
   not what holds it. The register facts were re-scoped to the ADJACENT neighbour — `canon_engine.md`
   §11.10, `canon_breathing_solution.md` Stop 4 — and the span moved by 0–2 semitones. What holds the
   line is the `figure_target` at 5.0 per step and the octave-nearest seat `canon_bass_plan._root_pos`
   gives it. The conclusion survives — a register ruling, not a tuning job — the mechanism does not.)*
4. **A shared harmonic plan is still owed**, and §11.9 documents why (three degenerate surrogates,
   one of which holds a single chord for thirteen of sixteen bars and throws away the planner's own
   `tonicises` flag). But it is worth less than (1) and (2): the previous attempt built one, moved
   the pair's agreement with it from 0.396 to 0.571 and the bass's chromatic content from zero to
   non-zero, and **Bob's verdict did not change**, because none of it addresses the continuity.

## 6 · Standing constraints on any attempt

- `way_of_working.md` governs. Predict on paper, ONE confirming compose, and **a surprising result
  is a full stop** — the attempt this brief comes from ran five successive narrowings of one cost
  term, each because another genre stopped composing, which is precisely the whack-a-mole the method
  exists to prevent.
- E010: a piece the checker reports any error on is not fit for audition. All eight canon genres
  currently compose 0-error at C/1000; keep it that way.
- E008: no comparison with past output as acceptance. The corpus bands in `canon_measure.py` are the
  reference, and then the operator's ear.
- The derivation invariant (`canon_invariant.derivation_breaches`) is asserted on every compose and
  is not negotiable: image voices are minted from the generator, never edited.
- Do not re-propose anything in §4, `canon_engine.md` §12's rulings, or
  `sg_engaging_subjects_solution.md` §10.
