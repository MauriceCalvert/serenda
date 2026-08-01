---
id: 134
slug: dance-overlay-not-wired
severity: medium
scope: data/genres/{allemande,courante,sarabande,gavotte,bourree,rigaudon}.yaml, src/brief, data/dances
rules: []
blocked_by: []
disposition: open
---

# Dance occasions compose the plain periodic gait — the metric-rhythmic overlay is not wired

genre_taxonomy.md Phase 3 ships the dance members as **occasions** over the
periodic Form (allemande, courante, sarabande, gavotte, bourrée, rigaudon; more
to come — passepied 3/8, loure 6/4, hornpipe 3/2, gigue as imitative). They
compose fault-clean, but as the *generic* periodic gait in the dance's metre and
tempo — **without** the characteristic dance overlay that gives each its identity:
the sarabande's weighted second beat (F0084), the gavotte's half-bar upbeat
(F0083), the bourrée's quarter upbeat, the courante's cadential hemiola, etc.

The overlay is fully specified in
[dance_idiom_model.md](../../docs/Tier3_Design/dance_idiom_model.md) (a
`data/dances/<dance>.dance.yaml` base layer overlaid below the genre file, with a
`dance:` reference and findings F0083–F0086) but the SPEC was merged without a
BUILD (memory: dance-idiom-model-design). Until it lands, a sarabande and a
gavotte differ only in metre/tempo, not in gait character.

## Repro

`python tools/compose.py --genre sarabande --home-key Am --seed 42` and
`--genre gavotte --home-key C --seed 42`: both render a plain periodic gait; the
sarabande has no beat-2 stress, the gavotte no half-bar upbeat.

## Fix

Build the overlay per dance_idiom_model.md (F0086's byte-identity-when-no-dance
guard first, per the dance build order), then reference `dance: <name>` from each
dance occasion's preset. The Phase-3 presets are the thin instantiations the spec
anticipates (§2), ready to gain the `dance:` line.

## Skipped 2026-07-19 (overnight run) -- the spec predates the standing 2-voice rule; needs a re-scope decision

Skipped: needs an operator SCOPE decision I cannot make unattended. The overlay is fully specified
in `dance_idiom_model.md`, but that spec predates and is written against the 4-voice arioso dance
SURFACE -- and the STANDING rule (operator 2026-07-17) is that everything we compose is STRICTLY
2-voice (soprano+bass periodic gait); the gavotte/bourree/sarabande are explicitly the 2-voice
PERIODIC GAIT, not the 4-voice arioso surface, and memory records that 4-voice arioso surface as the
ROOT of a 3-session whack-a-mole. The metric-rhythmic overlay itself (sarabande beat-2 weight, gavotte
half-bar upbeat, bourree quarter upbeat, courante hemiola) is conceptually orthogonal to voice count
-- it decides WHERE the accents/upbeats fall -- so it CAN in principle be reconciled to the 2-voice
gait. But doing so is a genuine re-design of the spec's overlay mechanics onto the 2-voice surface,
which is precisely the operator scope decision the batch order flags ("re-scope the overlay to 2-voice
before building; if it cannot be reconciled without an operator scope decision, SKIP + diagnose").
Building the 4-voice-shaped overlay as-specced would reintroduce the whack-a-mole; re-scoping it to
2-voice is a design commitment only the operator should make. Left open pending that scope ruling; the
Phase-3 presets already compose fault-clean as the plain 2-voice periodic gait in each dance's
metre/tempo (no character overlay).

## OPERATOR RULING 2026-08-01 -- GREENLIT to build

The operator has approved building this. It changes notes, so it is auditioned AFTER landing,
not before: build it canonically, verify against the checker (Bob's correctness floor), commit,
and flag it for the ear.

For this one the build starts with the RE-SCOPE the finding names: the overlay spec
predates the standing 2-voice rule, so the metric-rhythmic accents (sarabande beat-2
weight, gavotte half-bar upbeat, bourree quarter upbeat, courante hemiola) are
reconciled onto the 2-voice periodic gait FIRST. Do not build the 4-voice arioso
surface the spec is written against -- memory records that as the root of a
three-session whack-a-mole.

## 2026-08-01 -- the RE-SCOPE, decided; and the spec this finding points at is GONE from the tree

The operator's ruling makes the re-scope step one. It is done, and it turned up a blocker
the ruling could not have known about.

### The spec is not in the tree

`docs/Tier3_Design/dance_idiom_model.md` was pruned at **`6d27e2b8`** ("chore(repo): prune
legacy root/design docs") along with the rest of the retired Tier-2/Tier-3 design notes.
Recover it with `git show 6d27e2b8^:docs/Tier3_Design/dance_idiom_model.md` (612 lines); do
not restore it to the tree, it was pruned deliberately.

Five live documents still linked to it -- `genre_taxonomy.md` three times, and the
`sarabande` / `hornpipe` / `loure` / `sicilienne` genre files -- so the governing taxonomy
pointed readers at a file that does not exist. Fixed in the same commit as this note: they
point here now, and `genre_taxonomy.md` records where the note went.

### The re-scope: the overlay is ALREADY voice-count-neutral, except in one place

The 2026-07-19 skip note feared the spec was "written against the 4-voice arioso dance
SURFACE". Reading it against the code, that is true of its ILLUSTRATIONS and false of its
MECHANICS. The overlay is four facets, and three of them never touch voicing:

| facet | what it decides | 2-voice? |
|---|---|---|
| `metre` | the bar | already first-class everywhere |
| `beat_unit` + `beat_tempo` | the FELT beat -> crotchet BPM | a tempo conversion; no voices |
| `upbeat_beats` | the anacrusis | a bar layout; no voices |
| `rhythm_profile` | a RANKING BIAS over computed cells | re-weights a partition ranking |

`rhythm_profile` is explicitly "generative bias, never a literal cell list" (D005, the #0073
"COMPUTE rhythm, don't predefine" ruling). The gait renderer already computes its cells from
`enumerate_rhythm_patterns` and RANKS them; `subdivision` / `density` / `accent` re-weight
that ranking and resize the count band. A ranking bias has no opinion about how many voices
consume the cell. **So the overlay reconciles to the 2-voice periodic gait without redesign,
and building it does NOT reintroduce the 4-voice arioso surface.**

### The one place it does not, and the lever to use instead

`rhythm_profile.accent` -- the sarabande's beat-2 weight, the discriminator this finding
leads with. The spec's own field table says it is consumed by "nothing --
`is_strong_beat_onset` hardcodes 1&3", and the obvious build is to make that function read
the dance's accent list.

**That is the wrong lever and must not be built.** `is_strong_beat_onset` is the
METRIC-CONSONANCE authority: R015's unprepared-strong-beat-dissonance rule, the figure's
strong-beat snap, the spun support's beat placement, the rhythm budget's metric fit and the
piece checker all key off it. Making it dance-dependent would make the DISSONANCE RULE
dance-dependent -- a sarabande and a minuet would disagree about what a strong beat is, and
every guard downstream would shift under them. That is the coupled-space trap way_of_working
exists to refuse, and its blast radius is the whole checker.

The correct lever is the one the spec already identifies for its three other facets: the
**rhythm RANKING**. A sarabande's beat-2 weight is realised as an AGOGIC accent -- a longer
note landing on beat 2 -- and `rhythm_budget._metric_fit` already scores "total duration
landing on strong beats" as the primary preference among equal-count partitions. Give that
scorer the dance's accented beats alongside the metric ones and the gait's melody starts
putting its long notes there, in the dance's own vocabulary, with no change to what a strong
beat MEANS. Voice-count-neutral, D005-clean (a re-weighting, never a cell), and it cannot
move the dissonance rule because it does not touch it.

### The build order that follows

1. `data/dances/<name>.dance.yaml` for the six occasions; the resolver loads it as a base
   layer UNDER the genre file (`dance ⊂ genre ⊂ brief`, the monotonic overlay the resolver
   already runs, extended by one layer). F0086's byte-identity-when-no-dance guard first.
2. `accent` into `_metric_fit`'s preference, threaded from the brief to the gait renderer.
   The falsifier F0084 asks for: a sarabande whose long notes do NOT fall on beat 2 must
   fail the check.
3. `upbeat_beats` -> `anacrusis`. F0083 is a live blocker, not just unwired:
   `brief_resolver_journey._resolve_anacrusis` asserts `anacrusis <= beat_unit`, which
   REJECTS the gavotte's half-bar upbeat -- the very discriminator between gavotte and
   bourrée. Relax to `0 <= anacrusis < bar_length(metre)`, then wire it into the periodic
   model's first phrase bar (today it reaches nothing downstream, so a gavotte emits no
   upbeat at all).
4. `beat_unit`/`beat_tempo` -> the tempo conversion (also #0136's note).

Steps 2 and 3 change notes and are ear-gated as the ruling says. Step 1 is byte-identical by
construction and is what makes the rest testable.

**Disposition stays open**: the re-scope is decided and the lever is chosen, but nothing is
built. What has changed is that the build no longer starts from a missing document, and the
one lever that would have caused a whack-a-mole is ruled out with its blast radius named.
