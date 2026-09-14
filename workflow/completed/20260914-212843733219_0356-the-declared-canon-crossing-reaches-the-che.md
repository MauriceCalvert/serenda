## 2026-09-14 (21:28) — #0356 the declared canon crossing reaches the checker, pair-scoped; #0363 re-rooted

Two findings, both starting from the same discipline: verify a finding's root and its numbers
against the code BEFORE building on it.

#0363 -- the stated root is FALSE, and the finding is rewritten in place rather than re-filed.
It claimed a canon draws its subject from the DCP library, admitted on double-counterpoint
invertibility, and so sees ~3.5% of the population that would serve a canon. Three errors:

1. No `canon_engine` genre reads the library at all. All seven declare `intricacy: solo`, and
   `subject_source_dcp.generate` short-circuits on exactly that -- the subject is COMPOSED on
   demand (gesture-first product A, canon rhythm mine). Invertibility is not the entry ticket
   because there is no gate at that door.
2. The quotation it rested on -- "read ONLY the subject line" -- is the docstring of the SOLO
   wrapper `_pair_from_subject`. It says the canon never takes a library pair, not that it
   discards one. A label read as data.
3. Its measured table is the ONE-bar invention frame `4-4_1bar_bar_2v`. Every canon declares
   `subject_length_bars: 2`, so `frame_dirname` names `4-4_2bar_bar_2v` (398,762 / 262,875 /
   1,082 self-stretto / 11,071 mirror / 161 prizes / 500 listed).

The only genre reading the library is the legacy `canon.yaml` (no `intricacy`, so `ordinary`),
which is non-inverting -- so "inverting presets see 3.5%" describes no genre that exists.

What SURVIVED is the paragraph about the DELAY, and it is sharper than filed: `canon_admit.refusal`
mints each image over `span=subject.total` and `image_time` applies `m.delay`, so at every shipped
preset (delay 2 against a 2-bar subject) the two images occupy [0,2) and [2,4) and never overlap.
Four of the six `PAIR_GATE_HARD_KINDS` need simultaneity and cannot fire; the two that can are
per-voice (`range`, already guaranteed by `image_seatable`; `literal_repeat`). So the draw's only
canon-specific musical gate is VACUOUS by construction, and when a per-voice fault does fire it is
mislabelled "images clash". #0363 is now medium, scope `canon.canon_admit`, slug
`canon-admit-clash-test-is-vacuous`, with the falsification recorded in full so it is not re-raised.
Its fix is NOT settled -- it needs a corpus measurement and an operator ruling -- so nothing was
built from it.

#0356 -- IMPLEMENTED. `crossing_exempt: true` was read once at load, licensing the shared-body
seating, and died there; every crossing it caused read as unplanned. Its numbers were also stale
(filed at 55af8e76, before #0355's seat fix moved the register): 24 warnings / 6 crossings / 1 unison
do not reproduce -- the current tip reads 10 / 4 / 0, and `canon_fifth_accompanied` reads 3 with NO
crossing. Corrected in the finding; the wiring gap itself was confirmed static.

The fix carries the declaration to the checker and scopes the exemption to PAIRS, not just a region:
`CanonSpec.crossing_exempt` (one source, read by the load refusal too); `canon_map.image_pairs` /
`planned_crossing_pairs` beside `pair_crossing_class`; `PlanSpans` -> `FormalPlan` ->
`driver_spans._plan_spans`, which stamps the body (figuration) spans; `PieceSpan.exempt_pairs` and a
pair-aware `exempt(t, va, vb)`. `None` exempts every pair, so the imitative ENTRY span keeps its
meaning and every non-canon genre is unchanged by construction.

Two scoping answers, both from the canon's own derivation invariant rather than taste: the region is
the BODY (the appended close is composed, not derived, so a crossing there is genuinely unplanned),
and the pairs are the IMAGES only (the free bass is harmonised against the pair).

Verified by prediction then ONE confirming compose: `canon_third_accompanied` C/1000 went 10 -> 6
warnings, the 4 crossings gone, 0 errors, and 10 bars / 186 notes UNCHANGED -- a checker fix must not
move a note. The two `parallel_perfect` against the free bass survive, which is the pair scoping
working on a real piece. Controls unchanged: `canon_fifth_accompanied` 3/205,
`canon_contrary_accompanied` 3/192, `prelude_arch` 4 with no crossing. 135 targeted tests pass,
lawcheck clean, two falsifying fixtures added.

No Bob read: the piece is byte-identical, so there is nothing new to hear. Recorded rather than
skipped silently.

Two hard stops fired and both were real, not noise: the repro's counts (stale seat) and
`canon_fifth_accompanied`'s crossings having vanished entirely. M008 fired once too -- `domain_canon`
is at its cap, so the helper moved to `canon_map` instead of being shaved.
