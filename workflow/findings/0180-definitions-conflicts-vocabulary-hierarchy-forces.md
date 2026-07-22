---
id: 0180
slug: definitions-conflicts-vocabulary-hierarchy-forces
severity: medium
disposition: implemented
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

## Resolution

Reconciled by making `vocabulary.md` the sole authority for **terms** and scoping
`definitions.md` to **encoding conventions + permitted values**, without getting ahead
of the not-yet-landed code renames (`forces→instrumentation`, `ensemble→consort`,
atomic-`section`→`span`). Docs-only, byte-neutral (no code, YAML, or generated output
touched).

- **Preamble.** `definitions.md`'s blanket "this file wins over any contradiction" is
  scoped to encoding/value conflicts; a new paragraph defers all *term* authority to
  `vocabulary.md`, states the meanings/encodings split, and points the pitch-span terms
  (compass/ambitus/tessitura/register) to `vocabulary.md` §6 (definitions.md never
  defined them — finding item 3 was moot, now made explicit).
- **§17 Piece Decomposition.** Now opens with a pointer to `vocabulary.md` §1 as the
  canonical hierarchy of terms; the old table is replaced by (a) the 1-based encoding
  convention and (b) an explicit "current code planning structure, names mid-migration"
  paragraph that flags the Region/atomic-`section` names as colliding with
  `vocabulary.md` and pending the `span` ratification (rename.md §B). The
  motivic-continuity rule is retained but labelled a design constraint, not owned here.
- **`Forces` table.** Kept code-accurate (`keyboard`/`strings`/`ensemble`) with a term
  deferral header pointing to `vocabulary.md` §5 (consort/instrumentation) and noting the
  values persist only until the rename.md A1/A2 sweep lands.
- **Voice Generation Concepts.** Added a `treatment → transform` deferral note
  (`vocabulary.md` §7 / A002 pending), and clarified that "Section Labels" A/B label
  `vocabulary.md`-Sections (rhetorical divisions), which is already consistent.
- **`vocabulary.md`.** Its forward-reference updated from "pending reconciliation" to
  record that `definitions.md` now defers (doc drift fixed in the same commit).

The `section→span` sweep (rename.md §B) was subsequently **ratified and landed** in this
same branch ([[0184-rename-atomic-section-to-span]]): `definitions.md` §17's
"pending ratification" note is now a settled statement that the atomic tile is a **span**,
`vocabulary.md` §8 records the reserved-word split, and `laws.md` R016 uses "span".

**Update (2026-07-22):** the `ensemble→consort` and `forces→instrumentation` renames
subsequently **landed** in this same branch (findings [[0181-rename-ensemble-to-consort]]
and [[0182-rename-forces-to-instrumentation]], plus
[[0183-rename-ambitus-to-compass-instrument-sites]]). So the `definitions.md` Forces
deferral-note stopgap was replaced by a real **`Instrumentation & Consort`** value-encoding
section aligned to `vocabulary.md` §5, and `vocabulary.md` §5/§6 were flipped from
`[fixing]` to `[canonical]`. Tier 1 now names the canonical terms throughout with no
pending-rename caveats.
