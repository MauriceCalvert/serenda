---
id: 0350
slug: gesture-stream-prior-art-for-sg-gesture-first
severity: low
disposition: implemented
scope: docs/Tier3_Design/subject_gesture_first, src/analysis/gesture
rules: []
blocked_by: []
---

# The gesture-stream generator's rejection is prior art the SG gesture-first objective must read

Study of `src/analysis/gesture` (operator-requested, 2026-09-03). The gesture-stream
*generator* (finding #0118 D3, `GestureStreamModel`) was ear-rejected 2026-07-12 ("modern
player improvising Bach") and deleted. The verdict here: it was killed for two **fixable**
defects plus one **scope** limit — and its surviving analysis half already carries the exact
model the live SG gesture-first rethink is standing on. The rejection is a lesson, not a
dead end, and the current objective is at risk of repeating its one real mistake.

## What was actually rejected (and what survives)

Finding #0118 had three deliverables; only D3 was killed.

- **D1 ruler** — `gesture_ruler/regions/features/stats/figures`. A composer-CHARACTER
  floor ("does this land in Bach's neighbourhood", never "is it good"). Alive, exempt from
  the ear-oracle, never a generation objective.
- **D2 mining** — `gesture_mine` + `gesture_grammar_figures` → `data/mined/*/gesture_grammar.yaml`.
  Alive; wired into the banalyser analysis engine.
- **D3 generator** — deployed the grammar into notes. Ear-rejected, then deleted
  (`s/rm-gesture-stream`, 2026-07-12).

So "the gesture package was rejected" is false: its *composer* was.

## Why D3 produced the wrong thing — three causes, precisely

1. **The deterministic port had a bug — the actual killer (#0157).** The proven prototype
   (`prove_v2/v3`; `src/corpus/research/` was deleted on 2026-09-15, so read them with
   `git show 0d63d788:src/corpus/research/prove_v2.py`) used SOFT weighting (x3 / x0.3, never dropping) + full-distribution
   sampling. The A005 port turned DIRECTION into a HARD filter: it dropped opposite-direction
   figures and ranked the *tiny* `scale_up`/`skip_up` figures (~0.04 weight) FIRST regardless
   of count, then cycled only the top-3. So Bach and Telemann both opened on the same
   0.04-weight figure and stayed on shared scalars — and the figures that distinguish them
   (Bach's dominant `repeat`, the run/sustain split) were exactly what the bias overrode.
   Measured result: 19 of 30 melody bars byte-identical between the two composers. The fix
   was *specified* (soft multiply-never-drop weighting + a largest-remainder / low-discrepancy
   proportional schedule keyed on bar index — A005-safe, no RNG) but never built, because the
   parent was killed first. **The ear rejected a broken deployment of a working method.**

2. **The grammar was contaminated.** Bach was mined from the old `bach.db` (1883 pieces,
   C.P.E./W.F. galant works mixed in) by a naive all-2-voice count — no work-dedup, no genre
   coherence (unlike the banalyser). The input distribution was already smeared toward galant
   before deployment ran.

3. **The scope limit — this one IS "not what was needed."** By design the gesture stream owns
   TEXTURE (contrapuntal density, who-figures-when, bass role, imitation degree) and explicitly
   NOT melodic identity (design §2 boundary). Proven by construction: `prove_v2` generated
   Telemann and Zipoli *byte-identical*, because their difference is melodic material. Even a
   perfect gesture stream delivers only *texture-family* character (contrapuntal vs galant),
   never the melodic LIFE the operator's ear judges. It factored out precisely the thing that
   carries interest.

## Why this bears on the live SG gesture-first work

The D2 mining is not merely surviving — it is load-bearing for the current rethink. Its output
`data/mined/inventions/gesture_grammar.yaml` is the very evidence the SG gesture-first proposal
cites: melody tonal `leap: 306` >> scale ~73; succession `leap -> leap: 213`; rhythm
`run: 382`. The decoupled two-plane model (tonal is leap-dominant, rhythm is run-dominant,
and the two planes are *independent*) is the gesture stream's core representation, and the
SG rethink's "runs are bland; character is in the leap-inflected tail" is a rediscovery of the
same fact at the SUBJECT altitude.

The reusable lesson is #0157's failure mode, because the current objective risks repeating it.
#0157 washed out because a selection rule hard-ranked the *rare* figures first and starved the
character-bearing *majority* (leaps/repeats). The SG rethink already flags that the DCP
step-reward objective is "backwards — it rewards the rarest gesture (the run-tail root)". Same
mistake, one altitude down. #0157's unbuilt fix — soft weighting that never drops a figure,
plus deterministic proportional (largest-remainder) selection over the weighted counts — is
directly the shape a leap-favouring gesture-first objective should take.

## Action (for the SG gesture-first session, not this one)

Fold two items into `docs/Tier3_Design/subject_gesture_first.md` as a "prior art / objective-
weighting" note:

- the decoupled tonal/rhythmic two-plane model + succession bigrams from D2 (already the
  proposal's corpus ground — make the lineage explicit);
- #0157's soft-weighting + proportional-selection lesson as the shape of the objective, so the
  gesture-first weighting does not re-commit the hard-rank-the-rare-figure error.

## What NOT to do

- Do **not** revive D3 (`GestureStreamModel`). Operator ruled it out; a revival would be a
  fresh finding predicated on a clean single-composer grammar, not a resumption of #0118.
- Do **not** turn the D1 ruler into a generation objective — the project's named failure mode,
  and it violates the taste/ear ruling. It is usable only as an A/B provenance sanity check
  (do characterful subjects still land in Bach's neighbourhood), never as a solver score.

## Relation

Consumes the history of #0118 (gesture-stream 2-voice composer, wontfix) and #0157
(deploy washes out character, wontfix). Feeds the live SG gesture-first design
(`subject_gesture_first.md`). Surviving code: `src/analysis/gesture/` (D1 ruler + D2 mining),
archived design `docs/archive/gesture_stream_method.md`.

## Resolution

Verified against the tree on 2026-09-15: both items of the Action already live in the SG design docs. They were
folded in by the SG sessions, not by a session of this finding, so no change was needed here.

- **The two-plane model and its lineage.** `subject_gesture_first.md` cites `gesture_grammar.yaml` as the prior
  and records the #0118 note engine as WONTFIX (§ lines 181-213). `sg_engaging_subjects_solution.md` states
  "Two planes, decoupled" (line 193) and cites `gesture_grammar.yaml` for the leap-to-leap succession (line 150).
- **The #0157 weighting lesson as the objective's shape.** `subject_gesture_first.md` apportions head classes by
  largest remainder, "select across classes, never sample the peak" (lines 278-279, landed `a20aab6d`).
  `sg_engaging_subjects_solution.md` draws the head class by "a soft, proportional schedule ... per #0350's lesson:
  never drop a class, never rank the rare class first" (lines 229-230). It lists "No hard ranking of the rare class
  first" among its refusals (line 475). Both landed at `b3e7b86d`.

No code. Commit pending operator approval.
