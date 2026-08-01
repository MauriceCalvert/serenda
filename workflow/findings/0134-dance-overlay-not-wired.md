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
