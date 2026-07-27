## 2026-07-27 (18:52) — Requantisation spec + provenance findings

Approved the requantisation design and landed the spec, the queue entry and three
findings. No code yet -- this is the handoff artefact for the implementation session.

FINDING: the upstream quantiser (BarokV4/source/utility/quantise.py) has a binary-only
duration vocabulary. Measured on bach.db: 217,713 notes (5.68%) are dotted and 100% of
them are distorted -- the stored Duration column contains ZERO dotted values, only the
binary ladder. 5.83% of onsets are triple-subdivision and cannot land on the binary
lattice at all. Its predecessor quantiseV1.py HAD dotted and triplet tables; they were
deleted, leaving the comment "Careful of rounding from fractions".

The old approach (BFS reachable-sum lattice + nearest-neighbour argmin) cannot work for
mixed subdivisions: float-keyed dedup on values with no exact float (1/3) pollutes the
lattice, triplets densify it combinatorially, and once dense the binary-vs-triple choice
flip-flops arbitrarily. But rawOffset is an exact rational for ~96% of notes (median
residual 0.000e+00), so there is no timing noise to see through: the operation is
RECOGNITION (Fraction.limit_denominator), not snapping. That is why it is now tractable.

Corpus provenance is heterogeneous per contributor, not per corpus -- classicalarchives
is crowd-sourced. all.db is 96.3% exact; baroque is the DIRTIER half (94.0% vs 97.2%).
Full scans: bach_clean 99.88%, rameau 99.90%, handel 98.46%, bach 97.72%, scarlatti
58.11%. Per-piece exactness is sharply bimodal for bach (97.6% in the extreme bins).

In bach, provenance also predicts voice tangling (r=-0.350): clean pieces have 0.5%
median same-track overlap, dirty ones 38.5%. One flag catches both defects. The same
hypothesis was REFUTED for scarlatti (r=-0.077; its clean pieces are just as tangled at
32.7%), so its parking stands for the original reason and cleaning timing will not
unlock it.

Verified by a 7-agent sweep, both load-bearing answers adversarially confirmed:
- requantise belongs INSIDE Phase 6, between midi_populate and rebar. It must follow
  midi_populate (tTimeSignature does not exist in usable form before it) and precede
  rebar (bar is derived purely from Offset). p5_dedup quantiseError must deliberately
  stay upstream -- moving requantise ahead of it would silently change WHICH 882 pieces
  the corpus contains.
- src/ is NOT importable from gestures/tools/bach_clean today; no packaging mechanism
  exists anywhere in the tree. Four path changes needed, incl. gestures/pytest.ini.
- blast radius is total within the decoration stack, zero outside it. analysis/features,
  form, run and device read WORKSET DBs, none of which name bach_clean.db, so they are
  unaffected as long as bach.db itself is never requantised.
- the constant sweep is far smaller than it looked: ONE unambiguous hoist
  (thematic_transform.py:22), 72 module-policy sites that must stay local.

Filed #0193 (cadence_build orders by rawOffset while comparing quantised Offset -- the
defect 3f7fed9 fixed in cells/theme, one file short; BLOCKS the project), #0194
(tNote.beat never recomputed, goes stale), #0195 (four disagreeing duration
vocabularies; music_math.md still names andante as canonical).

Operator decision: whole-piece granularity for v1 -- a piece is requantised entirely or
marked unquantisable, no mixed state.
