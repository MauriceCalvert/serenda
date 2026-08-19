## 2026-08-19 (18:03) — Seed picks the metre; render stack metre-completed

Made the composing METRE seed-drawn, universally (operator ruling 2026-08-19).

MECHANISM (brief_resolver_metre.resolve_metre, one salted draw before tempo, A005): the seed
picks from the genre's figure-pool metres INTERSECTED with the metres the corpus profiled a
two-voice peer rhythm for. A genre with no figure pool keeps its declared metre, so dances /
invention are unchanged (a minuet stays 3/4). Palettes: prelude {2/4,3/4,4/4};
prelude_arch {2/2,3/4,3/8,4/4,6/8,9/8}. 8/4 is attested by one Adagio-sourced cell but sits
below the peer-rhythm profiling floor (35 bars), so it drops on CORPUS grounds, not by hand
(L021 forbids fabricating its rhythm).

RENDER STACK metre-completed for the drawn metres, since it was 4/4-centric:
- cadence templates (cadenza_finale/piana/grande/composta) authored for 2/4, 2/2, 9/8; the
  4-2-7-1 clausula keeps degree 2 over the dominant so the auto 4-3 suspension prepares a
  consonant 6th, never a strong-beat 7th; validated (sums, split-in-VALID_DURATIONS).
- CADENCE_BROADENING_DURATIONS += 9/8 (the held final tonic = one bar).
- rhythm_split._NOTE_SPANS and beam_units (_PRIMARY_STARTS/_SECONDARY_STEP) given the 3/8 row.

VERIFY: 210+ seeds compose across all metres both genres; new-metre pieces show only the known
chord_not_stated / unrooted_arrival faults (the VM instrument), NO strong-beat dissonance. 12
new falsifiable tests (reject fixtures for the peer-rhythm gate, the dance no-op, the table
refusal) + 166 existing tests green. Lawcheck clean.

AUDITIONS delivered to d:/downloads/serenda: prelude 2/4/3/4/4/4 (seeds 1000/1002/1007),
prelude_arch 3/8/6/8/9/8 (1004/1007/1012), C major, harpsichord/Werckmeister-III. Awaiting the
operator's ear.

DISCOVERED, pre-existing + out of scope: seeds 1154/1169 fail 'no spun span in this plan' at
ANY metre -- reproduces on main (a3a6b5d6) at 4/4 -- a rare device_schedule short-piece tiling
edge (~1% of seeds) where the trade span is dropped. Not caused by this change; not fixed here.
