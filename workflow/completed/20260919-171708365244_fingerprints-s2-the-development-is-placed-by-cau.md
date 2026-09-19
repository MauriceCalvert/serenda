## 2026-09-19 (17:17) — fingerprints S2: the development is placed by causes, the devices by a ledger

W1 + W2 built together on `s/fingerprints-s2`, off master `b5c6baac`. 79 files, +4270/-1081.
Uncommitted, awaiting approval.

## The settle step first, because two of its findings reverse the prompt

**The far point is NOT refuted as the pile's seat, and S3.2's headline is over-corrected.** The
"2 of 43 piles, against ~3.4 expected" comparison pools two different objects: 27 of the 43 piles
ARE the movement's own EXPOSITION -- a chain of entries one subject-length apart is what an
imitative exposition is, and 27 of the 29 measured works carry one, which this engine already
builds. Against the 16 INTERIOR piles and each station's share of the non-exposition bars the
distribution is FLAT: middle 10 (11.67 expected), return 4 (3.06), far point 2 (1.27). And the
placement law S3.2 was read against is `climax_placement.py`'s, which quotes the deleted
2026-08-04 dossier verbatim: the intensity peak sits at or just after the tonal far point "using
one of three interchangeable devices -- a stretto pile-up of entries, a diminution wave, or a raw
density surge". T2 sees only the first. It could not have confirmed the law and did not refute it.

What the numbers DO establish, and W1/W2 now honour: an interior pile is OPTIONAL (18 of 29 works
have none), station-indifferent, and small (sizes 2:8, 3:2, 4:5, 5:1). So the pile exists only
where the exhibition owes it one, and `draw_pile_size` draws from the INTERIOR series, never the
pooled one (63 % exposition by construction).

**`links_in_ground` is not the link population, twice over.** It is an ONSET-TO-ONSET distance --
one subject-length longer than the episode W1 draws, a 2x error on the duetti -- and the `link`
CLASS is a one-subject-wide window whose six invention values are L = 0.33, 0.33, 0.5, 1.0, 1.5,
2.25 bars, five of them below MIN_EPISODE_BARS. Settled: the positive `gap - subject` series over
the ruled population (n = 30 / 15 / 15).

Also settled: W1's panel count is NEITHER of S0's two keys (3.3 per walk at 45 target bars,
range 2-8); and S4.7 needs no `plan_spine` threading, because `ResolvedBrief.subject_length_bars`
is already on the brief and `build_spans` asserts it against the drawn pair.

## Built

Nine new modules: the development's grammar, walk, tiler, links, cells, stations and placer; the
exhibition ledger; the two invariant sets. Retired: `entry_planner_grid`, `entry_planner_alignment`
and the `align_journey` snap; `DEVELOPMENT_EPISODE_GAP_BARS`, `INVERSION_DEV_PERIOD`,
`STRETTO_DEV_TENSION`, `_SKELETON_CYCLE` and the `gap_idx % 2` lead parity. The imitative journey
is BOUNDED at the draw instead (`journey_bounds` -> `key_planner_arrival_jitter`), so nothing
downstream moves an arrival.

## One spec claim found false at the first compose

W1 S4.2 specified the prelude's `device_schedule_geometry.tile` with the arrivals as required
boundaries. It allocates proportionally, so the ground (mined span 20 against a ~30-bar target)
takes two thirds of the span and the panels compress into the tail; it splits a chunk at every
boundary, so an arrival near a chunk's end leaves a two-bar block; and every block must hold a
statement and its episode. **64 draws of invention C/1000 were rejected, every one for a block
under the minimum.** The prelude's tiler is proportional BECAUSE a prelude derives its journey
from its own walk. `development_tiler` lays out per ARRIVAL SEGMENT instead -- panels at their
mined spans, the ground as the residual -- which is W1's own brief in words.

## Confirmed

- duetto G/1: `L1 Exhibition: [exchange@8, exchange@10, inversion, exchange@12, mirror_stretto@1/4,
  stretto@1/4]` -- six combinations, each ONCE, at their stations. Walk conditioned in 2 attempts.
  12 errors, byte-identical to master's (the close's soprano range, untouched).
- sinfonia C/1000: 0 errors, 0 warnings. invention C/1000 1-bar and 2-bar: 0 errors.
- matrix (invention C/G/Am/Dm x 1000-1002): error-clean **8 of 12 on master, 9 of 12 now**, and
  master's one hard abort (#0472, Am/1000) is gone. One regression: G/1000 0 -> 2, both
  `literal_repeat`.
- 1394 targeted tests green; lawcheck --new-only clean; validate 453; M008 re-measured on every
  touched module (two grandfathered test modules that grew were SPLIT rather than allowed to).
- D018's falsifiable half now exists: five seeds, pairwise different entry grids, every gap-bin
  share inside Bach's per-work envelope.

## The prediction that missed, and the gates that did not pass

**Entry count: predicted 8-13 for the duetto, realised 16 (master 17).** The count is not the win
and the prediction should not have claimed it. What changed is that every entry has a REASON and
the spacing is drawn.

**Chaz found a defect and it is fixed.** The first layout kept only the walk's panels and
prepended a ground per segment, producing `D.sequence.down -> D.sequence.down` and `D.trade ->
D.modulate`, both count ZERO in the mined grammar. Corrected to a contiguous slice of the walk per
segment; the trace now prints `walk=` and `blocks=` apart because only the first is the grammar's.
Re-checked: every walked transition is in the grammar.

**Bob, blind on invention C/1000 (2-bar): NOT FIT.** Three causes, two of them W1's:
1. register fusion -- "no voice in this piece owns a register band"; one partner of an entry is
   transposed and the other is not. NOT W1's: that is W5 / #0466.
2. the episodes do not differ -- the retired skeleton cycle was a clock and deserved to die, but
   the device-driven replacement gives every ground LINK the same preference list. **W1 traded a
   clock for a constant.** Same root as G/1000's `literal_repeat`.
3. literal pastes -- two entries in the same key with the same lead seat identically. W1 puts more
   entries in the home key, so the collision rate rises.

So the ear is NOT asked yet. Owed: 2 and 3 above, #0472, and Bob on the duetto and sinfonia.
