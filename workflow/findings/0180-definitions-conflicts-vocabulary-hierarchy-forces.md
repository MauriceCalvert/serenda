---
id: 0180
slug: definitions-conflicts-vocabulary-hierarchy-forces
severity: medium
disposition: open
scope: docs/Tier1_Normative
rules: [A007]
blocked_by: []
---

# definitions.md contradicts the new vocabulary.md within Tier 1 (hierarchy + Forces)

Adding the canonical terminology file `docs/Tier1_Normative/vocabulary.md` (this
branch) leaves **two Tier-1 normative documents disagreeing about the same terms**,
each asserting authority. Doc drift is a defect (CLAUDE.md); a self-contradicting
normative tier is worse — a reader cannot tell which is correct. A007: terminology
must have ONE source of truth.

## Repro

Read both, side by side:

- **Hierarchy.** `definitions.md` §17 "Piece Decomposition" gives
  Piece → **Region** → **Section** (the *atomic* tile, typed `entry`/`episode`/
  `cadence`, one key, tiling the piece) → Bar → Beat → Note. `vocabulary.md` §1 gives
  Piece → **Section** (a *rhetorical division*) → **Phase** → **Device** → Bar → Note,
  with Voice and Beat as non-containers. "Section" means **different levels** in the two
  files; "Region" and "Phase"/"Device" exist in only one each.
- **Forces / scoring.** `definitions.md` "Forces" table lists values
  `keyboard`/`strings`/`ensemble`; `vocabulary.md` §5 replaces this with
  **consort** (group + mix) and **instrumentation** (mix-free voice→instrument), and
  §6 fixes the pitch-span terms (compass/ambitus/tessitura/register). `ensemble` is a
  *retired term* per vocabulary §8 but a live value in definitions.

Secondary drift to audit in the same pass: definitions.md Part II "Section Labels",
"Textures", "Passage Function" and the `Voice Generation Concepts` block all lean on
the OLD atomic-section meaning.

## Fix direction (not built)

`vocabulary.md` is the authority for **terms**; `definitions.md` keeps **numeric /
encoding conventions** and permitted **values**. Reconcile so Tier 1 never ships a
contradiction:

1. Replace `definitions.md` §17's hierarchy with a pointer to `vocabulary.md` §1 (keep
   only any value-level content that is genuinely encoding, e.g. 1-based bar numbering,
   which already lives elsewhere).
2. Replace the `Forces` vocabulary table with `Consort` / `Instrumentation` aligned to
   `vocabulary.md` §5 (this rides the `forces→instrumentation`, `ensemble→consort`
   renames in `d:\downloads\rename.md` / finding for those sweeps).
3. Align the pitch-span value definitions to §6 (compass = instrument, ambitus = line's
   realised span, tessitura = target band, register = qualitative).
4. Audit the Part II blocks above for the old section meaning.

Land in the same branch as `vocabulary.md` (`s/vocab-definitions`) so Tier 1 is never
self-contradictory in an integrated state. Relates to the vocabulary-normalisation
thread and the engine-unification design (`prelude-unification-design-diagnosis`).
