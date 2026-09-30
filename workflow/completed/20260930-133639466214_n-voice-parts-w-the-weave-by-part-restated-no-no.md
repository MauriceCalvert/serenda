## 2026-09-30 (13:36) — N-voice parts W: the weave by part, restated (no note moved)

N-voice parts core, stage W: the weave by part, restated. No note moved.

**What changed.** The woven path (the sinfonia) reads its parts from the formation, never from a voice index:
one resolver, `weave/weave_parts.py` (`WeaveParts(order, first, foundation)`, `weave_parts(scoring)` over
`imitative_parts.vertical_order`), carried as the required `WeaveComplex.parts`. The stretto's parts by function in
one rule for the station and the probe (`weave_stretto.stretto_parts`: the foundation leads, the first part
follows, the part between them dwells; it replaces two index statements, `(n - 1, 0, n - 2)` and `(2, 0, 1)`); every
side (`support_side`, the march's weaving pair, the stretto's upper subject), the episode table's two seats, the
support rotation's tessitura roles (`weave_parts.TESSITURA_ROLES`) and the rest pass's targets by the parts'
vertical order. The test-only `place_stack` deleted (S75); the arch gate's register through
`weave_register.register_dicts` (the K1 promise of design S3.4, never built); the episode-model memo keyed on the
seats it reads (a latent #0379-class defect: two scorings in one process shared a table). Design S10.6 items
140-149; build card W; working notes `output/nvoice_parts/w/`.

**Moved to T1 (item 140).** The station leads' owner turns and the stretto's parts from a schedule: the woven plan
has no owner schedule before T1, and reading the planned stretto lead moves published 010, whose bar-20 stretto is
planned on part 1 (the bass recorder: its trace line and its mix follow the plan) but has always sounded on the
bassoon and the flute over the recorder's one held note. His ruling (item 148): fix the MIX in a small stage, WS,
right after W; T1 still owns making a stretto honour its planned lead.

**Method.** Site map read inline; decisions and spec before code; ONE spec reviewer (`wf_e5e2df9a-531`: 3 material,
8 minor, all standing, all folded); his answers mid-stage (WS; then K12; "Use more agents here", item 149); built by
three parallel code writers and a docs writer on disjoint files (`wf_e4ec112e-7e2`); the built diff reviewed
(`wf_8ebccad2-29c`).

**Gate.** Baselines in the main checkout at master `18a3f9824` (master's `5951f3389` moved no Q1 file). Witness: 12
lines at 10 sites, 0 firings over 18 weave test files (170 passed) and the Q1 compose. Q1 all sets, performed pass:
1633 identical + 3 files differing only by the checkout path inside 007's pre-existing refusal, exit lines identical
(witnessed, and again after the strip); the plan mirror (82 / 78 / 4) and the chromatic probe (32) identical.
Stripped; pyflakes 0 new; the deleted-name grep empty; M008 within caps (`weave_place` 80 -> 71); lawcheck
`--new-only` clean; validate OK; targeted tests 40 files, 550 passed. The built-diff review's 3 material + 11 minor findings folded (the kept home order declared as T1's; the wiring spec's invariant restated; `tests/weave_site_parts_test.py` proves each converted site reads the order; `weave_line.transposed`, left with no caller, deleted with its two test uses), then Q1 re-taken: 1636 of 1636 identical, mirror and probe identical.
