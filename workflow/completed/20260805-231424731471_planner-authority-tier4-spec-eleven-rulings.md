## 2026-08-05 (23:14) — planner_authority Tier4 spec + eleven rulings

planner_authority Tier4 spec landed @86ae970c: docs/Tier4_Specs/planner_authority_specs.md,
3,785 lines, turning the design's architecture into a contract precise enough to transcribe.

Eleven operator rulings folded in the same commit:
- D017 governs interior cadences -- permitted, "only tiny ones"; only the FINAL moves to the close engine.
- The lead marginal is 0.6056/0.2673/0.1360 AND must not be set in stone: a population reference for
  the distribution test, never a per-piece target. The code constant carries no provenance comment,
  so its population is now recorded as unknown.
- definitions.md S2/S3 lose the spurious *4 on bar_length. A tree-wide sweep found ONLY those two
  lines -- I had estimated an unknown blast radius and was wrong.
- compose_pipeline.md's seed-XOR derivation deleted (no such constant, nothing uses XOR).
- renderer.md's render_cadence signature fixed; cadence_renderer.py recorded as a facade.
- SEED_FORM_EXORDIUM_SALT split out of SEED_FORM_TIER2_SALT. Two axes sharing a salt draw the
  identical sequence WITHIN one piece -- the collision that can be heard. Provably inert: both
  consumers sit behind flags frozen False, so no stream is consumed and no output can move.
- The eight unconverted models get a MINED per-genre bar-count draw by inverse-CDF, replacing the
  authored GENRE_BARS_RANGE. A better INPUT, not the conversion; _LENGTH_DEBT_MODELS stays.

REJECTED, with the reasoning recorded so it is not re-proposed: a hash-based stream derivation and a
whole-tree re-roll. Cross-piece salt aliasing is real but harmless -- a collision needs
seed1+salt1 == seed2+salt2, so equal salts mean the same piece, and every possible collision is
therefore between two DIFFERENT axes in two DIFFERENT pieces, which nothing can hear. Primality is
the wrong tool: aliasing is equality of sums, not a shared factor (primality defeats MODULUS
resonance -- see PEER_RHYTHM_CYCLE_BARS -- and does nothing here).

planner_authority.md S8's "steps 1-3 can begin now" amended: only step 1 is start-today. Steps 2, 3
and 4 each wait on a mining run (none blocked on evidence -- the corpus holds it all, only on the
run); step 5 waits on the lead_class autocorrelation, which does not exist.

No compose and no audition: the spec is the deliverable and the single code change consumes no
stream. Gate: brief_resolver_test + seed_variance_test + import_root_test green (51), lawcheck clean
on the three changed .py files, validate.py green.

Method worth keeping: a 12-agent survey for exact file:line facts, then the draft, then a 7-lens
adversarial audit with per-finding refutation -- 144 claims, 26 confirmed, 118 refuted, all 26
applied. Two of the confirmed were places the spec's own specified code violated its own new law
(a density-to-count crossing needing the sanctioned-crossing comment, and a local named `total`
tripping the fraction-of-a-total rule).
