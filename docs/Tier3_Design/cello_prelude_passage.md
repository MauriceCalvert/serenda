# Solo cello prelude on the passage engine (BWV 1007–1012): what the violin taught, and the rewrite

**Status (2026-10-05): C4 IS SHELVED BY THE OPERATOR ("shelve it", §13.3). Nothing was built. Its target was the
statement's returns over the tonic pedal, by R3's register-plan class reopened for the cello under RISE (§13.0). The
study and the design round are recorded here (§13.1-§13.2), and their branch and evidence are deleted under
`git_sop.md`'s parked-work rule. C1-C3 are on master, with §12.5's doc nits cleared (`6c5aea948`).**

**Status (2026-09-25): C1 IS ON MASTER, LANDED BY THE OPERATOR'S RULING OVER ITS UNMET RULE ("land it", after the
renders; §7.18), THEN COMMIT 9 (the survivor renames). C2, the middle (§11), IS BUILT THROUGH ITS FIFTH COMMIT on
`s/cello-c2` -- named key regions, `lands`, the landmark reader by class, the appended middle draw, the cello's
records, and S5a, the V⁶₅ where each middle key's free bass enters (S5b, the seam re-fit, measured and refused) --
measured, and REGISTERED before any compose of its pairs (§11.3: the L1 Frame lines, the exact fixed bars, the landmark
lists, the alternates, the prediction, and the session's decision that C2 lands only if the rule holds). C2 IS READ
AND DOES NOT LAND (§11.4): 1 of 4 FIT (E♭ major), 31 of 31 credited items, 0 COPIED, no hard stop; it stays on
`s/cello-c2`, master keeps C1, the renders are in `d:\downloads\serenda\OURS_cello_v2\`, and C3 opens on
"Mechanical, bars copied". C3, the copies (§12), IS BUILT THROUGH ITS THIRD COMMIT on `s/cello-c2` -- the walk's
holds per pedal (`pedal_holds`, §5.4 G13) and the fresh entry (`refit.fall: least_motion_fresh_entry`, G14), with the
census's copy laws -- and measured (§12.2: every arrival copy gone on all four registered placements, 0 of 80 exact or
re-bassed, the violin byte-identical) -- and REGISTERED before any compose of its pairs (§12.3: the L1 Frame lines
and the landmark lists C2's verbatim, the exact fixed bars with each arrival's first bar the one moved, the
alternates, the prediction, and the session's decision that C3 lands only if the rule holds). C3 IS READ AND DOES
NOT LAND (§12.4): 3 of 4 FIT (E♭, F minor, F♯ minor; the count met for the first time), 31 of 31 credited items, 0
COPIED, no hard stop, but the C2+ clause fails (the target gone in one piece, five credited sentences lost, new
faults above the target) on bars C3 did not change. C2 and C3 stay on `s/cello-c2`; master keeps C1; the renders
are in `d:\downloads\serenda\OURS_cello_v3\`. HE RULED "stop. land current state." (2026-09-28, §12.5): C2 and C3
are ON MASTER. Owed: the next stage (the statement's returns: only R3's dropped class reaches them) and the gate
(one blind read per piece).** The rule's own verdict stands as recorded: 1 of 4 FIT, 30 of
31 credited (§7.16), and the violin V1 precedent is the same (released by his ear, violin §11.15). The record of the
build, before the ruling: C0's five commits; C1's flip, in which the cello composes on the passage engine and the weave is deleted
(§5.5 and §7.10-§7.12, *As built*); the registration (commit 7, §7.15); and the read (commit 8, §7.16). Bob rated F
minor FIT and E major, E♭ major and F♯ minor NOT FIT. No hard stop fired and no passage was named COPIED; the renders
are in `d:\downloads\serenda\OURS_cello_v1\`. §6.5's one redesign round was measured and NOT spent: none of its three
admissible changes reaches a top fault of A, C or D without putting a credited sentence at risk (§7.17). So commits
5-8 were held on `s/cello-v` for the operator's ear on the renders; he ruled "land it" (§7.18). **Designed and revised after three critics (lessons and rulings, Chaz, violin
preservation), every item applied or refused with a measured reason (§10, the fix ledger), then a verification
pass whose two residues and seven fixes are applied (§10.1). No ruling is owed
before the build; every decision that is not the operator's is tagged `ruled: goal-2026-09-24` (his /goal:
*"continue unattended as far as possible … if you need musical opinion, ask Bob. Make sensible decisions
yourself"*).** Build C0 first (§6.1): the harmony move, the test harness, the gate tools and the violin-neutral
records, each screened byte-identical on the violin. Then C1: the cello flips to `line_engine: passage` and the
weave is deleted in the same commit, four pieces are pre-registered, composed once, read blind by Bob, and land on
his verdict (§7.14).

> **Note (2026-12-07):** C1-C3 remain master's cello prelude: the records `data/grammars/cello_prelude/` states
> (`pedal_holds`, `fall: six_five`, `refit.fall: least_motion_fresh_entry`, the middle pool) are §12.2's. Since this
> record, the consort is named `cello` (`cello_solo` until 2026-11-23), the genre's public name is `suite_solo` (the
> preset `cello_prelude` composes unchanged, 2026-11-25), and the line-engine registry holds `ground_line`, the solo
> chaconne's engine, beside `passage` (2026-11-25; `src/composition_model/solo_line_engines.py`).

Evidence (every `scratchpad\` path below is under
`C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda\202e3315-ca95-42d7-9e21-6a49be954f3d\scratchpad\`; bare
`design\`, `S\`, `M\`, `L\`, `chaz\`, `preserve\`, `reviser\`, `verify\` paths are under its `design\`): five study
slices (`scratchpad\study\A_violin_anatomy.md` … `E_gates_coordination.md`: why the violin
worked, the six cello preludes through the violin frame, the cello ear record, the code map, the gates), two designs
(`scratchpad\design\M_music.md` records and music, `A_arch.md` architecture and build), the synthesis's measurements
in `scratchpad\design\S\` (prototype `S\tree`, an export of master `c8eafd797` carrying M's prototype engine), the
three critiques with their own measurements (`L\`, `chaz\`, `preserve\`), and this revision's measurements in
`scratchpad\design\reviser\` (prototype `reviser\tree` = `S\tree` plus three DORMANT switches used only to measure
the alternatives §5.4 refuses; `reviser\run.sh` asserts that `common.constants.__file__` lies under the export
before any run, and passes the path as a Windows path). `canonical.db` read only, `mode=ro`. Nothing in
`D:\projects\serenda-wt\cello-v` or `D:\projects\serenda` was edited.

---

## 1. Verdict

1. **Rewrite the cello prelude on the violin's `passage` engine, not on its own.** The engine is instrument-general
   in code: V1's frame placed on the cello in 23 of 24 tonics with no code change (slice A §2c). What the cello needs
   is eight small generalisations, each a RECORD the violin's rule files state with V1's value (§5.4). Measured on the
   prototype: all six released violin pieces stay byte-identical (`.note/.mid/.trace`; each `.brief` changes only as
   predicted), the violin gate census is exact (505,924 walks, 563,216 realisations, 14/14 on candidate #1), and the
   **violin's whole 24-tonic census is exact** on the generalised engine: 72/72 placed, 64 on #1 (C late #181, F #9,
   A minor #6), 402 skipped, **3,012,450 walks and 3,380,520 realisations**, V1's numbers to the unit, 144 sampled
   lines 0 errors (`reviser\out\violin_census_all24.txt`).
2. **The weave, the S4d cell path, the R10 rules island, the synth island, the model files and the walk's device path
   are deleted in the flip commit** (F1): 42 `solo_line_*` modules, 10 `common/domain_*` modules and ~210 trimmed
   statements, about **2,320 src statements**, 14 test files deleted and 2 re-grounded, 35 data files and 14 tools
   (§5.5). The census miners stay: they are the source of the one harmony both preludes walk on (R7).
3. **C1 is the violin V1 in cello coordinates plus the cello's own 4/4.** The metre pool is 3/4 and 4/4. The 4/4
   fall strikes the bass on beats 1 and 3, the half-bar clock the operator called *"the dog's bollocks"*, and its
   summit runs from the dominant pedal note to the apex in every key. Register moves off the bottom string by four
   records: the dominant above T, fall voicings a fifth above their bass, pins at T+19, and the departure's bass on
   its applied dominant's third at T+2..T+6, as Bach's departures stand (§7.2, §7.4). What these records do NOT
   cure is measured and predicted piece by piece (§7.13): the floor rise into M2, the pin passages' 6/4 opening and
   bare last bar, the pin bass off the clock, the 3/4 summit's flick, and stasis in the 4/4 pin bars.
4. **Four pieces, pre-registered from the draw line alone, composed once, read blind:** **F minor 3/4 early h2 seed
   1006 (24 bars)**, F♯ minor 4/4 early h1 seed 1002 (22), E major 4/4 late h1 seed 1002 (27), E♭ major 3/4 early h1
   seed 1012 (22). F minor replaces the first draft's G minor, which re-laid BWV 1007/1's plan on 1007's own open-G2
   and open-D3 pedals (§7.13). Measured on the real engine: 94,023 walks, 106,042 exact realisations, every surface
   law held, every sampled line through the real checker error-free, no bar-contour run longer than one bar against
   any of 1006/1, 1007/1–1012/1 (§7.12). Every in-pitch landmark the pieces share with a source is listed for Bob,
   and three pre-registered alternates stand ready if he names one COPIED (§7.13).
5. **The gate is the violin's; Bob releases** (operator ruling 2026-09-21, *"for everything that needs my ear, i
   delegate to bob"*). C1 lands on master only if the violin screen is 0 bytes, the checker and the anti-copy gate
   are clean, Bob rates at least 3 of 4 FIT with no stop-9 category as any read's top fault and no COPIED naming,
   and the credits are recorded honestly (§7.14).
6. **From C1 on, Bob's top-named fault is the next stage** (§6.1). The predicted top fault is the violin's own:
   the mechanical, bar-copying surface (D1), now joined on the cello by stasis in the 4/4 pin bars.

---

## 2. The cello post-mortem in one page

### 2.1 The record

- **8 days, 44 commits** on cello paths (2026-09-16 → 23). The plan layer was rebuilt **four** times and the
  surface **five** (tiles → cells → strands-as-targets → weave → weave + held figure), with ~67k words of design and
  21 miners, 20 of them with the population hard-coded (violin_prelude.md §2.1).
- **Code:** 68 `solo_line_*` modules on master today, 2,737 statements; **42 of them (1,757) are reached only by
  the weave or only by tests** (slice D §1.2). Master composes the cello on the R10 rules island plus the weave.
- **The ear:** every whole-piece verdict after 2026-09-19 is negative: *"we've gone off the rails"* (09-19),
  *"the current pieces are worse than the simplistic ones we started with yesterday"* (09-20), *"cello prelude:
  musically poor"* (09-22), and *"preludes are no worse"* (09-23, a no-regression ruling, not a credit). Then
  *"the cello preludes are a failure, we don't care, we'll come back to them later"* (09-24), whose park half
  today's ask spends (slice C §0, §3).
- **Tests on master:** 25 of the 28 cello/solo-line test files green. The three reds are the #0492 files
  (`solo_line_line_test`, `solo_line_weave_test`) and the grammar stamp red
  (`cello_prelude_grammar_test::check_every_cited_mine_carries_the_promoted_corpus_stamp`); all three live in
  files or data this rewrite deletes (slice D §5).

### 2.2 Three root failures (everything else is a symptom)

1. **The object was not settled before it was measured.** The family, the texture (one line → compound melody →
   two woven voices), the held figure and the frame were each discovered after something had been built on their
   absence.
2. **Marginals where Bach holds a joint object.** Each layer was fixed separately: the figure redrawn per window,
   the clock's pin a per-window coin (`solo_line_clock.py:118`), the roof's class vs member, and the form drawn from
   bands. Drawing the form from bands *"removes the plagiarism and loses the FRAME"* (violin_prelude.md §2.3).
3. **Statistics as the target instead of the listener's sentence.** Bands at n = 3, "laws" from 3/3 of a subset
   (`apex_ceiling: G4`), Wilson floors moved 0.004–0.011 while Bob refused 4 of 4. The operator said it four times:
   *"we're chasing statistics, not nice music"*.

### 2.3 What worked, and is kept

| Kept | Evidence | Where it lives in C1 |
|---|---|---|
| **The exact half-bar bass clock** (seed 1002 in C, 1007 model, S4d cells, S3e strands, S3f exact pedal clock, the final note on the anchor) | *"clock2 is very close, starting to hear 2 voices well. final cadence note missing"* → **"the dog's bollocks. commit,merge,ff,prune"** (09-18 20:48Z) → *"publish clock_1002"* → *"fixed sounds right"* (09-19 12:05Z); landed `740e5b66c` (slice C L5) | The 4/4 fall's bass on beats 1 and 3, `ruled: op-2026-09-18` (§7.4). **Its percept is TESTED, not asserted:** release item (i), *"the bass heard as its own voice on beats 1 and 3"*, in both 4/4 pieces (§7.13). The pin passages do NOT keep it (measured, §7.4) |
| The frame Bob held in the copied form | master's BWV-1007-copied form took **one FIT in each of two blind reads** on 09-23 (G/1000, C/1005): *"a tonic pedal figure that returns, then a dominant pedal and cadential 6/4 peak that end in a real cadence"* (slice C L9, L11) | The Q11 frame (§7.2) |
| Pedal bariolage | *"the best writing in the piece … exactly how a cellist gets two voices out of one bow"* (Bob #0491, L8) | The `pin` passages; the open PEDAL in F♯ minor (§7.4). The pin is always the MIDDLE rank in C1; the credited upper pedal is a C2 stage (§6.1) |
| The held figure over stretches | *"Is there a FIGURE? Yes -- and it is the best thing here"* (L7); #0513 *"stretches"* | Held `fall`/`pin` cycles per passage; the arrival's first bar returns the statement's (the L7 ritornello, guarded against V1.1's C1 law, §6.1) |
| Categorical n/n laws | the repeat-run law, 6/6 vs 0/2283, ear-released (#0491) | The checker and P1 (§7.8) |
| The hand-read root grid | `_HAND_ROOTS`, `tools/research/mine_cello_prelude_chains.py:255-297` | Kept with the census chain (§5.5) |
| Predictions before every compose | — | §7.13 |

### 2.4 Corrections to the record (slice C §0, verified against the transcripts)

- **The cello HAS one operator-approved musical state**, not "only 'clock2 is very close'". Four minutes after that
  remark the operator ruled *"the dog's bollocks. commit,merge,ff,prune"*, then *"publish clock_1002"*, then
  *"fixed sounds right"*, landed as `740e5b66c`. S17 (`0cea238ec`) replaced the exact pin with a drawn one, and 38
  minutes after choosing that option he wrote *"we've gone off the rails"*.
- **"~19 Bob reads, every one NOT FIT" (violin_prelude.md §2.1) is wrong.** The copied form took FIT in each of two
  reads on 09-23 (`8a41d855/workflows/wf_96d38427-b69.json`). What was never FIT is everything drawn from marginals.
- **Three recorded "rulings" are session wording, not the operator's:**
  - *"a ceiling, not a pitch"*: the operator said *"what's this hardcoded g4 nonsense?"* and then *"that seems to
    imply that we're hardcoding for cello"*;
  - *"Draw the pin at Bach's rate"*: the session's (Recommended) AskUserQuestion option, which he picked; its
    implementation, a per-window coin, destroyed the approved clock;
  - **Q14 "keep S4d"**: memory records it as *"(mine, by 'additive')"*; no operator verbatim exists.
- `s/cello-bow` is COMMITTED (`624812bf3`, 2026-09-21), not "uncommitted"; its worktree is gone (slice E §3.4).

---

## 3. What the violin taught

### 3.1 Process, ranked by what the evidence says mattered (slice A §1a)

| Rank | Element | Evidence | The cello's inverse |
|---|---|---|---|
| 1 | **Ear first**: the texture sentence ruled on rendered Bach before any build (Q1–Q5, Q11–Q16) | 24 of Bob's 26 predicted credits are Q2 clauses the frame or the figure writes by construction (violin_prelude.md §11.15) | Texture changed three times in 48 h |
| 2 | **A crude first piece that already carries the FRAME** | Bob *"found a frame in all four"*; key stated 3/4, return 4/4, real cadence 4/4 | The rules-drawn form lost the frame |
| 3 | **Small scope, one compose per piece, no mined number** | 22–29 bars; composed once; 0 errors; every fixed bar as predicted | ~67k words; 7 unheard design sections |
| 4 | **Exact plan and surface censuses in all 24 tonics before any compose** | 72/72 placements, 3,012,450 walks, 2,880 lines 0 errors | The gate ran only in C; `apex_ceiling: G4` refused every piece in G or D |
| 5 | **Record discipline**: a value with two witnesses or a tagged door; the loader refuses `min`/`max`/`band` | Every V1 value is a law, a pool option or a sentence | Bands at n = 3 over a bimodal family |
| 6 | **Predictions, pre-registration, blind Bob, credited-sentence ledger, landing rule** | The predicted top faults were Bob's top faults in 4 of 4 reads | "Fault-scoped PASS"; approved states taken apart the next day |

The gates measured; they did not release. The violin's release rule was NOT met (24 of 26, the Bach-source stop 4/4)
and the operator's ear released V1 (*"all 4 are astounding"*). C1's landing rule is written against that fact (§7.14).

**Ear first, honestly scoped.** The cello's texture sentence (§4.2) is assembled from quoted ear material under the
delegation, not ruled by ear on rendered Bach as the violin's was. Bob's sentence is the spec, but its bass clause
is stricter than Bach: the lowest note falls on slot 1 in only 0.48–0.52 of bars in 1007/1–1009/1 (slice B §3). The
build must therefore meet the sentence it chose, and where it measurably cannot (the pin passages, §7.4) the
shortfall is predicted, never tailored out of the sentence.

### 3.2 Architecture, ranked (slice A §1b)

1. **The FRAME as a plan object**: a key-free `FrameDraw` placed in instrument coordinates as a `FramePlan`.
2. **The held figure as an explicit per-beat cycle** (`fall`, `pin`): credited in every read, and the cause of Bob's
   top fault in 3 of 4 (D1). Double-edged.
3. **The walk conditioned on what the surface can stand on** (`admits`, `guarded`, `plain`) plus the placement
   search: constructive, no redraw, every seed composes.
4. **Ranks on one line** (walker, pin, other): pedal bariolage at any rank.
5. **The line-engine registry**: one live path per genre.
6. **The swap test and the reachability test**: the reason the frame ports to the cello with no code change.

### 3.3 Lessons → structural rules for the cello

| # | Cello mistake | Root | Rule C1 enforces structurally |
|---|---|---|---|
| 1 | Texture changed three times; "held figure" discovered late | REDIRECT | The texture sentence is built from quoted ear material only (§4.2); C1 builds only objects the sentence names |
| 2 | A named model was the plan (R4) and stayed live | HABIT | The model files and their readers are deleted in the flip commit; the piece-free valve covers every slice |
| 3 | Figure, clock and form drawn per window, from marginals | MARGINAL | The frame is a plan object; figures are held per passage; the bass is a slot of the held cycle (the clock invariant, §5.4 G2) |
| 4 | Bands as targets | STATS | Every C1 value is a record; the loader refuses `min`/`max`/`band` and counts witnesses by PIECE, not by passage (§7.0); register is diagnosed, never targeted |
| 5 | `apex = G4` from a 3/3 subset | HABIT | No pitch literal. The law is "apex ≥ T+24" (6/6); the member T+27/28 is a door (Q4's consequence, 1011/1 alone), and its register cost is stated per gate key (§7.2) |
| 6 | A C-only gate hid key faults | PROXY | Plan and surface censuses over all 24 tonics before any compose (§7.12); the keys C1 is released for, and the known-faulty ones, are named in the landing commit and the runbook (§7.14) |
| 7 | Open strings stated twice | IDIOM | Instrument facts only through `Scoring`; the swap test on both instruments |
| 8 | 17 of 50 modules unreachable; wiring uncommitted | ACCRETION | The flip and the deletion are ONE commit; the reach test is the union over genres; nothing sits uncommitted past its session |
| 9 | The checker refused Bach | PROXY | Bach through the checker is a committed test with exact predicted counts, measured on TODAY's DB, before any compose (§7.8) |
| 10 | The violin was coupled to the cello through a cello file | COUPLING | The harmony moves to a neutral slice byte-identical, first (F2); every shared-code step carries the violin byte-identity screen, which refuses to run on the wrong tree (F4, §7.11) |
| 11 | Approved states lost; refusals relabelled | PROXY | The ledgers (§6.4), including a per-item disposition of the cello's own L1–L16 with a named stage for every loss; the landing rule quoted in the commit; a missing credit recorded as missing |
| 12 | Copy risk worst on the cello (every FORM witness but 1006/1 is a cello prelude) | COPY | No registered piece lays a source's plan on the source's own pedal pitches (G minor dropped, §7.13); the landmark list names every witness of every record a gate piece sounds; the committed landmark rule matches the same local function on the same absolute pitch; the plan-level gates it does not build are declared (§7.8) |

---

## 4. Population, texture and the fixed decisions

### 4.1 Population (F3, layered)

| Layer | Population | Governs |
|---|---|---|
| Instrument | `data/instruments/cello.yaml` through `Scoring` only (compass C2–D5 [36, 74], open C2 G2 D3 A3) | Compass, open strings |
| Form | F4: BWV 1006/1, 1007/1–1012/1 | Frame, pools, lengths, summit, close |
| Harmony | hand-read 1007/1–1009/1 (`bowed_prelude/walk_free.yaml`), shared with the violin | Walk, applied dominants |
| Idiom | the six cello preludes; 1011 (scordatura) and 1012 (five strings) give instrument-free facts only | Figures, pins, walker, spacing, departure bass, grain |

A fact that holds in the violin's F3 idiom AND the cello's is instrument-free (violin §6.1). Nothing in C1 reads a
cello-mined number at compose, and composing never reads `canonical.db` (R10).

### 4.2 Texture sentence (Bob's acceptance line; every clause quoted, sources in brackets)

> *"One unbroken running line of semiquavers [violin Q2], heard as 2 melodies, a soprano and a bass, connected by
> the rolling chords [operator 2026-09-19]. The bass sounds in a fixed register and on a fixed beat, every bar,
> without exception [Bob S13.10]; the soprano moves by step [operator 2026-09-20, 'pin it at the conjunct end',
> re-expressed as a sentence by slice C §3]. One semiquaver shape is held for stretches while the harmony changes
> under it, re-voiced bar by bar, so that what the listener hears changing is the chord and the register, never
> the pattern [Bob S11, cut to stretches by #0513]. In pedal passages the recurring pitch is a fixed voice [Bob
> #0491] against a voice walking by step, and an open string rings again and again [violin Q2]. The key is stated
> at the start over a tonic pedal figure that returns, and the opening comes back [Bob, rescue read; Q2]; the line
> climbs to a summit by a run, never a jump [Q2], and a dominant pedal and a cadential 6/4 peak end in a real
> cadence [Bob, rescue read], on the final note [operator: "final cadence note missing" → "fixed sounds right"]."*

**One rule for every clause the build does not fully write: keep the clause, predict the shortfall as measured.**
Deleting a clause to fit the build would tailor the target to the gate.

- **"heard as 2 melodies, a soprano and a bass"** (the operator's texture goal, *"the goal is compound melody, no
  more, no less"*, 09-20): the bass half is built (the clock in the falls) and TESTED in the 4/4 pieces by item (i);
  the soprano as a directed melody is not built (§8). Predicted NOT credited (§7.13).
- **"the soprano moves by step"** (restored against the first draft, which dropped it while keeping the equally
  unbuilt "2 melodies"): measured, the top rank inside the falls steps in 0.63–0.71 of bar changes and holds in
  0.23–0.36 (`reviser\out\registered_final.txt`); in the pin passages the top is O, which holds. Predicted partial:
  Bob may credit steps, not a melody.
- **"The bass sounds … on a fixed beat, every bar, without exception"**: held in every fall bar (slot 1 in 3/4,
  slots 1 and 9 in 4/4). **Broken in every pin passage**: the walker, the lowest voice there, sounds at slots 1, 7
  and 9 (3/4), 1, 7, 9 and 15 (4/4 stopped) and 1, 5, 9 and 13 (4/4 open). The one cycle that would keep the 4/4
  clock in the pins is refused by the checker's own backstop (measured, §7.4), so the fault is predicted (§7.13).
- **"an open string rings again and again"**: sounded in F♯ minor's open-A3 PEDAL only (§7.13).

### 4.3 The fixed decisions (ruled: goal-2026-09-24)

| Id | Decision | Governs | Status in this design |
|---|---|---|---|
| F1 | `cello_prelude` flips to `line_engine: passage`; everything only the weave reaches is deleted in the flip commit or the one right after, before any other cello work lands. Violin Q14 ("keep S4d") does not bind | §5.5, §7.11 commit 6 | **Flip and deletion are ONE commit** (A's D-A7), built in two locally screened halves and squashed (§7.11): the weave's fixtures refuse when no genre names the weave (`tests/solo_line_fixtures.py:34-46` via `tests/genre_fixture.py:115`), and the R7 promotion test globs the slice `frame.yaml` joins (`tests/analysis/cello_prelude_grammar_test.py:28-35`). The deletion covers the weave-only tool `probe_figure_hold.py` and the walk's device path |
| F2 | `walk_free.yaml` moves byte-identical to `data/grammars/bowed_prelude/`, first, with `_population.yaml` declaring `harmony: [BWV 1007/1, BWV 1008/1, BWV 1009/1]` and a `_readme.md`; both genres point there; the violin screen shows 0 bytes | §5.3, commit 1 | Adopted, with three refinements: the slice also declares `catalogue: [BWV 1007, BWV 1008, BWV 1009]` (the only key the piece-free valve reads, `cello_prelude_rules_piece_free_test.py:64-66`); the violin's own `harmony:` line is deleted (A007: declared once, where the harmony lives); and the promotion test is re-pointed in the same commit, asserting that `walk_free.yaml` is among the files it checks (measured: left unedited it silently drops from 74 items to 71, `preserve\`) |
| F3 | Population layered (supersedes R1) | §4.1 | Adopted |
| F4 | Violin byte-identity screen on every step touching shared code or data; generalisations enter as records the violin states with V1's value | §5.4, §7.11 | Adopted. Every generalisation is an explicit, MANDATORY record (an absent key is refused, L031), except (a) the clock invariant (a loader invariant V1's cycle satisfies) and (b) the free-bass hold fix (G6, a correctness fix: it differs from V1 only where V1 would have asserted, which V1's 24-tonic census never does; measured 0 bytes on the six pieces and the 24-tonic census exact on the prototype). No optional key is left absent: every section states `anchor`, with an explicit `none` where V1 had no key (§7.0) |
| F5 | The cello proceeds now on master; V1.1 rebases later; a later violin change that moves cello notes re-gates the cello with Bob | §6.1, §9 | Adopted; `violin_prelude.md` §11.16 tells V1.1's owner how the records were restated, and that V1.1 must add a NEW value name rather than redefine `distinct` |
| F6 | Render on master's `cello` chain (VPO, certified); tempo from the affect (3/4 at 59 was *"tempo is perfect"*); `s/cello-bow` not landed | §7.7 | Adopted; 4/4 at 59 bpm (a 4.07 s bar) has no ear verdict and stays the operator's asynchronous veto. **The sound is superseded 2026-09-28:** `s/cello-bow`'s Philharmonia cello landed on his ruling after one C3 prelude (*"VERY convincing, land it"*), so `cello` renders the generated Philharmonia patch, certified at A4 415.424 and, re-tuned region by region to the pitch the render plays, at 414.88 since 2026-09-29 (§7.7, §8) |
| F7 | Minor is in the first gate (supersedes R5) | §7.13 | Two of four gate pieces are minor |
| F8 | The violin's gate: prediction → one compose per registered pair → checker 0 errors → blind Bob with the COPIED question (D-b) → Chaz; Bob is the gate; renders to `d:\downloads\serenda\OURS_cello_v1\`, never an A/B | §6.2 | Adopted, with the COPIED adjudication fixed before the read (§7.14) |
| F9 | C1 keeps V1's crude-first-piece scale and frame structure | §7.2 | 22–27 bars |

**Challenge to a fixed decision: none.** No measurement contradicts F1–F9.

### 4.4 Supersessions and deferrals, to be told to the operator

| Superseded or deferred | By | Evidence |
|---|---|---|
| R1 family (1007–1009, "1010 and 1011 are out") | F3 | Already eroded by R9, R10 and violin Q1 |
| R5 major first | F7 | The rules-drawn form and violin V1 already reach minor |
| *"Draw the pin at Bach's rate"* (his pick of a Recommended option, 09-19) | Fixed cycles and the half-bar clock (§7.4) | Its per-window coin destroyed the one approved state (L5) and drew five Bob refusals under root B (slice C §2) |
| Q14 "keep S4d" (session wording) | F1 | Scoped to V1; its reason (S5) dies with the weave |
| **R3, rolled chords at the close (binds in slice C)** | **DEFERRED to C2**, not superseded | C1 ends on V1's arpeggio (`final: rise`); a chord final needs 3–4 notes at once against the engine's `max_simultaneous: 2`. Five of the six cello preludes end on a chord (slice B §1); predicted fault 10 (§7.13). **Ruled 2026-09-28: a stage after C4** (the rulings block below) |

**Operator rulings 2026-09-28 (recorded 2026-09-29).** Asked in the owed-questions sweep of 2026-09-28 (this table
and §9.2 items 1 and 5), he answered:
- **(10) The chord final** (R3's rolled chords at the close; 5 of Bach's 6 cello preludes end on a struck chord of 3-4
  notes): *"Yes, a stage after C4"*. Not superseded, and no longer C2's: its own stage, after C4.
- **(11) F♯ minor seed 1002 bars 2-5 against BWV 1007/1 bars 1-4** (the watch item, §9.2 item 5): *"Accept"*, as
  RESEMBLANCE, not a copy. Chaz's adjudication stands.
- **(12) The supersessions in this table** -- R1 (the family 1007-1009 only), R5 (major first), Q14 ("keep S4d") and
  *"Draw the pin at Bach's rate"*: *"Confirm replacements"*. F3, F7, F1 and the fixed cycles with the half-bar clock
  (§7.4) stand in their place.

---

## 5. Architecture

### 5.1 Shared and cello-specific

> **Note (2026-12-07):** commit 9 (§7.18) renamed `solo_line_plan` to `solo_line_walk_grid`, `solo_line_tiles` to
> `solo_line_pitch` and `domain_figure` to `domain_line_note`, and folded `solo_line_trace` into
> `solo_line_frame_trace`; the registry (`solo_line_engines.ENGINES`) holds `passage` and, since 2026-11-25,
> `ground_line`, one engine per genre.

| Part | Shared by both preludes | Cello-specific |
|---|---|---|
| Code | The `solo_line` Form, the one-engine registry, the passage engine (14 modules), the walk chain (`walk`, `walk_rules`, `walk_grammar`, `walk_anchors`, `quality`, `draw`), the trimmed `plan`, `tiles`, `trace`, `slice`, the checker (P1, repeat runs) | **None by name.** The cello's differences are record VALUES the engine implements generally (`above_tonic`, `distinct`, `member: third`, the `'4/4'` tables); no code names an instrument, a pitch or a genre |
| Harmony | `data/grammars/bowed_prelude/walk_free.yaml` | — |
| Rules | — | `data/grammars/cello_prelude/{frame,passages,_population}.yaml` |
| Instrument | — | `data/instruments/cello.yaml`, consort `cello` |
| Tests | One `PassageGenre` harness over every passage-engine genre; reach = the union | `tests/fixtures/passage/cello_prelude.yaml` (exact numbers) |
| Gate tools | `src/analysis/anticopy/` and its landmark table `data/anticopy/landmarks.yaml`; the Bach-through-checker test | — |

### 5.2 Slice layout after C1

```
data/grammars/bowed_prelude/    walk_free.yaml (moved, R100), _population.yaml, _readme.md
data/grammars/cello_prelude/    frame.yaml, passages.yaml, _population.yaml (rewritten), _readme.md (rewritten)
data/grammars/violin_prelude/   frame.yaml, passages.yaml (restated, V1's values), _population.yaml (harmony: line deleted), _readme.md
data/mined/cello_preludes/      arc, census, chains, figures, implied_harmony, plan, register, strands (.yaml), provenance.json
data/anticopy/                  landmarks.yaml (hand-read, one reader), _readme.md
tests/fixtures/passage/         violin_prelude.yaml, cello_prelude.yaml
```

The cello's `_population.yaml`: `catalogue: [BWV 1006 … BWV 1012]`, `form: [BWV 1006/1, BWV 1007/1 … BWV 1012/1]`,
`idiom: [BWV 1007/1 … BWV 1012/1]`, no `harmony:` line (M's Appendix C drops it; decision S9).

### 5.3 The harmony move (F2, commit 1)

- `git mv data/grammars/cello_prelude/walk_free.yaml data/grammars/bowed_prelude/`; `git diff --cached -M100%
  --stat` must show `R100`.
- `bowed_prelude/_population.yaml`: `population: {catalogue: [BWV 1007, BWV 1008, BWV 1009], harmony: [BWV 1007/1,
  BWV 1008/1, BWV 1009/1]}`. `catalogue` must list 1007 and 1009: `walk_free.yaml`'s `downbeats:` keys are the hits
  `check_the_per_piece_list_only_shrinks` needs while the file stays on `_PER_PIECE_STILL`.
- `_readme.md` states the byte rule: a change to `free_grammar` or `applied` moves notes of BOTH genres; a change to
  headers, `corpus.stamp` or `downbeats:` moves none. The owed re-mine (stamp 2026-09-17 against the 2026-09-23 DB)
  belongs to the harmony re-promotion (violin V4), never to a cello stage. (Re-stamped 2026-10-09 by the DCML S6
  re-mine, `5b0f25d7d`: the stamp is the 2026-10-08 generation, and no `free_grammar` or `applied` value moved.)
- Both genre files: `walk_grammar: bowed_prelude`. The loader needs no change (`solo_line_slice.read_grammar`
  resolves any slice name).
- **The promotion test is re-pointed in this commit** (`tests/analysis/cello_prelude_grammar_test.py:28`'s
  `_GRAMMAR_DIR` is hard-coded to `cello_prelude`): it covers both directories until commit 6 renames it
  `bowed_prelude_grammar_test.py`, and it asserts that `walk_free.yaml` is among the files it checks. Its collected
  count stays **74**, not 71 (measured, `preserve\`: unedited, the three `walk_free` checks vanish, the same single
  known red remains, and nothing fails).
- **Prediction:** 10 screen pieces (6 violin, 4 cello weave) move 0 bytes of `.note/.mid/.trace`; each `.brief`
  changes exactly one field, `walk_grammar:`, checked field by field (its line number differs between briefs: 59 or
  60 in the violin's, 62 in the weave's Dm; measured, `chaz\out\`, `preserve\out\`).

### 5.4 Engine generalisations: records the violin states with V1's value

| Id | Need (evidence) | Violin record = V1 | Cello record | Code | Lands |
|---|---|---|---|---|---|
| **G1** per-metre surface | 4/4 is 1007/1 and 1010/1 and the approved clock; `SurfaceRules` held one cycle per figure and `_fills` held it to every pool metre, so a [3/4, 4/4] pool refused at load (slice A §3) | `figures.fall`, `figures.pin.{open,stopped}`, `head`, `summit.run` under `'3/4'` | `'3/4'` and `'4/4'` | `SurfaceRules` fields keyed by metre; `_fills` holds each metre's own entries; the loader refuses a metre key the pool does not draw and a pool metre with no key. `_metre` (the label parser) is defined ONCE (A007; the prototype defines it twice, in `solo_line_frame_rules` and `solo_line_passage_rules`) | 5 (schema); 6 (the `'4/4'` records) |
| **G2** the fall's bass clock | The 4/4 fall strikes the bass at slots 1 and 9 | none (loader invariant) | none | *"The bass sounds on slot 1 and every P slots after, nowhere else, P dividing the bar."* V1's cycle holds with P = 12, the cello's 4/4 with P = 8. **M's rule ("slot 1, and only on a beat's first slot") is rejected: it ACCEPTS the violin's existing must-reject fixture, a bass at slots 1 and 5 of 12** (`tests/solo_line_passage_rules_test.py:45-50`; `S\out\clock_invariant.txt`). G2 ADMITS a 3/4 fall with the bass on every beat (slots 1, 5, 9; P = 4), which V1's loader refused; that widening is a decision (Bach's pedal on every beat head, 1009/1 45–60), tested by an explicit must-accept fixture (§7.10). Implemented in `chaz\tree_g2`: both slices load, all four must-rejects refuse, the L028 checker is silent | 5 |
| **G3** head pool by metre | A 4/4 bar at 59 bpm lasts as long as V1's 3/4 two-bar head | `pools.head: {'3/4': [1, 2]}` | `{'3/4': [1, 2], '4/4': [1]}` | `drawn_frame` draws `rng.choice(rules.heads[metre])` (the same list, the same order: 0 RNG change) | 5 |
| **G4** the dominant pedal's register | V1's "lowest dominant ≥ lowest open string" puts D a fourth BELOW T on the cello in G, F, B♭, A, Gm, Am and more, so the summit opens with a +20/+21 jump; Bach's dominant pedal lies above T in every piece that has one, 5/5 (1010/1 has none) | `dominant: lowest` | `dominant: above_tonic` | `coordinates(dominant_rule)`; registry, no default | record 5; `above_tonic` 6 |
| **G5** fall spacing | V1's close voicing above a C- or G-string bass is the *"mud"* refused twice; Bach's statement bars over a low tonic pedal space ≥ 7 (1007/1 1–4, 1010/1 1–4) | `spacing: 1` | `spacing: 7` | `voicings(spacing)` threaded, keyword-only, through the admits, the re-fit and the free bass (one definition, A007) | 5 |
| **G6** free-bass hold | V1's hold could strand the departure's bass on a member with no voicing: 7–10 of 10 sampled lines failed per minor combination with spacing 7 (M §9) | none (correctness) | none | The free bass holds, or moves, only among members that carry a voicing. V1 would have asserted where this differs; the violin's whole 24-tonic census never reaches that case (measured exact on the prototype) | 5 |
| **G7** the other rank | V1's `far` lets O take W's pitch class: the hollow octave pin bars (violin D2) | `other: far` | `other: distinct` | `other_pitches(other)`; the admits and the re-fit share it. Pitch-class exclusion ONLY; V1.1b's hold-or-step and figured beat 2 are not part of it, and V1.1 must name its rule anew rather than redefine `distinct` (a redefinition would move cello notes with no cello gate) | record exists; `distinct` 6 |
| **G8** the departure's bass | V1 entered at `pin.near` (T+12): the violin's D3, *"the floor jumps … peak spent early"*. Bach's departure applied dominants stand on their THIRD (slice B §1: A7/C♯, C7/E, D/F♯, F7/A, B♭7/D, E7/G♯), the third the lowest note in 4 of 6 (1007/1 6, 1010/1 13, 1011/1 16, 1012/1 7) | `departure_bass: {near: 12, member: nearest}` | `{near: 7, member: third}` | Below | record 5; `third` 6 |
| **G9** named key regions (C2, §11) | C2's middle visits two or three more keys after the pin (K-1, K-2: vi / iv, then IV / ♭VI); V1's code named exactly two regions (`REGIONS = (home, departure)`), so a third key needed a new field per key | `keys: {home, departure}`, opened as before | `keys: {home, departure, second, third}` | `REGIONS` → `HOME`; `FrameRules.keys`; the loader holds the keys stated to the keys opened, `home` among them, the first section opening `home`, every non-home key a record per mode (`solo_line_frame_rules._keys`) | C2 1 (code); 4 (records) |
| **G10** `lands`, a section's LAST bar (C2, §11) | K-4 (7/7): a middle key is CONFIRMED by V–I at the bar line; without a last-bar anchor M1 walks V V into the pin's I⁶₄ on 2,376 of 6,930 walks of E major 3/4 early 1 (measured) — B's *"only touched, never confirmed"* | `lands: none` ×10, *"restated as a record under goal-2026-09-25, value unchanged"* | M1, M3, M4 `lands: confirmed` (I); `none` elsewhere | `FrameSection.lands`, resolved through `anchors` like `anchor`; `solo_line_frame_keys.section_anchors`; a section that can be one bar long fixing two degrees refused in the LOADER | C2 1 (code); 4 (records) |
| **G11** the middle pool (C2, §11) | the frozen middle all three C2 designs shared (C2 critique: 1–2 note-level middles per placement over 40 streams) — V001 and *"surface variety is not real variety"* | no `pools.middle`: each mode's one empty option, every section sounds (the draw appends one inert `choice`) | `pools.middle` per mode: `[M3, M4]` (legs) or `[M3]` (one key after the pin) | `FrameRules.middles`; `drawn_frame` APPENDS `rng.choice(rules.middles[mode])` after the head; `frame_draw(..., middle)` keeps an optional section only when the middle names it; `FrameDraw.middle` | C2 3 (code); 4 (records) |
| **G12** the entering V⁶ (C2 S5a, §11.2) | `complete` over a free bass entering on its dominant's third doubles the leading tone, which moves in octaves with the bass into the tonic at every V⁶–I of M1, M3 and M4 (C2 built tree: one implied parallel per entering section, 2–3 per piece — B 2; A, C, D 3 — and 2.78–4.78 per piece
counting the statement → M1 and M3 → M4 seams, `output\c2\build\s5a\cmp_base.txt`; Bob D4 *"the leading note G# is doubled at the octave in bar 7"*). Over Bach's 16 dominants with the leading tone in the bass in the six preludes the seventh sounds above it in 16, and an upper leading tone resolves in octaves with the bass in 0 | `fall: complete` | `fall: six_five` -- where a FREE bass ENTERS on its chord's third the ranks sound the root, the fifth and the minor seventh, never the bass's pitch class; every other fall bar `complete` | `fall_voicings(fall, entering)`, the one definition the admits (`voiced`), the re-fit and the free bass share; the root is `bass_classes`'s (`_rooted`); an entering chord that is not a major triad over its third REFUSES (a V⁶₅ is a dominant's). The root doubled instead was measured and refused (39 more placements refuse) | C2 5 |
| **G13** the walk's holds per pedal (C3, §12) | a hold in the walk re-sounds a fall bar literally, because a fall holds ONE figure (C2 read: B 18 = 17, C 4 = 3 and 20 = 19); outside the echo-pair pieces Bach re-sounds no bar next to itself (0 in 219 bars) and re-figures a held chord, 12 of 12 (C3 study W1, W2). `hold: never` everywhere fails the walk-variety law (97-98 distinct walks of 200 at 6 of 36 gate placements) | `pedal_holds: {statement: once, dominant: once, close: once}`, V1's guard, *"restated as a record under goal-2026-09-25 ... with its value unchanged"* | `{statement: never_on_root, dominant: never, close: never}` | `FrameWalkView.unheld`, `BarRule.unheld`, `bar_rules(unheld=)`, `draw_walk(unheld=)`, all required; `step` refuses a hold on an unheld root (0 statements); `solo_line_frame_keys.walk_guards`, the one definition the placement search and the placed plan read, each rule mapped explicitly (`once` nothing, `never` every root, `never_on_root` the pedal's pinned bass); the loader holds the keys to the `pedals` names | C3 1 (code, `once`); 3 (the cello's values) |
| **G14** the fresh entry (C3, §12) | `least_motion` enters every passage on its close voicing, so the arrival re-sounds the statement's first bar, 4 of 4 C2 pieces (8 of the 18 copies), where Bach's arrival after a home-dominant pedal re-sounds the statement in 0 of 5 (W6); the entry nearest the line's last notes re-basses the approach's tonic six-four over T (1.62-1.73 bars a piece) | `refit.fall: least_motion` (unchanged) | `least_motion_fresh_entry`: a passage's first bar enters on the voicing nearest the close one whose three upper strands no earlier fall bar sounded over ANY bass; over the home dominant the close voicing; every later bar least motion | `FALL_REFITS` (whether a re-fit remembers the strands sounded, the one predicate the surface and the loader read); `fall_voicing(heard=)` with its L030 refusal; the rank state `(local, heard)`, `_barred`; the census's copy laws `fresh_entry`, `close`, `pedal_holds`, declared by the cello's expectation file | C3 2 (code); 3 (the cello's value) |

**G8, specified exactly** (Chaz fix 7). `_free_bass` enters, on the departure passage's FIRST bar, on the member
(`nearest`) or the chord's third (`third`) nearest T+`near`, ties lower. The root is read from the chord's own
pitch classes as the unique member r with r+7 and one of r+3, r+4 also members, asserted unique (L021), so a minor
third is handled (the prototype's `DEP_THIRD` tested only r+4 and r+7, enough for an applied dominant, not for the
definition). The ADMITS read the same definition: for `nearest`, V1's `voiced(bass=None)` unchanged ("some member in
[floor, apex) carries a voicing"); for `third`, the same condition on the third's pitches, at the passage's first
bar only. Later bars follow G6. No trace line is added (the violin's `.trace` must not change).

**What G8 does and does not do, measured** (`L\lessons_probe_out.txt`, `reviser\out\probe_final.txt`,
`reviser\out\m1_base.txt`). It cures the register half of the violin's D3: M1's highest note sits 7–8 below the
apex in the minor pieces and 4–5 below in the major (V1: apex − 2), and statement → M1 now steps +2 (minor) or +6
(major) where the violin jumped +10..+14. **It does not cure the floor rise; it moves it to M1 → M2**, +7..+12 in
173, 176, 174 and 177 of 200 walks (F minor, F♯ minor, E, E♭). The cause is geometric: M2's walker is the region's
fifth under a pin near T+19, the only entry from which a five-bar walker stepping down a step a bar closes on I
(T+10 in minor, T+14 in major), while G8 holds M1 at T+2..T+6. With `member: third` both minor gate pieces enter the
departure on the applied dominant's third (F minor G2 under E♭ major; F♯ minor G♯2 under E major), the major ones
likewise (E: A♯2, E♭: A2), where `member: nearest` put the minor ones on a 6/4. Every walk count, realisation count
and identical-bar weight of all 102 placements is unchanged by `third` (`S\out\sweep_diff.txt`); 204 sampled
checker lines 0 errors. It doubles the leading tone in the fall's upper ranks (F minor G2 … G3), as in 1010/1 bar 13.

**Measured cost** (A's M008 counter, `S\out\m008.txt`): G1, G3–G7 and M's `departure_bass` add +27 statements over
10 modules; the largest is `solo_line_passage_rules` 29 → 39, then `domain_passage_rules` 27 → 32 and
`domain_frame_rules` 58 → 61. G2 adds 2 (measured in `chaz\tree_g2`). G8's `member`, the piece count (§7.0) and the
required `anchor` add about +8 more [estimate]. Every module stays ≤ 80 and every function ≤ 30 (the largest,
`SurfaceRules.__post_init__`, 15). No new `common/domain_*` module is needed and `common/domain.py` is untouched
before commit 6.

**The reach test at commit 5** (Chaz fix 6): reach counts FUNCTIONS and is violin-only until commit 6. Any function
reached only by a cello value (a helper for `member: third`, for `above_tonic`, for `distinct`) would fail it at
commit 5. Each cello-only value is therefore written as a branch inside the function that already implements its
record's other values, or lands at commit 6 with its first user.

**As built (commit 5, 2026-09-25).** G1-G8, the piece count, the required `anchor` and the mandatory records as
specified, the violin stating V1's value for each (`violin_prelude.md` §11.16 lists every restated record and its
provenance). Facts the design did not fix, none a redesign:
- **One label writer, no parser.** Every per-metre table -- the head POOL in `frame.yaml` (G3) and the figures,
  heads and summit run in `passages.yaml` (G1) -- is read by `solo_line_passage_rules.by_metre`, which writes each
  pool metre's label (`'3/4'`) and holds the table to exactly those keys (a `note` beside them is prose). The
  prototype's two `_metre` label parsers are gone rather than merged (A007).
- **`departure_bass` is one record**, its value `{near, member}` like `walker`'s, both keys required (L031).
- **The admits take the slice's `PassageRules`.** `frame_admits` and `ranks_hold` read `other`, `spacing` and the
  departure bass from it, one argument where the prototype threaded two keywords (and G8 would have added a
  third); the re-fits (`other_rank`, `fall_voicing`) take the scalars, as they are memoized. G8's root read is
  `solo_line_frame_walk.bass_classes`, the one definition the admits and `_free_bass` share (reached by
  `nearest`, so the reach test holds at commit 5).
- **G2's refusal names V1's case** (*"its bass ONCE, on slot 1 when P is the bar"*), so V1's two fall
  must-rejects keep their match text as well as their cycles: the harness's node ids embed the match text, and
  every set-V id survives (§7.10's "only their match text changed" was not needed). G2's two new 16-slot cycles
  sit beside them in the violin's expectation file with their own text; the admitted every-beat fall is its
  `cycles.admitted`.
- **A witness names its movement first** (`BWV nnnn/m`): the piece count needs the prefix, so a witness without it
  now refuses, with its own must-reject.
- **The cello-only branches are tested at commit 5**, on the violin's gate, by `tests/solo_line_frame_values_test.py`
  (`above_tonic` puts D above T on its pitch class; `distinct` never admits W's or P's pitch class and narrows
  `far` somewhere in the gate; `third` reads a major and a minor third from the chord and refuses a diminished
  triad and an unvoiced third with no fallback). Set V gains this file from commit 5.
- **Cost, measured** (the repo's M008 counter): +59 statements over the eleven edited modules (the estimate was
  about +37), every module at most 62 and every function at most 18: `domain_frame_rules` 58 → 62,
  `domain_passage_rules` 27 → 36, `solo_line_frame` 27, `solo_line_frame_keys` 40 → 46, `solo_line_frame_rules`
  45 → 51, `solo_line_frame_walk` 42 → 61, `solo_line_passage` 51, `solo_line_passage_gesture` 47 → 49,
  `solo_line_passage_ranks` 26 → 28, `solo_line_passage_rules` 29 → 38, `solo_line_frame_records` 49 → 51.

**Not built in C1** (each measured, each a named C2 candidate):

| Item | Designer | Why not now |
|---|---|---|
| An apex rule shape `{reference: top_open, offset: 10, side: at_or_under}` | A (G3) | It is a `max` in instrument clothing; it refuses 8 of 24 tonics and sets the apex EQUAL to T+24 (the head's first note) in 7 keys (`A_arch\coords_probe_out.txt`). The violin's T-relative law stays; its register cost is stated per gate key (§7.2) |
| Ordered pedal criteria `[open, above_tonic, lowest]`, tonic pedal on the open string | A (G4) | Only D and D minor need `open` (tonic D3 = T+12, which breaks the Q4 head condition 2); neither is in the gate. `above_tonic` alone gives the dominant T+7 in all 23 keys |
| A head of length 0 (`heads:` per section) | A (G7) | Needs a statement-return gesture and a walk tie (1010/1 82–87 = 1–6); the walk module is at 80/80 |
| Removing the minor-pin refusal | A (G8) | C1's pools never reach it: 0 of 36 minor placements (M §4) |
| A 4/4 summit resolution rule | A (G9) | Not needed: the per-metre `summit.run` of 11 steps fills the 4/4 bar in every key; 0 surface failures over 102 placements |
| **A walker-entry record, `walker.entry: third`** (the pin passage's walker enters on the region's third) | Lessons critic A1–A3, measured here | It cures the M1 → M2 rise (≥ +7 in 0–19 of 200 walks, against 173–177) and the 6/4 opening (I6 in 200/200), but moves the bare bar to the MIDDLE of every pin passage (the walker crosses the pin's pitch class at bar 3; 200/200), roughly doubles the leaps over an octave (27.0, 34.0, 52.5 and 27.0 per piece against 15.0–20.5; E major ≈ 0.12 of intervals, above 1010/1's 66 in 91 bars), and drops the late home walker BELOW T (E: G♯2 → C♯2, onto the C string). `reviser\out\probe_entry_third.txt`, `registered_entry_third.txt`, `late_third.txt` |
| **A rising free bass** (`departure_bass` moving to the nearest voiced member above, every bar after the entry) | Lessons critic A1 ("M2 continues M1's floor"), measured here | It cures the M1 → M2 rise completely (0 of 200 walks ≥ +7; the census exact and error-free in all 102 placements, `census_all24_rise.txt`), but the voicing at spacing 7 follows the bass up and M1's highest note reaches apex − 2 in 174 and 177 of 200 walks in E and E♭: the violin's D3 "peak spent early", which cost the violin's G piece its summit credit. `reviser\out\probe_rise.txt`, `m1_rise.txt` |
| **A 4/4 pin cycle on the half-bar clock** (`[W P O P][O P O P]` ×2: the walker only on slots 1 and 9) | Lessons critic A4, measured here | With three ranks and the pin on every even slot, W only on slots 1 and 9 forces a P–O alternation through beats 2 and 4; E major's M2 then loops a 2-event cell 12 times across bars 18–20 and **the backstop refuses the line** (`census_gate_r1.txt`). In 3/4 no three-rank stopped cycle puts W on beat heads only except the one-beat rut the loader refuses (1009/1 62) |

### 5.5 The deletion map (commit 6; slice D §3, corrected by A §4 and Chaz §3)

| What | Count |
|---|---|
| `solo_line_*` modules, whole: the weave and its engine (12, 556), the R10 rules island (9, 300), the model-file readers (5, 227), the S4d cell path with #0492's reds (12, 518), the synth island + conjunct (4, 156) | **42 modules, 1,757 stmts** |
| Trims in kept modules: `solo_line_plan` 70 → 13, `solo_line_trace` 60 → 4, `solo_line_tiles` 45 → 21, `walk_anchors.pinned_bars`, `slice._KINDS`, the registry's weave line | ~143 stmts |
| **The walk's device path** (Chaz fix 5): the device loop in `solo_line_walk_rules._links` (`:90-98`), `PlanDevice` (`domain_model_parts.py:123`), `WalkPlan.devices`, `FrameWalkView.devices` (`domain_frame.py:97`). Production-dead once the frame passes `devices=()` and commit 3 retires the model plans' tests; kept for V4 it would be untested code (lesson 8). V4 rebuilds devices on the frame's own plan | ~15 stmts [estimate] |
| `common/domain_*` whole: `model_plan, archetype, form_rules, synth, synth_spans, bass, clock, top, weave, devices` | 10 modules, 353 stmts |
| Domain trims and field plumbing (`domain_figure` → `LineNote`, `domain_model_parts` −`PlanApex/PlanClose`, `FormalPlan`/`PlanSpans` −`model_plan/bass/top`, `ResolvedBrief.figure_hold_windows`) | ~53 stmts |
| **src total** | **≈ 2,320 stmts** (`theory/melodic_motion.py` stays: the kept strands miner imports it) |
| Tests deleted: `solo_line_{archetype, bass, conjunct, devices, line, plan, rules_plan, synth, weave_figure, weave}_test.py`, `analysis/cello_prelude_{bass_rules, model, form}_test.py`, `solo_line_fixtures.py` | 14 files |
| **Tests re-grounded** (Chaz fix 2; A §3.6, dropped by the first draft): `tests/solo_line_engines_test.py` (set V; imports `solo_line_weave_engine._walk_grammar` and `tests.solo_line_fixtures`) onto the one-engine registry; `tests/solo_line_test.py` (imports `drawn_model`, `model_bars`, `model_files`) onto a frame plan. Otherwise both are ImportErrors at collection | 2 files |
| Data: 19 grammar YAML in `cello_prelude/`, `data/models/cello_prelude/` (3 files) **and `data/models/_readme.md`** (the directory is then empty), 12 mined YAML (`archetypes, cells, checker_calibration, devices, dissonance, form, shape, style, succession, surface, texture, voices`) | 35 files |
| Tools: `mine_cello_prelude_{archetypes, cells, checkcal, devices, dissonance, form, shape, style, succession, surface, texture, voices}.py`, `probe_cello_prelude_voices.py`, **`probe_figure_hold.py`** (weave-only: it parses `L1 Weave` trace lines) | 14 tools |
| Genre key `figure_hold_windows`: removed, and added to `brief_resolver_genre._RETIRED_KNOBS` so a stale `.brief` is refused with the house message | 1 |
| **Kept under R7:** the census chain, 8 miners (6,261 stmts), 8 mined YAML + `provenance.json` | `walk_free.yaml`'s cited source and the only hand-read root grid |

**Import proof before the commit:** `pytest --collect-only -q tests -p no:cacheprovider` (0 collection errors); the
study's static closure over roots `driver`, every tool and every test (no import resolves to a deleted path, no kept
module orphaned; `chaz\closure.py` found 27 dangling imports, every one in a file this map edits once the two tests
above are added); `rg` for every deleted name over `src tools tests data workflow docs CLAUDE.md` (hits only in the
bannered docs and archives). `solo_line_walk_inputs_test` then holds the chain to TEN fields, not eleven.

**Old docs are bannered SUPERSEDED, not deleted** (A's D-A8): `cello_prelude.md` stays the design record of the walk
chain both preludes run (S8.11–S8.12); with `cello_prelude_rules_layer.md` and `cello_prelude_phrasing.md` it is the
corpus measurement record 133 files cite.

**As built (commit 6, the deletion).** The map held; measured with the repo's M008 counter on the tree before the
deletion and after it:
- **Deleted whole:** the 42 `solo_line_*` modules (1,757 statements) and the 10 `common/domain_*` modules (353):
  2,110 statements in 52 files. **Trimmed:** 240 statements over 14 kept modules -- `solo_line_plan` 70 → 13,
  `solo_line_trace` 60 → 4, `solo_line_tiles` 42 → 16 (`to_midi` went too: its callers were all the weave's),
  `solo_line_walk_rules` 42 → 17 and `solo_line_walk` 80 → 78 (the device path), `solo_line_walk_anchors` 61 → 57,
  `solo_line_slice` 15 → 14, `domain_figure` 37 → 10, `domain_model_parts` 69 → 36, `domain_form` 24 → 21, `base`
  59 → 56 and one each in `domain_brief`, `domain_frame` and `domain_walk_plan`. **src 51,570 → 49,220: 2,350
  statements removed** (the estimate was about 2,320). Every edited module stays within M008 (the largest,
  `solo_line_walk`, 78; its largest function, `step`, 17).
- **Files deleted: 108 in this half** -- 52 src, 7 tests (the other 7 of §5.5's 14 went at the flip, which could not
  collect them), 14 tools and 35 data files (19 grammar YAML, `data/models/` whole with its `_readme.md`, 12 mined
  YAML). The census chain's 8 miners, 8 mined YAML and `provenance.json` are kept (R7).
- **The device path went whole**, not only its loop: `BarRule.refused` and `BarRule.in_device` were empty and
  False on every frame, so the walk's `step` lost the two branches they fed and `_links` returns the static
  pedals' holds alone. The walk test's two device refusals went (70 → 68 items); the walk-inputs test holds the
  chain to ten fields and drops its model-plan field check (`solo_line_frame_test` holds `FrameWalkView` to
  `WalkPlan` field for field, and its count of the Protocol's fields goes 11 → 10: the one line the prediction
  missed, caught by its first run), 13 → 12.
- **Two follow-throughs the map did not list:** `solo_line_slice.slice_dir` lost its `kind` parameter (one kind was
  left, `grammars`; the refusal's text is unchanged), and the walk anchors' `tonic_bars` and `dominant_bars` became
  module-private (their other reader was the deleted `pinned_bars`).
- **The two renamed tests:** `tests/analysis/bowed_prelude_grammar_test.py` gates `walk_free.yaml` alone, its
  reference stamp `walk_free.yaml`'s own `corpus.stamp`; its sum fixture moved from the deleted `style.yaml` to
  `census.yaml`'s per-prelude hand spans (33 + 65 = 98). The stamp red is gone with `walk.yaml`.
  `tests/analysis/solo_line_rules_piece_free_test.py` holds every rule file of every declared slice (the list, its
  skip and its shrink check gone), and `check_the_form_rules_are_on_the_clean_side` reads every `frame.yaml`.
- **The retired knob:** `figure_hold_windows` left `ResolvedBrief`, the resolver and `_READ_BY_RESOLVER`, and
  `brief_resolver_genre._RETIRED_KNOBS` refuses it with the reason.
- **The import proof:** `pytest --collect-only -q tests` collects 7,591 with 0 errors; the closure
  (`scratchpad\build6b\closure6b.py`, chaz's `closure.py` adapted to read the deleted domain names from the pre-deletion
  tree and to check the trimmed names) finds 0 imports of a deleted module or name and 0 new orphans (the 13
  orphans before and after are `vendor.barok` modules); no def in a kept `solo_line_*` or edited domain module
  is unreferenced. The name scan (`scratchpad\build6b\scan.py`) finds the deleted names only in the three bannered docs,
  this design, the archives and `workflow/completed/`, plus the dated build records that name what they built
  and now say it was deleted (`violin_prelude.md`'s V1 record, `algorithmic_fingerprints.md`,
  `fingerprints_w4_octaves.md`, `prelude_voices.md`, `workflow/continue_code_drain.md`) and the one functional
  mention, the retired knob's own entry.
- **The gate, after the deletion.** The violin screen (six pieces against the branch-point baseline): 18
  `.note/.mid/.trace` files, 0 bytes; each `.brief` 74 → 73 fields, differing exactly in `walk_grammar` (commit
  1) and the lost `figure_hold_windows: 0`. Set V and the harness under both genres, one file at a time: frame
  census 210, frame 33, frame rules 61, frame swap 34, passage 144, passage rules 36, reach 2 (the union finds no
  dead def), passage census 66, engines 21, walk 68, walk inputs 12, quality 41, frame values 10, repetition
  pedal 28, brief keys 12, valve 12, promotion 17, `solo_line_test` 11 -- all passed. Anti-copy 30 and Bach
  through the checker 16 RAN on `canonical.db` (`SERENDA_CORPUS`), 0 skipped; the brief round trip 15; the 15
  roster sweeps green, none composing the cello in B major. Node ids against the flip's: every one kept but the
  deleted files' parametrisations and the checks named above.
- **Owed to the operator, not done:** §7.9's `CLAUDE.md` row. The build ran under a delegated session whose
  harness refuses an agent-directed change to `CLAUDE.md`, so the row still points at
  `cello_prelude_rules_layer.md`, whose SUPERSEDED banner now names this design and says R10 still binds. The
  row it should read: *"The solo cello prelude | `docs/Tier3_Design/cello_prelude_passage.md` -- the cello on the
  violin's passage engine (C1). **R10 still binds: composing never reads a named Bach piece.** The superseded
  `cello_prelude.md` (its S8.11-S8.12 the walk both preludes run), `cello_prelude_rules_layer.md` and
  `cello_prelude_phrasing.md` are the measurement record."* **Done since:** `CLAUDE.md`'s cello row now points at
  this design and states that R10 still binds.

---

## 6. Stages

### 6.1 The stages

- **C0 · Infrastructure, violin-neutral** (commits 0–5, §7.11). The plan; the harmony move (F2); the test harness per
  genre; the walk tests re-grounded on frame plans and `walk_free.yaml`'s unread `downbeats:` block stripped; the gate
  tools committed (anti-copy with the landmark rule, Bach through the checker, the read protocol); the violin-neutral
  records G1–G8 with V1's values, the piece count, the required `anchor` and the mandatory records. *Prediction:*
  0 violin bytes, the violin gate census exact at every commit and the violin's 24-tonic census exact at commit 5;
  0 cello weave bytes at commits 1–5. *Stop:* any byte, any count. Commits 0–4 ff to master early (A's D-A11): they
  are the base V1.1 rebases onto.
- **C1 · The cello on the passage engine, with its frame** (commits 6–9). Flip and deletion in one commit; the
  cello's rule files and expectation file; registration and prediction committed before any compose; the read; the
  survivor renames. *Sentence:* the texture sentence (§4.2). *Prediction:* §7.13. *Stop:* §7.14.
- **C2 onward · Bob's top-named fault first.** Candidates, with owners and the evidence already in hand. Every loss
  in §6.4's disposition table has a row here.

  | Fault Bob may name first | Candidate | Evidence / import |
  |---|---|---|
  | Mechanical, bars copied (predicted 1) | **The violin V1.1 laws**: RET (held-run returns), C1 (the close copies nothing but the return), G1 (least-motion lawful path per fall section), S2 | V1.1b design (not built, session paused); when it lands on master the cello states its records; otherwise the same laws enter as cello records. **Before V1.1's C1 law is imported, re-read L7**: the arrival's return of the statement's figure is the ritornello Bob called *"the best thing here"*, and C1 must not delete it silently. **C3 (§12) built C1 in its entry-only, strand form for the cello** (`least_motion_fresh_entry`, with the census law `close`) and the walk's holds per pedal (`pedal_holds`): it reaches the 8 arrival copies and 2 of the 3 lone holds of the C2 read, and removes L7 (faulted 4 of 4, credited 0 of 4 in C2). It leaves the statement returns (a register plan, R3's class: the operator's question), C 4 = 3 (a held V over the tonic pedal) and the approach = M1 copies |
  | Stasis in the pin bars (predicted 2) | A walker, or the other rank, that moves every BEAT inside the pin passage (a cello `pin.open`/`pin.stopped` whose free note changes per beat) | 1007/1 31–36 moves its free notes every beat; 1009/1 45–60 in 14 of 16 bars (1009/1 47: G2 C4 D4 C4 \| G2 B3 D4 B3 \| G2 A3 D4 A3) |
  | Too short; nothing pulls (predicted 3) | Applied SEVENTHS at the departure; devices inside the frame (violin V4); lengthening past F9 | Bach's departure dominants are seventh chords in 5 of 6 (1007 A7, 1008 C7, 1010 F7, 1011 B♭7, 1012 E7; slice B §1) |
  | The bass: the floor rise into M2, the pin bass off the clock, the 6/4 opening and bare last bar of the pins (predicted 4, 5) | A bass line with direction through the departure (L14), planned jointly with the pin register; shorter pin walkers | Measured candidates refused for C1 in §5.4 (third entry; rising free bass; half-bar pin cycle), each with its cost. 1009/1 24–26 (a three-bar walker, E3 E♭3 D3, once a bar on slot 1) and 35–36 (two bars) |
  | Register, the whole-span arch (L3) | The instrument-coordinate register (violin V3): a mid-piece trough and a long climb, the pin register planned with the departure; D and D minor on the open D3/A3 pedals (A's ordered criteria) | M §7.3: C, C♯, D, Cm, C♯m, Dm, E♭m bottom-heavy; G, A♭, A, B♭ high; L3 *"a real sag … then a long climb"* |
  | The summit (the 3/4 flick; the bare 4/4 scale) | **CL**, a climb alternating with the open or stopped dominant, starting in the approach's last bar, and **HP**, the held figure over the dominant pedal at the summit (L9, L10) | CL: 1007/1 37–38, 1008/1 43, 1012/1 70–73; HP: 1007/1 39–41, 1008/1 44–47, 1011/1 164–170 (slice B §2c) |
  | The pin as the TOP voice (L8) | A pin cycle whose pin is the highest rank, the walker and the other below | 1009/1 24–26 and 35–36, 1011/1 80–87 and 164–170, 1012/1 5–6 and 94–95 |
  | The key late (the heads omit degree 7) | A (member, −1) leading-tone step in the heads | V1's B♭ read: *"The bar-1 run leaves out A"* |
  | The opening/return | h = 0, the statement from bar 1, with a statement return | 1007/1, 1010/1; needs a walk tie |
  | The close | A chord final (R3; `max_simultaneous: 2`) | 5 of 6 cello finals are chords of 3–4 notes |
  | "No melody on top" | The soprano as a directed line (the compound-melody goal); a sequence object (L11) | Operator 09-19, 09-20; V1.1b dropped S1; L11 *"Bars 20-21 are a real sequence"*, L12 contrary motion |
  | — | Minor pin regions; minor-late; quaver grain and 12/8 | 1009/1 24–26, 1011/1 80–87; 1010/1, 1012/1 |

### 6.2 The common gate, in order (F8)

Prediction written and committed → ONE compose per registered (key, seed) → the pipeline checker, 0 errors (E010) →
the anti-copy gate, 0 HARD hits, the landmark report equal to the committed list → blind Bob, one piece per reader,
`.note` and `bob.md` only, asked the COPIED question (D-b) → Chaz (architecture; every predicted credit matched to
Bob's own words, quoted, never inferred; the COPIED adjudication applied as fixed in §7.14). Renders to
`d:\downloads\serenda\OURS_cello_v1\` after the read, the new pieces alone, never an A/B.

### 6.3 The landing rule (quoted in each landing commit)

A stage lands when all hold: (a) the violin screen is 0 bytes at the rebased tip and the violin census tests are
exact; (b) 0 checker errors and 0 anti-copy HARD hits on every registered piece; (c) Bob rates at least 3 of 4 FIT,
no read's TOP fault is a stop-9 category, and no read names a COPIED passage under the §7.14 adjudication (in C1, or
the pre-registered alternate clears it, §6.5 (ii)); for C2+,
before/after reads of the same registered pairs show the target fault gone, no credited sentence lost and no new
fault ranked above it; (d) the record is honest: credits quoted piece by piece against the prediction, "k of 4 FIT",
every missing predicted credit recorded as missing. If the stage's own sentence is refused: stop and re-analyse,
never tune a knob. Bob is refuted only by measuring the same thing at the bars he named.

**From C4 on, the gate is re-read by the operator's ruling of 2026-09-28** (answering §12.4's gate question with
*"Both changes"*: Chaz's two changes together). In (c):
- **Reads.** Each registered piece is read by THREE independent blind Bob readers (the ruling says two or more; three
  gives a strict majority). Each reader gets `bob.md` and one `piece_X.note`, is asked the COPIED question, and sees no
  other read. Letters are shuffled per reader.
- **The count.** A piece is FIT when at least 2 of its 3 reads rate it FIT. The stage needs at least 3 of 4 pieces FIT.
- **The TOP fault.** A stop-9 category fails (c) when it is the top fault in a majority of a piece's reads.
- **COPIED stays strict.** Any single read that names a COPIED passage (adjudicated per §7.14) triggers §6.5 (ii) as
  before.
- **The C2+ clause is read at the stage's CHANGED BARS only.** They are registered before the compose: every bar whose
  notes the stage can move, per pair. There, for each piece, in a majority of its reads: the target fault is not named;
  each credited item located in those bars (the last landed read's ledger) is credited again; and no new fault ranks
  above the target. Bars the stage did not change are not re-litigated.
- (a), (b) and (d) are unchanged. (d) records every read, with "k of 4 FIT (majority of 3)" and each read's verdict.

C4 was shelved before any read (§13.3), so this gate has never been exercised. The operator's later process-weight
defaults (`workflow/way_of_working.md` § *Process weight*, 2026-10-01: one critique round, Bob spot-checks) came after
it. A later cello stage states in its design which of the two it takes, and why.

### 6.4 Ledgers (in the committed design doc)

- **Credited sentences.** The C1 ledger starts at the read: every sentence Bob credits, per piece, re-read on the
  same pairs before any later landing.

  **The C1 ledger** (the read of 2026-09-25, §7.16): **30 credited items.** The pairs are A = E major 1002, B = F
  minor 1006, C = E♭ major 1012 and D = F♯ minor 1002. Each row gives the sentences Bob credited the item by,
  verbatim (Chaz's matching, `scratchpad\c1\adjudication.md` §4), and the counter-fault the same read names beside
  it. A later landing re-reads these on the same pairs: no credited sentence lost.

  | Piece | Item | Credited by (Bob, verbatim) | Against, in the same read |
  |---|---|---|---|
  | A · E | (a) | *"The key is E major. It is strongly implied inside bar 1 and certain on the downbeat of bar 2 (E2 under G#3-E3-B2)."*; *"It drops onto low E2 at bar 2, where a broken-chord figure over an E pedal begins."* | — |
  | A · E | (b) | *"Bar 26 is bar 1 and bar 24 is bar 2, so the listener hears the piece come home."* | — |
  | A · E | (c) | *"Bars 2-6: an E2 pedal on beats 1 and 3."*; *"Bars 20-23: a B2 pedal on beats 1 and 3."* | — |
  | A · E | (d) | *"Chords connect smoothly, with common tones held and the other voices moving by step (for example 2->3: G#->F#, E->D#)."*; *"When the harmony changes, the figure is moved unchanged onto the new chord."* | *"It does not change shape, register or pace for a stronger moment"* |
  | A · E | (e) | *"In bars 7-11 the lowest line walks down by step, B2-A2-G#2-F#2-E2, one note per bar, and lands home. It is a real bass line with a direction."*; the fixed voice: *"Bars 7-11 still drone on E in the middle."* | *"the middle E3 sounds on every other semiquaver for five bars (about 40 strokes)"* |
  | A · E | (f) | *"It is approached well."*; *"Bar 23 then runs a single scale from B2 all the way up to G#4"*; *"Then a single scale runs up to G#4 and tips down into low E2 at bar 24. The return is earned."* | *"The high point is a flick, not a landing."* |
  | A · E | (i) | *"Bars 2-6: an E2 pedal on beats 1 and 3."*; *"Bars 1 and 26 have no separate bass"*; *"Overall the bass is pedals plus two falling five-note walks: E pedal -> walk to E -> A# -> B -> walk to B -> B pedal -> E."* Scope: *"It is a real bass line with a direction"* covers 7–11, where the bass is off the clock | *"the cello's bottom is empty for four bars"* (15–19) |
  | B · Fm | (a) | *"The key is F minor. It is clear by the end of bar 1 (Ab-G-F with Db) and settled at bar 3 (low F with Ab-F-C above)"*; *"Bars 3-7: the low F is held as a pedal while the chords above it move away and come back."* | — |
  | B · Fm | (b) | *"The two-bar spiral descent of bars 1-2 returns verbatim at bars 22-23 to frame the piece."* | *"It ends by rewinding rather than by concluding."* |
  | B · Fm | (c) | *"Bars 3-7: F2 pedal, sounded once per bar on beat 1 only, under changing harmony."*; *"Bars 16-19: C3 pedal on beat 1, one bar each."* | — |
  | B · Fm | (d) | *"In bars 3-10 and 16-18 the figure keeps exactly the same shape ... and simply takes the new chord's notes. Shared notes stay put and the others move by step, so each change sounds like inner voices shifting under the hand, not a jump."* | — |
  | B · Fm | (e) | *"Bars 11-15 are the best passage. An inner Ab3 rings on every other semiquaver while the bass walks down step by step, Eb3-Db3-C3-Bb2-Ab2"*; *"The effect is a bell over a descending floor, and it is idiomatic cello bariolage."* | — |
  | B · Fm | (f) | *"The approach is long and well made"*; *"Then a single rising scale from Ab3 to Ab4 over the low C, with D and E natural, bursts to the top."*; *"The summit comes about four-fifths of the way through and is properly prepared."* | *"The summit has too little height above the start."* |
  | B · Fm | (g) | *"The real cadence is at bar 19 into 20: dominant pedal, then a root-position low F."*; *"bar 16 returns at bar 18 (dominant - tonic six-four - dominant)"*; *"sighs down a semitone to G4 over the dominant, and falls into a clean root-position close on F2 at bar 20."* | *"The leading tone E4 at the top of the cadence goes down to C4 and never resolves upward in its own register"* |
  | C · E♭ | (a) | *"The key is never in doubt"*; *"Key: E♭ major, heard at bar 2 and confirmed at bar 3."*; *"Bars 2-6: an E♭2 pedal"* | bar 1 only: *"so it does not yet name a key: it could be E♭, A♭, C minor or F minor."* |
  | C · E♭ | (b) | *"The frame closes neatly: bar 1's run comes back at bar 21, and the last note is the E♭4 the piece began on."* | *"the last three bars feel like déjà vu rather than an ending."* |
  | C · E♭ | (c) | *"Bars 2-6: an E♭2 pedal, struck once per bar on beat 1"*; *"Bars 15-18: a B♭2 dominant pedal, on beat 1 only."* | — |
  | C · E♭ | (d) | *"When the harmony changes, the figure keeps its exact shape and only swaps pitches."*; *"Where the figure moves between neighbouring chords the inner notes mostly step (bars 2-3, 5-6, 8-9, 15-16-17)."* | the lurch at 6–7: *"The bass jumps up an augmented fourth, E♭2 to A2."* |
  | C · E♭ | (e) | *"Bars 10-14 hold the one genuine line in the piece: the bass walks down F3-E♭3-D3-C3-B♭2 under a B♭3 pedal struck in alternation. It is an idiomatic texture and a clear change from the opening figure."* | *"B♭3 is struck on every other semiquaver for five bars, 30 times in all."* |
  | C · E♭ | (f) | *"The line gets there by the only rising scale in the piece, G3-A♭3-B♭3-C4-D4-E♭4-F4-G4 over the B♭2 dominant pedal."*; *"its only upward rush (bar 18) climbs to the single highest note, G4, placed late"* | *"It registers as a flick, not a summit."* |
  | C · E♭ | (g) | *"a dominant pedal with its seventh, then home. The home-coming is a real root-position cadence, B♭2 to E♭2 across bars 18-19."*; *"Placing it late, on the dominant seventh just before home, is right."* (no six-four named: he hears the peak on V7) | *"so the one real cadence carries little weight."* |
  | D · F♯m | (a) | *"The downbeat of bar 2, F#2 under A3-F#3-C#3, names F# minor. The E# over the held F# in bar 4, resolving to the tonic in bar 5, confirms it."* | *"Bar 1 alone does not name a key."* |
  | D · F♯m | (b) | *"The frame is clear: bar 1 returns at bar 21, and the last note is the first note, F#4."* | *"The whole close in bars 19-21 is pasted in."* |
  | D · F♯m | (c) | *"in the main figure (bars 2-9, 15-17, 19-20) the bass sounds only on beats 1 and 3, the same pitch both times, so it never moves inside a bar."* | — |
  | D · F♯m | (d) | *"When the harmony changes, the figure is simply moved onto the new chord at the barline, unchanged. In bars 2-5 and 15-17 the upper strands move to the next chord mostly by step, so the chord changes connect smoothly."* | the block slide at 6–7 (his fault 4) |
  | D · F♯m | (e) | *"walks down E-D-C#-B-A one step per bar in bars 10-14"*; *"At bar 10 the figure changes to a four-note bariolage cell around the open A and stays the same for five bars while only the bass walks."* | his fault 1, *"The piece parks on A major for seven of its 22 bars."* |
  | D · F♯m | (f) | *"In bar 18 a two-octave scale in the rising form of the minor, with the D# and E# that make it bright, runs from C#3 up to A4 over the held bass C#. It is the best bar in the piece."*; *"The peak is earned and well placed, 18 bars into 22."* | — |
  | D · F♯m | (g) | *"holds a dominant pedal in bars 15-18 and cadences squarely on F# at bar 19."*; *"The structural cadence is bar 18 to bar 19: the C# pedal resolves to F#."*; *"The peak is earned and well placed"* (no six-four named) | *"after bar 19 the dominant never returns in the bass."* |
  | D · F♯m | (h) | *"Bars 10-14 are a real bariolage, crossing strings around the open A."* | *"The inner A3 sounds on every other semiquaver for five bars"* |
  | D · F♯m | (i) | *"The bass line is sound. It holds a tonic pedal for 5 bars, walks down E-D-C#-B-A one step per bar in bars 10-14, holds a dominant pedal in bars 15-18 and cadences squarely on F# at bar 19."*; *"the bass sounds only on beats 1 and 3"*; *"It is a well-shaped bass line"*. Scope: *"In bars 10-14 it sounds on every beat, four times a bar, and there it is heard as a line."* | — |

  **Recorded missing:** A · E (g). He names the dominant pedal but no cadence: *"the close is framed and settled rather
  than cadential"*.
- **The cello's historical ledger L1–L16 is carried with a disposition per item** (preservation critic E-a; slice C
  §1). A KEPT or PARTIAL item binds a later stage the way a C1 credit does: a stage that touches it re-reads it. A
  LOST item has a named stage.

  | # | Credited sentence (short) | C1 | Why | Stage |
  |---|---|---|---|---|
  | L1 | op: *"a good start … very close to plagiarism of bwv1007"* | KEPT (frame), risk managed | Frame from witnesses, figures ours; no piece lays a source plan on the source's pedal pitches (G minor dropped); landmark lists | the COPIED question |
  | L2 | Bob: re-fit onto each chord; pedal alternation in the dominant block; falling scale; struck tonic | PARTIAL | `refit.fall: least_motion`; approach = fall over D. No scale object; the final is a rise | the close (R3) |
  | L3 | Bob: *"it genuinely goes somewhere … a real sag … a long climb"* | LOST | No whole-span register plan; the summit is one bar at ~0.85 | register (V3) |
  | L4 | op: *"1001 tempo is perfect"*; *"one voice jumping around"*, *"plodding"* | PARTIAL | 3/4 at 59 is the praised rate; 4/4 at 59 unheard; bass → top leaps in every fall bar (predicted fault 6) | operator's async veto |
  | **L5** | op: *"starting to hear 2 voices well"* → **"the dog's bollocks"** | PARTIAL, **tested** | The half-bar clock in the 4/4 falls; not in the pins (measured, §7.4); the approved figure's contour replaced for anti-copy. Release item (i) tests the percept in F♯ minor and E | item (i); pins: C2 "stasis"/"bass" |
  | L6 | op: *"2 melodies, a soprano and a bass"* | PARTIAL | Bass half kept; soprano not built | C2 soprano |
  | L7 | Bob: the FIGURE *"the best thing here"*, a ritornello | KEPT | Held cycles; the arrival's bar 1 = the statement's bar 1 | guard on V1.1's C1 law (§6.1) |
  | L8 | Bob: bariolage, the recurring pitch a fixed UPPER voice over open strings | PARTIAL | Open PEDAL in F♯ minor only; the pin is always the middle rank (`other_pitches` puts O opposite W) | C2 "pin as top voice" |
  | L9 | Bob FIT: tonic pedal figure returns; dominant pedal and cadential 6/4 peak; real cadence; both pedals open | PARTIAL | The frame clauses in all four; no gate piece has an open tonic or dominant pedal now; the HELD 6/4 over the pedal becomes a one-bar run | C2 HP/CL |
  | L10 | Bob: open G under IV and V7; a real pedal on the open D string; the most cello-like bars | LOST in C1 | No gate piece sounds an open tonic or dominant pedal (G minor dropped for copy) | register (D, Dm on open D3/A3) |
  | L11 | Bob FIT: pedal on the bottom C; a real sequence; one figure over I6-ii-V; climb | PARTIAL | Pedal, held figure over a moving bass, run, one chord a bar kept; the sequence lost | C2 devices (V4) |
  | L12 | Bob: held upper note climbs while the bass falls; minor-side colour | LOST | No soprano object; one applied dominant, in M1 | C2 soprano, sevenths |
  | L13 | Bob: opening returns; D pedal; V7-I | KEPT (V triad) | Frame | C2 sevenths |
  | L14 | Bob: *"the lowest notes do make a bass line that goes somewhere"* | PARTIAL | Only the pin walkers and M1's free bass move | C2 "bass line with direction" |
  | L15 | op: *"preludes are no worse"* | n/a | a no-regression ruling | — |
  | L16 | op: *"final cadence note missing"* → *"fixed sounds right"* | KEPT | T lowest on the arrival downbeat; the final rise ends on T+24, held | — |

  **At the C1 read** (§7.16):
  - **L5** is tested and not refuted. Item (i) is credited in both 4/4 pieces, with its scope recorded: the bass is a
    line across bars, and inside the bar only in the off-clock pin bars.
  - **L7** is credited in E major (*"Bar 26 is bar 1 and bar 24 is bar 2, so the listener hears the piece come
    home."*). F minor, E♭ and F♯ minor fault it as a rewind or a paste (B2, C6, D3).
  - **L8** is credited in F♯ minor (*"Bars 10-14 are a real bariolage, crossing strings around the open A."*). F
    minor's stopped 3/4 pin is heard as *"idiomatic cello bariolage"* too.
  - **L14** is credited in E major (*"It is a real bass line with a direction."*) and F♯ minor (*"The bass line is
    sound."*).
  - **L1's risk** is the watch item F♯ minor 2–5 against 1007/1 1–4, adjudicated RESEMBLANCE.

  **At C3** (§12; SYNTHESIS §8, measured on the built tree, conditioned on each C2 read's walk): the items whose bars
  C3 can move, each with its guard. The rest of the C2 ledger's 31 are kept by construction -- their bars are
  note-identical to the reads with P ≥ .956, or the item is the figure, the pins or the frame (C's 9-17 and its
  *"confirmed at bar 3"* with P .987, D's *"A-B-G#-A, F#-F#-E#-F# and C#-D-C#-C# in bars 2-5"* with P .956).

  | Item | Risk | Guard / registration |
  |---|---|---|
  | B (f) *"The peak is saved and it arrives"* | apex − 1 at bar 19, P .186 (the pre-existing class, .099 → .127 over all walks) | registered; a ceiling record is do-not-re-propose |
  | B (g) *"a proper cadential 6/4 (17-20)"* | B's approach is redrawn: `V VI V` (.268) sounds no six-four; `V i x` sounds it at 18 | registered |
  | B's long line *"E4 (17-18), F4 (19)"* | bar 18's top is F4 on every conditioned path | registered (wording) |
  | C (g) *"V, I6/4 twice, then V"* | "twice" was the named hold 19 = 20, which cannot recur; the pedal, the peak and the cadence are untouched | registered |
  | A (g) *"onto a root-position tonic"*, *"a cadential 6/4"* | the arrival is `I ii` (.867), C1's shape when (g) was missing (correlated, not traced); bars 23-27 keep the pedal, the six-four at 24 and the bass B2 → E2 | registered |
  | L7 (the arrival's bar 1 = the statement's bar 1) | REMOVED by the fresh entry | C2 faulted it 4 of 4 and credited it 0 of 4 |

- **Bob's top three faults per piece**, ranked as he wrote them. C1's are in §7.16.
- **Refuted claims** (slice C §2): *"dropped stitch"*, *"no rhythmic broadening"*, *"the chord has no fifth"*,
  *"smeared harmony"*, *"unplayable"* as leap distance.
- **Do-not-re-propose:** slice C §4's 37 items, plus five from this design: a cello "ceiling" record for the apex
  (a band's `max`, §5.4); M's first 4/4 fall draft, whose second half had 1007/1 bar 1's contour `+ + − + − + −`;
  the bass clock stated as "beat heads only" (it admits the violin's must-reject, §5.4 G2); a 4/4 three-rank pin
  cycle with the walker on slots 1 and 9 only (the backstop refuses it, §5.4); and a gate key whose tonic or
  dominant pedal lies on a source's own pedal pitch in the source's plan (G minor, §7.13). **Watch item** (do-not-
  re-propose #16, "surface tables chosen by metre"): choosing 4/4 chooses 1007/1's half-bar signature; the 4/4 fall
  is witnessed for its clock by 1007/1 alone (§7.4). **From C4 (§13.3):** a bar-by-bar causal record for the
  statement's returns (E1's `pedal_returns`): its close entry is unsafe in every placement, it adds unforced re-bassed
  copies, and it re-voiced E♭'s credited bar 3.

### 6.5 Budget and stops

- **Budget** (violin Q9's rule, adopted here): stop and go back to the operator if no piece is FIT after four landed
  stages or five build sessions.
- **Global stops:** a follow-on fault; a second compose of the same change; a surprise; the same top fault surviving
  two landings; E011 on a gap no listener named; any violin byte.
- **C1's one redesign round** (at most one, whichever branch fires first):
  - **(i) Landing (c) fails on quality.** ONE change aimed at Bob's top fault with a named cause, of one of two kinds
    only: replace a `door: provisional` record with a witnessed record, or build a class Bob named (a class with
    two witnesses, e.g. CL or HP). Never move a witnessed value toward a measured band; records are the knobs, and
    this is the only way one may be turned. A new committed prediction; the same pairs composed once more;
    before/after reads.
  - **(ii) Bob names a COPIED passage** (adjudicated per §7.14) whose source bars are on that piece's committed
    landmark list — ANY entry, in pitch or transposed (§10.1, fix 1): that piece is replaced by its **pre-registered
    alternate** (§7.13), composed once and read once; the other three reads stand. F minor has no alternate, so a
    COPIED naming of an entry on F minor's list ends C1 (the shared frame plan was the risk it carried). A COPIED
    naming NOT on the list means the copy instruments failed: stop and re-analyse the landmark rule, no redesign. Two
    or more COPIED namings: C1 stops and reports.
  - If one read triggers both, (ii) runs (a copy outranks a quality fault) and (i) is spent with it.
  - It lands only if (c) then holds and no C1-credited sentence is lost. Otherwise commits 5–8 stay on `s/cello-v`,
    master keeps the rules-drawn cello, the renders are delivered anyway, and the session reports.

---

## 7. C1 as designed

### 7.0 Rulings and door tags

| Id | Ruling | Governs |
|---|---|---|
| Q4 (2026-09-23, violin ear) | *"the opening is the class 1006/1 and 1009/1 share (a two-octave fall T+24 → T through the tonic chord, one or two bars) in a figure of our own"*. A FORM ruling on F4, which both slices share; adopted for the cello under goal-2026-09-24 | `pools.head`, `head`, `apex`, `span` |
| Q2 (2026-09-23) clauses | *"One unbroken running line of semiquavers"*; *"in pedal passages an open string rings again and again against a voice walking by step"*; *"the line climbs to a summit by a run, never a jump"* | `grain`, `walker`, `summit` |
| **op-2026-09-18** | the exact half-bar clock: *"clock2 is very close, starting to hear 2 voices well. final cadence note missing"*, then *"the dog's bollocks. commit,merge,ff,prune"* | the 4/4 `figures.fall`, `pools.metre` 4/4 |
| **op-2026-09-18-register** | *"1002 the tessitura leans heavily to the bottom"* | `spacing` |
| **E-slot** (2026-09-23, violin; quoted as precedent, not re-applied as a ruling) | *"replace E"*: the sharp-key gate slot is a key whose piece touches no 1006/1 landmark (in pitch) | the choice of E for the late slot (§7.13) |
| **goal-2026-09-24** | the /goal delegation; the texture sentence (§4.2) as Bob's acceptance line; V1's released values as the crude first piece's scale (F9) | every cello `door: provisional` and `door: sentence` not above |

**The violin's restated records keep V1's provenance** (preservation critic P7; violin lesson 11). `dominant:
lowest`, `spacing: 1` and `departure_bass: {near: 12, member: nearest}` are tagged `door: provisional, ruled:
goal-2026-09-23` (the violin's own delegation, already in its `rulings:` header since decision (D-c); `pin.near`,
which set V1's departure entry, carries the same tag), each with the note *"restated as a record under
goal-2026-09-24, value unchanged"*. The violin's per-metre records keep their existing witnesses and tags under
`'3/4'`. No violin record cites goal-2026-09-24, and the violin's header does not gain it.

**The loader refuses** (V1's, unchanged): a one-witness value without `door:` and `ruled:`; a `ruled:` id missing from
the file's `rulings:` header; any `min`, `max` or `band` key; a section that does not state `timing` and `applied`
(L031). **New, each with a must-reject fixture:**
- a metre key the pool does not draw, a pool metre with no key;
- a fall whose bass breaks the clock (G2);
- a `dominant`, `other`, `spacing`, `departure_bass.near` or `departure_bass.member` that is ABSENT (P5: each is
  mandatory per slice; measured, a global `member: third` moves all six violin pieces, 
  `preserve\out\violin_Stree_third`), or whose value the engine does not implement;
- **a section that does not state `anchor`** (D4, L031: an anchor is a guard, and "nobody said" must not mean
  "off"). `anchor: none` is the explicit value for V1's rows that had no key (head, statement, approach, summit,
  arrival, return, final on the violin): 0 violin bytes;
- **a record whose witnesses name fewer than two distinct PIECES** (by `BWV nnnn/m`) and that opens no door (B2:
  two passages of one piece are one witness, slice B §2c and violin §6.3). The violin's `lengths.departure` (1010/1
  27–29 and 46–48, noted by V1 itself as "both witnesses are one piece") is re-tagged `door: provisional, ruled:
  goal-2026-09-23` in the same commit: 0 bytes.

**As built (commit 6, the cello's rule files).** Each file's `rulings:` header quotes, dated and verbatim, the
rulings its own records cite: `frame.yaml` Q2, Q4, op-2026-09-18 and goal-2026-09-24; `passages.yaml` Q4,
op-2026-09-18, op-2026-09-18-register and goal-2026-09-24. goal-2026-09-24 quotes the /goal and the §4.2 sentence
without its bracketed sources, so every clause a `goal-2026-09-24` sentence door quotes is verbatim in it. Where
§7.0 gives Q2 the `grain` and the `summit` and §7.4/§7.5 tag the grain and the 4/4 run `ruled: goal-2026-09-24`
(Q2's clause), the per-record tags are built: Q2 is cited by `lengths.summit` alone, the one summit record no
section below tags (V1's own tag). `walker` (two pieces) and `departure_bass` (four) are witnessed laws with no
door; `dominant` is the 5/5 law. The cello's `sections` record cites no ruling (Q11 is the violin's; its order is
witnessed by the record's four pieces).

### 7.1 What C1 must earn, and what it leaves out

**It must earn** the texture sentence's built clauses in all four pieces (§7.13 items a–g), the open-string clause in
F♯ minor (item h), and the approved clock's percept in the two 4/4 pieces (item i). **It leaves out:** a soprano as
a melody; chords at the close (R3, deferred: `max_simultaneous: 2`, §4.4); h = 0; quaver grain and 12/8; the
instrument-coordinate register and the whole-span arch; devices, sequences and archetypes; applied sevenths; pins in
minor regions; CL and HP at the summit; the pin as the top voice; lengths past V1's. Each is §6.1's candidate list.

### 7.2 The frame, in the Q11 order

**Coordinates, from `Scoring` only:** T = the lowest tonic ≥ the lowest open string (C2); D = the lowest dominant
above T (`above_tonic`, T+7 in every key); the apex = the lowest tonic-triad member strictly above T+24 (T+28 major,
T+27 minor), asserted ≤ the compass top (L021). B major refuses at coordinates (D♯5 > D5), as it did in slice A.

**Laws** (the violin's, re-tested on the six cello preludes alone, slice B §1a): the first onset is the tonic (6/6);
the last bar spans T..T+24 (6/6); the top of the last two bars is the highest tonic ≤ the apex (6/6); the apex is
above the top open string and ≥ T+24 (6/6); the departure has an applied dominant and the close goes V→I (6/6); the
dominant pedal lies above T (**5/5**: 1010/1 has no dominant pedal, only a one-bar B♭2 trill at 81); the statement's
first bar is tonic harmony (7/7 in F4: 1006/1 bar 3, 1007/1 bar 1, 1008/1 bar 1, 1009/1 bar 2, 1010/1 bar 1, 1011/1
bar 1, 1012/1 bar 1).

**The apex MEMBER is a door, not a law** (lessons critic B1). The law is "≥ T+24" (6/6). "Strictly above T+24, the
lowest tonic-triad member" is the consequence of Q4 (the head opens on T+24, and the apex is the piece's unique
maximum) and matches 1011/1 alone (1 of 6 on the cello; it fails 1007/1, whose apex is T+24, and 1006/1). The record
is `door: sentence, ruled: Q4`, its note corrected: the first draft's *"the gate keys are chosen for it"* was false.
**Its register cost per gate key**, against the four-string cello apexes 63–67 (5/5, slice B §1a):

| Piece | Apex | Over the four-string ceiling (G4, 67) |
|---|---|---|
| F minor | A♭4, 68 (T+27) | +1 |
| F♯ minor | A4, 69 (T+27) | +2 |
| E major | G♯4, 68 (T+28) | +1 |
| E♭ major | G4, 67 (T+28) | 0 |

**Key choice keeps the note distribution near Bach's band; it does not keep the apex inside it.** Measured per key
(M §7.3, 20 walks × every combination):

| Band | Keys (notes < C3 / share ≥ A3) |
|---|---|
| In Bach's band (median 53–54, < C3 0.12–0.22, ≥ A3 0.23–0.39) | E (.20/.40), E♭ (.20/.38), Fm (.10/.31) |
| Near it | Em (.26/.28), F (.26/.34), F♯ (.08/.49), F♯m (.10/.52; .45 with G8) |
| Bottom-heavy | C, C♯, D, Cm, C♯m, Dm, E♭m (.24–.31 under C3) |
| High | G, Gm (.07/.60; .56 with G8), A♭, A, B♭, Am, G♯m, Bm, B♭m |

**Released keys** (lessons critic C1). The operator's *"tessitura leans heavily to the bottom"* was said of a piece
in C. A gate that avoids the bottom-heavy keys does not test that fault, so C1 is released, in the landing commit
and the runbook's cello bullet, for the four gate keys; every other key composes (102/102 placements, 0 errors) but
the bottom-heavy seven are **named known-faulty** (the operator's named register fault) and the high nine
out-of-family until the register stage; B major refuses. The operator is told (§9.2).

**Pools**, each drawn whole by one `rng.choice` in file order (metre → timing → head):

| Pool | Options | Witnesses / door |
|---|---|---|
| metre | [3, 4] ; [4, 4] | 1006/1, 1008/1, 1009/1 ; 1007/1, 1010/1, 1011/1 bars 1–26, `ruled: op-2026-09-18` |
| timing, major | early ; late | 1007/1, 1009/1, 1012/1 ; 1006/1, 1010/1 |
| timing, minor | early [WEAK] | 1008/1, 1011/1 |
| head, 3/4 | 1 ; 2 | 1009/1 bar 1 ; 1006/1 bars 1–2 (`door: sentence, ruled: Q4`) |
| head, 4/4 | 1 | 1009/1 bar 1, 1006/1 bars 1–2 (`door: sentence, ruled: Q4`) |

**Keys:** home I/i (7/7); departure V in major (1007, 1009, 1012), III in minor (1008/1, 1011/1 bars 15–17; weak).

**Lengths:** statement 5 (1006/1 3–7, 1007/1 1–5); **departure 3 (`door: provisional, ruled: goal-2026-09-24`;
its two passages, 1010/1 27–29 and 46–48, are one piece)**; pin 5 (`door: provisional, ruled: goal-2026-09-24`; the
cello's pin-and-walker joints run 3 and 2); approach 3 (1008/1 43–46, 1011/1 171–174); summit 1 (sentence); arrival
2 (provisional); final 1 (1006/1, 1012/1 last bars). **Length: 20 + 2h early, 25 + 2h late** (h = 1 or 2 in 3/4, 1
in 4/4): 22, 24, 27 or 29 bars.

**Sections** (V1's ten, one change; every row states `anchor`):

| # | Role | Bars | Walk | `anchor` | Surface |
|---|---|---|---|---|---|
| 1 | head | h | I | none | §7.3, from T+24 |
| 2 | statement | 5 | tonic pedal; bar 1 = I | **tonic (new on the cello row; the violin's row states `none`)** | `fall` over T |
| 3 | home (late, major) | 5 | own region, bar 1 = I | pin_opening | `pin` |
| 4 | M1 | 3 | bar 1 = V of X (applied) | departure | `fall`, free bass (G8) |
| 5 | M2 | 5 | bar 1 = I of X | pin_opening | `pin` |
| 6 | approach | 3 | dominant pedal (block) | none | `fall` over D |
| 7 | summit | 1 | V (`cadence − 1`) | none | §7.5 |
| 8 | arrival | 2 | `close` arch, bar 1 = I | none | `fall` over T |
| 9 | return | h | I | none | the head's notes |
| 10 | final | 1 | I | none | T → T+24, the last note held |

The statement anchor removes the second cause of V1's D6 (the walk drew IV or VI under T at the statement's first
bar, clouding the key in the violin's B♭). The first cause, the head omitting degree 7, stays (§7.3).

### 7.3 The opening (Q4)

The six conditions are V1's (violin §11.3): the first onset T+24 with nothing above; nothing below T and T opening
the next bar; every beat head a tonic-triad member; beat heads never rising; 1 or 2 bars; no beat head inside the
head equal to T. Asserted on every compose (`head_faults`). Figures as (member, steps), member 0 = T+24:

- 3/4 h1, h2: V1's (violin §11.3).
- **4/4 h1 (new):** `(0,0)(1,1)(1,0)(2,0)|(1,0)(2,1)(2,0)(3,1)|(3,0)(4,1)(4,0)(5,0)|(4,0)(5,1)(5,0)(6,1)`. In E:
  E4 C♯4 B3 G♯3 | B3 A3 G♯3 F♯3 | E3 C♯3 B2 G♯2 | B2 A2 G♯2 F♯2 → E2: a half-bar figure restated an octave lower,
  no repeated note, no x–step–x, all six conditions (M §2.7).
- Fixtures: must accept 1009/1 bar 1 and 1006/1 1–2; must reject 1007/1 bar 1, 1010/1 bar 1, a one-octave fall, and
  the condition-6 fixture (violin §11.3, unchanged).
- **Every head omits scale degree 7** (lessons critic A8): the steps are +1 above triad members and never reach it
  (no E♮ in F minor, no E♯ in F♯ minor, no D♯ in E, no D in E♭). E♭'s 3/4 h1 is V1's B♭ configuration, where Bob
  missed the key credit (*"The bar-1 run leaves out A"*). Predicted (§7.13); the (member, −1) leading-tone step is a
  C2 candidate, not built, because the 3/4 heads are V1's released figures.

### 7.4 Passages

**Figures** (one list of ranks per beat, a bar long; B bass, T top, U upper, I inner; W walker, P pin, O other):

| Record | Metre | Cycle | Lowest voice's slots | Witnesses / door | Near-miss (must not be the class) |
|---|---|---|---|---|---|
| `fall` | 3/4 | `[B T U I][T U I U][T I U I]` (V1's) | 1 | class F (one rank pattern held ≥ 3 bars, bass on slot 1): 1007/1 1–4, 1010/1 1–22 | 1008/1 bar 1 (a rising arpeggio into a scale) |
| `fall` | 4/4 | `[B T U I][T U I U][B U I U][T I U I]` | 1, 9 | **the half-bar clock is 1007/1 1–4 alone** (G2 at slots 1 and 9); 1010/1 strikes its bass once a bar and is dropped as a clock witness. `door: provisional, ruled: op-2026-09-18` | 1007/1 bar 5 (the held pattern breaks: bass once, the second half a scale) |
| `pin.stopped` | 3/4 | `[W P O P][O P W P][W P O P]` (V1's) | 1, 7, 9 | the class PS has three pieces (1009/1, 1011/1, 1012/1; slice B §2c); **the form, a held stopped pin against a walker down a step a bar, has one: 1009/1 24–26** (its walker sounds once a bar, on slot 1). 1012/1 5–6 is not one (its pin steps G3 → F♯3 and its lower voice moves every beat). `door: provisional, ruled: goal-2026-09-24` | 1009/1 27–32 (the walker RISES, two bars a step) |
| `pin.stopped` | 4/4 | 3/4's plus `[O P W P]` | 1, 7, 9, 15 | **no 4/4 witness** (1009/1 is 3/4, 1012/1 12/8): `door: provisional, ruled: goal-2026-09-24`; the one-step-a-bar walker rate in 4/4 is likewise a door | the same |
| `pin.open` (PEDAL) | 3/4, 4/4 | `[W P O P]` × 3 / × 4 | every beat head | the class PO has five pieces (1007/1 31–36, 1008/1 53, 1009/1 45–60 as BP, 1011/1 97–100, 1012/1; slice B §2c), with its free notes MOVING (1007/1 31–36 every beat). **The one-beat ×n form is a door**: on the cello only 1009/1 45–46 restates one beat through the bar (the violin's is 1006/1 17–28). `door: provisional, ruled: goal-2026-09-24` | 1012/1 1–2 (unison bariolage: the pin doubled on two strings, the triad climbing) |

Near-misses are [HAND-READ, one reader] from slice B §2a; the build turns each into a fixture before it lands.
Loader invariants with must-reject fixtures: the clock (G2); W on slot 1; P at fixed positions; open cycles only on
open strings (a stopped one-beat cycle is refused, which also rules out 1009/1 62's stopped OSC rut).

**The pin passages break the texture sentence's bass clause** (lessons critic A4, D7). In a pin passage the walker
is the lowest voice (every gate pin has it below), and it sounds at the slots in the table's fifth column, never on
one fixed beat. The only 4/4 cycle that would hold it to the half-bar clock (`[W P O P][O P O P]` twice) is refused
by the backstop (measured, §5.4), and no three-rank 3/4 stopped cycle can do it without the refused rut. The cycles
stay V1's (3/4) and door-tagged (4/4); the fault is predicted (§7.13 fault 4); the sentence is not narrowed (§4.2).

**Why the 4/4 fall is ours** (M §3): 1007/1 bar 1 is G2 D3 B3 A3 B3 D3 B3 D3, contour `+ + − + − + −`. Ours in F♯ minor
(bar 2, fixed) reads F♯2 A3 F♯3 C♯3 A3 F♯3 C♯3 F♯3 (`+ − − + − − +`) | F♯2 F♯3 C♯3 F♯3 A3 C♯3 F♯3 C♯3
(`+ − + + − + −`); neither half matches.
The halves differ, so one held chord gives two copies of a 16-note cell, never the three the literal gate needs.

**Pins** (`passages.yaml`): degrees 1 and 5 of the region (provisional); order `[open, near, tonic]` (1007/1 31–36,
1009/1 45–60: the cello's repeated pedals sit on the open string of their pitch class whenever one exists, 5/5 + 5/5);
**`near: 19`** (1009/1 35–36 G3 over C2, 1008/1 44–47 A3 over D2; V1's 12 puts the walker on the C and G strings).
**Walker:** `{step: −1, sides: [below, above]}`, below first (1009/1 24–26 below a stopped C4, 1008/1 44–47 above the
open A3). Its entry is V1's (nearest the pin); the measured alternative `third` is refused in §5.4. **Other:**
`distinct` (G7). **Re-fits:** `refit.other: hold`, `refit.fall: least_motion` (V1's). C2's fifth commit replaces the
cello's `fall: complete` by `six_five`, the V⁶₅ where the free bass enters (§5.4 G12, §11.2); the violin keeps V1's
`complete`. S5b's seam re-fit was refused (§11.2); the violin keeps V1's `refit.fall: least_motion`, and since C3 the
cello states `refit.fall: least_motion_fresh_entry`, the fresh entry (§5.4 G14, §12.2).

**Every late major's home pin falls to T+12** (lessons critic A9, measured): under `distinct` the home pin at T+19
leaves O no pitch under the apex, so the placement search takes the tonic an octave above T with the walker from
T+7 down to T (E #181, F #451, F♯ #271, A♭ #386, A #1 on its open A3; `reviser\out\registered_final.txt`, `late_fifth.txt`). The walker then
runs on the C and G strings, the register fault `near: 19` removes everywhere else. It is structural to the late
slot, not to E, and is predicted (§7.13).

**Spacing:** `spacing: 7` (G5), **`door: provisional, ruled: op-2026-09-18-register`** (lessons critic B6). Its
provenance is the operator's register ear, not a law: the statement bars over a low tonic pedal in two pieces space
≥ 7 (1007/1 1–4, G2 + 7/9/11/11; 1010/1 1–4, E♭2 + 7/7/7/7), but over the whole held-fall population over a bass
≤ G2 (42 bars) the lowest upper gap is ≥ 7 in only 45% (≥ 5 in 79%; span 15–27 in 40/42; `M\scripts\spacing2.py`),
and C1 applies it to every fall (statement, M1, approach, arrival). Measured on the gate keys 
(`M\scripts\variant.py`):

| Records | Notes < C3 | Bars topping under G3 | Median |
|---|---|---|---|
| V1's (near 12, spacing 1) | 0.21–0.32 | 28–35% | 51–54 |
| C1's (near 19, spacing 7) | 0.07–0.22 | 3–15% | 53–58 |
| Bach 1007–1011 | 0.12–0.22 | 2–13% (1011: 27%) | 53–54 |

Cost: a bass-to-top leap in every fall bar, 15.0–20.5 leaps > 12 per piece.

**Departure bass:** `{near: 7, member: third}` (G8), witnesses 1007/1 bar 6, 1010/1 bar 13, 1011/1 bar 16, 1012/1
bar 7 (the applied dominant's third the lowest note; slice B's hand-read labels give 6/6 first inversion).

**Grain:** `[1, 16]`, `door: sentence, ruled: goal-2026-09-24` (Q2's clause); witnesses 1007/1 (.997), 1008/1 (.948),
1009/1 (.967) at 1/16. 1010/1 and 1012/1 run in quavers (C2+).

**The backstop** (V1's): the checker's own `_check_literal_repeats` with P1 over the finished line must find nothing.

### 7.5 Summit, cadence and close

**The summit bar:** slot 1 is D, the lowest note; then a step run up the home key's natural scale to the apex (the 6 of
a cadential 6/4); then the dominant's members below the apex, falling, the first by step. In minor the speller raises
the run's 6th and 7th, in both octaves (Chaz: C minor 1002 composed G2 A2 B2 … A3 B3).

| Metre | `summit.run` | Record | Entry step D → run |
|---|---|---|---|
| 3/4 | 7 | `door: provisional, ruled: goal-2026-09-24` (V1's value) | +9 major, +8 minor (V1's shape; the "flick", predicted) |
| 4/4 | 11 | **`door: sentence, ruled: goal-2026-09-24`, clause *"the line climbs to a summit by a run, never a jump"* (Q2)** | **+2 in both modes** (major: the step above D; minor: the raised 6th, e.g. C♯3 → D♯3) |

The 4/4 run starts on the step above D because D (T+7) and the apex (T+27/28) lie twelve scale steps apart in every
key: D, twelve run notes, three resolution notes fill sixteen slots. **Its witnesses were mislabelled** (lessons
critic A6): 1007/1 37–39 and 1008/1 43–44 are climbs that ALTERNATE with the pedal note (class CL, three pieces:
1007/1 37–38, 1008/1 43, 1012/1 70–73); C1 builds a bare scale, so the record is a sentence door and CL is a C2
candidate. **The 3/4 flick is carried knowingly** (lessons critic A5): V1's §11.12 named the witnessed repair (start
the run from the pedal note), which in 3/4 needs the climb to begin in the approach's last bar (CL); that is C2 work,
and item (f) is predicted NOT credited in the 3/4 pieces. `summit.resolution: dominant` (1007/1 39, 1011/1 220). The
cadence is sounded in every walk: D lowest on the summit's slot 1, T lowest on the arrival's.

The gate's summit bars as they will be EMITTED (`reviser\out\registered_final.txt`, raised degrees applied):
- F minor (3/4): C3 · A♭3 B♭3 C4 D♮4 E♮4 F4 G4 **A♭4** · G4 E♮4 C4 (entry +8)
- F♯ minor (4/4): C♯3 · D♯3 E♯3 F♯3 G♯3 A3 B3 C♯4 D♯4 E♯4 F♯4 G♯4 **A4** · G♯4 E♯4 C♯4 (entry +2)
- E major (4/4): B2 · C♯3 D♯3 E3 F♯3 G♯3 A3 B3 C♯4 D♯4 E4 F♯4 **G♯4** · F♯4 D♯4 B3 (entry +2)
- E♭ major (3/4): B♭2 · G3 A♭3 B♭3 C4 D4 E♭4 F4 **G4** · F4 D4 B♭3 (entry +9)

**Final bar:** `rise` (1006/1, 1012/1): T and each tonic member to T+24, the last held. A chord final (5 of 6 cello
preludes) is C2's (R3, §4.4).

### 7.6 Placement and walk conditioning

V1's, unchanged in form (violin §11.4, §11.6): `admits` (pin bars admit only roots whose realised triad holds W's note
and leaves O a pitch; fall bars only roots with a complete voicing between the bass and apex−1 at `spacing`; the free
bass's bar 1 only roots whose third carries one, §5.4 G8), `guarded` (a second consecutive hold inside a fall passage
refused), `plain` (every bar but M1's). Since C3 a fourth, `unheld` (§5.4 G13, §12.2): at the guarded bars of a fall
over a pedal, the roots that pedal's `pedal_holds` rule refuses a hold on (`solo_line_frame_keys.walk_guards`) -- the
cello's `never` over the dominant and in the close (every root), `never_on_root` over the statement's tonic pedal (the
pedal's own root); the violin's `once` on every pedal refuses none, V1's guard alone. `placed_frame` skips candidates
with an empty bar, runs `bar_rules` and `backward` on the rest and takes the first live start state; if none, it
asserts naming every candidate (L021). No redraw, ever.

Deep placements are measured and deterministic: E major late takes candidate #181 (147 skipped on an empty bar, 33
with no live walk); the home pin falls to T+12 as §7.4 explains. Across all tonics the deepest is B♭ late, #482.

### 7.7 Genre, engine and data

**`data/genres/cello_prelude.yaml` at commit 6:** `occasion: prelude`, `form: solo_line`, `idiom: broken_chord`,
`voice_count: 1`, `harmonic_rhythm: bar`, `plan_models: cello_prelude`, `line_engine: passage`, `walk_grammar:
bowed_prelude`, `consort: cello`, `engrave_solo: true`, `base_subdivision: 16`, `metre: [3, 4]` (declared; the
frame pins the drawn metre, `src/brief/brief_resolver.py`'s `pinned_metre` call), `scope: medium`, `default_affect: Zaertlichkeit`,
`humanisation_intensity: 0.4`. No `figure_hold_windows` (a retired knob, refused if a stale brief names it). The
header comment is rewritten (the weave, R10 and S4d paragraphs go).

**Tempo:** predicted **59** in both metres (Andante 84 × √(2/4) at 16 notes per whole note, `planner/tempo.py:92-128`,
#0486): the value the operator called *"tempo is perfect"* in 3/4. 4/4 at 59 is unheard; the only 4/4 verdict on
record (*"awfully plodding"*) was at 51, before #0486 (Chaz composed 4/4 cello pieces through `tools/compose.py`:
`tempo_bpm: 59` and `set_tempo` 59).

**Engine:** unchanged dispatch; the grain assert (grain × `base_subdivision` = 1) holds with 16. The swap test shifts
both instruments −7 (A's D-A5): F minor on the cello ↔ B♭ minor on a compass [29, 67] with strings F1 C2 G2 D3.

**Sound** (F6): master's certified `cello` (VPO `cello-SOLO-PERF-KS-C6 (werck3 on C).sfz`, a4 416.322, compass
[36, 74]). Humanise the MECHANICAL `.mid` with `tools/humanise_midi.py --profile cello/cantabile --target vpo_ks
--intensity 0.4`, then `tools/reaper_render.py --consort cello`; the dynamics guard stays on (a record:
`--target` was retired 2026-09-29, see the note below). **Style
`cantabile`, not A's `baroque`:** the runbook names `cello/cantabile` as the cello's sustained publish condition
(`workflow/runbook.md`, the solo-lines bullet's cello recipe), and it is the style for *"the bowed & blown singing line"*; timbre is outside Bob and
the operator vetoes asynchronously. `s/cello-bow` is not landed.

**The sound since 2026-09-28 (this paragraph above is the record of C1-C3's VPO renders).** The
Philharmonia cello LANDED on his ruling after hearing the C3 F minor seed 1006 through it (*"VERY
convincing, land it"*), for every cello-bearing consort. `cello` loads the generated
`P:/Philharmonia/Cello/cello-philharmonia.sfz` (`tools/prepare_philharmonia_cello.py` +
`tools/build_philharmonia_cello_patch.py`: 328 regions; two bows on switch keys, 25 the short bow
and 24 the sustained, chosen per note by the articulation label; four dynamic layers crossfaded on
CC1; `amp_veltrack=0`; no `pitch_random`; every value from its committed calibration record, `data/tuning/calibration/cello_philharmonia.yaml`), certified at a4 414.88, compass [36, 74] (415.424 until 2026-09-29, when every region was re-tuned to the pitch the render plays and each dynamic slot levelled to its own median). The
`humanise_midi.py` recipe above no longer serves the cello: it armed `vpo_ks`'s target-wide 36/40 --
full-level C2/E2 notes on this patch -- and never the short bow. Render through the compose:
`tools/compose.py --genre cello_prelude --home-key <K> --seed <N> --humanise cello/cantabile` (0.4 from
the genre; the dialect is the consort mix's, `target: philharmonia`), then `tools/reaper_render.py --mid
<stem>.human.mid --consort cello --out <stem>.flac` (or `--render` on the compose); the runbook
carries it. External MIDI goes through `tools/humanise_midi.py <mid> <out> --consort cello --profile
cello/cantabile --intensity 0.4`, which arms 24/25 but does not phrase.

**Note to the C4 owner (2026-09-29; phase B of the Philharmonia landing, on `s/cello-philharmonia`,
which lands on master with the operator's approval): `--target` IS GONE.** Every CLI that took it
(compose, `--publish`, `publish.cmd`, `tools/humanise_midi.py`, `tools/reaper_render.py --genre`) now
refuses it, naming the fix: a voice's MIDI dialect is its patch's, declared by its instrument mix
(`data/humanisation/mix/cello.yaml` names `target: philharmonia`), and every edge takes it from the
consort. After C4 rebases onto that master:
- the compose recipe is the one above minus `--target vpo_ks`, and writes byte-identical files
  (screened on F minor seed 1006: all ten artefacts, `.human.mid` sha256 `324da0a8...`);
- `tools/humanise_midi.py` REQUIRES `--consort cello` and then arms the cello's own 24/25 (the
  same notes, velocities and CC1 as the old `--target vpo_ks` output, with every arm 36 -> 24 and
  40 -> 25), but it still does not phrase (no fills, string ring or CC7 ride), so compose stays THE
  cello recipe and humanise_midi the one for external MIDI;
- `tools/reaper_render.py` runs a render gate (`publisher.render_dialect`) before building the
  project: a `.human.mid` armed at 36/40 -- every `OURS_cello_v1`/`v3` file and anything made with
  the old humanise_midi recipe -- is REFUSED on `cello` (*"the MIDI arms switch keys [36, 40],
  which this patch's map [24, 25] does not hold"*). Recompose, or re-humanise with `--consort`.
- **phase A (note length, the same day) moves that `.human.mid`, in played lengths only** -- every note,
  onset, velocity, arm and CC1 value in force is unchanged, and the `.note` byte-identical. Each note
  now carries its performance record (label, shaping, written rest; render_mix.md 5.1): the 102 short
  bows that all played 0.85 of their gap range 0.77-0.93 by metric position, phrase end and leap
  (median 214 -> 206 ms), and the 13 notes of the closing ritardando that were read as rests are
  phrased (4 of them ring). 115 of 295 notes move; the tenuto (0.98) and the 89 rings do not. The
  humanise_midi route is byte-identical.

**Engraving:** one bass clef for the part (`staff_clef.solo_assignment`). The gate's highest note is A4 (F♯ minor),
above the third ledger line over the bass staff, inside `_LEDGER_ASSERT_MAX = 5` (Chaz engraved a 4/4 cello piece:
`\time 4/4`, one `\clef "bass"`). No tenor clef (§8).

### 7.8 The checker and the anti-copy gate

No checker change. **Bach through the checker is committed first** (commit 4, **`tests/analysis/
checker_bowed_preludes_test.py`**, replacing `checker_calibration.yaml`): the twelve movements read by catalogue triple
from `canonical.db` (opened `mode=ro`) through the `canonical_db` fixture (`tests/analysis/conftest.py:54-57`, which
is why both DB-backed gate tests live under `tests/analysis/`), each ONE line with chords intact
and Fraction onsets, on the open strings of `violin.yaml` or `cello.yaml` (1011 and 1012 on the four-string cello).
**Predicted exactly, on TODAY's DB** (Chaz's fatal item: the first draft's F3 row was measured before the 2026-09-23
22:24 rebuild; re-run with both `M\scripts\bach_check.py` and the violin's own `bach_real.py`,
`chaz\out\bach_real_today.txt`, `bach_check_f3.txt`, `bach_check_cello.txt`):

| Population | `literal_repeat` (error), before → after P1 | `dead_repeat` (error) | `range` (error) | Warnings |
|---|---|---|---|---|
| F3 | 5 → **3**: 1006/1 92–93; 1005/4 35–36, 95–96 (P1 clears 1006/1 16–28 and 66–78, its open-E pedals) | 0 | 0 | `unseated_repeat` 1 (1006/1 137), `bar_shape_repeat` 0 |
| Cello six | 10 → **8**: 1009/1 21–23, 62, 64, 66, 68, 70; 1010/1 56–57; 1012/1 94 | 12 → **10** after the chord fix: 1012/1 1, 2, 12, 13, 54, 55, 90–93 | 20: 1012/1 69, 71–75 (G5 above D5) | `unseated_repeat` 39, `bar_shape_repeat` 2 (1008/1 59, 1012/1 90) |

The first run confirms these or the step stops to explain, never to adjust. **The same stale F3 numbers are
corrected in commit 4's docs**: `docs/Tier1_Normative/laws.md` D019 (its residue list),
`docs/Tier4_Specs/piece_checker.md:380-383`, and `violin_prelude.md` lines 16, 1067 and 1104 (§0, §11.8).

**Running it from the worktree** (Chaz fix 3): the worktree has no `canonical.db`. The gate runs the test with
`SERENDA_CORPUS=D:\projects\serenda\corpus` and records that it RAN (a skip at a gate is hard stop 15, never a
green); the same holds for `tests/analysis/anticopy_test.py`.

**What C1 can fire:** `literal_repeat` no (stopped one-beat cycles refused by the loader; falls repeat at most twice;
open PEDALs exempted by P1; the backstop asserts it); `dead_repeat` no (the census asserts no pitch three times
running); `range` no (inside the compass by construction); `monotone_pitch_field` no (needs ≥ 32 bars);
`unwarranted_chromatic` no (the grid warrants every raise). Warnings `unseated_repeat` and `bar_shape_repeat` are
possible: 0 in the gate's 24 sampled lines, 2 `bar_shape_repeat` in the sweep's 204.

**The anti-copy gate is committed** (commit 4; A §6.1): `src/analysis/anticopy/` (`anticopy_line`, `anticopy_sources`,
`anticopy_gate`, `anticopy_landmarks`, each ≤ 80 statements), CLI `tools/analysis/anticopy_cli.py` **with `--db`**
(the miners' convention), test `tests/analysis/anticopy_test.py` on the `canonical_db` fixture. Sources are every
witness in the slice's rule files plus the population's `form` and `idiom`, loaded read-only by triple.
- **HARD:** ≥ 4 consecutive bars whose contours AND successive root intervals equal a source's; where the source
  has no roots for those bars the run is HARD (fails closed, A's D-A10; roots: the grid the kept `chains.yaml`
  publishes, imported from its miner, as built below). **Before
  it trusts a root, `anticopy_sources` asserts that each rooted source's bar count in `chains.yaml` (stamp
  2026-09-17, movement ids 368–403) equals its bar count in today's DB** (Chaz fix 9), with a must-reject fixture
  (a truncated root list).
- **REPORTED, the longest exact interval run** (flag > 13).
- **REPORTED, the LANDMARK rule** (lessons critic X2b, widened): a landmark is a (source, bars) that sounds **the
  same absolute pitch (open or stopped) in the same local function in the same frame role** as bars of ours. The
  pitch is the pedal, the pin, or the bass of an applied dominant; the local function is its scale degree and its
  chord's root degree in the key in force there (the home key in the statement, approach and arrival; the region
  in M1, M2 and home), mode-free, so the PARALLEL mode matches; the role classes are tonic pedal (statement,
  arrival), departure applied dominant (M1's first bar), region pedal (home, M2), dominant pedal (approach, summit).
  The critic's wording (home key equal or parallel) is the home-key case of this rule; the local-function case also
  catches a region landmark such as F♯ minor's with 1012/1. The sources' roles come from a hand-read table,
  `data/anticopy/landmarks.yaml` (slice B §1, §2a and §5a: each source's tonic pedal, dominant pedal, departure
  dominant and region pedals, with bars, the STOPPED region pedals of §2a included (1012/1 22–29 on E3 slipped past
  §5a's open-string column; §10.1 fix 5), each region's key from `tools/research/mine_cello_prelude_arc.py`'s `_HAND_KEYS`; a
  one-bar dominant event counts, so 1010/1 81's B♭2 trill is entered under the dominant role; [HAND-READ, one
  reader]); ours come from the piece's `.trace` (`L1 Frame passages`). **The CLI's
  landmark report for each registered piece must equal the IN-PITCH entries of the landmark list committed at
  registration (§7.13)**: a hit missing from the list, or a listed in-pitch entry the tool does not report, is hard
  stop 5.
- **Must reject** (HARD): 1007/1 bars 1–4 re-laid in C; 1009/1 45–49 with its own roots; a 4-bar contour run against
  a root-less source (1006/1 3–6). **Must report** (REPORTED): a 14-interval exact run; **the first draft's G minor
  as FOUR hits** (§10.1 N2): statement 3–7 and arrival 20–21 against 1007/1 1–5 and 16–18 (tonic pedal, open G2,
  parallel mode); M1 bar 8 against **1010/1 bar 13** (the departure's applied dominant F/A2 → B♭, not 1007/1 bar 6,
  whose bass is C♯3); approach and summit 16–19 against 1007/1 37–41 (dominant pedal, open D3);
  **E♭ bar 7 against 1010/1 bar 13** (F/A2 → B♭); **F♯ minor bars 7 and 10–14 against 1012/1 bars 7 and 12–15** (the
  V of A on G♯2, then the region pedal on open A3). **Must not report:** F minor's fixed bars (clean, slice B §5c).
  Every cello fixture is CONSTRUCTED from the placement's fixed bars (§7.13, the prototype's dumps) with its frame
  roles given, never from a compose of a registered pair, which happens once, at commit 8. **Must accept** (HARD):
  each passage genre's registered lines (violin: longest run 9, its M2 run against 1009/1 45–49 cleared by the
  roots).
- **Declared NOT built** (lessons critic X2c; the violin plan's §6.6 named both as HARD): *"no 3 consecutive passage
  records in a source's order"* needs the sources' passage tables, which do not exist as data (slice B §2a is a
  one-reader segmentation; the tables are violin V2's work); *"no two of 20 seeds share a tiling"* is false by
  construction for a frame with four tilings (V1 applied neither; A §6.1). **Every copy refusal on record is at plan
  level** (L1, L9, *"one plan in two keys"*), so C1's plan-level copy check is the landmark list (by rule and by
  hand, §7.13) plus Bob's COPIED question, whose *"the same passage plan bar for bar"* clause is the plan-level gate.
- **As built (commit 4, 2026-09-25).** Four facts the design did not have, none a redesign:
  - **The roots.** `chains.yaml` publishes the root grid (its position counts, `validation.*.positions`, and each
    part's bars) but does not hold it: the grid is its miner's `_HAND_ROOTS` (1007–1009) and `_READ_ROOTS`
    (1010–1012, 1011's intro only) in `tools/research/mine_cello_prelude_chains.py`, IMPORTED, never copied (the census and
    calibration miners' precedent); the CLI loads the miner by path, a flat tool not being a package. `root_grid`
    asserts the published position counts; `load_source` asserts that each grid's bars are one metre segment of the
    movement in today's DB (measured: 1007 42, 1008 63, 1009 88, 1010 91, 1011 1–26, 1012 104 bars, all equal). The
    sources are read by triple only; today's movement ids are 32–67, not the stamp's 368–403. A bar's root is the one
    in force on its downbeat.
  - **The local function.** Each role class fixes its chord (tonic pedal I, dominant pedal V, departure V of the
    region; a region pin's own degree), so the tool matches pitch, tonic (mode-free) and class. The unit joins every
    matching row of one source into one hit (G minor's statement 3–7 against 1007/1 1–5 and 16–18 is one), which gives
    §10.1 fix 4's counts: G minor 4, E♭ 4, F♯ minor 2, E 1, F minor 0 (committed as fixtures).
  - **The must-accept, measured on today's DB:** the violin's six released lines (the four gate pieces, D and A) —
    0 HARD; longest exact run B 7, G 9, B♭ 7, B minor 9, D 7, A 9; a contour run of 4–5 bars against 1009/1 45–60 in
    every open-PEDAL pin passage (G 16–20, B minor 11–15, D 7–11 and 15–19, A 8–12 and 16–20), every one cleared by
    the roots; one landmark report, D 1000's approach 20–23 (the dominant pedal on A3) against 1012/1 68–74 and 90–91
    and, by parallel mode, 1008/1 43–47. The table has no rows for 1006/1 or the violin idiom movements (slice B reads
    the cello preludes); the CLI names every source without rows.
  - **The sources moved under the violin's measurement.** Its scratch gate read `output/bwv*.note` (the E: roster);
    on today's DB the cello preludes' top lines are identical bar for bar, 1006/1's differs only after onset 1521 of
    1629, and the five violin idiom movements had their repeats written out, so today's runs against them can only be
    shorter. The same repeat doubling is why the F3 calibration read 7 → 5 before the rebuild (above).
  - **Fixtures** (`tests/fixtures/anticopy/`, with its `_readme.md`): `landmark_cases.yaml`, the five placements'
    frame lines constructed from their fixed bars with the exact report each must give; `lines/<slice>/`, a passage
    genre's registered lines with their expected verdicts, found through the roster (M010) — the violin's six copied
    from the branch-point baseline, never recomposed (identical but for the `.trace`'s CRLF, stored as LF); the
    cello's arrive with commit 8.

### 7.9 Files

**New:** `data/grammars/bowed_prelude/{_population.yaml, _readme.md}` (+ `walk_free.yaml` moved);
`data/grammars/cello_prelude/{frame.yaml, passages.yaml}` (+ `_population.yaml`, `_readme.md` rewritten);
`tests/fixtures/passage/{violin_prelude, cello_prelude}.yaml`; `src/analysis/anticopy/{__init__, _readme.md,
anticopy_line, anticopy_sources, anticopy_gate, anticopy_landmarks}.py`; `data/anticopy/{landmarks.yaml, _readme.md}`;
`tools/analysis/anticopy_cli.py`; `tests/analysis/anticopy_test.py`; `tests/analysis/checker_bowed_preludes_test.py`;
`docs/Tier3_Design/cello_prelude_passage.md` (this design).

**Edited (engine, M's ten plus G2/G8, the piece count and the required anchor):** `solo_line_passage_rules.py`,
`solo_line_passage.py`, `solo_line_passage_ranks.py`, `solo_line_passage_gesture.py`, `solo_line_frame_rules.py`,
`solo_line_frame_keys.py`, `solo_line_frame_walk.py`, `solo_line_frame.py`, `solo_line_frame_records.py`,
`common/domain_passage_rules.py`, `common/domain_frame_rules.py`.
**Edited (other):** `solo_line.py`, `solo_line_engines.py` (weave line), `solo_line_plan.py`, `solo_line_trace.py`,
`solo_line_tiles.py`, `solo_line_walk_anchors.py`, `solo_line_walk_rules.py` (device loop out), `solo_line_slice.py`,
`common/domain.py` (facade lines), `domain_form.py`, `domain_frame.py` (`devices` out), `domain_walk_plan.py`
(`devices` out), `domain_model_parts.py` (`PlanDevice`, `PlanApex`, `PlanClose` out), `base.py`, `formal_planner.py`,
`domain_brief.py`, `brief_resolver.py`, `brief_resolver_genre.py` (`_RETIRED_KNOBS`), `brief_keys.py`,
`checker/piece_checker_repeat_runs.py:46-48` (prose), `theory/root_motion.py` (prose); both genre files; the violin
rule files (restated, V1's values and provenance, `anchor: none` rows, the departure length re-tagged);
`walk_free.yaml` (commit 3: `downbeats:` block and `models_built_first` removed, header corrected).

**Deleted:** §5.5.

**Docs, same commits:** `CLAUDE.md`'s cello row (points at `cello_prelude_passage.md`; R10 still binds);
`workflow/runbook.md` solo-lines bullet (the C1 gate lines, the released keys and the known-faulty ones, the refused
key B major, the read protocol, `SERENDA_CORPUS` for the DB-backed gate tests); `src/composition_model/_readme.md`,
`src/common/_readme.md`, `data/genres/_readme.md`, `data/grammars/_readme.md`, `data/mined/_readme.md`,
`data/models/` (removed); `docs/Tier4_Specs/piece_checker.md:380-394` (cites the committed Bach test; the F3 counts
corrected); `docs/Tier1_Normative/laws.md` D019 (the F3 residue corrected); `violin_prelude.md` lines 16, 1067, 1104
(F3 counts), §7.2, §7.4 (Q14 superseded), §8 V6 (done), §11.7–§11.9 (`walk_grammar: bowed_prelude`), new §11.16 (the
commit-5 restatements for V1.1's owner: every restated record and its provenance; `anchor: none`; the piece count;
**C1's `other: distinct` is pitch-class exclusion only, not V1.1b's `distinct`, so V1.1 adds a new value name**);
`workflow/todo.md:631-735` (#0492's red register struck: its files are deleted); the three old cello docs bannered.

### 7.10 Tests

- **Harness** (commit 2, A §3.1): `genre_fixture.engine_genres(form, engine)`; `PassageGenre(stem, slice,
  walk_grammar, subdivision, instrument, compass, open_strings, expected)`; every exact number moves from Python
  dicts into `tests/fixtures/passage/<slice>.yaml`, found through the roster; `COMBINATIONS` derived from the pools;
  the stem is a pytest id only (M010). Files: `solo_line_frame_{census, _, rules, swap}_test`,
  `solo_line_passage_{_, rules, census, reach}_test`, both fixture modules. **Mechanical equivalence proof**
  (preservation critic P3): the node-id list of set V (`pytest --collect-only -q`) is recorded before commit 2;
  after commits 2, 5 and 6 every violin id and every must-reject still exists, modulo the genre prefix; and a check
  asserts that the `COMBINATIONS` derived from the pools EQUAL the expectation file's keys, so a pool change fails
  instead of silently changing coverage.
- **Commit 5's test edits, enumerated** (Chaz fix 1, preservation P4; restated at commit 2 by function and
  expectation key, the harness having moved the literals into `tests/fixtures/passage/violin_prelude.yaml`). G1, G4,
  G5 and G7 change keyword-only signatures and the `SurfaceRules` shape, and G3 the heads' (per metre); the call
  sites restated (the violin's values passed from its rules, never as literals; every count stays exact, only the
  assertions' form changes):
  - `solo_line_frame_census_test.py`: `_fixture_a` (`coordinates`, `frame_admits`), `_fixture_b` (`frame_admits`),
    `check_fixture_b_walks_without_condition_two_and_no_walk_is_rank_clean` (`ranks_hold`);
  - `solo_line_frame_fixtures.py`: `ranks_clean` (`ranks_hold`); `derived_combinations` and `combinations` (G3: a
    draw's heads become its metre's own);
  - `solo_line_frame_test.py`: `check_a_pool_the_expectation_file_does_not_state_refuses` (it grows `rules.heads`);
  - `solo_line_frame_rules_test.py`: `check_the_committed_rules_load` (`rules.heads`), and the expectation file's
    `rules.heads` and `must_reject.records.one_witness` (the path `pools.head.options`);
  - `solo_line_passage_rules_test.py`: `check_the_committed_surface_loads` with the expectation file's `surface`
    block (the tuple `fall`, `summit_run`, `heads`); the file's `must_reject.cycles.falls[].refuses` (the match
    strings `"its bass ONCE, on slot 1"`), `must_reject.fill` (the paths `figures.fall.value` and `head.1`) and
    `must_reject.opening_head.head`;
  - `solo_line_passage_test.py`: `check_the_opening_class_accepts_and_rejects_bach` and `_each_gate_head` with
    `check_every_gate_head_is_the_class_with_no_x_step_x` (`rules.heads`, `surface.heads[head]`);
    `check_the_summit_is_a_run_to_the_apex_over_d_resolving_to_v` (`summit_run`).
- **Reach:** the union over genres; `_GOVERNED` unchanged in scope; cello-only branches per §5.4.
- **Swap:** −7 for both instruments; the cello's twin already matches every bar in the prototype census.
- **New must-rejects:** G2's (4/4 bass at slots 1 and 5; slots 1 and 7), with V1's two fall must-reject cycles kept
  VERBATIM and only their match text changed (preservation P6); per-metre loader refusals; an absent `dominant`,
  `other`, `spacing`, `departure_bass.near` or `.member` (P5); an unknown value of each; a `member: third` whose chord
  has no voiced third (asserts, no fallback); a section without `anchor` (D4); a two-witness record from one piece
  without a door (B2); the root-list bar-count mismatch (§7.8).
- **New must-accept:** a 3/4 fall with the bass on every beat (slots 1, 5, 9), the widening G2 makes deliberately
  (P6); `anchor: none`.
- **Landmark fixtures:** §7.8's must-report and must-not-report lines.
- **Walk chain** (commit 3): `solo_line_walk_test`, `solo_line_quality_test`, `solo_line_walk_inputs_test` re-grounded
  on frame plans; the S3a per-model gate and the two Bach-grid checks of `cello_prelude_walk_rules_test` retired with
  their model plans (A's D-A6); the degree-numbering check moves into the walk test. At commit 6 the inputs test holds
  the chain to ten fields (`devices` gone).
- **Re-grounded at commit 6:** `solo_line_engines_test.py`, `solo_line_test.py` (§5.5).
- **Valve** (commit 6): renamed `tests/analysis/solo_line_rules_piece_free_test.py`; `_PER_PIECE_STILL` empty, so the
  list, its skip and its shrink check go; `check_the_form_rules_are_on_the_clean_side` re-pointed at every `frame.yaml`.
- **Promotion:** re-pointed at commit 1 (§5.3); renamed `bowed_prelude_grammar_test.py` at commit 6, reference stamp
  from `walk_free.yaml`'s own `corpus.stamp`; the strands red disappears with `walk.yaml`.
- **Round trip and sweeps** (commit 6): `brief_round_trip_test` becomes the first round trip of a passage-engine
  brief (measured to hold, `chaz\roundtrip.py`); the 15 roster sweeps (A §3.9) resolve or compose the cello; a sweep
  that composes it in B major is a hard stop (fix the sweep to ask for a property, never widen the genre).

**As built (commit 6, the flip).** The cello joins every harness test through
`tests/fixtures/passage/cello_prelude.yaml`. Two tables grew for a second metre: a gate key's summit is keyed by
metre (one key's 3/4 and 4/4 summits differ), and `check_the_sections_are_the_q11_order_with_their_bars` adds the
metre to its id where a genre draws two (two metres share a timing, head and length; every violin id unchanged).
Both expectation files state the LOADED values of the four mandatory records, which
`check_the_mandatory_records_load_as_the_expectation_file_states` asserts by name (Chaz, commit 5's review). Of the checks commit 2 marked generic, all pass under the
cello unchanged (the Bach opening class, the census anchor laws, the loader must-rejects at generic positions, the
malformed draw, the grain) but one: the literal-apex fixture placed the ORIGINAL's apex on the shifted instrument,
which lies over the shifted cello's compass top (A-flat4 over G4), so the fixture now places the shifted apex on
the original, which every genre's plan admits. The cello declares two kinds only its tables reach: `pedal` (F-sharp
minor's open-A3 PEDAL in both metres; the 4/4 piece's stopped twin refused) and `opening_head` (the 4/4 head with T
on beat 4's head). The weave's tests that could not collect once no genre named the weave went at the flip
(`tests/solo_line_fixtures.py`, with `genre_fixture.engine_field`, its only reader, and the six files importing it);
`solo_line_engines_test.py` is re-grounded (the weave's walk-grammar check becomes the named engine refusing a brief
with no walk grammar; the per-engine roster read is `engine_genres`) and `solo_line_test.py`'s model checks became
frame draws.

**Run only at the gates** (E009), one file at a time, serially (parallel runs on this machine return empty, slice D §5).

### 7.11 Build order, commits and screens

Worktree `W = D:\projects\serenda-wt\cello-v` (branch `s/cello-v`), `PY = W\.venv\Scripts\python.exe`. Before each
commit `PY workflow/tools/validate.py`; after it `PY workflow/tools/log.py "<title>"` (body on stdin).

**The screen** (git_sop §*Before/after baseline*; never `git stash`): export HEAD with `git archive HEAD | tar -x`,
compose the set there, apply the step, compose in `W`, `cmp` `.note .mid .trace`, diff the `.brief` field by field
against the predicted fields. **The screen REFUSES rather than prints** (preservation critic P1, measured): the venv
carries an editable `__editable__.serenda-0.1.0.pth` pointing at `W\src`, so a `PYTHONPATH` Python cannot resolve
(a Git Bash `/c/...;...` value) silently loads the WORKTREE and makes the baseline equal the change. The screen
passes the export as a Windows path (`pwd -W`) and ASSERTS, before composing the baseline, that
`common.constants.__file__` lies under the export (as `reviser\run.sh` does). Violin set: B 1004, G 1006, B♭ 1000,
Bm 1003, D 1000, A 1006 (once per session also `cmp`'d against the released files in the violin session's
`v1_compose\` and `v1_compose_DA\`: measured identical, 18/18). Cello weave set until commit 6: C, D, B♭, Dm at seed
1000.
**Gate set V** (the violin's, exact): `solo_line_frame_census_test, _frame_test, _frame_rules_test, _frame_swap_test,
_passage_test, _passage_rules_test, _passage_reach_test, _passage_census_test, _engines_test, _walk_test,
_walk_inputs_test, _quality_test, _frame_values_test (from commit 5: the only tests of `above_tonic`, `distinct` and
`third` before the cello lands), repetition_pedal_test, brief_keys_test`, the valve and the promotion test (646–846 s
for the violin alone).

| # | Commit | Screens / tests | Prediction |
|---|---|---|---|
| 0 | `docs/Tier3_Design/cello_prelude_passage.md` (this design) | — | — |
| 1 | Harmony slice (§5.3); the promotion test re-pointed | violin + cello weave; set V + promotion test | 10 pieces 0 bytes; one `.brief` field each; the promotion test at 74 items with only its known red |
| 2 | Test harness; violin expectation file | set V; node ids recorded before and compared after | same assertions, same numbers, same node ids; `COMBINATIONS` = expectation keys; no src change |
| 3 | Walk tests re-grounded; `downbeats:` stripped; valve list 8 → 7 | both screens; set V + walk tests + valve | 0 bytes; `.brief` unchanged (measured, `preserve\c3`) |
| 4 | Gate tools: anti-copy with the landmark rule and its fixtures, the source bar-count assertion, Bach through the checker under `tests/analysis/`, the read protocol and the COPIED adjudication in the runbook; the stale F3 counts corrected in `laws.md`, `piece_checker.md`, `violin_prelude.md` | set V + the two new tests, run with `SERENDA_CORPUS` and recorded as RAN | violin lines 0 HARD, longest exact run 9; the §7.8 counts exactly |
| — | **ff 0–4 to master** (rebase, re-screen first) | | |
| 5 | G1–G8 with V1's values and provenance; the piece count; `anchor` required (`none` on the violin's seven rows); the mandatory records; the enumerated test edits (§7.10); `violin_prelude.md` §11.16 | both screens; set V; node ids; **the violin's 24-tonic census** (preservation E1) | 0 bytes; `.brief` unchanged; gate census exact (505,924 / 563,216 / 14 on #1); **24-tonic census exact: 72/72, 64 on #1, 402 skipped, 3,012,450 walks, 3,380,520 realisations, 144 sampled lines (2 per placement) 0 errors**, run by the reviser's census script in its all-keys mode on the worktree's own tree (`reviser\scripts\census.py`; the prototype's `reviser\out\violin_census_all24.txt`; V1's 2,880 was 40 lines a placement and is not re-run) |
| 6 | **Flip + delete, one commit, built in two locally screened halves then squashed** (preservation P8): **6a** the cello-only values (`above_tonic`, `distinct`, `third`, the `'4/4'` records), the cello rule files and expectation file, the genre file, the weave's tests; **6b** §5.5 whole (src, data, tools, the device path, the two re-grounded tests), docs | violin screen after 6a and after 6b; set V + the cello through the harness; `pytest --collect-only`; the 15 sweeps; round trip; valve; promotion; Bach test | violin 0 bytes at both halves; each violin `.brief` loses exactly `figure_hold_windows: 0` (present today, `M\out\violin_before\*.brief:60-61`); the cello's census equals §7.12's |
| 7 | Registration and prediction (§7.13): the four pairs, the fixed bars, the landmark lists, the pre-registered alternates, the credits and faults, committed; **as run: §7.15** | — | — |
| 8 | The read, recorded: compose once, checker, anti-copy (landmark report = list), blind Bob, Chaz (adjudication), renders | — | as §7.13 |
| 9 | Survivor renames: `solo_line_plan` → `solo_line_walk_grid`, `domain_figure` → `domain_line_note`, `solo_line_tiles` → `solo_line_pitch`, `spans_line` into `solo_line_frame_trace`. **`domain_model_parts` keeps its name** (§10.1 fix 3: master's `theory/harmony_scale.py` and the live N-voice session's `tools/nvoice_s1_5a_*.py` now import its `PITCH_CLASSES`) | violin screen + the four registered cello pairs recomposed as a SCREEN and `cmp`'d against commit 8's files (as built, §7.18: against the pre-rebase tip and the delivered `.human.mid`, commit 8's files having gone) | 0 bytes both |
| — | Land (§7.14), then prune | | |

**Commit 8 commands** (Bash tool; `C = <scratch>\c1_compose`, `O = d:/downloads/serenda/OURS_cello_v1`):
```
for p in Fm:1006 F#m:1002 E:1002 Eb:1012; do k=${p%:*}; n=${p#*:}
  $PY tools/compose.py --genre cello_prelude --home-key $k --seed $n --out $C > $C/log_$k.txt 2>&1
  SERENDA_CORPUS=D:/projects/serenda/corpus $PY tools/analysis/anticopy_cli.py --slice cello_prelude \
      --db D:/projects/serenda/corpus/canonical.db --note $C/cello_prelude_${k}_$n.note \
      --trace $C/cello_prelude_${k}_$n.trace >> $C/anticopy.txt
done
# Bob: each .note copied, body identical, to <scratch>/bob_c1/piece_A..D.note; the key in bob_c1_key_PRIVATE.txt
for each piece: $PY tools/humanise_midi.py $C/cello_prelude_${k}_$n.mid $O/OURS_cello_v1_${k}_$n.human.mid \
      --profile cello/cantabile --target vpo_ks --intensity 0.4
  $PY tools/reaper_render.py --mid $O/OURS_cello_v1_${k}_$n.human.mid --consort cello --out $O/OURS_cello_v1_${k}_$n.flac
# delete the .rpp files (Remove-Item for the operator); write $O/README.md: pairs, bars, notes, tempo 59, "not an A/B"
```
(A record. `--target` was retired 2026-09-29: the humanise line now replays as `--consort cello` and
arms the Philharmonia cello's 24/25; its old output is refused at the render gate. See the note to the C4 owner in
§7.7's Sound paragraph.)
Check `set_tempo` 59 in each `.mid` and `tempo_bpm: 59` in each `.brief`.

**Bob's read protocol** (A §6.3; in this doc and the runbook, NOT in `bob.md`): one isolated reader per piece;
inputs `workflow/bob.md` and ONE `piece_X.note`; *"… a complete prelude for unaccompanied cello by a composer you know
nothing about. Read EVERY note, bar by bar. Open no other file … Give FIT or NOT FIT; what is good; the faults, most
serious first, each with its 1-based bars; one sentence a listener would say; then the opening, the key, what returns,
the lowest line, the figure against the harmony, the high point and the ending. Finally: does any passage sound COPIED
from a piece you know — the same notes, or the same passage plan bar for bar? Name the piece and the bars, ours and
the source's, or say "none". A genre, a method or a family resemblance is not a copy; say so if that is all you
hear."* Schema: `verdict, good, faults[{bars, fault}], one_sentence, opening, key, what_returns, lowest_line,
figure_and_harmony, high_point, ending, copied[{piece, our_bars, source_bars, kind}]`.

**Coordination:** do not touch the violin's V1.1 branch (then paused; refused 2026-09-29 and deleted, `violin_prelude.md`
§12), `s/cello-bow`, the three `.claude\worktrees` (live
sessions 5c26b2a6, e73a8b6d, b8172785), the fingerprints worktrees, `rescue/*`, `common/constants*.py`, or the
operator's dirty `data/tuning/certificates/organ.yaml`. Rebase `s/cello-v` onto master before every ff and re-take
both baselines after every rebase (N-voice lands often; master has since moved to `a316525f8`, docs only). `s/cello-wire`
is prunable at close-out: save its status, tracked diff and untracked files to scratch first (A §7).

### 7.12 Feasibility, measured

All numbers from the prototype (`S\tree` / `reviser\tree`, slice `cello_c1`; the build names it `cello_prelude`, and
the slice name enters no draw: `drawn_frame` seeds `random.Random(seed + 7307)`), walk grammar
`cello_prelude/walk_free.yaml` (moved byte-identical at commit 1), G8 as `member: third`.

| Measure | Gate (Fm, F♯m, E, E♭) | All tonics (23; B refused) |
|---|---|---|
| Placements | 4/4 (Fm #6, F♯m #1, E #181, E♭ #1) | 102/102 combinations; 48 on #1; deepest B♭ late #482 |
| Walks / exact realisations (walk × M1 colour × rank state) | **94,023 / 106,042** | **2,095,530 / 2,362,512** |
| On every realisation: re-fits found, no three identical bars, no pitch three times running, D and T lowest at the cadence, apex the unique maximum, range in C2–D5, the −7 twin a fifth lower bar for bar | all held | all held |
| Sampled lines through the Form's hooks, render and the real `check_piece` (grid, P1) | 24: 0 errors, 0 warnings | 204: 0 errors, 2 `bar_shape_repeat` warnings |
| `literal_repeat` without P1 | 6 of 6 F♯ minor lines, 0 elsewhere | 90 lines, all in the 39 open-PEDAL placements |

Sources: `reviser\out\census_gate_final.txt`; `S\out\census_all24_third.txt` (reproduced line for line by Chaz,
`chaz\out\census_all24.txt`; the records are unchanged by this revision). F minor walks and realises exactly as the
first draft's G minor did (28,938 / 32,648), so the gate totals are unchanged. Chaz also composed unregistered pairs
through the full `tools/compose.py` (B♭ 1000 at #482, C minor 1002 in 4/4, D 1003 in 4/4 engraved, A 1006, B minor
1000 engraved): 0 errors, 0 warnings.

**Violin on the generalised engine** (the prototype, every cello-only switch off): the six released pieces
byte-identical (`M\out\violin_after4`; `chaz\out\violin_tree`; `preserve\out\violin_Stree`); the gate census 14/14 on
#1, 505,924 walks, 563,216 realisations; **the 24-tonic census 72/72, 64 on #1 (C late #181, F #9, A minor #6), 402
skipped, 3,012,450 walks, 3,380,520 realisations, 144 sampled lines 0 errors** (4 `bar_shape_repeat` warnings), V1's
§11.11 numbers exactly (`reviser\out\violin_census_all24.txt`).

**Per piece** (200 sampled walks, `reviser\out\registered_final.txt`):

| Piece | Walks / realisations | Identical adjacent bars, mean (max) | Median pitch | < C3 | ≥ A3 | Leaps > 12 per piece | Top rank in falls: hold / step / leap |
|---|---|---|---|---|---|---|---|
| F minor 1006 | 28,938 / 32,648 | 1.06 (3) | 55 | 0.10 | 0.27 | 15.0 | .23 / .71 / .06 |
| F♯ minor 1002 | 28,938 / 32,648 | 1.12 (4) | 56 | 0.11 | 0.45 | 18.0 | .26 / .69 / .05 |
| E major 1002 | 18,810 / 21,204 | 2.05 (5) | 54 | 0.21 | 0.37 | 20.5 | .33 / .66 / .01 |
| E♭ major 1012 | 17,337 / 19,542 | 2.23 (4) | 55 | 0.17 | 0.41 | 15.0 | .36 / .63 / .01 |

**The bass and the pins, per piece** (200 sampled walks, `reviser\out\probe_final.txt`; the lessons critic's probe):

| Piece | Statement → M1 floor | M1 → M2 floor ≥ +7 | Pin passage's first bar | Pin passage's last bar | Lowest voice's slots in the pins |
|---|---|---|---|---|---|
| F minor | +2 | 173 of 200 (+7 119, +8 40, +12 10, +10 4) | I6/4 (walker on the fifth), 200/200 | 2 pitch classes, 200/200; bare fifth E♭–A♭ 135 | 1, 7, 9 |
| F♯ minor | +2 | 176 (+7 117, +8 40, +12 18, +10 1) | I6/4, 200/200 | 2 pcs; bare fifth A–E 129 | 1, 5, 9, 13 (open) |
| E major | +6 (statement → home +7, 200/200) | 174 (+7 115, +8 49, +12 10) | I6/4 in home and M2, 200/200 each | 2 pcs in both; home E–B 200, M2 B–F♯ 118 | 1, 7, 9, 15 |
| E♭ major | +6 | 177 (+7 120, +8 39, +12 16, +10 2) | I6/4, 200/200 | 2 pcs; bare fifth B♭–F 125 | 1, 7, 9 |

The violin V1 four measured the same way (`L\lessons_probe_violin_out.txt`): M1 → M2 never rises (−3..0); pin
passages open on the third in 5 of 6; the falls' bass on slot 1.

**Root paths per section** (exact): statement 35 (Fm, F♯m), 38 (E), 36 (E♭); home 1 (E: I II I V I); M1 11; M2 2
(I II I II I or I II I V I); approach 14 (minor), 11 (major); arrival 4 (minor), 3 (major).

**Anti-copy, study side** (`S\scripts\anticopy.py`, 200 walks; each piece has ONE contour sequence, fixed by its
cycles; `reviser\out\anticopy_final.txt`): the longest contour-equal run with any of 1006/1, 1007/1–1012/1 is
**1 bar** in every piece (F minor bar 19 ~ 1009/1 13 and 1011/1 25, bar 24 ~ 1010/1 49; F♯ minor 22 ~ 1010/1 49;
E 27 ~ 1010/1 49; E♭ 18 ~ 1009/1 13 and 1011/1 25, 22 ~ 1010/1 49). The hard gate is 4.

**Measured and refused for C1** (§5.4, with their costs): the walker entering on the region's third
(`reviser\out\probe_entry_third.txt`), the rising free bass (`probe_rise.txt`, `m1_rise.txt`,
`census_all24_rise.txt`: 102/102, the same walks and realisations, 0 errors), and the 4/4 half-bar pin cycle
(`census_gate_r1.txt`: the backstop fires in E major).

**As built (commit 6, the flip).** The reviser's census script, run on the worktree's own code with the slice named
`cello_prelude` and the walk grammar `bowed_prelude`, reproduces both prototype runs line for line: the four
registered pairs (94,023 walks, 106,042 realisations, 24 lines 0 errors, `literal_repeat` without P1 on F♯ minor's
six only) and the 24-tonic census (102/102, 48 on #1, B♭ late #482, 2,095,530 walks, 2,362,512 realisations, 204
lines 0 errors, 2 `bar_shape_repeat` warnings); B major refuses at the coordinates (*"the apex D#5 lies above the
compass top D5"*). The harness's GATE is every combination of each gate key's mode, as the violin's is: 18
placements of nine draws (Fm, F♯m 3 each; E, E♭ 6 each), 390,510 walks and 440,364 realisations, each placement's
counts the 24-tonic census's line for it; §7.12's 94,023 / 106,042 are the four registered placements among them,
asserted placement by placement, with every bar §7.13 fixes and the four summits of §7.5 as emitted. Every sampled
line through the engine (6 per placement, 108) is error-free, and the −7 twin writes every bar a fifth lower.

### 7.13 Registration, pre-registration and prediction

**Pre-registration:** each seed is the lowest ≥ 1000 whose `L1 Frame draw` line, for that mode, has the row's metre,
timing and head, read from the draw line alone before any walk or note exists (the violin's §11.12 rule). Minor draws:
3/4 early h1 1000, 3/4 early h2 1006, 4/4 early h1 1002; major: 3/4 early h1 1012, 3/4 early h2 1015, 3/4 late h1
1000, 3/4 late h2 1006, 4/4 early h1 1003, 4/4 late h1 1002 (`M\out\place_all24.txt`).

| # | Key | Draw | Seed | Bars | Placement | Pins | Range |
|---|---|---|---|---|---|---|---|
| 1 | **F minor** | 3/4 early h2 | 1006 | 24 | #6 (5 skipped); T F2, D C3, apex A♭4 | M2 stopped A♭3, walker E♭3 D♭3 C3 B♭2 A♭2 | F2–A♭4 |
| 2 | **F♯ minor** | 4/4 early h1 | 1002 | 22 | #1; T F♯2, D C♯3, apex A4 | M2 **open A3 PEDAL**, walker E3 D3 C♯3 B2 A2 | F♯2–A4 |
| 3 | **E major** | 4/4 late h1 | 1002 | 27 | #181; T E2, D B2, apex G♯4 | home stopped E3, walker B2 A2 G♯2 F♯2 E2; M2 stopped B3, walker F♯3 E3 D♯3 C♯3 B2 | E2–G♯4 |
| 4 | **E♭ major** | 3/4 early h1 | 1012 | 22 | #1; T E♭2, D B♭2, apex G4 | M2 stopped B♭3, walker F3 E♭3 D3 C3 B♭2 | E♭2–G4 |

*(Added at registration, commit 7, §7.15; the table is left as it was registered.) The Range column is T–apex: in F
minor and F♯ minor M1's last bar can sound a whole tone below T (D♯2 at bar 10, E2 at bar 9), the low step §7.12's "M1
→ M2 +12" measured.*

**Coverage:** major E, E♭ / minor Fm, F♯m; 3/4 Fm, E♭ / 4/4 F♯m, E; early ×3 / late E; h1 ×3 / h2 Fm; stopped
tonic pedals ×4 (F2, F♯2, E2, E♭2); an open PEDAL pin (F♯m, open A3) / stopped pins ×4 (Fm, E home and M2, E♭);
every piece inside or near Bach's register band (< C3 0.10–0.21, ≥ A3 0.27–0.45). **No gate piece sounds an open
tonic or dominant pedal**, and that is deliberate: C1 places one only in C, C minor, G and G minor (T on open C2 or
G2, D = T+7 on open G2 or D3), each a source key (1009, 1011, 1007) or a source's parallel, where the pedal lies on
the source's own open string.

**Why these four** (decisions S8, S13–S15):
- **F minor replaces G minor** (lessons critic X1, measured on `S\out\registered_third.txt` against
  `study\dumps\1007.txt`). G minor's bars 3–7 were five bars of a held fall over open G2 and bar 8 the departure's
  applied dominant on its third: 1007/1 bars 1–6 shifted two bars; its bars 16–20 were an open-D3 dominant pedal, a
  climb to a cadential 6/4 apex and the cadence onto G2: 1007/1 37–42. Only the mode differed. The violin's G piece,
  an OCTAVE above 1007's strings, still drew *"Faintly the Prelude of the G-major cello suite"*; this one sat on
  1007's own strings, against the operator's *"very close to plagiarism of bwv1007"* and *"we're trying to write a
  cello prelude, not bwv1007"*. The first draft itself predicted it as "the likeliest COPY naming", its own hard stop.
  The "open low tonic" slot is dropped by the violin's own argument for dropping "tonic high": every key with an open
  low tonic is a source's. F minor: slice B §5c "collision: none"; placement #6; < C3 0.10, ≥ A3 0.27 (inside the
  band); identical adjacent bars 1.06; no in-pitch landmark.
- **F♯ minor** (S8; its rationale corrected, lessons critic B4). The gate must sound the cello's open-string pedal
  class (PO, five pieces: 1007/1 31–36, 1008/1 53, 1009/1 45–60 as BP, 1011/1 97–100, 1012/1; slice B §2c; ledger
  L8, *"the best writing in the piece"*) and exercise P1 on a composed cello line. (The first draft cited "slice B
  law 2, 5/5 + 5/5", which is the law about where tonic and dominant pedals LIE, not about bariolage.) F♯ minor is
  the only non-source key whose open PEDAL lies mid-instrument (`M\out\place_all24.txt`): F major and A minor put it
  on open G2 with O under it (A minor's is 1009/1's G2 pedal in C), B minor's apex is D5 at the compass top (≥ A3
  0.72), E minor's is open D3 in G (1007/1's key and pitch), and C, G, D, A are source keys. Its costs: high (≥ A3
  0.45, apex A4, +2 over the four-string ceiling) and an in-pitch REGION landmark with 1012/1 (listed below).
- **E major, late** (lessons critic D1; the E-slot precedent quoted). The violin's E-slot ruling, *"replace E"*,
  asked for a sharp-key slot whose piece touches no 1006/1 landmark, and its own test was **in pitch** (violin §11.0,
  §11.12: *"No gate piece touches a 1006/1 landmark in pitch; fault 6 names the transposed ones"*). The cello's E
  touches no 1006/1 landmark in pitch: 1006/1 is a violin piece two octaves higher, its home pedal the open E5; ours
  is in 4/4 on a stopped E3 (the cello has no open E). It has ONE cello in-pitch landmark, found by the verification
  pass (§10.1 N1): its home pin, a stopped E3 region tonic pedal (bars 7–11), against 1012/1 22–29, a stopped E3
  pedal in 1012/1's E-minor region; it stands on the same footing as F♯ minor's accepted 1012/1 region landmark. It
  does share 1006/1's late PLAN in 1006/1's key (head → statement → home
  pin with the walker below → departure), which is listed for Bob. Every other late major measured is worse: F
  (#451; notes < C3 0.26; its M2 on open G2 is 1009/1's G2 pedal in C by local function), F♯ (#271; the same T, D
  and pedal coordinates as F♯ minor, so the gate would lose a key; apex A♯4, +3), A♭ (#386; ≥ A3 0.55, apex C5), A
  (#1; ≥ A3 0.72, its home pedal on open A3 = 1007/1 31–36's and 1012/1 12–15's pitch) (`reviser\out\late_fifth.txt`,
  `alternates.txt`). E is kept as the least bad, the operator is told (§9.2), and F♯ is its pre-registered alternate.
- **E♭ major** (lessons critic D2), kept with its complete in-pitch landmark list (three events with 1010/1, below).
  E and E♭ are the only in-band majors (M §7.3). The first draft's rationale, "the stopped tonic pedal of 1010's
  class", chose the source's own key for its class and is withdrawn: E♭ is kept for register, its landmarks are
  listed for Bob, and it differs from 1010/1 in metre (3/4 against 4/4), grain (semiquavers against quavers), timing
  (early against late), opening (a head against a statement from bar 1) and statement length (5 against 9). A♭ is
  its pre-registered alternate.

**Every bar the placement fixes** (identical over 200 walks; the trace's internal sharp spelling, so F4 in F♯ minor
is E♯4 and C♯4 in F minor is D♭4; the emitted spelling of the summits is in §7.5; `reviser\out\registered_final.txt`):

- **F minor 1006:** 1–2 head F4 C♯4 C4 F4 | C4 A♯3 G♯3 C4 | G♯3 G3 F3 G♯3 ‖ F3 C♯3 C3 F3 | C3 A♯2 G♯2 C3 | G♯2 C3 A♯2
  G2 · 3 statement F2 G♯3 F3 C3 | G♯3 F3 C3 F3 | G♯3 C3 F3 C3 · 8 M1 **G2** A♯3 G3 D♯3 | A♯3 G3 D♯3 G3 | A♯3 D♯3 G3
  D♯3 · 11–13 M2: D♯3 G♯3 C4 G♯3 | C4 G♯3 D♯3 G♯3 | D♯3 G♯3 C4 G♯3, then C♯3 under G♯3 with A♯3, then C3 with D♯4 ·
  16 approach C3 E4 C4 G3 | E4 C4 G3 C4 | E4 G3 C4 G3 · 19 summit (§7.5) · 20 arrival = bar 3 · 22–23 return = 1–2 ·
  24 final F2 G♯2 C3 F3 G♯3 C4 F4.
- **F♯ minor 1002:** 1 head F♯4 D4 C♯4 A3 | C♯4 B3 A3 G♯3 | F♯3 D3 C♯3 A2 | C♯3 B2 A2 G♯2 · 2 statement F♯2 A3 F♯3 C♯3
  | A3 F♯3 C♯3 F♯3 | F♯2 F♯3 C♯3 F♯3 | A3 C♯3 F♯3 C♯3 · 7 M1 **G♯2** B3 G♯3 E3 | B3 G♯3 E3 G♯3 | G♯2 G♯3 E3 G♯3 | B3 E3
  G♯3 E3 · 10–12 M2 E3 A3 C♯4 A3 ×4 | D3 A3 B3 A3 ×4 | C♯3 A3 E4 A3 ×4 · 15 approach C♯3 F4 C♯4 G♯3 | F4 C♯4 G♯3 C♯4 |
  C♯3 C♯4 G♯3 C♯4 | F4 G♯3 C♯4 G♯3 · 18 summit (§7.5) · 19 arrival = bar 2 · 21 return = bar 1 · 22 final F♯2 A2 C♯3
  F♯3 A3 C♯4 F♯4.
- **E major 1002:** 1 head E4 C♯4 B3 G♯3 | B3 A3 G♯3 F♯3 | E3 C♯3 B2 G♯2 | B2 A2 G♯2 F♯2 · 2 statement E2 G♯3 E3 B2 |
  G♯3 E3 B2 E3 | E2 E3 B2 E3 | G♯3 B2 E3 B2 · 7–11 home, every bar fixed: B2/G♯3, A2/F♯3, G♯2/B3, F♯2/B3, E2/B3
  (walker/O) under E3 · 12 M1 A♯2 C♯4 A♯3 F♯3 | … · 15–17 M2 under B3, O D♯4, C♯4, F♯4 · 20 approach B2 D♯4 B3 F♯3 | …
  · 23 summit · 24 arrival = bar 2 · 26 return = bar 1 · 27 final E2 G♯2 B2 E3 G♯3 B3 E4.
- **E♭ major 1012:** 1 head D♯4 C4 A♯3 G♯3 | G3 F3 D♯3 C3 | A♯2 G♯2 G2 F2 · 2 statement D♯2 G3 D♯3 A♯2 | … · 7 M1 A2
  C4 A3 F3 | … · 10–12 M2 under A♯3, O D4, C4, F4 · 15 approach A♯2 D4 A♯3 F3 | … · 18 summit · 19 arrival = bar 2 ·
  21 return = bar 1 · 22 final D♯2 G2 A♯2 D♯3 G3 A♯3 D♯4.

**Checker:** 0 errors in all four; 0 warnings expected (possible: `unseated_repeat`, `bar_shape_repeat`);
`literal_repeat` without P1 fires on F♯ minor only.

**Leaps:** summit → arrival −19 in all four (F minor C4 → F2, F♯ minor C♯4 → F♯2, E B3 → E2, E♭ B♭3 → E♭2); arrival
→ return +16/+17 (M §8.3); into the summit +8 (F minor) and +9 (E♭), +2 (F♯ minor and E); bass → top in every fall
bar (15.0–20.5 leaps > 12 per piece); M1 → M2 +7..+12 in 86–89% of walks.

*(Added at the read, commit 8, §7.16; the line is left as registered.) E major composed arrival → return **+15**
(C♯3 → E4): its arrival's second bar, bar 25, is a registered varying bar, and the walk took ii there, where a 4/4
fall ends on its lowest upper note. "+16/+17" was carried from M §8.3 and never re-derived for the major arrival's ii
path. Recorded as a prediction-text error, not a surprise stop (§7.16).*

**Credits Bob should give** (the release items, **31**):

| Item | Clause | Pieces |
|---|---|---|
| (a) | the key stated at the start over a tonic pedal | all 4; **at risk in E♭** (the h1 head omits D, V1's B♭ configuration) |
| (b) | the opening comes back | all 4 |
| (c) | the bass on a fixed beat in a fixed register in the held falls (beat 1 in 3/4; beats 1 and 3 in 4/4) | all 4 |
| (d) | one shape held while the harmony changes under it, re-voiced bar by bar | all 4 |
| (e) | a pedal passage: a fixed voice against a voice walking by step | all 4 |
| (f) | the summit reached by a run, never a jump | all 4; **predicted MISSED in F minor and E♭** (+8/+9 into a 7-step run, V1's *"flick of the wrist"*) |
| (g) | a dominant pedal and a cadential 6/4 peak ending in a real cadence, on the final note | all 4 |
| (h) | an open string ringing again and again against the walking voice | F♯ minor |
| **(i)** | **the bass heard as its own voice, on beats 1 and 3 (L5's percept, tested, not asserted)** | **F♯ minor, E; at risk** (never re-heard on this engine; the pin bars break the clock) |

Predicted: **26 to 29 of 31**. Predicted missed: (f) in F minor and E♭. At risk: (a) in E♭, (i) in both 4/4 pieces.
If Bob does not credit (i), the claim that C1 reproduces L5 is refuted and recorded so. **Predicted NOT credited:**
*"heard as 2 melodies, a soprano and a bass"* (no soprano line is built; Bob's likely words: the top goes nowhere).
**Predicted partial, not counted:** *"the soprano moves by step"* (the top rank steps in 0.63–0.71 of fall bar
changes and holds in the rest; the pins' top, O, holds).

**Faults predicted, most likely first:**
1. **Mechanical** (the violin's D1): identical adjacent bars (mean 1.06–2.23, up to 5); the arrival's first bar copies
   the statement's in all four; the return is the head. **Worse than the violin in the 4/4 pins:** F♯ minor's open
   PEDAL plays one beat four times for three fixed bars (10–12: E3 A3 C♯4 A3 ×4; the violin's is ×3), and E's home
   repeats 15 of 16 notes bar to bar (only the four W notes change).
2. **Stasis in the 4/4 pin bars** (root D; Bob: *"a bar of three pitches is a bar of silence that keeps making
   noise"*): 16 notes on 3 pitches, 4.07 s per bar at 59, against 12 notes and 1.94 s in the violin bars Bob
   credited. E major 10 of 27 bars (home 5, M2 5), F♯ minor 5 of 22. Bach's cello pedals move their free notes every
   beat (1007/1 31–36; 1009/1 45–60 in 14 of 16 bars); the 4/4 stopped cycle and its walker rate have no 4/4 witness.
3. **Too short; nothing pulls:** 22–27 bars against Bach's 42–104; applied dominants only in M1, triads, never the
   sevenths Bach's departures carry; one chord a bar.
4. **The bass** (the likeliest route to stop 9, taken knowingly, §5.4):
   - the floor rises into M2 by +7..+12 in 173–177 of 200 walks in all four (G8 moved V1's D3 jump there, measured);
     E also rises +7 from the statement into its home pin (200/200);
   - in every pin passage the lowest voice leaves the clock (slots 1, 7, 9 / 1, 7, 9, 15 / 1, 5, 9, 13), against the
     texture sentence's *"on a fixed beat, every bar, without exception"*;
   - E's home walker B2 → E2 runs on the C and G strings (the late slot's T+12 home pin, §7.4).
5. **The pin passages' harmony:** every pin passage opens on a second-inversion tonic, the walker on the region's
   fifth (5 of 5 passages, 200/200; Bob's *"the tonic sounds like a suspension, not a home"*), and closes on a bar of
   two pitch classes, the walker landing on the pin's (5 of 5, 200/200; a bare fifth in 118–200 of 200: F minor 135,
   F♯ minor 129, E home 200, E M2 118, E♭ 125). The violin's pins opened on the third in 5 of 6.
6. **Leaps:** bass → top in every fall bar; −19 out of the summit; +16/+17 into the return; +7..+12 into M2.
7. **The summit:** the 3/4 entry flicks +8 (F minor) and +9 (E♭) into the run; the 4/4 summit is a bare 13-note
   scale where its class (CL) alternates with the pedal note.
8. **The key late in E♭:** every head omits degree 7 (no E♮, E♯, D♯, D), and E♭'s is V1's B♭ configuration.
9. **Register high** at the apex: F minor A♭4 (+1 over the four-string ceiling), F♯ minor A4 (+2), E G♯4 (+1); F♯
   minor's notes ≥ A3 0.45.
10. **A bare arpeggio ending** (5 of 6 cello preludes end on a chord; R3 deferred).
11. **The departure's doubled leading tone** (G2 … G3 in F minor, G♯2 … G♯3 in F♯ minor), as in 1010/1 bar 13.

**Landmarks per piece** (every witness of every record the piece sounds, placed in its own key and on its own open
strings; **IN PITCH** = the §7.8 rule's hits, which the CLI must report exactly; the rest are transposed
resemblances; Bob is asked COPIED, per D-b):
- **F minor 1006. In pitch: none.** Transposed: 1007/1 1–6's plan (a five-bar tonic-pedal statement, then the
  applied dominant on its third; here a tone lower on a stopped F2, not 1007's open G2); 1006/1 1–7's plan (a two-bar
  fall, then five bars on T); 1008/1 and 1011/1 (minor → III); 1010/1 13 (the applied dominant on its third, the
  class); 1009/1 24–26 (the stopped pin with a walker below); 1009/1 35–36 and 1008/1 44–47 (`pin.near: 19`).
- **F♯ minor 1002. In pitch: 1012/1 bar 7 → bars 12–15** (E7/G♯2 → A, then open A3 in A; ours bar 7 E/G♯2 → A, then
  the open-A3 PEDAL in A, bars 10–14): the same pitches in the same local functions (V of A on its third; the region's
  tonic pedal on open A3). Same pitch, other function: 1008/1 44–47 (open A3 as the dominant of D minor; the witness
  of `pin.near: 19`) and 1007/1 31–36 (open A3 over V of G; the PO witness). Transposed: 1007/1 1–4's half-bar bass
  clock (the class, no contour shared); 1010/1's held fall over a stopped tonic pedal; 1009/1 bar 1's head class.
- **E major 1002. In pitch: 1012/1 22–29** (region pedal, stopped E3, degree 1 of the region in force: ours the home
  pin, bars 7–11, E major; theirs 1012/1's E-minor region, mode-free; §10.1 N1). No 1006/1 landmark in pitch (1006/1
  is a violin piece two octaves higher). Transposed: 1006/1's late plan in 1006/1's own key (head → five-bar statement → home pin with the walker below →
  departure; its home pedal is open E5 with the walker below, ours a stopped E3 in 4/4, 27 bars against 138); 1006/1
  3–7 (statement), 13–28 (home pedal); 1009/1 bar 1 (head class); 1009/1 35–36, 1008/1 44–47 (`pin.near: 19`).
- **E♭ major 1012. In pitch, three events with 1010/1:** the statement's held fall over stopped E♭2 (ours 2–6;
  1010/1 1–9, and 82–87 on its return); the departure F/A2 → B♭ (ours bar 7; 1010/1 bar 13, F7/A2 → B♭); the V on
  B♭2 before the tonic returns over E♭2 (ours 15–19; 1010/1 81, a one-bar B♭2 trill, then 82–87). Transposed:
  1009/1 bar 1 (head class); 1007/1 6, 1012/1 7 (the departure on the third); 1009/1 24–26.

**Pre-registered alternates** (used only by §6.5's branch (ii): a COPIED naming whose source bars are on the piece's
list; each alternate composed once, read once; placements and register measured, `reviser\out\alternates*.txt`,
`late_fifth.txt`):

| If Bob names COPIED on | Alternate | Placement | Its cost |
|---|---|---|---|
| E major (1006/1's plan) | **F♯ major 4/4 late h1, seed 1002** | #271 (216 skipped) | T/D as F♯ minor's; apex A♯4 (+3); < C3 0.10, ≥ A3 0.44 |
| E♭ major (1010/1) | **A♭ major 3/4 early h1, seed 1012** | #1 | high: ≥ A3 0.65, median 60, apex C5 (+5) |
| F♯ minor (1012/1) | **G♯ minor 4/4 early h1, seed 1002** | #6 (5 skipped) | high: ≥ A3 0.54, apex B4 (+4); no open PEDAL, so item (h) is lost. (C♯ minor, the clean low alternative, is bottom-heavy: < C3 0.33, the operator's named fault) |
| F minor | none | — | F minor has no in-pitch landmark and no alternate: a COPIED naming of an entry on its list ends C1; one off its list means the copy instruments failed: stop |

The alternates' own landmark lists are committed with the registration (commit 7; §10.1 fix 2), measured on the
landmark rule: F♯ major 1002, A♭ major 1012 and G♯ minor 1002 each have **none in pitch**
(`design\verify\out\landmark_alternates.txt`).

**The landmark report's unit** (§10.1 fix 4) is one hit = (role, our bars, source, source bars); the summit bar joins
the dominant-pedal hit (the role class is "dominant pedal (approach, summit)"). In that unit E♭ major has FOUR in-pitch
hits, all with 1010/1: statement 2–6 against 1010/1 1–9 and arrival 19–20 against 1010/1 82–87 (tonic pedal, stopped
E♭2); M1 bar 7 against 1010/1 13 (the departure's applied dominant on A2); approach and summit 15–18 against 1010/1 81
(the dominant, B♭2). F♯ minor's are M1 bar 7 against 1012/1 7 and M2 10–14 against 1012/1 12–15; E major's is home
7–11 against 1012/1 22–29.

### 7.14 Landing rule (fixed before the read) and hard stops

**Landing rule** (§6.3, quoted in the landing commit). C1 lands on master only if all hold:
- **(a)** the violin screen at the rebased tip is 0 bytes and set V is exact;
- **(b)** 0 checker errors, 0 anti-copy HARD hits, a silent backstop, and a landmark report equal to the committed
  list, on every registered piece;
- **(c)** Bob rates at least 3 of 4 FIT; no read's TOP fault is a stop-9 category; and no read names a COPIED
  passage under the adjudication below (or §6.5 (ii)'s alternate clears it);
- **(d)** the record is honest: Chaz matches each of the 31 items to Bob's own words, the commit states "k of 4 FIT"
  and "n of 31", and every missing predicted credit is recorded as missing, never relabelled.

**Why 3 of 4, not "every credit on every piece":** the violin's every-credit rule was NOT met by the four pieces the
operator then called *"all 4 are astounding"* (3 of 4 FIT, 24 of 26). Under the /goal, Bob's verdict stands in for his
ear (ruling 2026-09-21), so the landing threshold is the score his taste baseline actually earned.

**The COPIED adjudication, fixed before the read** (preservation critic E-f). Chaz counts a naming as COPIED only when
Bob's `copied[]` maps source bars one-to-one onto ours for **4 or more consecutive bars**, as the same notes or the
same passage plan bar for bar (the HARD gate's own length). A naming with no bar mapping, a mapping shorter than 4
bars, or *"the outline/layout is borrowed"* is RESEMBLANCE under (D-b): recorded in the ledger with its bars, never a
stop. A COPIED naming goes to §6.5 (ii) if its source bars are on the piece's list, and ends the redesign (stop 8)
if they are not.

**Hard stops** (stop, record, re-analyse; never tune a knob):
1. any violin `.note`, `.mid` or `.trace` byte, or a `.brief` field other than the predicted, at any commit;
2. any violin census or test count differs, including the 24-tonic census at commit 5, or a violin node id vanishes;
3. any cello weave byte at commits 1–5;
4. the import-closure proof fails, a kept module is orphaned, or reach finds a dead def;
5. the committed cello census differs from §7.12, a placement, fixture, must-reject or must-report misbehaves, or the
   landmark report differs from the committed list;
6. the Bach-through-checker counts differ from §7.8's restated counts;
7. any checker error in a composed piece; the backstop fires;
8. an anti-copy HARD hit; a COPIED naming off the piece's landmark list; a second COPIED naming;
9. **as any read's TOP fault:** a new figure every bar, one figure for the whole middle, a lurching bass, or a frame
   Bob cannot find (the violin's §11.15 applied it so: B minor's *"the bass jumps UP a seventh"* was fault 4 and did
   not stop). The likeliest route here is predicted fault 4, the floor rise into M2, a bet taken knowingly with the
   two measured fixes and their costs in §5.4;
10. a redraw, or a second compose of a registered pair outside commit 9's screen (an alternate is a new pair,
    composed once);
11. anything that contradicts §7.13's fixed bars or §7.5's emitted summits;
12. a rebase that moves violin notes (V1.1 landed mid-build): re-baseline, and stop unless V1.1 explains every byte;
13. a roster sweep composing the cello in B major;
14. a pre-commit hook rejection not fixed at source;
15. **a screen whose `common.constants.__file__` is not under the export, or a DB-backed gate test that skipped**
    instead of running (preservation P1, Chaz fix 3).

### 7.15 Registration as run (commit 7)

Run on `s/cello-v` at commit 6's tip (`f9542d15a`), from the built code, **before any note of a registered pair
exists**: no `tools/compose.py`, no seeded walk (`draw_walk` is never called), no `.note`, `.mid` or `.trace`. The
predictions were written first (`scratchpad\c1\prediction.txt`, from §7.5, §7.12, §7.13 and the expectation file).
What ran:

1. **The draw lines.** `draw_line(draw=drawn_frame(...))` on the genre's `plan_models` slice (`cello_prelude`) for
   seeds 1000–1039 in each mode, written to a file first; each row's seed then read from that text alone, the violin's
   §11.10 step 6 method (`preregister.py` → `draw_lines.txt`, `registration.txt`).
2. **The placements.** The resolved brief (`brief_resolver.resolve`, genre `cello_prelude`, the key and the seed) and
   the consort's scoring (`driver_pipeline._resolve_scoring`: `cello`, compass C2–D5, open strings C2 G2 D3 A3)
   through the Form's `body_bars` and the engine's own `plan_spine`, its trace recorded, stopping before
   `build_spans`; the plan is the one the harness places (asserted equal). The walk census is exact (the harness's
   `forward` and `section_paths`, every walk, never a sample).
3. **The fixed bars.** An exact surface DP over walk state × M1 colour × rank state (the harness's surface census,
   each bar written by the built `bar_surface` under the chord it sounds), pruned to realisations that complete: a bar
   is FIXED when every realisation writes it the same. Every pin passage is also written whole, by `bar_surface`, on
   each root path it can take. The summit is spelled by the built speller (`spell_line`) under the summit bar's grid
   slot, taken from the grid of the harness's seedless lowest-root walk (`first_walk`); the summit is V on every walk
   (`placements.py` → `placements.txt`, `placements.yaml`).
4. **The landmark lists.** The committed tool (`landmark_hits`, `data/anticopy/landmarks.yaml`) against the CLI's own
   sources (`slice_sources('cello_prelude')`, seven movements), on a trace made of `plan_spine`'s own `L1 Frame
   keys/pedals/passages` lines plus the `L1 Surface` entry of M1's first bar (its voicing, the rank state
   `bar_surface` returns, one on every realisation). Each constructed trace equals, byte for byte, the committed
   fixture's (`tests/fixtures/anticopy/landmark_cases.yaml`), and the hits are the same against every source of the
   table (`compare.py` checks all of it against the expectation file and this list).

**Verdict: every item equals §7.13.** The seeds (1006, 1002, 1002, 1012) and all nine combinations' lowest seeds; the
placements (T, D, apex, candidate, skips), the pins and walkers, the section root paths, the walks and realisations;
the SET of fixed bars (exactly §7.13's "Every bar the placement fixes" and the expectation file's `registered` bars)
and every one note for note; the summits as §7.5 emits them; the landmark lists (F minor none; F♯ minor 2; E 1; E♭ 4);
the alternates' seeds (1002, 1012, 1002), placements (#271 with 216 skipped, #1, #6 with 5 skipped) and lists (none in
pitch). No hard stop fired. One clarification of §7.13's Range column, which contradicts no fixed bar and no summit,
is recorded below and pointed to from §7.13.

**Pre-registration.** The lowest seed ≥ 1000 per combination, from the draw lines alone (all nine equal §7.13's):

```
major 3/4 early h1: 1012
major 3/4 early h2: 1015
major 3/4 late h1: 1000
major 3/4 late h2: 1006
major 4/4 early h1: 1003
major 4/4 late h1: 1002
minor 3/4 early h1: 1000
minor 3/4 early h2: 1006
minor 4/4 early h1: 1002
```

The draw lines, verbatim (the gate, then the alternates):

```
L1 Frame draw: cello_prelude seed 1006 minor, 3/4, timing early, head 2; head 2 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 2 | final 1; 24 bars
L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 27 bars
L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 27 bars
L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
```

**The placements as built** (`plan_spine`'s trace lines, verbatim; the draw line is each trace's first):

```
L1 Frame placed: cello_prelude seed 1006 in Fm, T F2 D C3 apex G#4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i Fm bars 1-7 | III Ab bars 8-15 | i Fm bars 16-24
L1 Frame pedals: I bars 3-7 | V bars 16-19 block apex | I bars 20-21
L1 Frame passages: statement bars 3-7 fall over F2 | M1 bars 8-10 fall over a free bass | M2 bars 11-15 pin stopped G#3, walker below D#3 C#3 C3 A#2 G#2 | approach bars 16-18 fall over C3 | arrival bars 20-21 fall over F2

L1 Frame placed: cello_prelude seed 1002 in F#m, T F#2 D C#3 apex A4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: i F#m bars 1-6 | III A bars 7-14 | i F#m bars 15-22
L1 Frame pedals: I bars 2-6 | V bars 15-18 block apex | I bars 19-20
L1 Frame passages: statement bars 2-6 fall over F#2 | M1 bars 7-9 fall over a free bass | M2 bars 10-14 pin open A3, walker below E3 D3 C#3 B2 A2 | approach bars 15-17 fall over C#3 | arrival bars 19-20 fall over F#2

L1 Frame placed: cello_prelude seed 1002 in E, T E2 D B2 apex G#4; candidate #181 (147 skipped on an empty bar)
L1 Frame keys: I E bars 1-6 | I E bars 7-11 | V B bars 12-19 | I E bars 20-27
L1 Frame pedals: I bars 2-6 | V bars 20-23 block apex | I bars 24-25
L1 Frame passages: statement bars 2-6 fall over E2 | home bars 7-11 pin stopped E3, walker below B2 A2 G#2 F#2 E2 | M1 bars 12-14 fall over a free bass | M2 bars 15-19 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | approach bars 20-22 fall over B2 | arrival bars 24-25 fall over E2

L1 Frame placed: cello_prelude seed 1012 in Eb, T D#2 D A#2 apex G4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Eb bars 1-6 | V Bb bars 7-14 | I Eb bars 15-22
L1 Frame pedals: I bars 2-6 | V bars 15-18 block apex | I bars 19-20
L1 Frame passages: statement bars 2-6 fall over D#2 | M1 bars 7-9 fall over a free bass | M2 bars 10-14 pin stopped A#3, walker below F3 D#3 D3 C3 A#2 | approach bars 15-17 fall over A#2 | arrival bars 19-20 fall over D#2
```

| Piece | Walks / realisations | Root paths (statement, home, M1, M2, approach, arrival) | Realised range |
|---|---|---|---|
| F minor 1006 | 28,938 / 32,648 | 35, —, 11, 2, 14, 4 | F2–G#4, or D#2–G#4 (D#2 at bar 10 in 11,130 of 32,648 realisations) |
| F♯ minor 1002 | 28,938 / 32,648 | 35, —, 11, 2, 14, 4 | F#2–A4, or E2–A4 (E2 at bar 9 in 11,130 of 32,648 realisations) |
| E major 1002 | 18,810 / 21,204 | 38, 1, 11, 2, 11, 3 | E2–G#4 |
| E♭ major 1012 | 17,337 / 19,542 | 36, —, 11, 2, 11, 3 | D#2–G4 |

**The Range column of §7.13 is T–apex.** In E and E♭ the realised floor is T. In both minor pieces M1's last bar, a
fall over the free bass (G8) on the III region's fifth, can sound a whole tone BELOW T: F minor bar 10 on D♯2 (E♭2;
the bar is V of A♭, its I⁶₄ or iii⁶ over E♭2), F♯ minor bar 9 on E2 (V of A, I⁶₄ or iii⁶ over E2), each in 11,130 of
32,648 realisations (exact). It is not new: §7.12's probe drew it in 10 and 18 of 200 sampled walks (its "M1 → M2 +12"
is the step from that low bar to M2's first walker note, D♯3 and E3), and §7.13's fault 4 predicts the +12. The
composed range is therefore registered as T–apex, or T−2–apex with the low note on M1's last bar only; any other note
below T, or one below T−2, is a surprise at commit 8. The prediction itself is unchanged. (G♯ minor, the F♯ minor
alternate, likewise reaches F♯2 at bar 9; F♯ and A♭ major stay T–apex.)

**Every bar the placement fixes, as built** (`bar_surface`'s written pitches in the trace's internal sharp spelling,
beats run together; the summit as WRITTEN, on the natural scale in minor). Every other bar varies with the walk:

- **F minor 1006** (fixed: 1, 2, 3, 8, 11, 12, 13, 16, 19, 20, 22, 23, 24; varying: 4, 5, 6, 7, 9, 10, 14, 15, 17, 18,
  21):

  ```
   1 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
   2 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
   3 F2 G#3 F3 C3 G#3 F3 C3 F3 G#3 C3 F3 C3
   8 G2 A#3 G3 D#3 A#3 G3 D#3 G3 A#3 D#3 G3 D#3
  11 D#3 G#3 C4 G#3 C4 G#3 D#3 G#3 D#3 G#3 C4 G#3
  12 C#3 G#3 A#3 G#3 A#3 G#3 C#3 G#3 C#3 G#3 A#3 G#3
  13 C3 G#3 D#4 G#3 D#4 G#3 C3 G#3 C3 G#3 D#4 G#3
  16 C3 E4 C4 G3 E4 C4 G3 C4 E4 G3 C4 G3
  19 C3 G#3 A#3 C4 C#4 D#4 F4 G4 G#4 G4 E4 C4
  20 F2 G#3 F3 C3 G#3 F3 C3 F3 G#3 C3 F3 C3
  22 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
  23 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
  24 F2 G#2 C3 F3 G#3 C4 F4
  ```

- **F♯ minor 1002** (fixed: 1, 2, 7, 10, 11, 12, 15, 18, 19, 21, 22; varying: 3, 4, 5, 6, 8, 9, 13, 14, 16, 17, 20):

  ```
   1 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
   2 F#2 A3 F#3 C#3 A3 F#3 C#3 F#3 F#2 F#3 C#3 F#3 A3 C#3 F#3 C#3
   7 G#2 B3 G#3 E3 B3 G#3 E3 G#3 G#2 G#3 E3 G#3 B3 E3 G#3 E3
  10 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3
  11 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3
  12 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3
  15 C#3 F4 C#4 G#3 F4 C#4 G#3 C#4 C#3 C#4 G#3 C#4 F4 G#3 C#4 G#3
  18 C#3 D3 E3 F#3 G#3 A3 B3 C#4 D4 E4 F#4 G#4 A4 G#4 F4 C#4
  19 F#2 A3 F#3 C#3 A3 F#3 C#3 F#3 F#2 F#3 C#3 F#3 A3 C#3 F#3 C#3
  21 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
  22 F#2 A2 C#3 F#3 A3 C#4 F#4
  ```

- **E major 1002** (fixed: 1, 2, 7, 8, 9, 10, 11, 12, 15, 16, 17, 20, 23, 24, 26, 27; varying: 3, 4, 5, 6, 13, 14, 18,
  19, 21, 22, 25):

  ```
   1 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
   2 E2 G#3 E3 B2 G#3 E3 B2 E3 E2 E3 B2 E3 G#3 B2 E3 B2
   7 B2 E3 G#3 E3 G#3 E3 B2 E3 B2 E3 G#3 E3 G#3 E3 B2 E3
   8 A2 E3 F#3 E3 F#3 E3 A2 E3 A2 E3 F#3 E3 F#3 E3 A2 E3
   9 G#2 E3 B3 E3 B3 E3 G#2 E3 G#2 E3 B3 E3 B3 E3 G#2 E3
  10 F#2 E3 B3 E3 B3 E3 F#2 E3 F#2 E3 B3 E3 B3 E3 F#2 E3
  11 E2 E3 B3 E3 B3 E3 E2 E3 E2 E3 B3 E3 B3 E3 E2 E3
  12 A#2 C#4 A#3 F#3 C#4 A#3 F#3 A#3 A#2 A#3 F#3 A#3 C#4 F#3 A#3 F#3
  15 F#3 B3 D#4 B3 D#4 B3 F#3 B3 F#3 B3 D#4 B3 D#4 B3 F#3 B3
  16 E3 B3 C#4 B3 C#4 B3 E3 B3 E3 B3 C#4 B3 C#4 B3 E3 B3
  17 D#3 B3 F#4 B3 F#4 B3 D#3 B3 D#3 B3 F#4 B3 F#4 B3 D#3 B3
  20 B2 D#4 B3 F#3 D#4 B3 F#3 B3 B2 B3 F#3 B3 D#4 F#3 B3 F#3
  23 B2 C#3 D#3 E3 F#3 G#3 A3 B3 C#4 D#4 E4 F#4 G#4 F#4 D#4 B3
  24 E2 G#3 E3 B2 G#3 E3 B2 E3 E2 E3 B2 E3 G#3 B2 E3 B2
  26 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
  27 E2 G#2 B2 E3 G#3 B3 E4
  ```

- **E♭ major 1012** (fixed: 1, 2, 7, 10, 11, 12, 15, 18, 19, 21, 22; varying: 3, 4, 5, 6, 8, 9, 13, 14, 16, 17, 20):

  ```
   1 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
   2 D#2 G3 D#3 A#2 G3 D#3 A#2 D#3 G3 A#2 D#3 A#2
   7 A2 C4 A3 F3 C4 A3 F3 A3 C4 F3 A3 F3
  10 F3 A#3 D4 A#3 D4 A#3 F3 A#3 F3 A#3 D4 A#3
  11 D#3 A#3 C4 A#3 C4 A#3 D#3 A#3 D#3 A#3 C4 A#3
  12 D3 A#3 F4 A#3 F4 A#3 D3 A#3 D3 A#3 F4 A#3
  15 A#2 D4 A#3 F3 D4 A#3 F3 A#3 D4 F3 A#3 F3
  18 A#2 G3 G#3 A#3 C4 D4 D#4 F4 G4 F4 D4 A#3
  19 D#2 G3 D#3 A#2 G3 D#3 A#2 D#3 G3 A#2 D#3 A#2
  21 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
  22 D#2 G2 A#2 D#3 G3 A#3 D#4
  ```

**The pin passages on every root path they can take** (M2's two paths share their first three bars; E's home has one
path):

```
F minor 1006
  M2 [I II I II I]
    11 D#3 G#3 C4 G#3 C4 G#3 D#3 G#3 D#3 G#3 C4 G#3
    12 C#3 G#3 A#3 G#3 A#3 G#3 C#3 G#3 C#3 G#3 A#3 G#3
    13 C3 G#3 D#4 G#3 D#4 G#3 C3 G#3 C3 G#3 D#4 G#3
    14 A#2 G#3 C#4 G#3 C#4 G#3 A#2 G#3 A#2 G#3 C#4 G#3
    15 G#2 G#3 C4 G#3 C4 G#3 G#2 G#3 G#2 G#3 C4 G#3
  M2 [I II I V I]
    11 D#3 G#3 C4 G#3 C4 G#3 D#3 G#3 D#3 G#3 C4 G#3
    12 C#3 G#3 A#3 G#3 A#3 G#3 C#3 G#3 C#3 G#3 A#3 G#3
    13 C3 G#3 D#4 G#3 D#4 G#3 C3 G#3 C3 G#3 D#4 G#3
    14 A#2 G#3 D#4 G#3 D#4 G#3 A#2 G#3 A#2 G#3 D#4 G#3
    15 G#2 G#3 D#4 G#3 D#4 G#3 G#2 G#3 G#2 G#3 D#4 G#3
F# minor 1002
  M2 [I II I II I]
    10 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3
    11 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3
    12 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3
    13 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3
    14 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3
  M2 [I II I V I]
    10 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3
    11 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3
    12 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3
    13 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3
    14 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3
E major 1002
  home [I II I V I]
     7 B2 E3 G#3 E3 G#3 E3 B2 E3 B2 E3 G#3 E3 G#3 E3 B2 E3
     8 A2 E3 F#3 E3 F#3 E3 A2 E3 A2 E3 F#3 E3 F#3 E3 A2 E3
     9 G#2 E3 B3 E3 B3 E3 G#2 E3 G#2 E3 B3 E3 B3 E3 G#2 E3
    10 F#2 E3 B3 E3 B3 E3 F#2 E3 F#2 E3 B3 E3 B3 E3 F#2 E3
    11 E2 E3 B3 E3 B3 E3 E2 E3 E2 E3 B3 E3 B3 E3 E2 E3
  M2 [I II I II I]
    15 F#3 B3 D#4 B3 D#4 B3 F#3 B3 F#3 B3 D#4 B3 D#4 B3 F#3 B3
    16 E3 B3 C#4 B3 C#4 B3 E3 B3 E3 B3 C#4 B3 C#4 B3 E3 B3
    17 D#3 B3 F#4 B3 F#4 B3 D#3 B3 D#3 B3 F#4 B3 F#4 B3 D#3 B3
    18 C#3 B3 E4 B3 E4 B3 C#3 B3 C#3 B3 E4 B3 E4 B3 C#3 B3
    19 B2 B3 D#4 B3 D#4 B3 B2 B3 B2 B3 D#4 B3 D#4 B3 B2 B3
  M2 [I II I V I]
    15 F#3 B3 D#4 B3 D#4 B3 F#3 B3 F#3 B3 D#4 B3 D#4 B3 F#3 B3
    16 E3 B3 C#4 B3 C#4 B3 E3 B3 E3 B3 C#4 B3 C#4 B3 E3 B3
    17 D#3 B3 F#4 B3 F#4 B3 D#3 B3 D#3 B3 F#4 B3 F#4 B3 D#3 B3
    18 C#3 B3 F#4 B3 F#4 B3 C#3 B3 C#3 B3 F#4 B3 F#4 B3 C#3 B3
    19 B2 B3 F#4 B3 F#4 B3 B2 B3 B2 B3 F#4 B3 F#4 B3 B2 B3
Eb major 1012
  M2 [I II I II I]
    10 F3 A#3 D4 A#3 D4 A#3 F3 A#3 F3 A#3 D4 A#3
    11 D#3 A#3 C4 A#3 C4 A#3 D#3 A#3 D#3 A#3 C4 A#3
    12 D3 A#3 F4 A#3 F4 A#3 D3 A#3 D3 A#3 F4 A#3
    13 C3 A#3 D#4 A#3 D#4 A#3 C3 A#3 C3 A#3 D#4 A#3
    14 A#2 A#3 D4 A#3 D4 A#3 A#2 A#3 A#2 A#3 D4 A#3
  M2 [I II I V I]
    10 F3 A#3 D4 A#3 D4 A#3 F3 A#3 F3 A#3 D4 A#3
    11 D#3 A#3 C4 A#3 C4 A#3 D#3 A#3 D#3 A#3 C4 A#3
    12 D3 A#3 F4 A#3 F4 A#3 D3 A#3 D3 A#3 F4 A#3
    13 C3 A#3 F4 A#3 F4 A#3 C3 A#3 C3 A#3 F4 A#3
    14 A#2 A#3 F4 A#3 F4 A#3 A#2 A#3 A#2 A#3 F4 A#3
```

**The summits.** Written by `bar_surface`, then spelled by `spell_line` under the summit's slot (in minor the slot
raises the 7th, and pass 2 the 6th that steps into it): each equals §7.5's emitted bar.

```
Fm   written C3 G#3 A#3 C4 C#4 D#4 F4 G4 G#4 G4 E4 C4; emitted C3 G#3 A#3 C4 D4 E4 F4 G4 G#4 G4 E4 C4
F#m  written C#3 D3 E3 F#3 G#3 A3 B3 C#4 D4 E4 F#4 G#4 A4 G#4 F4 C#4; emitted C#3 D#3 F3 F#3 G#3 A3 B3 C#4 D#4 F4 F#4 G#4 A4 G#4 F4 C#4
E    written B2 C#3 D#3 E3 F#3 G#3 A3 B3 C#4 D#4 E4 F#4 G#4 F#4 D#4 B3
Eb   written A#2 G3 G#3 A#3 C4 D4 D#4 F4 G4 F4 D4 A#3
```

**The landmark lists** (the §10.1 unit: role, our bars, source, source bars; IN PITCH, the tool's hits, which the
commit-8 CLI report must equal, hard stop 5). The M1 voicings the traces carry: F minor 1006 `L1 Surface: 8
G2-D#3-G3-A#3`; F♯ minor 1002 `L1 Surface: 7 G#2-E3-G#3-B3`; E major 1002 `L1 Surface: 12 A#2-F#3-A#3-C#4`; E♭ major
1012 `L1 Surface: 7 A2-F3-A3-C4`.

- **F minor 1006:** none.
- **F♯ minor 1002:** M1 7–7 against BWV 1012/1 7–7; M2 10–14 against BWV 1012/1 12–15.
- **E major 1002:** home 7–11 against BWV 1012/1 22–29.
- **E♭ major 1012:** statement 2–6 against BWV 1010/1 1–9 and 82–87; M1 7–7 against BWV 1010/1 13–13; approach 15–18
  against BWV 1010/1 81–81; arrival 19–20 against BWV 1010/1 1–9 and 82–87.

The transposed entries (§6.5 (ii): a COPIED naming of ANY entry, in pitch or transposed) are §7.13's "Landmarks per
piece", quoted in the block below as `listed_in_7_13`.

```yaml
# cello_prelude_passage.md S7.15: the registration as run (commit 7), before any note of a pair exists.
# `landmarks` are the IN-PITCH hits in the S10.1 unit; `cli` the exact LANDMARK lines
# tools/analysis/anticopy_cli.py must print for the composed piece (hard stop 5 on any difference);
# every report also prints `NO LANDMARK ROWS: BWV 1006/1` (the slice's one source without rows).
schema_version: 1
registered:
  - key: Fm
    seed: 1006
    draw: minor 3/4 early h2
    bars: 24
    placement: {candidate: 6, skipped: 5, T: F2, D: C3, apex: G#4}
    range: {floor: F2, top: G#4, below_t: {bar: 10, pitch: D#2, realisations: 11130, of: 32648}}
    landmarks: []            # in pitch: none; the CLI prints no LANDMARK line
    cli: []
    alternate: none            # a COPIED naming on its list ends C1 (S6.5 (ii))
    listed_in_7_13: |
      **F minor 1006. In pitch: none.** Transposed: 1007/1 1–6's plan (a five-bar tonic-pedal statement, then the applied dominant on its third; here a tone lower on a stopped F2, not 1007's open G2); 1006/1 1–7's plan (a two-bar fall, then five bars on T); 1008/1 and 1011/1 (minor → III); 1010/1 13 (the applied dominant on its third, the class); 1009/1 24–26 (the stopped pin with a walker below); 1009/1 35–36 and 1008/1 44–47 (`pin.near: 19`).
  - key: F#m
    seed: 1002
    draw: minor 4/4 early h1
    bars: 22
    placement: {candidate: 1, skipped: 0, T: F#2, D: C#3, apex: A4}
    range: {floor: F#2, top: A4, below_t: {bar: 9, pitch: E2, realisations: 11130, of: 32648}}
    landmarks:
      - {role: M1, ours: [7, 7], source: BWV 1012/1, theirs: [[7, 7]]}
      - {role: M2, ours: [10, 14], source: BWV 1012/1, theirs: [[12, 15]]}
    cli:
      - 'LANDMARK M1 ours 7-7 BWV 1012/1 7-7'
      - 'LANDMARK M2 ours 10-14 BWV 1012/1 12-15'
    alternate: {key: G#m, seed: 1002}
    listed_in_7_13: |
      **F♯ minor 1002. In pitch: 1012/1 bar 7 → bars 12–15** (E7/G♯2 → A, then open A3 in A; ours bar 7 E/G♯2 → A, then the open-A3 PEDAL in A, bars 10–14): the same pitches in the same local functions (V of A on its third; the region's tonic pedal on open A3). Same pitch, other function: 1008/1 44–47 (open A3 as the dominant of D minor; the witness of `pin.near: 19`) and 1007/1 31–36 (open A3 over V of G; the PO witness). Transposed: 1007/1 1–4's half-bar bass clock (the class, no contour shared); 1010/1's held fall over a stopped tonic pedal; 1009/1 bar 1's head class.
  - key: E
    seed: 1002
    draw: major 4/4 late h1
    bars: 27
    placement: {candidate: 181, skipped: 147, T: E2, D: B2, apex: G#4}
    range: {floor: E2, top: G#4, below_t: none}
    landmarks:
      - {role: home, ours: [7, 11], source: BWV 1012/1, theirs: [[22, 29]]}
    cli:
      - 'LANDMARK home ours 7-11 BWV 1012/1 22-29'
    alternate: {key: F#, seed: 1002}
    listed_in_7_13: |
      **E major 1002. In pitch: 1012/1 22–29** (region pedal, stopped E3, degree 1 of the region in force: ours the home pin, bars 7–11, E major; theirs 1012/1's E-minor region, mode-free; §10.1 N1). No 1006/1 landmark in pitch (1006/1 is a violin piece two octaves higher). Transposed: 1006/1's late plan in 1006/1's own key (head → five-bar statement → home pin with the walker below → departure; its home pedal is open E5 with the walker below, ours a stopped E3 in 4/4, 27 bars against 138); 1006/1 3–7 (statement), 13–28 (home pedal); 1009/1 bar 1 (head class); 1009/1 35–36, 1008/1 44–47 (`pin.near: 19`).
  - key: Eb
    seed: 1012
    draw: major 3/4 early h1
    bars: 22
    placement: {candidate: 1, skipped: 0, T: D#2, D: A#2, apex: G4}
    range: {floor: D#2, top: G4, below_t: none}
    landmarks:
      - {role: statement, ours: [2, 6], source: BWV 1010/1, theirs: [[1, 9], [82, 87]]}
      - {role: M1, ours: [7, 7], source: BWV 1010/1, theirs: [[13, 13]]}
      - {role: approach, ours: [15, 18], source: BWV 1010/1, theirs: [[81, 81]]}
      - {role: arrival, ours: [19, 20], source: BWV 1010/1, theirs: [[1, 9], [82, 87]]}
    cli:
      - 'LANDMARK statement ours 2-6 BWV 1010/1 1-9, 82-87'
      - 'LANDMARK M1 ours 7-7 BWV 1010/1 13-13'
      - 'LANDMARK approach ours 15-18 BWV 1010/1 81-81'
      - 'LANDMARK arrival ours 19-20 BWV 1010/1 1-9, 82-87'
    alternate: {key: Ab, seed: 1012}
    listed_in_7_13: |
      **E♭ major 1012. In pitch, three events with 1010/1:** the statement's held fall over stopped E♭2 (ours 2–6; 1010/1 1–9, and 82–87 on its return); the departure F/A2 → B♭ (ours bar 7; 1010/1 bar 13, F7/A2 → B♭); the V on B♭2 before the tonic returns over E♭2 (ours 15–19; 1010/1 81, a one-bar B♭2 trill, then 82–87). Transposed: 1009/1 bar 1 (head class); 1007/1 6, 1012/1 7 (the departure on the third); 1009/1 24–26.
alternates:                # S7.13; each composed once and read once, only under S6.5 (ii)
  - key: F#
    seed: 1002
    draw: major 4/4 late h1
    bars: 27
    placement: {candidate: 271, skipped: 216, T: F#2, D: C#3, apex: A#4}
    range: {floor: F#2, top: A#4, below_t: none}
    landmarks: []            # in pitch: none; the CLI prints no LANDMARK line
    cli: []
    replaces: E
  - key: Ab
    seed: 1012
    draw: major 3/4 early h1
    bars: 22
    placement: {candidate: 1, skipped: 0, T: G#2, D: D#3, apex: C5}
    range: {floor: G#2, top: C5, below_t: none}
    landmarks: []            # in pitch: none; the CLI prints no LANDMARK line
    cli: []
    replaces: Eb
  - key: G#m
    seed: 1002
    draw: minor 4/4 early h1
    bars: 22
    placement: {candidate: 6, skipped: 5, T: G#2, D: D#3, apex: B4}
    range: {floor: G#2, top: B4, below_t: {bar: 9, pitch: F#2, realisations: 11130, of: 32648}}
    landmarks: []            # in pitch: none; the CLI prints no LANDMARK line
    cli: []
    replaces: F#m
```

**The alternates** (§7.13; composed once and read once, only under §6.5 (ii)):

```
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 27 bars
L1 Frame placed: cello_prelude seed 1002 in F#, T F#2 D C#3 apex A#4; candidate #271 (216 skipped on an empty bar)
L1 Frame keys: I F# bars 1-6 | I F# bars 7-11 | V C# bars 12-19 | I F# bars 20-27
L1 Frame pedals: I bars 2-6 | V bars 20-23 block apex | I bars 24-25
L1 Frame passages: statement bars 2-6 fall over F#2 | home bars 7-11 pin stopped F#3, walker below C#3 B2 A#2 G#2 F#2 | M1 bars 12-14 fall over a free bass | M2 bars 15-19 pin stopped C#4, walker below G#3 F#3 F3 D#3 C#3 | approach bars 20-22 fall over C#3 | arrival bars 24-25 fall over F#2

L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
L1 Frame placed: cello_prelude seed 1012 in Ab, T G#2 D D#3 apex C5; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Ab bars 1-6 | V Eb bars 7-14 | I Ab bars 15-22
L1 Frame pedals: I bars 2-6 | V bars 15-18 block apex | I bars 19-20
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-9 fall over a free bass | M2 bars 10-14 pin stopped D#4, walker below A#3 G#3 G3 F3 D#3 | approach bars 15-17 fall over D#3 | arrival bars 19-20 fall over G#2

L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 3 | M2 5 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 22 bars
L1 Frame placed: cello_prelude seed 1002 in G#m, T G#2 D D#3 apex B4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i G#m bars 1-6 | III B bars 7-14 | i G#m bars 15-22
L1 Frame pedals: I bars 2-6 | V bars 15-18 block apex | I bars 19-20
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-9 fall over a free bass | M2 bars 10-14 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | approach bars 15-17 fall over D#3 | arrival bars 19-20 fall over G#2
```

| Alternate | Replaces | Placement | Realised range | In-pitch landmarks |
|---|---|---|---|---|
| F♯ major 1002 (major 4/4 late h1) | E major 1002 | #271 (216 skipped); T F#2, D C#3, apex A#4; 27 bars | F#2–A#4 | none |
| A♭ major 1012 (major 3/4 early h1) | E♭ major 1012 | #1 (0 skipped); T G#2, D D#3, apex C5; 22 bars | G#2–C5 | none |
| G♯ minor 1002 (minor 4/4 early h1) | F♯ minor 1002 | #6 (5 skipped); T G#2, D D#3, apex B4; 22 bars | G#2–B4, or F#2–B4 (F#2 at bar 9) | none |

**The prediction, unchanged.** Quoted verbatim from §7.13 (the checker, the leaps, the credits (a)–(i) with their
pieces, the predicted 26 to 29 of 31, the ranked faults); nothing in this section changes it:

> **Checker:** 0 errors in all four; 0 warnings expected (possible: `unseated_repeat`, `bar_shape_repeat`);
> `literal_repeat` without P1 fires on F♯ minor only.
>
> **Leaps:** summit → arrival −19 in all four (F minor C4 → F2, F♯ minor C♯4 → F♯2, E B3 → E2, E♭ B♭3 → E♭2); arrival
> → return +16/+17 (M §8.3); into the summit +8 (F minor) and +9 (E♭), +2 (F♯ minor and E); bass → top in every fall
> bar (15.0–20.5 leaps > 12 per piece); M1 → M2 +7..+12 in 86–89% of walks.
>
> **Credits Bob should give** (the release items, **31**):
>
> | Item | Clause | Pieces |
> |---|---|---|
> | (a) | the key stated at the start over a tonic pedal | all 4; **at risk in E♭** (the h1 head omits D, V1's B♭ configuration) |
> | (b) | the opening comes back | all 4 |
> | (c) | the bass on a fixed beat in a fixed register in the held falls (beat 1 in 3/4; beats 1 and 3 in 4/4) | all 4 |
> | (d) | one shape held while the harmony changes under it, re-voiced bar by bar | all 4 |
> | (e) | a pedal passage: a fixed voice against a voice walking by step | all 4 |
> | (f) | the summit reached by a run, never a jump | all 4; **predicted MISSED in F minor and E♭** (+8/+9 into a 7-step run, V1's *"flick of the wrist"*) |
> | (g) | a dominant pedal and a cadential 6/4 peak ending in a real cadence, on the final note | all 4 |
> | (h) | an open string ringing again and again against the walking voice | F♯ minor |
> | **(i)** | **the bass heard as its own voice, on beats 1 and 3 (L5's percept, tested, not asserted)** | **F♯ minor, E; at risk** (never re-heard on this engine; the pin bars break the clock) |
>
> Predicted: **26 to 29 of 31**. Predicted missed: (f) in F minor and E♭. At risk: (a) in E♭, (i) in both 4/4 pieces.
> If Bob does not credit (i), the claim that C1 reproduces L5 is refuted and recorded so. **Predicted NOT credited:**
> *"heard as 2 melodies, a soprano and a bass"* (no soprano line is built; Bob's likely words: the top goes nowhere).
> **Predicted partial, not counted:** *"the soprano moves by step"* (the top rank steps in 0.63–0.71 of fall bar
> changes and holds in the rest; the pins' top, O, holds).
>
> **Faults predicted, most likely first:**
> 1. **Mechanical** (the violin's D1): identical adjacent bars (mean 1.06–2.23, up to 5); the arrival's first bar copies
>    the statement's in all four; the return is the head. **Worse than the violin in the 4/4 pins:** F♯ minor's open
>    PEDAL plays one beat four times for three fixed bars (10–12: E3 A3 C♯4 A3 ×4; the violin's is ×3), and E's home
>    repeats 15 of 16 notes bar to bar (only the four W notes change).
> 2. **Stasis in the 4/4 pin bars** (root D; Bob: *"a bar of three pitches is a bar of silence that keeps making
>    noise"*): 16 notes on 3 pitches, 4.07 s per bar at 59, against 12 notes and 1.94 s in the violin bars Bob
>    credited. E major 10 of 27 bars (home 5, M2 5), F♯ minor 5 of 22. Bach's cello pedals move their free notes every
>    beat (1007/1 31–36; 1009/1 45–60 in 14 of 16 bars); the 4/4 stopped cycle and its walker rate have no 4/4 witness.
> 3. **Too short; nothing pulls:** 22–27 bars against Bach's 42–104; applied dominants only in M1, triads, never the
>    sevenths Bach's departures carry; one chord a bar.
> 4. **The bass** (the likeliest route to stop 9, taken knowingly, §5.4):
>    - the floor rises into M2 by +7..+12 in 173–177 of 200 walks in all four (G8 moved V1's D3 jump there, measured);
>      E also rises +7 from the statement into its home pin (200/200);
>    - in every pin passage the lowest voice leaves the clock (slots 1, 7, 9 / 1, 7, 9, 15 / 1, 5, 9, 13), against the
>      texture sentence's *"on a fixed beat, every bar, without exception"*;
>    - E's home walker B2 → E2 runs on the C and G strings (the late slot's T+12 home pin, §7.4).
> 5. **The pin passages' harmony:** every pin passage opens on a second-inversion tonic, the walker on the region's
>    fifth (5 of 5 passages, 200/200; Bob's *"the tonic sounds like a suspension, not a home"*), and closes on a bar of
>    two pitch classes, the walker landing on the pin's (5 of 5, 200/200; a bare fifth in 118–200 of 200: F minor 135,
>    F♯ minor 129, E home 200, E M2 118, E♭ 125). The violin's pins opened on the third in 5 of 6.
> 6. **Leaps:** bass → top in every fall bar; −19 out of the summit; +16/+17 into the return; +7..+12 into M2.
> 7. **The summit:** the 3/4 entry flicks +8 (F minor) and +9 (E♭) into the run; the 4/4 summit is a bare 13-note
>    scale where its class (CL) alternates with the pedal note.
> 8. **The key late in E♭:** every head omits degree 7 (no E♮, E♯, D♯, D), and E♭'s is V1's B♭ configuration.
> 9. **Register high** at the apex: F minor A♭4 (+1 over the four-string ceiling), F♯ minor A4 (+2), E G♯4 (+1); F♯
>    minor's notes ≥ A3 0.45.
> 10. **A bare arpeggio ending** (5 of 6 cello preludes end on a chord; R3 deferred).
> 11. **The departure's doubled leading tone** (G2 … G3 in F minor, G♯2 … G♯3 in F♯ minor), as in 1010/1 bar 13.

**What commit 8 compares against this section.** Each composed trace's `L1 Frame draw`, `placed`, `keys`, `pedals` and
`passages` lines equal the lines above verbatim; every fixed bar is the bar above, note for note; each pin passage is
the one above on the root path the walk took; the summit is §7.5's emitted bar; the range is the registered one; the
CLI's LANDMARK lines are the `cli` lines of the block above, exactly; and the checker, the leaps, the credits and the
faults are read against the quoted prediction.

### 7.16 The C1 read (2026-09-25)

**Verdict: C1 does NOT land. Bob rated 1 of 4 FIT, and 30 of the 31 release items are credited.** F minor is FIT;
E major, E♭ major and F♯ minor are NOT FIT. Landing condition (c) fails on quality, and no hard stop fired. §6.5's
branch (i) fires. Branch (ii) does not: no read names a COPIED passage, so no alternate was composed. Chaz's call for
the one redesign round is §6.1's row *"Too short; nothing pulls"*, built as a melodic-sequence class (SEQ). The
prediction is left as registered (§7.13, §7.15); where the outcome differs, it is recorded here and never relabelled.

**What ran** (commit 8's first half, on `s/cello-v` at commit 7's tip `36ef795ae`; the §7.11 commands). The
prediction was written before any compose (`scratchpad\c1\prediction_c8.txt`). Each registered pair was composed
exactly once, from `W`, into a directory that did not exist before:

| Pair | Metre | Bars | Notes | Checker | Anti-copy (HARD; LANDMARK lines) |
|---|---|---|---|---|---|
| F minor 1006 | 3/4 | 24 | 283 | 0 errors, 0 warnings | 0; none |
| F♯ minor 1002 | 4/4 | 22 | 343 | 0 errors, 0 warnings | 0; `M1 ours 7-7 BWV 1012/1 7-7`, `M2 ours 10-14 BWV 1012/1 12-15` |
| E major 1002 | 4/4 | 27 | 423 | 0 errors, 0 warnings | 0; `home ours 7-11 BWV 1012/1 22-29` |
| E♭ major 1012 | 3/4 | 22 | 259 | 0 errors, 0 warnings | 0; the four 1010/1 lines (statement 2–6, M1 7, approach 15–18, arrival 19–20) |

- Bars and notes are as predicted. Every compose exited 0, so the backstop was silent. `tempo_bpm: 59` is in every
  `.brief`, and `set_tempo` 59 in every `.mid` and `.human.mid`.
- Each trace's `L1 Frame draw`, `placed`, `keys`, `pedals` and `passages` lines equal §7.15's verbatim. The M1
  `L1 Surface` entries are the registered ones: F minor `8 G2-D#3-G3-A#3`, F♯ minor `7 G#2-E3-G#3-B3`, E
  `12 A#2-F#3-A#3-C#4`, E♭ `7 A2-F3-A3-C4`.
- Every fixed bar of §7.13 equals the composed bar note for note (by MIDI). Every pin passage is one registered root
  path, and each summit is §7.5's emitted bar (F minor bar 19, F♯ minor 18, E 23, E♭ 18). `compare_c8.py`, which
  parses every expected value from this document's text, reports 0 fails. Its first pass reported two false
  mismatches, because it compared the minor summits against §7.15's fixed-bar list, which prints them AS WRITTEN. The
  script was corrected to skip only a summit listed as written, and re-run on the same files; nothing was recomposed.
- Range: F minor F2–A♭4, F♯ minor F♯2–A4, E E2–G♯4, E♭ E♭2–G4. The apex is the unique maximum in each. The optional
  note below T was not taken (F minor bar 10 bass G2, F♯ minor bar 9 bass A2).
- Every anti-copy report exits 0 with 0 CLEARED and 0 FLAGGED, and prints `NO LANDMARK ROWS: BWV 1006/1`. The longest
  exact interval run is 9 (F minor, E), 8 (F♯ minor) and 7 (E♭).
- Leaps: summit → arrival −19 in all four. Into the summit: +8 F minor, +9 E♭, +2 F♯ minor and E. M1 → M2 floor: +8
  F minor, +7 F♯ minor, +7 E, +10 E♭. Leaps > 12: 15, 17, 19 and 15 (the 200-walk means 15.0, 18.0, 20.5 and 15.0).
  Arrival → return: +17 in F minor, F♯ minor and E♭, and **+15 in E major**.
- Identical adjacent bars: F minor 1 (20–21), F♯ minor 1 (8–9), E 1 (12–13), E♭ 3 (3–4, 7–8, 19–20). The median
  pitches (55, 56, 54, 55) equal §7.12's.

**The one item seen and not predicted: E major's arrival → return is +15, not +16/+17.**
- Cause: bar 25, the arrival's second bar, is a registered varying bar (§7.12 registers three major arrival root
  paths). This walk took ii there (`L2h Harmony bar 25 E ii PD`; `L1 Surface 25 E2-C#3-F#3-A3`), and a 4/4 fall ends on
  its lowest upper note, so C♯3 → E4 is +15. The "+16/+17" was carried from M §8.3 and never re-derived for the major
  arrival's ii path. The model admits the result; only the summary line omitted it.
- **Ruled a prediction-text error, not a surprise stop.** §7.15 reads the leaps with the credits and the faults,
  "against the quoted prediction". No §7.14 stop covers a leap size, and nothing that is compared exactly moved.
- The strongest case for a stop is that an exact number was contradicted. The same reading would stop on the two
  favourable (f) credits below, and would make landing (d) inapplicable. §7.13 carries a note pointing here.
- Also not predicted, and allowed: all four M2 pins took the same root path, [I II I V I].

**Bob's four blind reads.** One reader per piece, under a letter, by the §7.11 protocol: `workflow/bob.md` and one
`piece_X.note`. Each body is byte-identical to the composed file (`cmp`); its one non-data line is the CSV header,
which names no genre, key, seed or composer, so nothing was stripped. The key, revealed (`scratchpad\c1\bob_c1_key_PRIVATE.txt`; the order is
shuffled from the registration's):

| Piece | Key, seed, draw | Bars | Verdict | His one sentence |
|---|---|---|---|---|
| A | E major, 1002, 4/4 late h1 | 27 | NOT FIT | *"A nice warm-up: it keeps rocking between the same two chords, plays the same thing again higher up, climbs once near the end and finishes where it started."* |
| B | F minor, 1006, 3/4 early h2 | 24 | **FIT** | *"A lovely little F-minor unfolding with a proper climb to the top, but the middle wanders, and it ends by playing its opening again, which leaves it over before it has really said much."* |
| C | E♭ major, 1012, 3/4 early h1 | 22 | NOT FIT | *"Nice enough E♭ arpeggios that wander out to the dominant and come straight home: it's over before it starts."* |
| D | F♯ minor, 1002, 4/4 early h1 | 22 | NOT FIT | *"Nice cello arpeggios and a lovely run near the end, but it idles in the middle and the ending is just the beginning played again."* |

**His top three faults per piece**, in his ranking and words. Chaz mapped each one to §7.13's predicted faults and
§6.1's rows:

| Piece | # | Bars | Bob's words | Predicted fault | §6.1 row |
|---|---|---|---|---|---|
| A | 1 | 2–6 (with 7–11) | *"The music stalls in the tonic. Bars 2, 4 and 6 are identical, and so are bars 3 and 5."* ... *"Bars 7-11 still drone on E in the middle."* | 1 (+2) | Mechanical (+ pin stasis) |
| A | 2 | 12–20 | *"A block replayed at a new pitch. Bars 14-19 are bars 6-11 moved up a fifth, note for note, with the same length, figure and middle drone."* | 1 (not predicted as a transposed block) | Mechanical |
| A | 3 | whole | *"The harmony has almost nowhere to go."* ... *"There is no minor-key region, no sequence that travels, and no build of tension before the dominant pedal at 20."* | 3 | Too short; nothing pulls |
| B | 1 | 8–16 | *"The middle drifts, and then the piece yanks itself home. The move to Ab major is only touched, never confirmed."* ... *"Ab then comes in on a weak six-four (bar 11)."* | 3 (+5) | Too short; nothing pulls (+ the pin's 6/4 opening) |
| B | 2 | 20–24 | *"It ends by rewinding rather than by concluding."* | 1 (+10) | Mechanical |
| B | 3 | 1–24 | *"It is slight."* ... *"roughly a quarter of those bars are exact repeats of other bars"* | 3 (+1) | Too short; nothing pulls |
| C | 1 | 2–22 | *"There is no middle."* ... *"There is no sequence, no episode, no confirmed second key and no build. Seven bars copy an earlier bar note for note"* | 3 (+1) | Too short; nothing pulls |
| C | 2 | 6–7 | *"The first chromatic note arrives as a lurch. The bass jumps up an augmented fourth, E♭2 to A2."* | 4 (the floor, statement → M1 +6), next to 11 | The bass |
| C | 3 | 7–14 | *"The move to B♭ is never confirmed by a cadence."* ... *"Bar 14 arrives on a bare B♭-F fifth with no third."* | 3 (+5) | Too short; nothing pulls (+ the pin's bare last bar) |
| D | 1 | 8–14 | *"The piece parks on A major for seven of its 22 bars. Bar 9 is a note-for-note copy of bar 8. Bars 10-14 are one four-note cell"* ... *"ring a doorbell"* | 2 (+1) | Stasis in the pin bars |
| D | 2 | 2–9, 15–17, 19–20 | *"Every note of the main figure is a chord tone: no passing note, neighbour note or suspension in any of these bars."* | not predicted | "No melody on top" / devices |
| D | 3 | 5, 9, 19, 20, 21 | *"Five of 22 bars are exact copies of other bars"* | 1 | Mechanical |

- *"Nothing pulls"* is the rank-1 headline in B and C, and all four reads name it.
- Exact copies lead A. They are also the evidence Bob gives inside A's, C's and D's rank-1 faults, and he marks them
  certain.
- Stasis in the pin bars leads D.
- The prediction ranked mechanical copies first and "nothing pulls" third. The reads invert that order at the top.

**The rest of his faults, against the prediction** (Chaz's mapping; a letter and number is that piece's ranked fault):
- **Predicted and seen:**
  - Fault 1 is in the top three of all four reads.
  - Fault 2: A1, A4 (*"A drumming middle note"*) and D1. Also C5, which the prediction did not expect because C is in
    3/4.
  - Fault 3 is in all four reads (A3, B1, B3, C1, C3, D5, D6).
  - Fault 4, the floor rise into M2: C4 (*"The lowest line jumps up a seventh, G2 to F3"*), B5, and A's lowest line
    (*"the cello's bottom is empty for four bars"*). The pin bass off the clock is not named as a fault.
  - Fault 5, the 6/4 opening: B1 and C3 (*"then B♭ over F"*). The bare last bar: C3, D5, and A4 (*"bare
    octave-and-fifth sounds"*, at 11 and 19).
  - Fault 7: A5 (*"a flick, not a landing"*) and C (*"It registers as a flick, not a summit."*). B4 is a different
    complaint: too little height above the start.
  - Fault 10: B2, C6, A7.
  - Fault 11: D4 (*"the leading note G# is doubled at the octave in bar 7"*).
- **Predicted and NOT seen:**
  - Fault 6: the bass-to-top leaps, the −19 and the return leap are not named.
  - Fault 8: E♭'s bar 1 is described (*"so it does not yet name a key: it could be E♭, A♭, C minor or F minor"*), but
    never as a fault.
  - Fault 9, register high: the one register complaint (B4) runs the other way.
- **Not predicted:**
  - D2: no non-chord tones.
  - A2: the home pin and the M2 pin heard as one block transposed.
  - C2 and D4: the departure's lockstep block motion at 6–7.
  - B4: *"The summit has too little height above the start."* It is a minor third above the opening F4.

**The credits, per piece.** Chaz matched each of the 31 items to Bob's own words. The preconditions, stated before
matching:
- A credit exists only in Bob's text. It is never inferred from a missing complaint.
- A counter-fault in the same read is recorded beside the credit and does not cancel it. This is the violin precedent
  (`violin_prelude.md` §11.15): B major's summit was credited beside *"You hear a flick upward, not a summit"*.
- Item (g) is credited when his text names three things: the dominant pedal, the peak over it, and a real cadence onto
  the tonic. "On the final note" is read as §6.4 L16 defines it. The words "six-four" are not required; only B names
  one.
- Item (i) is credited when his text names the bass on beats 1 and 3 and names the bass as a voice or line of its own.

Every credited sentence is in §6.4's C1 ledger, quoted, with the counter-fault beside it.

| Item | A · E major | B · F minor | C · E♭ major | D · F♯ minor |
|---|---|---|---|---|
| (a) key over a tonic pedal | credited | credited | credited (at risk) | credited |
| (b) the opening comes back | credited | credited | credited | credited |
| (c) bass on a fixed beat, fixed register | credited | credited | credited | credited |
| (d) one shape held, re-voiced | credited | credited | credited | credited |
| (e) a fixed voice against a walker | credited | credited | credited | credited |
| (f) summit by a run | credited | credited (predicted MISSED) | credited (predicted MISSED) | credited |
| (g) dominant pedal, peak, real cadence | **NOT credited** | credited | credited | credited |
| (h) an open string against the walker | — | — | — | credited |
| (i) bass as its own voice, beats 1 and 3 | credited (at risk) | — | — | credited (at risk) |
| **Credited** | **7 of 8** | **7 of 7** | **7 of 7** | **9 of 9** |

**30 of 31.** Predicted: 26 to 29. The prediction was wrong on three items, two in the favourable direction and one
against. They are recorded as prediction misses:
- **(f) in F minor and E♭: predicted MISSED, credited.**
  - F minor: *"The summit comes about four-fifths of the way through and is properly prepared."* The predicted cause,
    the +8 entry C3 → A♭3, is not named.
  - E♭: *"The line gets there by the only rising scale in the piece"*. He still hears *"a flick, not a summit"*, but
    gives its cause as the F4 ceiling (*"only one step above a note the ear knows too well"*), not the +9 entry.
- **(g) in E major: not predicted missing, and NOT credited.**
  - He names the dominant pedal (*"a dominant pedal, a climb and a return"*), but no cadence. His text says the
    reverse: *"the close is framed and settled rather than cadential"*; *"The piece stops by going back to where it
    started rather than by cadencing into the final chord."* He names no six-four.
  - Its cause is not traced: Bob is refuted only by a measurement at the bars he named, and none was taken. The bar he
    names in the close, 25 (*"Bar 25 adds a plagal colour over the E pedal"*), is the arrival's ii, the same bar
    behind the +15 leap.
- **At risk, and credited:** (a) in E♭ (*"The key is never in doubt"*; predicted fault 8 appears in bar 1 only, as a
  description); (i) in both 4/4 pieces.
- **L5, item (i): not refuted, with its scope recorded.**
  - Both 4/4 reads credit the bass as a line across bars. Neither says the half-bar clock makes it a second voice
    inside the bar.
  - F♯ minor says the reverse of the clock bars: *"so it never moves inside a bar"*. He hears the bass as a line inside
    the bar only in the off-clock pin bars: *"In bars 10-14 it sounds on every beat, four times a bar, and there it is
    heard as a line."*
  - E major's evaluative sentence, *"It is a real bass line with a direction"*, covers bars 7–11, where the bass is off
    the clock.
- **Predicted NOT credited, and not credited:** *"heard as 2 melodies, a soprano and a bass"* is in no read.
  - F♯ minor denies a line inside the bar: *"A listener hears a chord chart put through an arpeggiator: harmony but no
    line inside the bar."*
  - The predicted words, "the top goes nowhere", appear in two reads only. A: *"Meanwhile the top goes G#-F#-B-B-B and
    then sticks."* C: *"Bars 12-14 also have an identical top, F4, heard nine times."*
  - B and D instead credit a long-span top line. B: *"The long line works. The top of the figure climbs slowly over
    sixteen bars: Ab3 in bar 3, C4 by bars 6-7, Eb4 in bars 13-15, E4/F4 in bars 16-18."* D: *"The top line climbs over
    the whole piece and earns its peak."*
- **Predicted partial, not counted:** *"the soprano moves by step"*.
  - A: *"Over the B2 pedal the top voice steps up one bar at a time, D#4 (20), E4 (21), F#4 (22)."*
  - D: *"The top then lifts chromatically to E#4 in bar 15 and reaches F#4 in bars 16-17."*
  - B's climb is by chord steps, not scale steps. C's top holds, and he faults it.

**The COPIED adjudication** (§7.14, fixed before the read). **Every `copied[]` is empty: 0 COPIED namings.**
- No piece needs its alternate, and stop 8 does not fire.
- F minor's rule, that a COPIED naming of a list entry ends C1, does not fire either. Bob on B: *"the overall plan all
  differ, and no passage matches a known piece note for note or bar for bar."*

Every naming is RESEMBLANCE, recorded with its bars. "On the list" means an entry of that piece's committed §7.13 /
§7.15 list, in pitch or transposed:

| Piece | Named | Ours / source bars | Bob's words | On the list? |
|---|---|---|---|---|
| A · E | BWV 1009/1 opening gesture | ours 1 / 1009/1 1 (implied) | *"recalls the opening gesture of the C major Prelude, BWV 1009, but the notes differ"* | yes, transposed ("1009/1 bar 1 (head class)") |
| A · E | BWV 1007/1 manner | no bars | *"here the harmonies differ ... and so does the contour"* | no |
| A · E | BWV 1006/1 bariolage manner | no bars | *"again with different notes and a different plan"* | the listed "1006/1's late plan" and "13–28 (home pedal)" are explicitly NOT heard as the plan |
| B · F minor | BWV 1007/1, BWV 846 | no bars (family) | *"I hear only a family resemblance"* | "1007/1 1–6's plan" is listed; Bob denies the plan |
| B · F minor | BWV 1009/1 start | no bars ("the outline") | *"The outline ... loosely recalls the start of the Cello Suite No. 3 Prelude (BWV 1009)"* | no; "the outline is borrowed" is RESEMBLANCE by rule |
| C · E♭ | BWV 1009/1 bar 1 | ours 1 / 1009/1 1 (one bar) | *"That is the gesture that opens Bach's C major cello prelude, BWV 1009, bar 1. It is not the same notes."* | yes, transposed ("1009/1 bar 1 (head class)") |
| C · E♭ | BWV 846 method | ours 5–7 | *"That is method, not copying."* | no |
| D · F♯ minor | **BWV 1007/1 1–4** | **ours 2–5 / 1007/1 1–4 (four bars)** | *"BWV 1007 bars 1-4 use the same harmonic frame. Here it is in minor, with a different figure contour ... and different notes. The schema is common property"*; *"No passage reproduces a source's notes or its passage plan bar by bar."* | **yes, transposed** ("1007/1 1–4's half-bar bass clock") |
| D · F♯ minor | BWV 1009/1 opening gesture | ours 1 | *"the notes and pattern differ"* | yes, transposed ("1009/1 bar 1's head class") |

**The near-miss, a watch item and not a stop: F♯ minor bars 2–5 against 1007/1 1–4.**
- It is four consecutive bars, on a listed entry. It is RESEMBLANCE on two counts: D's `copied[]` is empty, and Bob
  denies both COPIED clauses in words (not the same notes; not the passage plan bar for bar).
- Our statement's root path is i iv V i (trace `L2h Harmony`, bars 2–5). It was drawn from the `bowed_prelude` walk
  grammar, whose harmony is mined from 1007/1, 1008/1 and 1009/1 (F2, `_population.yaml`). That path is 1007/1 1–4's
  progression over a tonic pedal, in the parallel mode.
- The HARD gate passed it by design: it requires contour AND roots, and the contours differ.
- This is where ledger L1's risk lives (*"very close to plagiarism of bwv1007"*). The operator is told (§9.2).

**The landing rule (§7.14), as measured.**
- **(a)** The violin screen at the rebased tip and set V: the orchestrator's check, not measured in this record.
- **(b) Holds.**
  - `Faults: 0 error(s), 0 warning(s)` in all four traces, and `VERDICT: 0 HARD` in all four anti-copy reports.
  - Every compose exited 0, so the backstop was silent.
  - The LANDMARK lines equal §7.15's `cli` lines exactly (the table above). Every report prints
    `NO LANDMARK ROWS: BWV 1006/1`.
- **(c) FAILS: 1 of 4 FIT**, where at least 3 are required. No read's TOP fault is a stop-9 category (below), and no
  read names a COPIED passage.
- **(d) Holds, with this record:** "1 of 4 FIT", "30 of 31", and E major's (g) recorded as missing.
- **The stage's sentence is not refused.** 30 of the texture sentence's 31 release items (§4.2) are credited, so
  §6.3's "sentence refused: stop and re-analyse" does not fire. The pieces fail on what the sentence does not govern:
  a middle that does not travel, and exact bar copies. The violin split the same way (24 of 26 credits, 3 of 4 FIT);
  the cello's credit rate is higher and its FIT count lower.

**Hard stops (§7.14).** None fired.

| Stop | Result |
|---|---|
| 5 | Held: the landmark report equals the committed list; the fixed bars, pins and summits match (`compare_c8.txt`, 0 fails) |
| 7 | Held: 0 checker errors; the backstop silent |
| 8 | Held: 0 HARD; 0 COPIED namings |
| 9 | Held: each TOP fault checked below |
| 10 | Held: each pair composed once; no redraw |
| 11 | Held: every fixed bar and summit equals §7.15 / §7.5 |

**Stop 9, the TOP fault only**, each read checked against its strongest case:
- **A:** *"The music stalls in the tonic."* This is repeats and a drone in 2–11, none of the four categories. He finds
  the frame (*"The plan is easy to follow and has a frame."*), and the figure changes at 7 and returns at 12 and 15.
- **B:** *"The middle drifts, and then the piece yanks itself home."* The strongest case reads *"A listener cannot say
  when the excursion arrived or when it ended"* as a frame he cannot find. Rejected:
  - His `key` field places the frame exactly: *"It moves to Ab major (the relative major) in bars 8-15, stays on the
    dominant C in bars 16-19, and is back in F minor from bar 20 to the end."* This equals the trace's
    `III Ab bars 8-15 | i Fm bars 16-24` and the V pedal at 16–19.
  - His fault is the region's harmonic articulation, not a missing frame, and the read is FIT.
- **C:** *"There is no middle."* The strongest case reads a missing middle as a missing frame. Rejected:
  - He names every section: *"tonic pedal, then out to B♭, then a dominant pedal with its seventh, then home"*;
    *"The frame closes neatly"*. The trace agrees: `V Bb bars 7-14`, the V pedal at 15–18, home at 19.
  - He names two figures in the middle, so it is not one figure for the whole middle: *"At bar 10 the figure switches
    to a pedal pattern"*; *"Figure A returns at bar 15."*
- **D:** *"The piece parks on A major for seven of its 22 bars."* The strongest case is one figure for the whole middle,
  because 10–14 are *"one four-note cell"*. Rejected: the middle is 7–14 (M1 7–9, M2 10–14), and by his own text it
  carries two figures (*"At bar 10 the figure changes to a four-note bariolage cell ... The original figure comes back
  at bar 15"*). The fault is predicted fault 2.
- **A lurching bass tops no read.** The nearest are ranked lower: C2 (*"The bass jumps up an augmented fourth, E♭2 to
  A2"*), A6 (*"The lowest line jumps from E2 straight up a tritone to A#2"*), B5 (the bass G2 → E♭3 at 10–11) and C4
  (G2 → F3).

**The alternate: none ran.** No read names a COPIED passage, so §6.5 (ii) did not fire. No `piece_E.note` exists, and
the private key names A to D only.

**The render delivery** (after the read; the new pieces alone, never an A/B). `d:\downloads\serenda\OURS_cello_v1\`
holds four `.flac` files, their `.human.mid` files and a README.
- Each composed `.mid` was re-humanised with `tools/humanise_midi.py --profile cello/cantabile --target vpo_ks
  --intensity 0.4`, then rendered with `tools/reaper_render.py --consort cello`, once per piece. Each log reads
  *"temperament certified: consort cello, 1 patch slot(s) tuned to werck3 on C"*, then applies the room reverb.
- The dynamics guard stayed on (no `--allow-flat-dynamics`), and no render refused. Each `.flac` is 44.1 kHz stereo,
  normalised to −23.0 LUFS. The `.rpp` projects were deleted.

  | File | Bars / notes | Length | Peak after normalising |
  |---|---|---|---|
  | `OURS_cello_v1_Fm_1006.flac` | 24 / 283 | 1:17 | −10.4 dBFS |
  | `OURS_cello_v1_F#m_1002.flac` | 22 / 343 | 1:33 | −12.0 dBFS |
  | `OURS_cello_v1_E_1002.flac` | 27 / 423 | 1:54 | −10.4 dBFS |
  | `OURS_cello_v1_Eb_1012.flac` | 22 / 259 | 1:11 | −11.0 dBFS |

- The README states the pairs, bars, notes, tempo 59 and "not an A/B"; Bob's verdict and one sentence per piece,
  quoted; "1 of 4 FIT, so C1 does not land", and that he found no copied passage. It names two things as the
  operator's to veto, because Bob reads notes only: 4/4 at 59 bpm (a 4.07 s bar, never heard), and the cello sound
  (`cello`, VPO solo cello, Werckmeister III on C, `cello/cantabile` at 0.4).

**Chaz's next-stage call (§6.5 (i)).**
- **The target is §6.1's row "Too short; nothing pulls"** (predicted fault 3). Each rank-1 fault is counted under the
  row its headline names:

  | Row | Rank-1 fault in | Also named in |
  |---|---|---|
  | Too short; nothing pulls | **B, C** | A (fault 3), D (faults 5 and 6) |
  | Mechanical, bars copied | A | evidence inside C1 and D1; B2, B3, D3 |
  | Stasis in the pin bars | D | A (inside 1, and fault 4) |

- **Its one admissible candidate is a melodic-sequence class, SEQ**, one of §6.1's "devices inside the frame" (violin
  V4). It is §6.5 (i)'s second kind, a class Bob named with at least two witnesses.
  - Bob named it as missing in three reads. A: *"no sequence that travels"*. C, in its TOP fault: *"There is no
    sequence, no episode, no confirmed second key and no build"*. D: *"no sequence, no second key and no
    working-out"*.
  - Its witnesses are 1008/1, 1009/1, 1010/1 and 1012/1 (slice B §2c). 1009/1's are 7–12, 15–17 and 37–44 (a held
    contour over falling fifths).
- **The named cause.** The frame's middle is one 3-bar fall over the free bass (M1), then one 5-bar pin on the
  region's tonic (M2). All four M2 pins took [I II I V I], and M1 holds or returns its roots (F minor V I V, E♭ V V
  ii, F♯ minor V I I). `passages.yaml` offers only `fall` and `pin`, so nothing in the middle can travel between
  keys.
- **The other two candidates are not admissible.**
  - Applied sevenths at the departure: Bob named no departure seventh. `anchors.departure: V` is a 7/7 law, not a
    `door: provisional` record, and chord quality is not a record. It is C2 work.
  - Lengthening past F9: F9 is a fixed decision (§4.3: "C1 keeps V1's crude-first-piece scale and frame structure").
- **The rejected targets, and the harm of each.**
  - *Mechanical, bars copied*, with §6.1's candidate, the violin V1.1 laws (RET, C1, G1, S2). These are checker laws,
    not witnessed classes, and none of the copies' causes is a `door: provisional` record: `refit.fall: least_motion`
    is `door: sentence`, the statement and M1 root paths belong to the walk grammar, and the arrival = statement and
    return = head copies are by design (L7, Q4). So it is not an admissible kind. V1.1b is also unbuilt (V1.1 paused;
    its empty branch pruned 2026-09-28). Its C1 law would delete the arrival's return that A credits (*"Bar 26 is bar 1 and bar 24 is bar
    2, so the listener hears the piece come home."*, the L7 guard).
  - *Stasis in the pin bars*: replace the `door: provisional` `figures.pin.stopped['4/4']` and
    `figures.pin.open['4/4']` with a free note that moves every beat (1007/1 31–36; 1009/1 45–60 in 14 of 16 bars).
    It is admissible (the first kind), but it is aimed at D's top fault, not the plurality one. It leaves F minor and
    E♭ byte-identical, so C cannot become FIT, and leaves A's rank-1 copies and A's fault 2 untouched. Landing needs A
    and D both to become FIT; on A's own words the likely outcome is 2 of 4, and the one round would be spent without
    landing.
- **Before any SEQ build:**
  1. Audit the existing, unwired sequence machinery before proposing a new mechanism:
     `src/episode/episode_planner_transposition.py` and `src/episode/figure_select*.py` (the imitative genres'
     sequential episodes), `src/analysis/device/detect_seq.py` and `detect_seq_runs.py` (the SEQ detector), and
     `src/device_schedule/`.
  2. Place it inside the existing sections, so F9's frame structure and bar counts stand.
  3. Guard every C1-credited sentence (§6.4), above all those in the middles it touches: B's (e), *"Bars 11-15 are the
     best passage."*; B's (d), across 3–10; C's (e), 10–14; D's (e) and (h), 10–14.
  4. Commit a new prediction, compose the same four pairs once more, and read before and after.
- **If the SEQ build is judged too large for the one change** (V4-sized), §6.5's last bullet applies: commits 5–8
  stay on `s/cello-v`, master keeps the rules-drawn cello, the renders are delivered anyway (done), the session
  reports, and C2 opens on "nothing pulls".

Evidence (`scratchpad\c1\`): `prediction_c8.txt` (written first); `compose\` (the four pairs' `.note`, `.mid`,
`.human.mid`, `.trace`, `.brief`, `.ly`, `.mxl`, `.pdf`, `.artefacts`, `log_*.txt`, `anticopy.txt`); `compare_c8.py`
→ `compare_c8.txt`; `bob\piece_A.note` … `piece_D.note`; `bob_c1_key_PRIVATE.txt`; `adjudication.md` (Chaz, with
Bob's four reads quoted); `render_README.md`.

### 7.17 The redesign round, measured, and not spent (2026-09-25)

**Verdict: no change is chosen; §6.5's last bullet applies. C1 does not land: commits 5-8 stay on `s/cello-v`,
master keeps the rules-drawn cello, the renders are delivered, the session reports.** No registered pair was composed a
second time.

Before spending the one round, its three admissible candidates were each built on a prototype of HEAD and measured at
the bars Bob named (`scratchpad\redesign\`: `R_fresh.md`, `S_departure.md`, `P_pin.md`, each with its scripts), and a
judge applied a criterion fixed before it read them (`design_round.md`): choose the change that removes or materially
reduces the TOP fault, at Bob's bars, in the most of the three NOT FIT pieces; disqualify any change that moves a
violin byte, fails a placement, or puts a C1-credited sentence at measured risk.

| Candidate | What it is | Witnesses | Top faults of A / C / D | Credited sentences at risk |
|---|---|---|---|---|
| R | no bar re-sounds an earlier non-adjacent bar of its held run (`refit.fall: least_motion_fresh`) | 5 pieces; Bach's adjacent repeats (13 of 20, 3 pieces) kept legal | A1 reduced (the copies go, the tonic stall stays); C1, D1 unchanged | B (d), (f); A (d); D (a), (d), (f)/(g) |
| S | the departure a falling-fifth chain entering X from V (`arrivals.departure: V`) | 6 of 7 read strictly | A1 unchanged; C1 marginal; D1 reduced (9=8 goes; the pin cell stays) | A (i); B's top fault worsens (its root-position A♭ goes) |
| P | the pin passage's free note moves every beat | 66 of 78 cello pin bars, 5 pieces | A1, C1 unchanged; D1's one-cell clause removed | D (e) false by construction; fails 9 of 102 placements as specified |

None removes a top fault in even one of A, C and D outright, and each puts a credited sentence at measured risk, so
3 of 4 FIT is out of the round's reach. The strongest case for spending it (S, read clause by clause) ends at best at
2 of 4 (B and D) for a second compose. Every candidate held the violin at 0 bytes.

**What the three measurements establish for C2** (a diagnosis, not a measured design): A's stall comes from the late
timing's eleven tonic bars plus the statement's I-V-I-V-I; C's and D's *"no middle"* from the middle's fall-then-pin
structure and M1 root paths that repeat a root; *"never confirmed"* from the arrival in X on a six-four (the pin
walker's entry on the fifth). C2 changes the section root paths, not the voicings or the pin's surface.

**Fixed at source in the same pass:** `anticopy_gate.trace_roots` asserted on an applied numeral (`V/V`), reachable
from HEAD because M1 is `applied: true` and V II V I is one of M1's root paths in every gate placement (the registered
four happened not to draw it). It now reads `V/X` at a fifth above X's root and refuses any other applied form, with
a must-accept (V/V in G, V/iii in A minor) and three must-rejects (`V7/V`, `V/bVII`, `vii/V`).

**What the operator is asked** (his ear released the violin V1 over its unmet rule, violin §11.15): to listen to
`d:\downloads\serenda\OURS_cello_v1\` (the four pieces, new, not an A/B) and rule whether C1 lands. If it does, the
branch is ready: rebase, the violin screen, ff master, prune.

### 7.18 The landing, by his ruling (2026-09-25)

**He ruled "land it".** C1 lands over its unmet rule, on the violin V1 precedent; §7.16's verdict is not relabelled. C2
opens on "nothing pulls" from §7.17's diagnosis when he asks for it.

- **Rebase.** `s/cello-v` rebased clean onto master `dd44bf99f` (N-voice S2.2 and S2.2b: tools, data and N-voice
  src in `planner/`, `register/`, `playability/` and `common/constants_texture.py`; the three files both sides
  touched are readmes and `prelude_voices.md`). No surviving module imports any of the 80 `.py`
  files the branch deletes.
- **Violin screen** (master `dd44bf99f` exported by `git archive`, `common.constants.__file__` asserted under the export,
  against the rebased tip; the six pieces with `--no-pdf --no-annotate --mechanical`): 18 of 18 `.note/.mid/.trace` 0
  bytes. Each `.brief` differs by exactly the line commit 6 registered, `figure_hold_windows: 0` removed.
- **Cello screen.** Commit 8's composed files had gone with the build session's scratchpad, so the screen is anchored
  on what survived: the pre-rebase tip `ae517065a`, exported and asserted as above, against the rebased tip. 20 of 20
  `.note/.mid/.trace/.brief` 0 bytes. Humanisation is deterministic (`src/humanisation/`), so the rebased tip's four
  `.mid`, re-humanised with §7.11's command, were compared with the delivered `OURS_cello_v1_*.human.mid`: 4 of 4
  byte-identical. The pieces that land are the pieces Bob read and the renders he heard.
- **Gate at the rebased tip**, one file at a time: set V at the counts of §5.5's gate (frame census 210, frame 33,
  frame rules 61, frame swap 34, passage 144, passage rules 36, reach 2, passage census 66, engines 21, walk 68, walk
  inputs 12, quality 41, frame values 10, repetition pedal 28, brief keys 12, `solo_line_test` 11, valve 12, promotion
  17); anti-copy 31 (the `V/X` fix's fixtures) and Bach through the checker 16, RAN on `canonical.db`; and the eight
  N-voice test files master's two new commits touched, all passed.
- **ff:** `git merge-base --is-ancestor` held, then `git update-ref` moved master `dd44bf99f` → `458e237b8`;
  `maurice` rebased on it with `--autostash`.
- **Commit 9** (§7.11), as built: `solo_line_plan` → `solo_line_walk_grid`, `domain_figure` → `domain_line_note`,
  `solo_line_tiles` → `solo_line_pitch` (`git mv`, R100 before the docstrings); `spans_line` moved into
  `solo_line_frame_trace` with its own bar formatter (`_span_bars`: that module's `_bars` writes "bar N"), and
  `solo_line_trace.py` deleted. `domain_model_parts` keeps its name. Every live reference follows: the imports, the
  walk-inputs test's `_CHAIN`, `domain_walk_plan`'s, `harmony_scale`'s and the inverse test's docstrings, both
  `_readme.md` files and two `prelude_voices.md` rows, one of which still said the solo line renders through
  `draw_weave`. Dated records (§5.5's ledgers, the superseded campaign docs, the log, archived findings) keep the old
  names. `harmony_scale.scale_pcs`'s bare `% 12` became `% PITCH_CLASSES` with its L028 justification, the one
  lawcheck hit in the files commit 9 touches (byte-inert). **Screened** against master `458e237b8` exported and
  asserted as above: violin 24 of 24 `.note/.mid/.trace/.brief` 0 bytes, cello 20 of 20 0 bytes, the four re-humanised
  `.mid` identical to the delivered `.human.mid`; the gate's 29 files at the same counts; `pytest --collect-only`
  collects 8,773 with no error. Two independent reviews of the diff (reference completeness, including dynamic
  imports and data; accuracy of every changed sentence) found no missed reference and three false doc sentences,
  corrected before the commit.

---

## 8. What the goal requires that this plan does not address

- **Taste:** whether C1 is good is the operator's; Bob stands in by delegation.
- **Sound:** timbre, felt tempo (4/4 at 59 is unheard), bowing. Outside Bob. The timbre question this item held --
  the Philharmonia patch on `s/cello-bow`, unheard and unable to land as it stood -- is CLOSED: he heard one C3
  prelude through it on 2026-09-28 and ruled *"VERY convincing, land it"*, and it landed for every cello-bearing
  consort (§7.7).
- **Compound melody's soprano:** the texture goal's other half (*"2 melodies, a soprano and a bass"*). C1's top rank
  moves by least motion; a directed soprano is a new object (C2+), additive and violin-neutral.
- **The bass as a line:** C1's bass is a pedal in the falls, a walker in the pins and a free bass in M1. The floor
  rise into M2, the pins' off-clock walker and the pins' 6/4 openings and bare closes are predicted, not cured; each
  measured cure (§5.4) had a cost Bob has already named elsewhere.
- **Length and harmonic pull:** 22–27 bars against 42–104; no applied sevenths, no devices, one chord a bar.
- **The family's other textures:** quavers (1010, 1012), 12/8 (1012), the overture and fugue (1011), unison
  bariolage, sequences, scale runs, chords (6/6 of the finals are chords or a codetta), CL and HP at the summit, the
  pin as the top voice.
- **Register in instrument coordinates:** C1 keeps the T-relative frame and chooses keys; the apex exceeds the
  four-string ceiling in three of four gate keys; C, D, Cm, Dm (bottom-heavy) and G, A, B♭ (high) are composable but
  outside Bach's band and are released as known-faulty; D and D minor lack their open D3/A3 pedals; no gate piece
  sounds an open tonic or dominant pedal.
- **Engraving:** no tenor clef; a line above about G4 reads on ledger lines in bass clef.
- **Checking:** multistops are unchecked; the single-line harmony checks (seventh resolution, leading tone) are unbuilt;
  the plan-level copy gates are declared unbuilt (§7.8).
- **Plagiarism** is gated and listed, not proven absent.
- **The reference piece** (seed 1002 in C at `740e5b66c`) is not recomposed: it is the weave path, its renders are
  gone, and its reproducibility is [UNVERIFIED]; its ruling is carried as the 4/4 clock record and tested by item (i).
- **V1.1's own work** (its laws, its critics' round-b verdicts, which were not found on disk).

---

## 9. Open items resolved under the delegation, and what is owed to the operator

### 9.1 Decisions (ruled: goal-2026-09-24)

**Where the two designs disagreed** (S = the synthesis), **and where the critics moved the design** (S13 on, this
revision):

| # | Decision | Reason, one line |
|---|---|---|
| S1 | The fall's bass invariant is A's clock (slot 1 and every P after, P dividing the bar), not M's beat-head rule | M's rule accepts the violin's existing must-reject (bass at slots 1 and 5 of 12); measured, `S\out\clock_invariant.txt` |
| S2 | The apex keeps the violin's T-relative rule (M); A's `top_open` ceiling shape is not built | It is a band's `max`; it refuses 8 tonics and ties the apex to T+24 in 7 keys (`coords_probe_out.txt`) |
| S3 | The dominant is M's single record `lowest`/`above_tonic`; A's ordered criteria wait for `open` (D, Dm) | `above_tonic` alone gives T+7 in all 23 keys; the criteria list earns nothing in C1 |
| S4 | The 4/4 summit is a per-metre `summit.run: 11` (M); A's G9 resolution rule is not built | The run fills the bar in every key, 0 failures in 102 placements |
| S5 | No h = 0 in C1 (M over A's G7) | Needs a statement return and a walk tie; the walk module is at 80/80 |
| S6 | No new `domain_passage_metre` module (A) | M's prototype keeps `domain_passage_rules` at 32 statements |
| S7 | The departure's bass enters on its applied dominant's third (`{near: 7, member: third}`) | Bach's departures stand on the third; M's value put both minor gate pieces on a 6/4; every count unchanged, 0 failures |
| S8 | F♯ minor in the gate | The gate must sound an open-string PEDAL and exercise P1; F♯m is the only non-source key whose open PEDAL sits mid-instrument |
| S9 | The harmony population is declared once, in `bowed_prelude` | A007 |
| S10 | Landing: ≥ 3 of 4 FIT with honest credits, not every credit | The violin's every-credit rule failed on the pieces the operator called astounding |
| S11 | Humanise `cello/cantabile`, not A's `cello/baroque` | The runbook's cello publish condition; timbre is the operator's veto |
| S12 | Every unbuilt clause of the texture sentence is kept and predicted as measured, including the restored *"the soprano moves by step"* | Neither tailor the target to the gate nor treat two unbuilt clauses differently (lessons D6) |
| **S13** | **F minor 3/4 early h2 seed 1006 replaces G minor; the "open low tonic" slot is dropped** | G minor re-laid 1007/1 1–6 and 37–42 on 1007's own pedal pitches (lessons X1) |
| **S14** | **E major is kept for the late slot, under the E-slot precedent's own in-pitch test (no 1006/1 landmark; one cello region landmark, 1012/1 22–29, listed, §10.1 N1); F♯ major is its alternate** | Every other late major is outside the band or lands a source (measured, §7.13; lessons D1) |
| **S15** | **E♭ major is kept, with its three in-pitch 1010/1 landmarks listed; A♭ is its alternate** | The only other in-band major; the difference from 1010/1 is large; Bob judges (lessons D2) |
| **S16** | **Pre-registered alternates, and a COPIED naming handled by §6.5 (ii)** | A key swap chosen after the read would be selection; one chosen before it is registration (preservation E-f) |
| **S17** | **COPIED = ≥ 4 consecutive bars mapped one-to-one** | The HARD gate's length; "outline borrowed" is resemblance (preservation E-f) |
| **S18** | **The floor rise into M2, the pins' 6/4 opening and bare close are predicted, not cured** | The walker-entry record and the rising free bass were measured; each cure costs a fault Bob has named (§5.4; lessons A1–A3) |
| **S19** | **The pin passages keep V1's cycles; their off-clock bass is predicted; the sentence is not narrowed** | The half-bar pin cycle is refused by the backstop, and no three-rank 3/4 cycle keeps the beat (lessons A4) |
| **S20** | **The landmark rule matches the same local function on the same absolute pitch in the same role** | The critic's "home key equal or parallel" is its home-key case; the local-function case catches region landmarks (lessons X2) |
| **S21** | **The loader counts witnesses by piece; the violin's departure length is re-tagged its own delegation** | A structural rule, not a per-record tag (lessons B2); 0 bytes |
| **S22** | **Every section states `anchor`; `none` is explicit** | L031 (lessons D4); 0 violin bytes |
| **S23** | **`dominant`, `other`, `spacing` and `departure_bass` are mandatory per slice** | A global `third` moves all six violin pieces (preservation P5) |
| **S24** | **G2 admits a 3/4 fall with the bass on every beat; a must-accept fixture says so** | A deliberate widening of the violin's loader (preservation P6); Bach's BP pedal |
| **S25** | **The walk's device path is deleted at commit 6** | Production-dead after the flip; kept, it would be untested (Chaz fix 5); V4 rebuilds on the frame |
| **S26** | **The 4/4 summit run is a sentence door; CL and HP are C2** | Its cited witnesses alternate with the pedal, which C1 does not build (lessons A5, A6) |
| **S27** | **The apex member is a door (Q4 + 1011/1), with its register cost stated** | "Law 6/6/7/7" was the "≥ T+24" law, not the member (lessons B1) |
| **S28** | **Violin records restated under C1 keep V1's provenance (`goal-2026-09-23`) with a restatement note** | A released value must not claim a cello-session ruling (preservation P7) |

**Adopted from the music design (M's O1–O8):** metre 3/4 + 4/4; `dominant: above_tonic`, `spacing: 7`, `pin.near: 19`,
`other: distinct`, the statement anchored to I; the 4/4 fall, pin and head figures; the minor pin refusal kept; E, E♭
in the gate with their seeds; the prediction's credits and faults (extended by S7, S8, S13–S19).
**Adopted from the architecture design (A's D-A1–D-A13):** census chain kept (D-A1); checker calibration deleted,
Bach-through-checker test committed (D-A2); records both slices state, cello-only values landing with their first user
(D-A3); per-slice expectation files (D-A4); −7 swap for both instruments (D-A5); S3a and the Bach-grid walk checks
retired (D-A6); flip and deletion one commit (D-A7); old docs bannered, new doc `cello_prelude_passage.md` (D-A8); the
one-engine registry kept, survivors renamed, `plan_models:` kept (D-A9; `WalkPlan` loses `devices`, S25); anti-copy
fails closed (D-A10); commits 0–4 ff early (D-A11); the landing rule's redesign round (D-A12, restricted by §6.5);
`downbeats:` stripped (D-A13).
**Adopted from the study:** Q4 applied to the cello's opening (a FORM ruling on the shared F4); the pedal-pin "rate"
superseded; Q14 not binding; the reference piece not recomposed; the violin's Q9 budget rule adopted.

### 9.2 Owed to, or to be told to, the operator

1. **Tell him the supersessions and the deferral** (§4.4): R1, R5, *"Draw the pin at Bach's rate"*, Q14; **R3 (rolled
   chords at the close) deferred to C2**, because the engine sounds at most two notes at once. [Told; ruled 2026-09-28:
   replacements confirmed, the chord final a stage after C4 (§4.4's rulings block).]
2. **Tell him the three session-worded "rulings"** are not his (§2.4), and that the approved clock state is the cello's
   one credited state, C1's 4/4 clock record, and tested by release item (i).
3. **Tell him the gate keys and why:** G minor was dropped as a 1007 copy on 1007's own strings; E was kept for the
   late slot under his violin E-slot ruling's own in-pitch test (he may overrule: F♯ major is ready); E♭ carries three
   in-pitch 1010/1 landmarks, listed for Bob; F♯ minor carries one 1012/1 region landmark.
4. **Tell him the released keys:** C1 is released for F minor, F♯ minor, E and E♭; every other key composes, but C,
   C♯, D, C minor, C♯ minor, D minor and E♭ minor are bottom-heavy (his *"tessitura leans heavily to the bottom"*) and
   G, G minor, A♭, A, B♭, A minor, G♯ minor, B minor and B♭ minor sit high, until the register stage; B major refuses.
5. **The C1 renders**, delivered to `d:\downloads\serenda\OURS_cello_v1\` after the read (done 2026-09-25, §7.16):
   his asynchronous veto on timbre and on 4/4 at 59 bpm (Bob cannot take either).
   - **Tell him the read:** 1 of 4 FIT (F minor), 30 of 31 credited, and Chaz's next-stage call (§7.16). Told; he
     ruled "land it" (2026-09-25, §7.18).
   - **Tell him the watch item:** F♯ minor bars 2–5 share 1007/1 1–4's harmonic frame, in minor, over a tonic pedal.
     Bob named it and called the schema *"common property"*; Chaz adjudicated it RESEMBLANCE, not COPIED. It sits
     on the operator's own *"very close to plagiarism of bwv1007"* line (L1). [Told; ruled 2026-09-28: *"Accept"*, as
     resemblance (§4.4's rulings block).]
6. **`s/cello-bow`** stayed his, unable to land as it stood (§8) -- RESOLVED 2026-09-28: he heard one C3 prelude
   through its Philharmonia cello, ruled *"VERY convincing, land it"*, and it landed for every cello-bearing
   consort (§7.7).
7. **Violin Q6 (law M011) and Q8** remain owed from the violin plan; C1 does not assume them. [Answered 2026-09-28:
   M011 yes, now in `laws.md` (its text ratified 2026-09-29); Q8 moot.]
8. **The Bach-through-checker counts** in `laws.md` D019, `piece_checker.md` and `violin_prelude.md` were stale since the
   2026-09-23 DB rebuild; commit 4 corrects them.
9. Nothing else blocks the build.

---

## 10. Fix ledger (revision of 2026-09-25)

Three critics: **lessons and rulings** (`critique_lessons.md`; 2 fatal, A1–A10, B1–B7, C1, D1–D7, E1), **Chaz**
(`critique_chaz.md`; 1 fatal, fixes 1–10), **violin preservation and ear ledger** (`critique_preserve.md`; P1–P8,
E-a–E-f). Every item is applied in the section that owns it. Where a critic offered "fix, or predict", the choice and
its measured reason are given. **No item is refused outright**; three first-choice fixes are refused as BUILDS with
measured reasons, and their critics' fallback (prediction) is applied.

| Item | Where | Disposition |
|---|---|---|
| **Lessons X1 (FATAL)** G minor re-lays 1007/1 | §1, §7.13, §9.1 S13, §6.4 | **Applied.** F minor 3/4 early h2 seed 1006 registered; measured #6, < C3 0.10, ≥ A3 0.27, 1.06 identical bars, 0 in-pitch landmarks; the "open low tonic" slot dropped; G minor kept only as a must-report fixture |
| **Lessons X2 (FATAL)** copy instruments blind to landmarks | §7.8, §7.13, §3.3 row 12 | **Applied.** (a) Lists completed: 1010/1 13 (and 1–9, 81–87) for E♭; 1012/1 7 → 12–15 and 1008/1 44–47 for F♯ minor; 1007/1 1–6's plan for F minor (transposed). (b) The rule widened to the same local function on the same absolute pitch in the same role (the critic's parallel-mode case included); must-report fixtures: the former G minor 3–8 vs 1007/1 1–6, E♭ 7 vs 1010/1 13, F♯ minor 7 and 10–14 vs 1012/1 7 and 12–15; the CLI's report must equal the committed list. (c) The passage-order and tiling gates declared unbuilt with A's reasons |
| **Chaz FATAL** stale F3 counts | §7.8, §7.11 commit 4, §9.2 | **Applied.** Restated on today's DB: F3 `literal_repeat` 5 → 3 after P1, `range` 0, `unseated_repeat` 1, `bar_shape_repeat` 0; cello unchanged; `laws.md` D019, `piece_checker.md:380-383`, `violin_prelude.md` 16/1067/1104 corrected in commit 4 |
| Lessons A1 floor rise moves to M1 → M2 | §5.4 (G8, Not built), §7.12, §7.13 fault 4, §7.14 stop 9 | **Fix built and measured, refused as a build; predicted.** Walker entry on the third: ≥ +7 in 0–19/200, but leaps > 12 double (27–52.5/piece) and the late home walker drops below T. Rising free bass: 0/200, but M1's top at apex − 2 in 174–177/200 in the majors (the violin's D3). Predicted in all four; stop 9 is top-fault-only, the bet stated |
| Lessons A2 I6/4 at every pin opening | §7.12, §7.13 fault 5 | **Predicted** for all 5 pin passages (the critic's alternative). Measured: the only walker cure (third entry) moves the bare bar to the middle and costs the leaps above; the cause is geometric (a five-bar walker stepping down between two I anchors must run 5 → 1) |
| Lessons A3 bare last pin bar | §7.12, §7.13 fault 5 | **Predicted** for all five passages with per-piece bare-fifth counts; same cause and measured alternative as A2 |
| Lessons A4 pin bass off the clock | §4.2, §5.4, §7.4, §7.13 fault 4 | **Fix measured and refused; predicted; sentence NOT narrowed.** The 4/4 half-bar pin cycle fires the backstop (a 2-event cell ×12, E bars 18–20); no three-rank 3/4 stopped cycle keeps the beat without the refused rut. Narrowing the sentence was the critic's option; it is declined under S12 (keep every clause, predict the shortfall) |
| Lessons A5 3/4 summit flick | §7.5, §7.13 item (f), §6.1 | **Applied (predict branch):** (f) predicted MISSED in F minor and E♭, not counted as a likely credit; CL (starting in the approach's last bar) is C2 |
| Lessons A6 4/4 summit has no witness | §7.5 | **Applied:** `door: sentence` (Q2's clause); the CL witnesses re-labelled as the unbuilt class |
| Lessons A7 F♯ minor ×4, E home repeats | §7.13 fault 1, §6.1 | **Applied:** predicted; the per-beat walker a C2 candidate (1009/1 47) |
| Lessons A8 heads omit degree 7 | §7.3, §7.13 item (a), fault 8 | **Applied (predict branch)** for all four; (a) at risk in E♭; the (member, −1) step is C2 (the 3/4 heads are V1's released figures) |
| Lessons A9 E's home pin at T+12 | §7.4, §7.13 fault 4 | **Applied:** predicted; measured structural to the late slot (E, F, F♯, A♭, A all fall to T+12), so replacing E would not cure it |
| Lessons A10 L5 percept untested | §2.3, §7.13 item (i) | **Applied:** item (i) for F♯ minor and E (same as preservation E-b) |
| Lessons B1 apex member "law" | §7.2, §3.3 row 5, S27 | **Applied:** door (Q4 + 1011/1), note corrected, register cost per gate key |
| Lessons B2 departure 3 from one piece | §7.0, §7.2, S21 | **Applied, the critic's "better" form:** the loader counts pieces; the cello and violin records door-tagged; must-reject fixture |
| Lessons B3 `pin.stopped` one witness | §7.4 | **Applied:** door; witness text corrected (1009/1 24–26 only; 1012/1 5–6 removed with the reason) |
| Lessons B4 `pin.open` a violin idiom | §7.4, §7.13 | **Applied:** class PO (five pieces) vs the ×n form (door; 1009/1 45–46 only); S8's rationale corrected |
| Lessons B5 4/4 clock witnessed by 1007/1 alone | §7.4, §6.4 | **Applied:** 1010/1 dropped as a clock witness; the do-not-re-propose #16 watch item recorded |
| Lessons B6 spacing 7 a subset law | §7.4, §5.4 G5 | **Applied:** `door: provisional, ruled: op-2026-09-18-register` (provisional rather than the critic's `sentence`, because the register ruling is not a clause of the texture sentence); "8/8 law" dropped; the 45% population figure stated |
| Lessons B7 dominant above T is 5/5 | §7.2, §5.4 G4 | **Applied** |
| Lessons C1 gate avoids the named register fault | §7.2, §7.9 runbook, §9.2 item 4 | **Applied:** released keys named; bottom-heavy keys known-faulty; operator told |
| Lessons D1 E major late vs the E-slot ruling | §7.0, §7.13, S14, §9.2 | **Applied:** precedent quoted, its in-pitch test applied, alternatives measured (F, F♯, A♭, A); E kept, F♯ pre-registered |
| Lessons D2 E♭ is 1010/1's key | §7.13, S15 | **Applied:** three in-pitch landmarks listed; rationale withdrawn and replaced; A♭ pre-registered |
| Lessons D3 R3 left out silently | §4.4, §7.1, §9.2 item 1 | **Applied** |
| Lessons D4 L031 on the absent anchor | §4.3 F4, §7.0, §7.2, S22 | **Applied:** `anchor` required; `none` explicit; must-reject fixture; 0 violin bytes |
| Lessons D5 redesign round is a knob | §6.5 | **Applied:** only a provisional door replaced by a witnessed record, or a named class built; never toward a band |
| Lessons D6 soprano clauses inconsistent | §4.2, §7.13, S12 | **Applied:** both kept, predicted as measured |
| Lessons D7 sentence assembled, stricter than Bach | §3.1, §4.2 | **Applied:** stated; the build's shortfall predicted (A4) |
| Lessons E1 24-tonic violin census | §1, §7.11 commit 5, §7.12 | **Applied and measured:** exact on the prototype (72/72; 3,012,450 / 3,380,520; 144 lines 0 errors) |
| Chaz 1 commit-5 test edits | §7.10 | **Applied** (merged with P4) |
| Chaz 2 re-ground two tests | §5.5, §7.10 | **Applied** |
| Chaz 3 DB access | §7.8, §7.10, §7.11, stop 15 | **Applied:** `tests/analysis/`, `canonical_db` fixture, `SERENDA_CORPUS`, recorded as ran; `anticopy_cli --db` |
| Chaz 4 F♯ minor summit entry +2 | §7.5, §7.13 | **Applied:** +2 in both 4/4 pieces; emitted spellings listed |
| Chaz 5 F1 completeness | §5.5, S25 | **Applied:** `probe_figure_hold.py`, the device path and `data/models/_readme.md` deleted |
| Chaz 6 reach at commit 5 | §5.4 | **Applied:** cello-only values as branches in existing functions, or landed at commit 6 |
| Chaz 7 G8 admits | §5.4 | **Applied:** specified exactly; minor third handled; no trace line |
| Chaz 8 `_metre` twice | §5.4 G1 | **Applied** |
| Chaz 9 root bar counts vs today's DB | §7.8, §7.10 | **Applied:** assertion plus must-reject fixture before commit 4 trusts a root |
| Chaz 10 trivia | §5.3, §5.5, §7.11 | **Applied:** `.brief` checked field by field; the stale panel-cross claim removed; `figure_hold_windows` retired in `_RETIRED_KNOBS` |
| Preserve P1 vacuous screen | §7.11, stop 15; `reviser\run.sh` | **Applied** |
| Preserve P2 promotion test lapse | §4.3 F2, §5.3, §7.11 commit 1 | **Applied:** 74 items asserted |
| Preserve P3 harness proof | §7.10, §7.11 commit 2 | **Applied** |
| Preserve P4 test edits | §7.10 | **Applied** (with Chaz 1) |
| Preserve P5 mandatory records | §7.0, S23 | **Applied** |
| Preserve P6 G2's must-rejects and the P = 4 widening | §5.4 G2, §7.10, S24 | **Applied:** V1's two cycles verbatim; the P = 4 fall admitted by decision, with a must-accept fixture |
| Preserve P7 provenance | §7.0, S28 | **Applied:** `goal-2026-09-23` plus a restatement note; the violin header unchanged |
| Preserve P8 split commit 6; `distinct` note | §7.11 commit 6, §5.4 G7, §7.9 §11.16 | **Applied** |
| Preserve E-a ledger disposition | §6.4 | **Applied:** per-item table with stages |
| Preserve E-b test L5 | §7.13 item (i) | **Applied** |
| Preserve E-c L7 before V1.1's C1 law | §6.1 | **Applied** |
| Preserve E-d stasis in 4/4 pins | §7.4, §7.13 fault 2 | **Applied:** predicted; the 4/4 cycle and walker rate door-tagged |
| Preserve E-e stages for the losses | §6.1, §6.4 | **Applied:** HP/CL, pin on top, bass with direction, the arch |
| Preserve E-f adjudication and stop 8 | §6.5 (ii), §7.13 alternates, §7.14 | **Applied:** ≥ 4-bar rule; a registration branch with pre-registered alternates; off-list namings stop |

**New facts found in this pass:** the violin's 24-tonic census is exact on the generalised engine (E1 turned from
a screen to add into a measurement); every late major's home pin falls to T+12 (A9 is the slot's, not E's); the
third-entry walker and the rising free bass are both feasible in all 102 placements and both refused on musical cost;
a three-rank 4/4 pin cycle on the half-bar clock cannot pass the backstop; F♯ minor carries an in-pitch region
landmark with 1012/1 that the critic's home-key rule would not have caught.

### 10.1 The verification pass (2026-09-25)

A final Chaz pass (`design\verify.md`; evidence `design\verify\out\`) confirmed every fatal item above fixed on its own
prototype copy, and found two residues of the X2 fix, each fatal as written and each a list or fixture correction
with no redesign. Both are applied, with its seven fixes:

| Item | Where | Disposition |
|---|---|---|
| **N1 (FATAL as written)** the widened landmark rule reports E major's home pin (stopped E3, degree 1, bars 7–11) against 1012/1 22–29 (a stopped E3 pedal in 1012/1's E-minor region); §7.13 said "none" | §7.13 (E's rationale, E's list), §9.1 S14 | **Applied:** entry added to E's in-pitch list and to `landmarks.yaml`, a must-report fixture; E kept on the same footing as F♯ minor's 1012/1 region landmark (`verify\out\landmark_verify.txt`) |
| **N2 (FATAL as written)** the G minor must-report fixture paired bar 8 with 1007/1 6; its bass A2 is 1010/1 13's | §7.8 | **Applied:** restated as the four hits the rule reports |
| 1 §6.5 (ii) vs the alternates table | §6.5, §7.13 | **Applied:** "on the list" = any entry, in pitch or transposed; F minor has no alternate, so a COPIED naming on its list ends C1 |
| 2 the alternates' own lists | §7.13 | **Applied:** committed at commit 7; each measured "none in pitch" |
| 3 master drift: `domain_model_parts` now imported by `theory/harmony_scale.py` and N-voice tools | §7.11 commit 9 | **Applied:** that rename is dropped; baseline re-taken on master `1d1c31806` (the six violin pieces byte-identical to the released files) |
| 4 the landmark report's unit | §7.13 | **Applied:** (role, our bars, source, source bars); the summit joins the dominant-pedal hit; E♭ has four hits |
| 5 `landmarks.yaml` provenance | §7.8 | **Applied:** stopped region pedals (slice B §2a) and `_HAND_KEYS` regions included |
| 6 the `canonical_db` fixture's path | §7.8 | **Applied:** `tests/analysis/conftest.py:54-57`; both DB tests under `tests/analysis/`, `mode=ro` |
| 7 the violin 24-tonic census at commit 5 | §7.11 | **Applied:** the script named; 144 lines predicted (2 a placement) |

---

## 11. C2 -- the middle: confirmed keys, a second leg, and the appended middle draw (2026-09-25)

**Status: built through its fifth commit on `s/cello-c2`, measured, and REGISTERED (§11.3); no registered pair is
composed.** The fifth commit is S5a, the V⁶₅ where each middle key's free bass enters. S5b, the seam re-fit, was
measured and refused (§11.2). The registration (§11.3) holds the four pairs' L1 Frame lines, their exact fixed bars,
their landmark lists, the alternates and the prediction, all derived without a compose. It also records the
session's landing decision, which replaces the operator question of §11.1. The one compose per pair, the read, comes
next.

### 11.1 The study and the design

**The target** is the C1 read's plurality top fault (§7.16), *"nothing pulls / no middle"*: rank 1 in B (F minor,
*"The move to Ab major is only touched, never confirmed"*) and C (E♭, *"no sequence, no episode, no confirmed second
key and no build"*), named in all four reads. §7.17's diagnosis: change the SECTION ROOT PATHS -- the fall-then-pin
middle and the six-four arrival in X -- not the voicings or the pin's surface.

**The study** (`output\c2\study\`): U1 where every bar's root is decided and why the walk cannot sequence (the free
grammar mined with devices excluded, the run cap, weight-0 moves); U2 Bach's middles as witnessed classes, n/n with
bars -- K-1 two or more non-home keys 7/7; K-2 the second key vi or ii in major 5/5, iv by the second or third key in
minor 2/2; K-3 each later middle key entered on its own V (21 of 31 regions, 6 of 7 pieces); K-4 a middle key
CONFIRMED by V(7)-I at the bar line, its root or third in the bass, 7/7 (its fifth 0 of 22); K-9 a pin LEFT by a fall
5/7; K-10 period-2 V-I legs 5/7; U3 the four C1 pieces bar by bar and the credited sentences inside the middle; U4 the
violin's coupling and V2's failed frozen template; U5 the deleted device path.

**Three designs, three critics, one judge** (`output\c2\design\`): D1 a forced six-chord device chain -- refused, its
C-major and E-minor chain sounds BWV 1009/1 48-53's roots bar for bar in pitch and it was not buildable as specified;
D2 records -- named key regions, `lands`, the middle left by two-bar V-I legs -- the base; D3 Bach's form order -- its
landmark reader and its S3b restatement taken, its region split refused (M2 forced to one path in 102 of 102
placements, one note-level middle in 40 of 40 streams) and its late turn refused (it deletes A (e)'s bars). The
critics (`critique_chaz.md`, `critique_lessons.md`, `critique_preserve.md`) found what all three shared: a frozen
middle (1-2 note-level middles per placement), tripled implied parallels at every V⁶→I and at the lockstep into the
pedal, and the approach-bar copy in major. The judge's synthesis (`output\c2\design\SYNTHESIS.md`): D2's records, D3's
landmark reader and S3b restatement, Chaz's `applied: false`, one APPENDED middle draw, and a measurement-gated seam
voicing (S5, not yet built).

**The frame** (Q11 order; `[M4]` sounds when the drawn middle names it): head h · statement 5 · [home 5, late] · M1 2
· M2 5 · M3 2 · [M4 2] · approach 3 · summit 1 · arrival 2 · return h · final 1. Keys: major I · (I) · V · vi · [IV] ·
I; minor i · III · iv · [♭VI] · i. M1, M3 and M4 each open on V of their key and land on its tonic (V⁶ -> I, the root
in the bass); M2 is C1's pin in X with its two root paths; the middle's bass runs the leading tone -> X's root, the
pin's walker, a semitone up to Y's leading tone and root, [Z's leading tone and root], the dominant.

**What it is predicted to do, and what it cannot** (SYNTHESIS §0, §11): X, Y [and Z] confirmed in all four, legs in
the three reads that named "no sequence" (A, C, D), B's rank-1 clauses reached. A's and D's rank-1 faults (the tonic
stall of bars 2-11; the pin cell 9-13) lie outside C2 by construction, so the expected FIT is about 1.1 of 4 and
§6.3 (c)'s 3 of 4 is out of reach. SYNTHESIS §11.4 put a choice to the operator before the one registered compose:
land C2 on its own test, as he landed C1, or hold it until A's opening and D's pin passage are designed. **The session
decided it instead, under goal-2026-09-25** (§11.3): *"C2 lands on master only if the rule holds, else stays on
s/cello-c2 and C3 follows."*

### 11.2 As built (steps 1-5 of SYNTHESIS §12; step 5 is S5a only)

| Commit | What |
|---|---|
| 1 | named key regions (G9), `lands` (G10), `bVI` in the resolver; both slices state `lands: none` (C1's and V1's value) |
| 2 | the anti-copy landmark reader chooses a passage's bars by its CLASS; M3, M4 join the departure class |
| 3 | the appended middle draw (G11); neither slice states a pool yet |
| 4 | the cello's records, its expectation file restated to the measured numbers, the S3b test restated, these docs |
| 5 | S5a: the cello's `fall: six_five`, the V⁶₅ where each middle key's free bass enters (§5.4 G12); the registered fixed bars restated; S5b refused |
| fix | `f35c20ac7`, surfaced by the registration (§11.3): G♯, D♯ and A♯ minor take their relative majors' key signatures (`output/key_notation.key_to_fifths`, one table per mode), so the G♯ minor alternate engraves; no key that engraved before changes (the violin screen cannot see this: it
compares `.note/.mid/.trace/.brief`, and `key_to_fifths` feeds only the `.mxl`; the registration check diffed the
old and new `key_to_fifths` and `key_signature_alters` over all 42 key strings: only G♯m, D♯m and A♯m change, from
refused to 5, 6 and 7) |

**The cello's records** (`data/grammars/cello_prelude/frame.yaml`; every value witnessed from two pieces or a door):

| Record | Value | Witnesses / door |
|---|---|---|
| `keys.second` | major vi; minor iv (`weak`) | 1009/1 14-28, 1010/1 20-28, 1006/1 37-52; 1008/1 14-15, 1011/1 13-15 |
| `keys.third` | major IV; minor ♭VI | 1012/1 50-61, 1006/1 57-80; ♭VI `door: provisional`, `ruled: goal-2026-09-25` (one piece, 1008/1 26-27) |
| `lengths.departure` | 2 (was C1's 3-bar door, one piece) | 1007/1 6-7, 1011/1 16-17, 1010/1 18-19 |
| `lengths.second` | 2 (M3, M4) | 1007/1 11-12, 1008/1 14-15, 1011/1 16-17 |
| `anchors.confirmed` | I, the tonic a middle key lands on | K-4, 7 pieces |
| `pools.middle` (appended after the head) | major `[M3, M4]` (1010/1, 1012/1, 1006/1), `[M3]` (1007/1, 1009/1, `weak`); minor `[M3, M4]` (1008/1, 1011/1, `weak`), `[M3]` `door: provisional`, `ruled: goal-2026-09-25` | better-witnessed first, as `timing` |
| `sections` | 12 rows: M1 `lands: confirmed`, `applied: false`; M3 `{bars: second, opens: second, anchor: departure, lands: confirmed}` and M4 (`opens: third`) after M2, both `applied: false`, free-bass falls | the note: the pin is LEFT by one or two two-bar keys (K-9, K-10, K-4) |
| `rulings` | `goal-2026-09-25` quoted, dated: *"continue unattended as far as possible. you have unlimited permissions, including to commit,merge,ff,prune. if you need musical opinion, ask Bob. Make sensible decisions yourself."* | the ruling C2's two doors cite |

**The code** is §5.4's G9-G11 and the landmark reader (commit 2); `solo_line_walk.py` is untouched (78 of 80) and
`WalkPlan` keeps its ten fields. The violin states `lands: none` on its ten rows and no middle pool; it moved no byte
at any commit.

**Measured on the built tree** (evidence `output\c2\build\`: `measurements.md`, `build_log.md`, `expect_cello.txt`,
`registered_paths_c4.txt`, `census\`, `copies_c4.txt`, `variety_c4.txt`, `prefix_*.txt`, `probes\`, `gate\`,
`screens\`). No registered pair was composed: their numbers are the walk census's, or `engine_line`'s on content
streams 1..N, never the compose stream.

| SYNTHESIS §13 | Result |
|---|---|
| 1 the registered pairs | draws exactly as §6.3 predicted: A E 1002 4/4 late h1 **legs**, B F minor 1006 3/4 early h2 **one key**, C E♭ 1012 3/4 early h1 **legs**, D F♯ minor 1002 4/4 early h1 **legs**; placements #181, #6, #1, #1; walks 2,508 / 3,710 / 2,376 / 3,710; bars 30 / 25 / 25 / 25; key regions, section paths and the middle's bar-by-bar basses as §8 (`measurements.md` §1) |
| 2 `applied: false` inert | realisations = walks on all 36 gate placements and every placed 24-tonic placement; four non-registered probes composed with M1, M3, M4 `applied: true` and `false`: 12 of 12 files byte-identical |
| 3 pre-M1 retention | A 1.000, B .972, C .971, D .960 (D2's coupled method) |
| 4 the 24-tonic census | 216 placements (24 tonics x every combination incl. the middle): 204 placed, 12 refused (B major's apex, as C1), 54 on #1, 615,246 walks = realisations; 1,220 sampled lines through `check_piece` (never a registered pair's compose stream), **0 errors**; 54 placements take other pins than C1's (C, F, G, A minor, E minor, B minor, every combination; no gate key) |
| 5 the gate | 36 placements (the four gate keys x every combination incl. the middle), 103,128 walks = realisations (twice D2's 51,564); the surface laws on every realisation; sampled lines error-clean |
| 6 exact copies | non-designed means A 3.88, B 3.00, C 3.72, D 2.92 = D2's; A 23 = 13 and C 18 = 8 certain (standing after S5a; S5b refused, below) |
| 8 middle variety | 10 distinct middles per mode across all placements (D2 5, C1 32); per key across its combinations 4 (6 in C, G, E minor, B minor; 2 in F, A minor), where D2 had one harmonic plan per key |
| 10 M008 | every module <= 80, every function <= 30 (`domain_frame_rules` 69, `solo_line_frame_rules` 67, `anticopy_landmarks` 72, `domain_frame` 70, `solo_line_frame_keys` 48, `solo_line_frame` 30) |
| 11 `lands` load-bearing | E major 3/4 early 1 legs: with M1's `lands` none, 2,376 of 6,930 walks walk M1 V V into the pin's I⁶₄; with it, 2,376 of 2,376 land on I |
| 12 the S3b restatement; the anchor laws | a genre naming no applied section asserts no colour (the cello), a genre naming one keeps Bach's bands (the violin); the doctored must-reject refused; the `lands` law on every walk of the 50 gate placements, with its must-reject |
| 13 the violin screens | 24 of 24 files byte-identical at every commit; the violin 24-tonic census identical (72 placed, 64 on #1, 402 skipped, 3,012,450 walks) |
| 14 the piece-free valve | 12 passed at every commit |

**Departures from the synthesis, each small and stated** (the full list is in `build_log.md`): the loader also
refuses a middle option naming a section that does not sound in every drawn timing (a `[late]` section would give an
early draw a middle naming a role it lacks); the non-home `keys` records must state exactly the two modes (a stray
refuses); the `lands` fixture is a declared must-reject kind of the harness (the cello declares it); the harness
writes a combination with its middle's roles joined by `+` (`major 4/4 late 1 M3+M4`), so the violin's strings are
unchanged. The append law is checked against a separate reference: a fresh salted stream that draws only metre,
timing and head, then the middle (`tests/solo_line_frame_test.py`), with a must-reject that draws the middle before
the head. The first build toggled the pool on and off instead, and that check could never fail: one `choice` over
one option and over two uses up the stream alike. A section's `anchor`, `lands` or `keeps` naming a record whose value
is not a numeral refuses in the loader, and the refusal names the section, the field, the record and its value.

**S5a, the entering V⁶₅ (commit 5; design and prototype `output\c2\s5\S5_spec.md`, this build's evidence
`output\c2\build\s5a\` and `measurements.md` §S5a).** Steps 1-4 doubled the leading tone at every middle key's V⁶:
the free bass enters on the dominant's third (G8) and `complete` sounds all three members above it, so an upper
leading tone moves in octaves with the bass into the tonic, inside M1, M3 and M4 and across the statement → M1 and
M3 → M4 bar lines -- the class Bob named in D (*"the leading note G# is doubled at the octave in bar 7"*). The cello's
`fall` is now `six_five` (G12): where a FREE bass ENTERS on its chord's third, the ranks sound the root, the fifth and
the minor seventh above the root, one each, never the bass's pitch class. Its witnesses are Bach's V⁶₅ bars, 1008/1
25, 1011/1 8 and 20, 1012/1 32 (1008/1 23, a vii°7, dropped), which also carry a ♭9 in three of the four and a
non-chord tone in all; over his 16 dominants with the leading tone in the bass in the six preludes the seventh sounds
in 16, the leading tone's pitch class above the bass in 5 (1010/1 38 a chord tone of the B♭7/D arpeggio, 1010/1 69
inside a dim7 arpeggio, 1008/1 14 and 54 and 1012/1 102 in lines), and an upper leading tone resolves in octaves with
the bass in 0. Every other fall bar stays `complete`; the violin states `complete`; `refit.fall` stays
`least_motion` in both slices (the cello's until C3's fresh entry, §12.2). One definition, `solo_line_frame_walk.fall_voicings(fall, entering)`, serves the
admits (`voiced`), the re-fit and the free bass; `voicings` gains the pitch classes its ranks sound; `_rooted` is the
root reading `bass_classes` already made. A V⁶₅ is a dominant's, so an entering chord that is not a major triad over
its third REFUSES, naming the fix (must-rejects: every gate key's minor and diminished triads, through
`fall_voicings` and through the surface's `fall_voicing`; `tests/solo_line_seam_test.py`).

**The departure from the prototype:** S5_spec's `six_five` applied to any bar over a free bass on its chord's third,
and asserting "a major triad" there would refuse every minor tonic after an entry, since the free bass tries each
member of the chord in turn (`_free_bass`, `voiced`), and would give a later major triad over its third a seventh that
is no dominant's. So the rule names the ENTRY bar, the V⁶ that `departure_bass: third` makes. On the three
placements whose draw the prototype shares (A, C, D), this build's surfaces equal the prototype's S5a-only tree
(`s5\tree_a`) on 40 of 40 content streams each.

**S5b, the seam re-fit, was measured and refused** (`refit.fall: least_motion_seam`: a passage's first bar after a
fall bar re-fitted from it by least motion among the voicings free of parallels with the bass; `S5_spec.md` §3.2,
§6). It removes the last two parallels per piece, the lockstep into the dominant pedal, but in minor it spends
apex − 1 at the approach's first bar in 40 of 40 streams (the violin's *"peak spent early"* class), it fails the (d)
guard at the seams it re-fits, and it CAUSES the major approach copy it was meant to remove: on the S5a-only tree the
approach's first bar has one voicing free of both the parallels and the copy, in 120 of 120 major gate lines (the S5
critic, `s5\critic\copy_probe_tree_a.txt`), and S5b's re-fit of M4 leaves the copy as the only parallel-free voicing
(`s5\scripts\copy_probe_s5.txt`). None of `least_motion_seam`, its seam threading through `bar_surface` or its
parallel detector was built.

**Measured** (streams 1-40 of the four registered placements through `engine_line`, never the compose stream; 12
non-registered probes composed on commit 4's export and on this tree):

| Screen | Result |
|---|---|
| implied parallels per piece (D2's detector) | A 6.00 → **2.00**, B 4.78 → **2.00**, C 6.42 → **2.00**, D 6.78 → **2.00**; the two left are the lockstep into the pedal (M4 → approach; B's M3 → approach). Probes 5.08 → 2.00 (12 of 12 at 2) |
| the approach-bar copy in major | present, as predicted: A 23 = 13 and C 18 = 8 in 40 of 40 streams, before and after; 7 of 7 major probes |
| exact copies, non-designed mean | A 3.88, B 3.00, C 3.73, D 2.92: unchanged against the same base under
`s5_compare.py`'s rule (3.73 on `48bdbf74f`; commit 4's C 3.72 above is Chaz's `copies.py`); the probes' counts unchanged probe by probe |
| (d) guard at every V⁶₅ → I | 40 of 40 held or stepped at every M1, M3, M4 pair of all four placements |
| (d) guard at the seams (a predicted cost) | statement → M1, streams leaping (an upper rank > 2 semitones): B 29 → 36, C 19 → 40, D 24 → 34 (C's (7,8,9) in 9); M3 → M4: A and C (4,5,5) → (2,2,4), nearer, D (2,2,3) → (3,5,5); M4 → approach unchanged |
| register | the highest note before the summit: A, B, C unchanged; D apex − 3 → apex − 2 in 37 of 40 (M4's V⁶₅, G4 under A4) |
| what moved | only the entering bars (M1, M3, M4 first bars, 40 of 40 streams each); notes moved A 5.7%, B 4.7%, C 7.1%, D 6.9%, probes 4.1-7.1% (E011's bar does not apply: a listener named the class) |
| admissibility | The cello 24-tonic census over (tonic, metre, timing, head, middle): 216 placements, **204 placed, 12 refused (B major's apex)**, 54 on #1, 12,510 skipped, 615,246 walks = realisations, every placement's candidate, skips, walks and pins identical to commit 4's (the registered four among them: #181, #6, #1, #1; 2,508, 3,710, 2,376, 3,710 walks); 1,220 sampled lines through `check_piece` (never a registered pair's compose stream), **0 errors**; warnings 168 → 102 (on the placements of C, G, A, E minor and B minor, `monotone_pitch_field` 18 → 0, `bar_shape_repeat` 20 = 20) |
| the expectation file | only `registered.bars` moved: B 8, 15; D 7, 14, 16; A 12, 19, 21; C 7, 14, 16, restated to the measured V⁶₅ surfaces (D's bar 7 is now G♯2 · D4 B3 E3, an E⁷ over G♯); the bar sets, draws, placements, walks, paths, pins and gate totals unchanged |
| checker | 0 errors in 24 probe composes |
| violin | 24 of 24 files byte-identical against master; its 24-tonic census identical; the screen now refuses a run comparing fewer than 24 files |
| M008 | `solo_line_frame_walk` 61 → 76 (`fall_voicings` 9), `solo_line_passage_ranks` 28 → 29, `anticopy_landmarks` 72 → 71 |

**Not in C2's first five steps** (SYNTHESIS §12 step 6): the registration, which is now §11.3 (the four `L1 Frame`
line sets, the exact fixed bars, the landmark lists and alternates, the prediction, and the session's landing
decision in place of the operator's ruling); after it, one compose per pair. The lockstep into the pedal (2 per
piece) and the major approach copy stand. In major, a seam rule that took the approach's one voicing
free of both (the critic's count above) would reach the two together; none is designed, and minor is not measured.

### 11.3 Registration and prediction (before any compose)

This section was written on `s/cello-c2` at `f35c20ac7` (the five build commits, their two review fixes, and the
key-signature fix below). It was written **before any note of a registered pair exists**. Nothing composed E 1002,
F minor 1006, E♭ 1012 or F♯ minor 1002: no `tools/compose.py` run, no `draw_walk`, no `build_spans`, no compose
stream. **One alternate was composed before this registration, as a probe and not as an alternate** (the
registration check's correction of this section's first text): C's A♭ major 1012 was among D2's design probes
(`output\c2\design\D2_records\screen\proto_cello2\`) and among S5's and S5a's non-registered probes, the last on
the built tree (`output\c2\build\s5a\`). Composition is deterministic and nothing was chosen from those runs, so
its surface is known but its one READ stays blind: if C's read names a COPIED passage on its list, A♭ 1012 is
composed once into the read directory and read once (§7.14). No other alternate and no registered pair was
composed. (Set V's passage tests do compute those four compose streams in memory at every
gate. They assert laws and write nothing; this is the build log's disclosure, as in C1. This registration read none
of them.) It is C1's §7.13 and §7.15 for C2. The evidence is in `output\c2\build\registration\`:
`register.py` → `registration.txt`, `registration.json`, `draw_lines.txt`; `seams.py` → `seams.txt`; `probes.sh` →
`probes\`; `compare_probes.py` → `compare_probes.txt`; and `probes_keysig\`. What ran:

1. **The draw lines.** `draw_line(drawn_frame(...))` for seeds 1000–1199 in each mode, written to a file first. Each
   pair's seed and its probes were then read from that text alone, as the violin's §11.12 does.
2. **The L1 Frame lines, as a compose prints them.** The resolved brief (`brief_resolver.resolve`: genre
   `cello_prelude`, the key, the seed) and the compose's scoring (`driver_pipeline._resolve_scoring`) went through the
   Form's `body_bars` and `plan_spine`, with the tracer recorded. `plan_spine` writes the draw and placement lines and
   draws nothing. The harness's own placement (`place`) was asserted to print the same lines.
3. **The census.** The walk census is exact: the harness's `forward` and `section_paths`, every walk. The surface
   census (`surface_census`) held the surface laws on every realisation, with the twin a fifth lower.
4. **The FIXED bars, exactly.** The surface census's own dynamic programme ran over walk state × colour × rank state,
   each bar written by the built `bar_surface` under the chord it sounds, and it collected every distinct writing of
   every bar. A bar is FIXED when it has exactly one writing. Nothing was sampled. The four exact sets and every note
   equal the expectation file's `registered.bars`, which were measured on content streams 1–200.
5. **The landmark lists.** The committed `landmark_hits` ran over the CLI's own sources (`slice_sources`), on a trace
   of `plan_spine`'s L1 Frame lines plus an `L1 Surface` line. That line holds each departure's first bar (M1, M3,
   M4): its voicing, the one rank state every realisation writes there.
6. **The confirmation.** For each pair and each alternate, the next two seeds of the same key that draw the same
   frame (metre, timing, head and middle) were composed ONCE each. They are NON-registered probes, 14 composes, run
   with `read_compose.sh`'s own command. The anti-copy CLI was run on each (`SERENDA_CORPUS`, `canonical.db`).
   `compare_probes.py` then held each probe to the registered values: its L1 Frame lines, with the seed aside; every
   fixed bar note for note by MIDI, the summit as emitted; its `Faults:` line; and its LANDMARK lines, exactly.

**Verdict: every item is registered, and the probes confirm it (14 of 14, 0 differences).** The four pairs' draws,
placements, walks and paths are §11.2's (SYNTHESIS §8). Their landmark lists are SYNTHESIS §10's predicted lines,
exactly. **Two things were found:**
- **(1) G♯ minor could not engrave.** `key_to_fifths` read a minor key as its same-root major's signature minus three,
  and G♯, D♯ and A♯ are theoretical majors. So G♯m, D♯m and A♯m refused at engraving, after the `.note` and `.trace`
  were written. C1's pre-registered alternate for D was therefore never composable. It was fixed at source, one table
  per mode, in `f35c20ac7` (the G♯m probes confirm it: `.note` identical, `\key gis \minor`, `<fifths>5</fifths>`).
- **(2) The A♭ alternate is no longer landmark-free.** Its M3 over E3, V⁶₅ of F minor, sounds 1008/1 bar 6 in pitch.

**Pre-registration.** Each pair's seed is the lowest ≥ 1000 whose draw line has its whole C2 combination, read from
the draw lines alone. The next two such seeds are its probes, and the alternates' probes are found the same way:

| Pair | Combination | Seeds drawing it | Probes | Alternate's probes |
|---|---|---|---|---|
| A · E | major 4/4 late 1 M3+M4 | **1002**, 1020, 1024, 1027, 1036 | E 1020, 1024 | F♯ 1020, 1024 |
| B · F minor | minor 3/4 early 2 M3 | **1006**, 1015, 1040, 1060, 1064 | Fm 1015, 1040 | — |
| C · E♭ | major 3/4 early 1 M3+M4 | **1012**, 1014, 1022, 1026, 1032 | E♭ 1014, 1022 | A♭ 1014, 1022 |
| D · F♯ minor | minor 4/4 early 1 M3+M4 | **1002**, 1009, 1020, 1024, 1025 | F♯m 1009, 1020 | G♯m 1009, 1020 |

**The four pairs, registered:**

| | A · E major 1002 | B · F minor 1006 | C · E♭ major 1012 | D · F♯ minor 1002 |
|---|---|---|---|---|
| Frame draw | 4/4, late, head 1, middle **[M3, M4]** (the legs) | 3/4, early, head 2, middle **[M3]** (one key) | 3/4, early, head 1, middle **[M3, M4]** | 4/4, early, head 1, middle **[M3, M4]** |
| Bars / notes | 30 / 471 | 25 / 295 | 25 / 295 | 25 / 391 |
| Placement | #181 (147 skipped); T E2, D B2, apex G♯4 | #6 (5 skipped); T F2, D C3, apex A♭4 | #1; T E♭2, D B♭2, apex G4 | #1; T F♯2, D C♯3, apex A4 |
| Walks = realisations | 2,508 | 3,710 | 2,376 | 3,710 |
| Key regions | I E 1–6 · I E 7–11 · V B 12–18 · vi C♯m 19–20 · IV A 21–22 · I E 23–30 | i Fm 1–7 · III A♭ 8–14 · iv B♭m 15–16 · i Fm 17–25 | I E♭ 1–6 · V B♭ 7–13 · vi Cm 14–15 · IV A♭ 16–17 · I E♭ 18–25 | i F♯m 1–6 · III A 7–13 · iv Bm 14–15 · ♭VI D 16–17 · i F♯m 18–25 |
| Pins | home stopped E3, walker B2 A2 G♯2 F♯2 E2; M2 stopped B3, walker F♯3 E3 D♯3 C♯3 B2 | M2 stopped A♭3, walker E♭3 D♭3 C3 B♭2 A♭2 | M2 stopped B♭3, walker F3 E♭3 D3 C3 B♭2 | M2 **open A3**, walker E3 D3 C♯3 B2 A2 |
| Root paths | statement 38, home 1 (I II I V I), M1 / M3 / M4 V I, M2 2 (I II I II I, I II I V I), approach 11, arrival 3 | statement 35, M1 / M3 V I, M2 2, approach 14, arrival 4 | statement 36, M1 / M3 / M4 V I, M2 2, approach 11, arrival 3 | statement 35, M1 / M3 / M4 V I, M2 2, approach 14, arrival 4 |
| Range | E2–G♯4 (T–apex) | F2–A♭4 | E♭2–G4 | F♯2–A4 |
| Fixed bars | 1, 2, 7–16, 19–23, 26 (summit), 27, 29, 30 | 1, 2, 3, 8–12, 15, 16, 17, 20 (summit), 21, 23, 24, 25 | 1, 2, 7–11, 14–18, 21 (summit), 22, 24, 25 | 1, 2, 7–11, 14–18, 21 (summit), 22, 24, 25 |
| Varying bars (distinct writings) | 3 (5), 4 (6), 5 (7), 6 (7), 17 (2), 18 (2), 24 (4), 25 (6), 28 (3) | 4 (5), 5 (6), 6 (6), 7 (7), 13 (2), 14 (2), 18 (5), 19 (6), 22 (4) | 3 (5), 4 (6), 5 (5), 6 (7), 12 (2), 13 (2), 19 (4), 20 (6), 23 (3) | 3 (5), 4 (6), 5 (6), 6 (7), 12 (2), 13 (2), 19 (5), 20 (6), 23 (4) |

No note sounds below T in any pair. C1's minor pieces could sound T−2 on M1's last bar (§7.15); C2's M1 lands on I
with its root in the bass. Colour is inert: `applied: false` gives realisations = walks in all four.

**The L1 Frame lines each compose must print, verbatim** (derived by `plan_spine`, never by a compose):

```
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 30 bars
L1 Frame placed: cello_prelude seed 1002 in E, T E2 D B2 apex G#4; candidate #181 (147 skipped on an empty bar)
L1 Frame keys: I E bars 1-6 | I E bars 7-11 | V B bars 12-18 | vi C#m bars 19-20 | IV A bars 21-22 | I E bars 23-30
L1 Frame pedals: I bars 2-6 | V bars 23-26 block apex | I bars 27-28
L1 Frame passages: statement bars 2-6 fall over E2 | home bars 7-11 pin stopped E3, walker below B2 A2 G#2 F#2 E2 | M1 bars 12-13 fall over a free bass | M2 bars 14-18 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | M3 bars 19-20 fall over a free bass | M4 bars 21-22 fall over a free bass | approach bars 23-25 fall over B2 | arrival bars 27-28 fall over E2

L1 Frame draw: cello_prelude seed 1006 minor, 3/4, timing early, head 2; head 2 | statement 5 | M1 2 | M2 5 | M3 2 | approach 3 | summit 1 | arrival 2 | return 2 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1006 in Fm, T F2 D C3 apex G#4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i Fm bars 1-7 | III Ab bars 8-14 | iv Bbm bars 15-16 | i Fm bars 17-25
L1 Frame pedals: I bars 3-7 | V bars 17-20 block apex | I bars 21-22
L1 Frame passages: statement bars 3-7 fall over F2 | M1 bars 8-9 fall over a free bass | M2 bars 10-14 pin stopped G#3, walker below D#3 C#3 C3 A#2 G#2 | M3 bars 15-16 fall over a free bass | approach bars 17-19 fall over C3 | arrival bars 21-22 fall over F2

L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1012 in Eb, T D#2 D A#2 apex G4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Eb bars 1-6 | V Bb bars 7-13 | vi Cm bars 14-15 | IV Ab bars 16-17 | I Eb bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over D#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped A#3, walker below F3 D#3 D3 C3 A#2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over A#2 | arrival bars 22-23 fall over D#2

L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1002 in F#m, T F#2 D C#3 apex A4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: i F#m bars 1-6 | III A bars 7-13 | iv Bm bars 14-15 | bVI D bars 16-17 | i F#m bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over F#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin open A3, walker below E3 D3 C#3 B2 A2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over C#3 | arrival bars 22-23 fall over F#2
```

The departures' `L1 Surface` entries are the same on every realisation. Each is the V⁶₅ over the leading tone, with
no upper leading tone, and each decides that departure's landmark:
- A `12 A#2-F#3-C#4-E4 | 19 C3-G#3-D#4-F#4 | 21 G#2-E3-B3-D4`
- B `8 G2-D#3-A#3-C#4 | 15 A2-F3-C4-D#4`
- C `7 A2-F3-C4-D#4 | 14 B2-G3-D4-F4 | 16 G2-D#3-A#3-C#4`
- D `7 G#2-E3-B3-D4 | 14 A#2-F#3-C#4-E4 | 16 C#3-A3-E4-G4`

**Every bar the placement fixes** (the exact census: every realisation writes it alike). Pitches are in the trace's
internal sharp spelling with the beats run together, and the summit is shown AS EMITTED (in minor the speller raises
its 6th and 7th). The expectation file's `registered.bars` equal these bars, the summit aside. M2's last two bars
have one writing per root path, and both are listed:

- **A · E major 1002:**

  ```
   1 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
   2 E2 G#3 E3 B2 G#3 E3 B2 E3 E2 E3 B2 E3 G#3 B2 E3 B2
   7 B2 E3 G#3 E3 G#3 E3 B2 E3 B2 E3 G#3 E3 G#3 E3 B2 E3
   8 A2 E3 F#3 E3 F#3 E3 A2 E3 A2 E3 F#3 E3 F#3 E3 A2 E3
   9 G#2 E3 B3 E3 B3 E3 G#2 E3 G#2 E3 B3 E3 B3 E3 G#2 E3
  10 F#2 E3 B3 E3 B3 E3 F#2 E3 F#2 E3 B3 E3 B3 E3 F#2 E3
  11 E2 E3 B3 E3 B3 E3 E2 E3 E2 E3 B3 E3 B3 E3 E2 E3
  12 A#2 E4 C#4 F#3 E4 C#4 F#3 C#4 A#2 C#4 F#3 C#4 E4 F#3 C#4 F#3
  13 B2 D#4 B3 F#3 D#4 B3 F#3 B3 B2 B3 F#3 B3 D#4 F#3 B3 F#3
  14 F#3 B3 D#4 B3 D#4 B3 F#3 B3 F#3 B3 D#4 B3 D#4 B3 F#3 B3
  15 E3 B3 C#4 B3 C#4 B3 E3 B3 E3 B3 C#4 B3 C#4 B3 E3 B3
  16 D#3 B3 F#4 B3 F#4 B3 D#3 B3 D#3 B3 F#4 B3 F#4 B3 D#3 B3
  17 C#3 B3 E4 B3 E4 B3 C#3 B3 C#3 B3 E4 B3 E4 B3 C#3 B3    (M2 I II I II I)
  17 C#3 B3 F#4 B3 F#4 B3 C#3 B3 C#3 B3 F#4 B3 F#4 B3 C#3 B3    (M2 I II I V I)
  18 B2 B3 D#4 B3 D#4 B3 B2 B3 B2 B3 D#4 B3 D#4 B3 B2 B3    (I II I II I)
  18 B2 B3 F#4 B3 F#4 B3 B2 B3 B2 B3 F#4 B3 F#4 B3 B2 B3    (I II I V I)
  19 C3 F#4 D#4 G#3 F#4 D#4 G#3 D#4 C3 D#4 G#3 D#4 F#4 G#3 D#4 G#3
  20 C#3 E4 C#4 G#3 E4 C#4 G#3 C#4 C#3 C#4 G#3 C#4 E4 G#3 C#4 G#3
  21 G#2 D4 B3 E3 D4 B3 E3 B3 G#2 B3 E3 B3 D4 E3 B3 E3
  22 A2 C#4 A3 E3 C#4 A3 E3 A3 A2 A3 E3 A3 C#4 E3 A3 E3
  23 B2 D#4 B3 F#3 D#4 B3 F#3 B3 B2 B3 F#3 B3 D#4 F#3 B3 F#3
  26 B2 C#3 D#3 E3 F#3 G#3 A3 B3 C#4 D#4 E4 F#4 G#4 F#4 D#4 B3    (summit)
  27 E2 G#3 E3 B2 G#3 E3 B2 E3 E2 E3 B2 E3 G#3 B2 E3 B2
  29 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
  30 E2 G#2 B2 E3 G#3 B3 E4
  ```

- **B · F minor 1006:**

  ```
   1 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
   2 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
   3 F2 G#3 F3 C3 G#3 F3 C3 F3 G#3 C3 F3 C3
   8 G2 C#4 A#3 D#3 C#4 A#3 D#3 A#3 C#4 D#3 A#3 D#3
   9 G#2 C4 G#3 D#3 C4 G#3 D#3 G#3 C4 D#3 G#3 D#3
  10 D#3 G#3 C4 G#3 C4 G#3 D#3 G#3 D#3 G#3 C4 G#3
  11 C#3 G#3 A#3 G#3 A#3 G#3 C#3 G#3 C#3 G#3 A#3 G#3
  12 C3 G#3 D#4 G#3 D#4 G#3 C3 G#3 C3 G#3 D#4 G#3
  13 A#2 G#3 C#4 G#3 C#4 G#3 A#2 G#3 A#2 G#3 C#4 G#3    (M2 I II I II I)
  13 A#2 G#3 D#4 G#3 D#4 G#3 A#2 G#3 A#2 G#3 D#4 G#3    (M2 I II I V I)
  14 G#2 G#3 C4 G#3 C4 G#3 G#2 G#3 G#2 G#3 C4 G#3    (I II I II I)
  14 G#2 G#3 D#4 G#3 D#4 G#3 G#2 G#3 G#2 G#3 D#4 G#3    (I II I V I)
  15 A2 D#4 C4 F3 D#4 C4 F3 C4 D#4 F3 C4 F3
  16 A#2 C#4 A#3 F3 C#4 A#3 F3 A#3 C#4 F3 A#3 F3
  17 C3 E4 C4 G3 E4 C4 G3 C4 E4 G3 C4 G3
  20 C3 G#3 A#3 C4 D4 E4 F4 G4 G#4 G4 E4 C4    (summit, emitted; written C3 G#3 A#3 C4 C#4 D#4 F4 G4 G#4 G4 E4 C4)
  21 F2 G#3 F3 C3 G#3 F3 C3 F3 G#3 C3 F3 C3
  23 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
  24 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
  25 F2 G#2 C3 F3 G#3 C4 F4
  ```

- **C · E♭ major 1012:**

  ```
   1 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
   2 D#2 G3 D#3 A#2 G3 D#3 A#2 D#3 G3 A#2 D#3 A#2
   7 A2 D#4 C4 F3 D#4 C4 F3 C4 D#4 F3 C4 F3
   8 A#2 D4 A#3 F3 D4 A#3 F3 A#3 D4 F3 A#3 F3
   9 F3 A#3 D4 A#3 D4 A#3 F3 A#3 F3 A#3 D4 A#3
  10 D#3 A#3 C4 A#3 C4 A#3 D#3 A#3 D#3 A#3 C4 A#3
  11 D3 A#3 F4 A#3 F4 A#3 D3 A#3 D3 A#3 F4 A#3
  12 C3 A#3 D#4 A#3 D#4 A#3 C3 A#3 C3 A#3 D#4 A#3    (M2 I II I II I)
  12 C3 A#3 F4 A#3 F4 A#3 C3 A#3 C3 A#3 F4 A#3    (M2 I II I V I)
  13 A#2 A#3 D4 A#3 D4 A#3 A#2 A#3 A#2 A#3 D4 A#3    (I II I II I)
  13 A#2 A#3 F4 A#3 F4 A#3 A#2 A#3 A#2 A#3 F4 A#3    (I II I V I)
  14 B2 F4 D4 G3 F4 D4 G3 D4 F4 G3 D4 G3
  15 C3 D#4 C4 G3 D#4 C4 G3 C4 D#4 G3 C4 G3
  16 G2 C#4 A#3 D#3 C#4 A#3 D#3 A#3 C#4 D#3 A#3 D#3
  17 G#2 C4 G#3 D#3 C4 G#3 D#3 G#3 C4 D#3 G#3 D#3
  18 A#2 D4 A#3 F3 D4 A#3 F3 A#3 D4 F3 A#3 F3
  21 A#2 G3 G#3 A#3 C4 D4 D#4 F4 G4 F4 D4 A#3    (summit)
  22 D#2 G3 D#3 A#2 G3 D#3 A#2 D#3 G3 A#2 D#3 A#2
  24 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
  25 D#2 G2 A#2 D#3 G3 A#3 D#4
  ```

- **D · F♯ minor 1002:**

  ```
   1 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
   2 F#2 A3 F#3 C#3 A3 F#3 C#3 F#3 F#2 F#3 C#3 F#3 A3 C#3 F#3 C#3
   7 G#2 D4 B3 E3 D4 B3 E3 B3 G#2 B3 E3 B3 D4 E3 B3 E3
   8 A2 C#4 A3 E3 C#4 A3 E3 A3 A2 A3 E3 A3 C#4 E3 A3 E3
   9 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3
  10 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3
  11 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3
  12 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3    (M2 I II I II I)
  12 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3    (M2 I II I V I)
  13 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3    (I II I II I)
  13 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3    (I II I V I)
  14 A#2 E4 C#4 F#3 E4 C#4 F#3 C#4 A#2 C#4 F#3 C#4 E4 F#3 C#4 F#3
  15 B2 D4 B3 F#3 D4 B3 F#3 B3 B2 B3 F#3 B3 D4 F#3 B3 F#3
  16 C#3 G4 E4 A3 G4 E4 A3 E4 C#3 E4 A3 E4 G4 A3 E4 A3
  17 D3 F#4 D4 A3 F#4 D4 A3 D4 D3 D4 A3 D4 F#4 A3 D4 A3
  18 C#3 F4 C#4 G#3 F4 C#4 G#3 C#4 C#3 C#4 G#3 C#4 F4 G#3 C#4 G#3
  21 C#3 D#3 F3 F#3 G#3 A3 B3 C#4 D#4 F4 F#4 G#4 A4 G#4 F4 C#4    (summit, emitted; written C#3 D3 E3 F#3 G#3 A3 B3 C#4 D4 E4 F#4 G#4 A4 G#4 F4 C#4)
  22 F#2 A3 F#3 C#3 A3 F#3 C#3 F#3 F#2 F#3 C#3 F#3 A3 C#3 F#3 C#3
  24 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
  25 F#2 A2 C#3 F#3 A3 C#4 F#4
  ```

**What the fixed bars make certain** (`seams.txt`; every item is two fixed bars, or one fixed bar against every writing
of its neighbour). Each is compared at the read like a fixed bar, never "read against the prediction":
- **Every middle key is confirmed at the bar line**: V⁶₅ over the leading tone, then the tonic with its root in the
  bass (A 12→13, 19→20, 21→22; B 8→9, 15→16; C 7→8, 14→15, 16→17; D 7→8, 14→15, 16→17).
- **The unit recurs, and M4 repeats M3 note for note.** The V⁶₅'s first bar is one voicing moved: A 19 = 12 + 2,
  21 = 12 − 2; B 15 = 8 + 2; C 14 = 7 + 2, 16 = 7 − 2; D 14 = 7 + 2, 16 = 7 + 5. M4's first bar is M3's moved (A −4,
  C −4, D +3).
- **The copies.** The designed ones: the arrival's first bar is the statement's (A 27 = 2, B 21 = 3, C 22 = 2, D 22 = 2),
  and the return is the head (A 29 = 1, B 23–24 = 1–2, C 24 = 1, D 24 = 1). **The major approach copy:** A 23 = 13 and
  C 18 = 8. No two adjacent fixed bars are identical.
- **The lockstep into the dominant pedal.** Every voice moves one step, with octaves and fifths against the bass: A
  22→23, B 16→17, C 17→18 (a tone up), D 17→18 (a semitone down). These are §11.2's two implied parallels per piece.
- **Bass seams:** into M1, A E2→A♯2 (+6), B F2→G2 (+2), C E♭2→A2 (+6), D F♯2→G♯2 (+2); into M2, +7 in all four (A
  B2→F♯3, B A♭2→E♭3, C B♭2→F3, D A2→E3); M2→M3 +1 in all four; M3→M4 A −5, C −5, D +2; into the pedal, A +2, B +2,
  C +2, D −1.
- **Leaps:** summit → arrival −19 in all four. Arrival → return +15 or +17 (A, C), +16 or +17 (B, D). Into M1, the upper
  ranks leap on 36 of 40 streams in B, 40 in C and 34 in D (§11.2).
- **The top line through the middle:** A F♯4 E4 D4 C♯4 over the legs (19–22); C F4 E♭4 D♭4 C4 (14–17); D E4 D4 G4 F♯4
  E♯4 (14–18, where G4 at 16 is apex − 2); B D♭4 C4 C4 B♭3 E♭4 at 8–12, E♭4 at 15, D♭4 at 16, E4 at 17.

**The landmark lists.** In pitch: the tool's hits in the §10.1 unit (role, our bars, source, source bars). These are
the exact LANDMARK lines the CLI must print for the composed pair (hard stop 4 below), and every report also prints
`NO LANDMARK ROWS: BWV 1006/1`:

| Pair | LANDMARK lines (exact) | Change from C1 (§7.15) | Probes |
|---|---|---|---|
| A · E | `LANDMARK home ours 7-11 BWV 1012/1 22-29`; `LANDMARK M4 ours 21-21 BWV 1012/1 7-7` | + M4: our E⁷/G♯2 → A (IV of E) is 1012/1's E7/G♯2 → A | E 1020, 1024: equal |
| B · F minor | `LANDMARK M3 ours 15-15 BWV 1010/1 13-13` | **B's first landmark**: our F⁷/A2 → B♭m (iv) is 1010/1's F7/A2 → B♭ | Fm 1015, 1040: equal |
| C · E♭ | `LANDMARK statement ours 2-6 BWV 1010/1 1-9, 82-87`; `LANDMARK M1 ours 7-7 BWV 1010/1 13-13`; `LANDMARK approach ours 18-21 BWV 1010/1 81-81`; `LANDMARK arrival ours 22-23 BWV 1010/1 1-9, 82-87` | bar numbers only | E♭ 1014, 1022: equal |
| D · F♯ minor | `LANDMARK M1 ours 7-7 BWV 1012/1 7-7`; `LANDMARK M2 ours 9-13 BWV 1012/1 12-15`; `LANDMARK M4 ours 16-16 BWV 1007/1 6-6` | M2's row moves from C1's `ours 10-14` to `ours 9-13` (M1 is two bars); + M4, **a 1007/1 row in pitch**: our A⁷/C♯3 → D (♭VI) is 1007/1 6's A7/C♯ → D | F♯m 1009, 1020: equal |

Each list is frame-determined: it reads only the L1 Frame lines and the departures' fixed first bars. Each pair's two
probes print its lines exactly, with 0 HARD. Section 6.5 (ii) counts ANY entry of a piece's list, in pitch or
transposed, so each piece's full list is its in-pitch rows above plus:
- **A · E major:** C1's §7.13 entries, which still stand, since bars 1–11 are C1's. These are 1006/1's late plan in
  1006/1's own key (head → five-bar statement → home pin with the walker below → departure); 1006/1 3–7 and 13–28;
  1009/1 bar 1 (the head class); and 1009/1 35–36 and 1008/1 44–47 (`pin.near: 19`). C2 adds vi then IV
  (`keys.third`'s witnesses, 1012/1 50–61 and 1006/1 57–80) and the V⁶₅ class (1008/1 25, 1011/1 8 and 20, 1012/1 32;
  `passages.yaml`'s `fall: six_five`).
- **B · F minor:** C1's entries. These are 1007/1 1–6's plan; 1006/1 1–7's plan; 1008/1 and 1011/1 (minor → III);
  1010/1 13 (the class, now in pitch too); 1009/1 24–26; and 1009/1 35–36 and 1008/1 44–47. C2 adds iv as the second
  minor key (1008/1 14–15, 1011/1 13–15) and the V⁶₅ class.
- **C · E♭ major:** C1's entries: 1009/1 bar 1, 1007/1 6 and 1012/1 7 (the departure on the third), and 1009/1 24–26.
  C2 adds C's middle, which follows 1010/1's cadences in 1010/1's key: G/B2 → C minor at 14→15 against 1010/1 25→27,
  and E♭/G2 → A♭ at 16→17 against 1010/1 17→19. That is the lessons critic's reading (SYNTHESIS §10), not re-measured
  here and not a table row. C2 also adds vi then IV and the V⁶₅ class.
- **D · F♯ minor:** same pitch, other function (C1's): 1008/1 44–47 and 1007/1 31–36. Transposed: 1007/1 1–4's half-bar
  bass clock and harmonic frame (C1's near-miss, ours 2–5); 1010/1's held fall over a stopped tonic pedal; and 1009/1
  bar 1. C2 adds the minor legs V/iv iv V/♭VI ♭VI V against 1008/1 25–30's function at +4 semitones (lessons critic,
  SYNTHESIS §10), and ♭VI's one witness, 1008/1 26–27 (the door).

**The pre-registered alternates, re-measured** (§7.13's, which share their pair's seed and mode and so draw the same
frame and middle; used only by the COPIED branch below; each is composed once and read once):

| If Bob names COPIED on | Alternate | Draw | Placement | Walks | Bars | Range | In-pitch landmarks (exact CLI lines) |
|---|---|---|---|---|---|---|---|
| A · E major | **F♯ major 1002** | major 4/4 late h1 [M3, M4] | #271 (216 skipped); T F♯2, D C♯3, apex A♯4 | 2,508 | 30 | F♯2–A♯4 | none |
| C · E♭ major | **A♭ major 1012** | major 3/4 early h1 [M3, M4] | #1; T G♯2, D D♯3, apex C5 | 2,376 | 25 | G♯2–C5 | **`LANDMARK M3 ours 14-14 BWV 1008/1 6-6`**: new in C2, F minor's V⁶₅ over E3 is 1008/1 6's C7/E3 → F |
| D · F♯ minor | **G♯ minor 1002** | minor 4/4 early h1 [M3, M4] | #6 (5 skipped); T G♯2, D D♯3, apex B4 | 3,710 | 25 | G♯2–B4 (C1's F♯2 on bar 9 is gone) | none; it engraves only since `f35c20ac7` |
| B · F minor | **none** | — | — | — | — | — | a COPIED naming of an entry on B's list ends C2's read for B |

```
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 30 bars
L1 Frame placed: cello_prelude seed 1002 in F#, T F#2 D C#3 apex A#4; candidate #271 (216 skipped on an empty bar)
L1 Frame keys: I F# bars 1-6 | I F# bars 7-11 | V C# bars 12-18 | vi D#m bars 19-20 | IV B bars 21-22 | I F# bars 23-30
L1 Frame pedals: I bars 2-6 | V bars 23-26 block apex | I bars 27-28
L1 Frame passages: statement bars 2-6 fall over F#2 | home bars 7-11 pin stopped F#3, walker below C#3 B2 A#2 G#2 F#2 | M1 bars 12-13 fall over a free bass | M2 bars 14-18 pin stopped C#4, walker below G#3 F#3 F3 D#3 C#3 | M3 bars 19-20 fall over a free bass | M4 bars 21-22 fall over a free bass | approach bars 23-25 fall over C#3 | arrival bars 27-28 fall over F#2

L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1012 in Ab, T G#2 D D#3 apex C5; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Ab bars 1-6 | V Eb bars 7-13 | vi Fm bars 14-15 | IV Db bars 16-17 | I Ab bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped D#4, walker below A#3 G#3 G3 F3 D#3 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over D#3 | arrival bars 22-23 fall over G#2

L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1002 in G#m, T G#2 D D#3 apex B4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i G#m bars 1-6 | III B bars 7-13 | iv C#m bars 14-15 | bVI E bars 16-17 | i G#m bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over D#3 | arrival bars 22-23 fall over G#2
```

The alternates' departures: F♯ `12 C3-G#3-D#4-F#4 | 19 D3-A#3-F4-G#4 | 21 A#2-F#3-C#4-E4`, A♭ `7 D3-A#3-F4-G#4 |
14 E3-C4-G4-A#4 | 16 C3-G#3-D#4-F#4`, G♯m `7 A#2-F#3-C#4-E4 | 14 C3-G#3-D#4-F#4 | 16 D#3-B3-F#4-A4`. Each alternate's
two probes print its L1 Frame lines, its fixed bars and its LANDMARK lines exactly (the G♯m pair after the fix; its
summit, bar 21, is not in the harness's summit table, so `compare_probes.py` checked 15 of its 16 fixed bars, and
bar 21 was read by eye as the expected emitted form, E♯ and F𝄪 raised).

**The COPIED adjudication, fixed before the read (§7.14's, unchanged).** Chaz counts a naming as COPIED only when Bob's
`copied[]` maps source bars one-to-one onto ours for **4 or more consecutive bars**, as the same notes or as the same
passage plan bar for bar (the HARD gate's own length). A naming with no bar mapping, a mapping shorter than 4 bars, or
*"the outline/layout is borrowed"* is RESEMBLANCE under D-b: it is recorded in the ledger with its bars and is never
a stop. The consequences:
- **A COPIED naming whose source bars are on the piece's list** (any entry, in pitch or transposed): that piece is
  replaced by its alternate, composed once and read once, and the other three reads stand.
- **A COPIED naming off the list** means the copy instruments failed: stop and re-analyse the landmark rule, with no
  redesign.
- **Two or more COPIED namings:** C2 stops and reports.
- **B has no alternate.** A COPIED naming of an entry on B's list ends C2's read for B: B is recorded COPIED, and
  §6.3 (c) fails (*"no read names a COPIED passage"*), so C2 does not land. That includes B's first landmark, M3 15
  against 1010/1 13. That landmark is ONE bar. To count as COPIED, Bob must map four consecutive bars, for instance
  1010/1 13–16 onto our 15–18. Otherwise it is RESEMBLANCE.

**Credited items at risk** (§6.4's C1 ledger: 30 items, and A (g) recorded missing). SYNTHESIS §9 is restated below
for the built stage. K means kept by mechanism: the same notes, re-barred at most. R means at risk as worded.

| Piece | Items | Status | Why |
|---|---|---|---|
| A | (a), (c), (d), (e) | K | bars 1–11 are C1's (P 1.000, D2's coupled method); (c)'s B2 pedal re-barred 23–26 |
| A | (b) | K | 29 = 1, 27 = 2 |
| A | (f) *"It is approached well."* | R | the approach's first bar now copies bar 13 |
| A | (i) *"E pedal -> walk to E -> A# -> B -> walk to B -> B pedal -> E"* | R as worded | the route gains B♯2 C♯3 G♯2 A2 before the B pedal |
| A | (g) | missing in C1, predicted still missing | the close is unchanged: arrival paths I I .467, I V .317, I ii .216 |
| B | (a), (b), (c) | K | P .972; (c)'s C3 pedal re-barred 17–20 |
| B | (d) *"Shared notes stay put and the others move by step, so each change sounds like inner voices shifting under the hand, not a jump."* | **R, measured** | statement → M1 at 7→8: 36 of 40 streams move a rank more than 2 semitones (the (d) guard fails there, §11.2); the V⁶₅ → I pairs hold 40 of 40 |
| B | (e) *"Bars 11-15 are the best passage ... Eb3-Db3-C3-Bb2-Ab2"* | K | the pin and walker are identical, now at 10–14 |
| B | (f); (g) item | K | the summit (20) and the cadence (20→21) are fixed bars |
| B | (g) *"bar 16 returns at bar 18"* | R | only on the approach path V i V (P .110) |
| C | (a), (b), (c), (e), (f), (g) | K | P .971; the pin is identical at 9–13; the B♭2 pedal re-barred 18–21 |
| C | (d) *"the inner notes mostly step (bars 2-3, 5-6, 8-9, 15-16-17)"* | R, measured | 6→7 leaps in 40 of 40 streams; M1 is now 7–8 |
| D | (a), (b), (c), (e), (f), (g), (h) | K | bars 2–5 identical (P .960); the open-A3 pin at 9–13; the summit (21) and the cadence (21→22) fixed |
| D | (d) | R, measured | 6→7 leaps in 34 of 40 streams; bars 2–5 kept |
| D | (i) *"holds a tonic pedal ..., walks down E-D-C#-B-A ..., holds a dominant pedal ... and cadences squarely"* | R as worded | the route gains A♯2 B2 C♯3 D3 between the walker and the pedal |

Two credited sentences are not ledger items but are at risk: B's long line (*"Eb4 in bars 13-15, E4/F4 in bars
16-18"*: the top is now E♭4 at 12 and 15, and at 13–14 on M2's I ii I V I path (P .595; D♭4 and C4 on I ii I ii I),
D♭4 at 16, E4 at 17), and D's lift (*"lifts chromatically to E#4 in bar 15 and
reaches F#4 in bars 16-17"*: now G4 at 16, then F♯4, then E♯4).

**Watch items** (not rows, and not stops; each is read against its bars):
- **D's 1007/1 row and the L1 line.** D is the piece already on the operator's *"very close to plagiarism of bwv1007"*
  line. Its bars 2–5 share 1007/1 1–4's harmonic frame (C1's near-miss, RESEMBLANCE by D's own words), and now M4 16
  sounds 1007/1 6's C♯3 → D in pitch. The two are ten bars apart, so neither is four consecutive mapped bars.
- **C on 1010/1's cadences.** C's statement, M1, approach and arrival are four in-pitch 1010/1 rows. Its middle adds
  1010/1's 25→27 and 17→19 cadences in 1010/1's own key.
- **D's 1012/1 order.** M1 7–8 (E7/G♯2 → A) runs straight into the open-A3 pin 9–13: 1012/1 7 → 12–15, at its pitch,
  now adjacent. The two-bar arrival 7–8 is registered above.
- **A's two pins a fifth apart** (A2 in C1): 14–18 = 7–11 + 7, with bars 14–16 certain and all five on M2's path
  I II I V I (P .595).

**The prediction** (written first, as `output\c2\build\prediction_c2.txt`, which states the same in prose; the
SYNTHESIS §11.1 form, for the stage as built, with S5a in, S5b out, two implied parallels per piece at the lockstep into the pedal,
the major approach copy present and the statement → M1 upper leaps grown):

| Piece | Faults that go | Faults that remain | New faults Bob may name | Verdict |
|---|---|---|---|---|
| **A** · E, 30 bars, the legs | A3's *"no minor-key region"* (C♯m confirmed 19→20); *"almost nowhere to go"* reduced (B, C♯m, A); *"no sequence that travels"* reached at 19–22 if the legs are heard as one (21 = 19 − 4) | **A1** rank 1: bars 1–11 C1's note for note (*"Bars 2, 4 and 6 are identical, and so are bars 3 and 5"*, the E3 drone 7–11). **A2** rank 2: 14–18 = 7–11 + 7. *"no build"* (IV → V a step); A6 E2 → A♯2 at 11→12; A5 the flick; A7 the return; (g) stays missing | 23 = 13 note for note (certain, ten bars apart); the V⁶₅ → I unit three times; the lockstep 22→23; a `bar_shape_repeat` at 22 | **NOT FIT**, P ≈ 0.05 |
| **B** · F minor, 25 bars, one key | B1's *"only touched, never confirmed"* (A♭ root-position at 8→9); *"yanks itself home"* (the bass A♭2 A2 B♭2 C3, 14→17, iv → V); *"the middle drifts"* reduced (A♭ and B♭m confirmed) | the six-four at 10 (now after a root-position A♭); B2 *"rewinding"* (23–24 = 1–2, 21 = 3); B3 *"slight"* (25 bars); B4 the summit a minor third above F4; B5 A♭2 → E♭3 into M2 | M3 = M1 a tone up (15 = 8 + 2); the lockstep 16→17; the upper leaps at 7→8 (36 of 40), against (d); 1010/1 13 at 15 (one bar: RESEMBLANCE unless four are mapped) | **FIT**, P ≈ 0.75 |
| **C** · E♭, 25 bars, the legs | C1's *"no confirmed second key"* (B♭ 7→8, Cm 14→15, A♭ 16→17); C3's *"never confirmed by a cadence"*; *"no sequence"* reached if heard (16 = 14 − 4) | **C2 the lurch** E♭2 → A2 at 6→7, certain and heavier (the upper ranks leap in 40 of 40 streams, (7,8,9) in 9): it may rise to rank 1, which is stop 9 (P ≈ 0.3). *"no build"*, *"no episode"*; the bare B♭–F at 13 (P .595); C4 B♭2 → F3 into M2; C5 the drumming B♭3 9–13; the F4 ceiling under the summit; C6 the return | 18 = 8 note for note (certain); the unit three times; the lockstep 17→18; the middle on 1010/1's cadences in its key | **NOT FIT**, P ≈ 0.25 |
| **D** · F♯ minor, 25 bars, the legs | D4 the doubled leading tone at 7 (now E7/G♯2, no upper G♯); D1's *"Bar 9 is a note-for-note copy of bar 8"*; *"no second key"* (Bm 14→15, D 16→17); *"no sequence"* reached if heard (16 = 14 + 3) | **D1** rank 1: the pin cell 9–13 and A major for 7 of 25 bars (7–13); D2 every note a chord tone (the sevenths are chord tones); the pasted close 22–25; D3's copies (the designed 22 = 2, 24 = 1) | the top at G4 on 16 (apex − 2) then E♯4 at 18, against *"The top line climbs over the whole piece and earns its peak"*; the 1007/1 row at 16; 1012/1's order at its pitch; the lockstep 17→18 (a semitone down); the upper leaps at 6→7 (34 of 40) | **NOT FIT**, P ≈ 0.10 |

- **Expected FIT ≈ 1.15; P(≥ 3 of 4) ≈ 0.03**, taking the four estimates as independent. They are the registrar's
  estimates, moved from SYNTHESIS §11.1's (A .05, B .7, C .3, D .08) for the stage as built:
  - B is up: S5a removed its doubled leading tones, and every rank-1 clause is reached.
  - C is down: S5a made the 6→7 upper leap certain (19 → 40 of 40 streams).
  - D is up a little: D4 and the 9 = 8 copy are gone.
- **The gates.** Checker: 0 errors; 0 warnings expected, with one `bar_shape_repeat` possible at M4's last bar (A 22,
  C 17, D 17, as in 4 of the 14 probes; none in F minor). Anti-copy: 0 HARD, and LANDMARK lines equal to the list.
  **COPIED: 0 predicted**, every naming RESEMBLANCE; P(any COPIED) ≈ 0.1. The likeliest are D (1007/1), then C (1010/1),
  then B (1010/1 13).
- **Credits: 27 to 30 of the 30 re-credited.** The six at-risk rows above are the likeliest losses; A (g) stays missing
  (P ≈ 0.7).
- **The C2+ conditions** (§6.3):
  - The target, *"nothing pulls / no middle"*, is reduced in all four (every middle key confirmed; a sequence in the
    three reads that named it missing) and gone in B. *"No build"* remains in A and C.
  - No credited item is lost by mechanism; six are at risk as worded.
  - The candidates for a new fault ranked above the target are C's lurch (item 7 below, C1's stop 9, if it tops C's read), A's copies and
    D's pin cell (A1 and D1 already outrank the target).

**The landing arithmetic, and the session's decision.** §6.3 (c) lands a stage only if Bob rates at least 3 of 4 FIT.
C2 is predicted to reach 1 (B), perhaps 2 (C), so it is predicted NOT to land. SYNTHESIS §11.4 put the choice to the
operator before the compose: land on the target test as he landed C1, or hold. The session decided it here instead, under the /goal
(goal-2026-09-25, *"Make sensible decisions yourself"*). The session's decision is: ***"C2 lands on master only if
the rule holds, else stays on s/cello-c2 and C3 follows."*** The rule is §6.3's (a)–(d), with its C2+ clause read on
the same four pairs before (§7.16) and after. The predicted outcome is therefore:
- C2 stays on `s/cello-c2`;
- the renders are delivered anyway (`d:\downloads\serenda\`, the new pieces alone, never an A/B);
- C3 opens on the read's plurality top fault: predicted A's mechanical tonic stall (A1), D's pin stasis (D1) or C's
  lurch (SYNTHESIS §11.3's two, plus the lurch S5a made certain).

§6.5's *"the same top fault surviving two landings"* cannot fire, because C2 does not land. A ruling by the operator
to land C2 over the rule, as he landed C1, would be his; this record would then be quoted in that commit unchanged.

**Hard stops for the read** (§7.14's, adapted; stop, record, re-analyse, never tune a knob):
1. **The frame lines.** A registered compose whose `L1 Frame draw`, `placed`, `keys`, `pedals` or `passages` line
   differs from the lines above, verbatim; or whose bars or notes differ (A 30 / 471, B 25 / 295, C 25 / 295,
   D 25 / 391).
2. **The fixed bars.** Any fixed bar other than its notes above (by MIDI); an M2 last-two bar that is neither of its
   registered writings; a summit other than its emitted bar; a departure's `L1 Surface` entry other than above; a
   note outside T–apex; an apex that is not the unique maximum. (The certainties listed above are fixed bars, so they
   fall here.)
3. **The checker.** Any checker error; a compose that exits non-zero (the backstop, or an engraving refusal).
4. **The anti-copy gate.** An anti-copy HARD hit; LANDMARK lines other than the registered ones, or a
   `NO LANDMARK ROWS` line naming anything but `BWV 1006/1`.
5. **COPIED.** A COPIED naming off the piece's list; a second COPIED naming.
6. **Composes.** A second compose of a registered pair (`output\c2\tools\read_compose.sh` refuses a directory that
   exists); a redraw; an alternate composed outside the COPIED branch, or twice.
7. **A stop-9 category (C1's §7.14 numbering; this list's item 7) as any read's TOP fault:** a new figure every bar, one figure for the whole middle, a lurching bass, or a
   frame Bob cannot find. The likeliest route is C's lurch E♭2 → A2 at 6→7 (certain, now with every stream's upper
   ranks leaping) reaching rank 1, P ≈ 0.3; A's E2 → A♯2 at 11→12 is next.
8. **The tree.** The read's tip is not this registration's commit (any code change re-opens the registration); the
   tip is dirty; `common.constants.__file__` is not under the tree; a DB-backed anti-copy run skipped.
9. **The violin.** Any violin byte at the read's tip (the six-piece screen, 24 files).

**What the read compares against this section:**
- each composed trace's five L1 Frame lines, verbatim, and its departures' `L1 Surface` entries;
- every fixed bar, note for note by MIDI, and each M2 last-two bar against its two writings;
- the summit, as emitted;
- the range;
- the bars and notes;
- `Faults: 0 error(s)`;
- the CLI's LANDMARK lines, exactly.

The credits, the faults and the verdicts are read against the prediction above, and every miss is recorded, never
relabelled.

```yaml
# cello_prelude_passage.md S11.3: the C2 registration, before any note of a pair exists (s/cello-c2 f35c20ac7).
# `cli` = the exact LANDMARK lines tools/analysis/anticopy_cli.py must print (hard stop 4); every report also prints
# `NO LANDMARK ROWS: BWV 1006/1`. `fixed` = the exact fixed bars (the summit included); their notes are the blocks
# above and tests/fixtures/passage/cello_prelude.yaml `registered.bars` (equal).
schema_version: 1
registered:
  - {pair: A, key: E, seed: 1002, draw: major 4/4 late h1, middle: [M3, M4], bars: 30, notes: 471,
     placement: {candidate: 181, skipped: 147, T: E2, D: B2, apex: G#4}, walks: 2508, range: [E2, G#4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 29, 30], summit: 26,
     departures: '12 A#2-F#3-C#4-E4 | 19 C3-G#3-D#4-F#4 | 21 G#2-E3-B3-D4',
     cli: ['LANDMARK home ours 7-11 BWV 1012/1 22-29', 'LANDMARK M4 ours 21-21 BWV 1012/1 7-7'],
     alternate: {key: 'F#', seed: 1002}}
  - {pair: B, key: Fm, seed: 1006, draw: minor 3/4 early h2, middle: [M3], bars: 25, notes: 295,
     placement: {candidate: 6, skipped: 5, T: F2, D: C3, apex: G#4}, walks: 3710, range: [F2, G#4],
     fixed: [1, 2, 3, 8, 9, 10, 11, 12, 15, 16, 17, 20, 21, 23, 24, 25], summit: 20,
     departures: '8 G2-D#3-A#3-C#4 | 15 A2-F3-C4-D#4',
     cli: ['LANDMARK M3 ours 15-15 BWV 1010/1 13-13'],
     alternate: none}
  - {pair: C, key: Eb, seed: 1012, draw: major 3/4 early h1, middle: [M3, M4], bars: 25, notes: 295,
     placement: {candidate: 1, skipped: 0, T: D#2, D: A#2, apex: G4}, walks: 2376, range: [D#2, G4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 24, 25], summit: 21,
     departures: '7 A2-F3-C4-D#4 | 14 B2-G3-D4-F4 | 16 G2-D#3-A#3-C#4',
     cli: ['LANDMARK statement ours 2-6 BWV 1010/1 1-9, 82-87', 'LANDMARK M1 ours 7-7 BWV 1010/1 13-13',
           'LANDMARK approach ours 18-21 BWV 1010/1 81-81', 'LANDMARK arrival ours 22-23 BWV 1010/1 1-9, 82-87'],
     alternate: {key: Ab, seed: 1012}}
  - {pair: D, key: 'F#m', seed: 1002, draw: minor 4/4 early h1, middle: [M3, M4], bars: 25, notes: 391,
     placement: {candidate: 1, skipped: 0, T: 'F#2', D: 'C#3', apex: A4}, walks: 3710, range: ['F#2', A4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 24, 25], summit: 21,
     departures: '7 G#2-E3-B3-D4 | 14 A#2-F#3-C#4-E4 | 16 C#3-A3-E4-G4',
     cli: ['LANDMARK M1 ours 7-7 BWV 1012/1 7-7', 'LANDMARK M2 ours 9-13 BWV 1012/1 12-15',
           'LANDMARK M4 ours 16-16 BWV 1007/1 6-6'],
     alternate: {key: 'G#m', seed: 1002}}
alternates:
  - {key: 'F#', seed: 1002, replaces: A, bars: 30, placement: {candidate: 271, skipped: 216, T: 'F#2', D: 'C#3',
     apex: 'A#4'}, walks: 2508, range: ['F#2', 'A#4'], cli: []}
  - {key: Ab, seed: 1012, replaces: C, bars: 25, placement: {candidate: 1, skipped: 0, T: 'G#2', D: 'D#3', apex: C5},
     walks: 2376, range: ['G#2', C5], cli: ['LANDMARK M3 ours 14-14 BWV 1008/1 6-6']}
  - {key: 'G#m', seed: 1002, replaces: D, bars: 25, placement: {candidate: 6, skipped: 5, T: 'G#2', D: 'D#3',
     apex: B4}, walks: 3710, range: ['G#2', B4], cli: []}
```

---

### 11.4 The C2 read (2026-09-25)

**Verdict: C2 does NOT land. Bob rated 1 of 4 FIT, and all 31 release items are credited:** the 30 of the C1 ledger,
and A (g), which was missing in C1. E♭ major is FIT; E major, F minor and F♯ minor are NOT FIT.
- Landing condition (c) fails on quality. Its C2+ clause fails as well:
  - the target is gone in one piece;
  - six C1 credited sentences are lost;
  - new faults rank above the target in two.
- No hard stop fired, and no read names a COPIED passage, so no alternate was composed.
- Under the session's decision (§11.3), C2 stays on `s/cello-c2`, the renders are delivered anyway, and C3 follows.
- **Chaz's call for C3 is §6.1's row "Mechanical, bars copied"**: rank 1 in E and E♭, and named in all four reads.
- The prediction is left as registered (§11.3). Where the outcome differs, it is recorded here and never relabelled.

In this section A–D are the registered pairs (A = E 1002, B = F minor 1006, C = E♭ 1012, D = F♯ minor 1002), never
Bob's letters.

**What ran.** `output\c2\tools\read_compose.sh` ran on `s/cello-c2` at `349538489`, the registration commit
`2ba0fbcc4`'s successor. That successor is a correction of this section's text plus the violin `frame.yaml`'s
`rulings:` header: two quoted rulings, with no record value, no code and no cello data. The script composed each
registered pair exactly once, into a directory that did not exist before, from a clean tree, then ran the anti-copy
CLI on `canonical.db`:

| Pair | Metre | Bars | Notes | Checker | Anti-copy (HARD; LANDMARK lines) |
|---|---|---|---|---|---|
| A · E major 1002 | 4/4 | 30 | 471 | 0 errors, 0 warnings | 0; `home ours 7-11 BWV 1012/1 22-29`, `M4 ours 21-21 BWV 1012/1 7-7` |
| B · F minor 1006 | 3/4 | 25 | 295 | 0 errors, 0 warnings | 0; `M3 ours 15-15 BWV 1010/1 13-13` |
| C · E♭ major 1012 | 3/4 | 25 | 295 | 0 errors, 0 warnings | 0; the four 1010/1 lines (statement 2–6, M1 7, approach 18–21, arrival 22–23) |
| D · F♯ minor 1002 | 4/4 | 25 | 391 | 0 errors, 0 warnings | 0; `M1 ours 7-7 BWV 1012/1 7-7`, `M2 ours 9-13 BWV 1012/1 12-15`, `M4 ours 16-16 BWV 1007/1 6-6` |

- **The registration check: 0 mismatches.** `output\c2\read\compare_c2.py` parses every registered value from this
  document's §11.3 text and makes 251 checks. It found 0 mismatches and 0 document inconsistencies, and it needed no
  correction.
  - Parsed and matched: the L1 Frame lines, the departures' `L1 Surface` entries, every fixed bar by MIDI (69), M2's
    last two bars (8, each on a registered writing and on the path its trace's harmony took), the summits as emitted,
    the bars and notes, the range with the apex the unique maximum, the `Faults:` lines, and the LANDMARK lines.
  - It also checks every fixed-bar certainty:
    - the 11 V⁶₅ → I confirmations;
    - the units;
    - the copies;
    - the four locksteps;
    - the 19 bass seams;
    - the −19 and +17 leaps;
    - the top lines through the middle.
  - It parses §11.3 at `2ba0fbcc4` too. All 11 registered blocks are identical, so the successor moved no registered
    value.
  - It can fail: `mutate_c2.py` doctored copies of the composes, and 13 of 13 mutations were refused on their named
    checks.
- Every compose and every anti-copy run exited 0, so the backstop was silent. Each report prints `NO LANDMARK ROWS:
  BWV 1006/1` and `0 HARD, 0 flagged`. `tempo_bpm: 59` is in every `.brief`.
- Range: E E2–G♯4, F minor F2–A♭4, E♭ E♭2–G4, F♯ minor F♯2–A4. No note is below T, and each apex sounds once.
- The varying bars:
  - M2 took `I II I V I` in E and F minor, and `I II I II I` in E♭ and F♯ minor.
  - The arrivals took I I (E, E♭) and i V (F minor, F♯ minor).
  - F minor's approach took V V i. Its bar 18 repeats bar 17.
- The notes hold 23 bars that repeat an earlier bar (`copies_c2.txt`): E 7, F minor 5, E♭ 7, F♯ minor 4.

**Bob's four blind reads.** One reader per piece, by the §7.11 protocol: `workflow/bob.md` and one `piece_X.note`,
each byte-identical to its compose. The key (`output\c2\read\bob_key_PRIVATE.txt`) is shuffled from the registration's
order: piece_A = D, piece_B = A, piece_C = B, piece_D = C.

| Pair | His letter | Bars | Verdict | His one sentence |
|---|---|---|---|---|
| A · E major | B | 30 | NOT FIT | *"Nice, solid E-major cello arpeggios, but it goes round the same two chords for ages and only starts going anywhere a few bars before it ends."* |
| B · F minor | C | 25 | NOT FIT | *"A tidy, sombre little study: it sighs its way down, rocks in place for a while, flicks up to its peak, then plays its opening again and stops."* |
| C · E♭ major | D | 25 | **FIT** | *"A tidy little arpeggio prelude that changes chords politely, sticks on a few bars, and ends by replaying its own opening."* |
| D · F♯ minor | A | 25 | NOT FIT | *"A tidy, pleasant broken-chord prelude that knows where it is going, but plays the same pattern all the way there and slips a gear just before the climax."* |

**His top three faults per pair**, in his ranking and words, mapped to §11.3's prediction and §6.1's rows:

| Pair | # | Bars | Bob's words | Predicted | §6.1 row |
|---|---|---|---|---|---|
| A | 1 | 2–6, 27–28 (and 29) | *"A two-bar treadmill."* … *"bars 2, 4 and 6 are identical, and so are bars 3 and 5. Bar 2 then comes back unchanged at bars 27 and 28"* | A1, rank 1 | Mechanical |
| A | 2 | 7–11, 14–18 | *"One texture for ten bars, and the second five bars are the first five moved up a fifth, note for note."* | A2, rank 2 | Mechanical (+ pin stasis) |
| A | 3 | 22–23 | *"IV to V is played by sliding the whole chord shape up a tone"* … *"parallel octaves (A2/A3 to B2/B3) and parallel fifths (A2/E3 to B2/F#3)"* | new fault: the lockstep 22→23 | — (§11.2's lockstep; S5b refused) |
| B | 1 | 10–14 | *"Five bars of treading water."* … *"A fifth of the piece goes nowhere, and it goes there by relaxing, at the point where a prelude should be building."* | **not predicted** | Stasis in the pin bars |
| B | 2 | 21–24 | *"The close is assembled from spare parts."* | B2 | Mechanical |
| B | 3 | 3–9, 15–22 | *"One chord per bar, broken the same way 14 times"* | not predicted for B | "No melody on top" / devices |
| C | 1 | 3–4, 19–20, 22–23 | *"Whole bars repeated literally, note for note, with the bar next to them."* | C6 in part; 3 = 4, 5 = 2 and 19 = 20 not in C's row | Mechanical |
| C | 2 | 22–25 | *"The close is second-hand."* | C6 | Mechanical |
| C | 3 | 2–8, 14–23 | *"Mechanical surface. 17 of 25 bars use one 12-note mould"* | not predicted for C | "No melody on top" / devices |
| D | 1 | 17–18 | *"the whole D-major chord slides down a semitone onto C# as one block: a gear slip at the piece's hinge."* | new fault: the lockstep 17→18, predicted; its rank 1 was not | — (§11.2's lockstep) |
| D | 2 | 2–8, 14–20, 22–23 | *"One stencil."* | D2 | "No melody on top" / devices |
| D | 3 | 9–13 | *"Five bars prolong A major with one four-note cell played four times a bar"* … *"so the relative major is prolonged but never confirmed, and the middle of the piece idles."* | D1 (predicted rank 1); *"never confirmed"* not predicted | Stasis in the pin bars (+ nothing pulls) |

- Exact copies lead A and C. They are named in all four reads: A1; B2 and B4; C1 and C2; D4.
- The pin's stasis leads B and is named in all four: A2, B1, C6, D3.
- The lockstep into the dominant pedal leads D and is A3.
- *"Every note a chord tone"*, one template, is in all four (A7, B3, C3, D2). It was predicted for D only.

**The rest of his faults, against the prediction:**
- **Predicted and seen:**
  - A5 (the V region; A6's E2 → A♯2, *"a bass leap of an augmented fourth"*);
  - A6 (*"The climax is only one step up."*, A5 predicted);
  - B5's 16→17 (the lockstep seam, heard as *"an augmented second in the line the ear follows"*);
  - C5 (the F4 ceiling);
  - C6 (the drumming B♭3);
  - D4 (the pasted close);
  - D7's 6–7 (the upper leaps at 6→7).
- **Not predicted:**
  - A4, the bare fifths at 11 and 18 (C1's A4, carried by the unchanged pins);
  - A7;
  - B4 (*"Bar 18 repeats bar 17 exactly"*, the approach path V V i);
  - B5's 5→6;
  - B6 (*"sounds like a flourish, not an arrival"*);
  - C4 (*"leaves out the leading note D in both octaves"*: C1's predicted fault 8, named for the first time);
  - D5 (the dominant pedal on C♯3);
  - D6 (the string crossings: C1's predicted fault 6, named for the first time);
  - D7's 15–16;
  - D8 (*"The leading note E#4 near the top of the cadence falls to C#4"*).
- **Predicted and NOT seen:**
  - **C's lurch.** It was predicted certain and heavier, possibly rank 1: stop 7's likeliest route (P ≈ 0.3). He
    credits it instead: *"A rising augmented fourth to A2 (bar 7), which is bold but carried by its resolution up to
    Bb2 (bar 8)."* and *"Bar 7 is the first real event."*
  - The major approach copies, A 23 = 13 and C 18 = 8, both certain.
  - B's six-four at 10, B4's height and B5 as a fault.
  - The unit three times. He credits it: *"three applied dominants"* … *"Each one resolves properly"*.
  - The 1007/1 row at D 16 and 1012/1's order.
  - D's G4 at 16 before E♯4. He credits the climb: *"G4 at 16, A4 at 21"*.
  - The bare B♭–F at C 13. Its path was not taken.

**The target, "nothing pulls / no middle", before (§7.16) and after:**

| Pair | Before | After | Outcome |
|---|---|---|---|
| A | A3: *"The harmony has almost nowhere to go."* | *"Bars 12-26: a sound tonal plan, clearly paced"*; *"Bars 19-26: the top voice has a real arch."*; against, A5 (rank 5): *"never confirmed by a root-position cadence."* … *"The new key is announced, never settled."*; *"There is no minor-mode passage"* | reduced; rank 3 → 5 |
| B | B1: *"The move to Ab major is only touched, never confirmed."* | *"The relative major, Ab, is reached in bar 9 through Eb7/G (bar 8) and held through bar 14."*; *"The key plan is sound and you can hear it"*; then B1 at the pin: *"A fifth of the piece goes nowhere"* | key clauses gone; the stasis is rank 1 at the unchanged pin |
| C | C1: *"There is no middle."* | *"Bars 14-17 are the best four bars."* … *"There is real harmonic pull here (high confidence)."* | **gone**; FIT |
| D | D5–D6: *"no sequence, no second key and no working-out"* | *"Bars 14-17 are a real small sequence"*; *"The key scheme is i - III - iv - VI - V - i"*; against, D3: *"never confirmed"*; *"A major (7-13), reached through E7/G#, never by a root-position V-I"* | reduced |

- The confirmation holds in the notes: V⁶₅ over the leading tone → I on its root, 11 of 11.
- E and F♯ minor refuse it, and they name the first inversion. Every middle key enters on its dominant's third (G8,
  G12), so no middle key in any pair has a root-position V. He is right on the notes.
- New faults rank above the target in A (A3, the lockstep 22→23) and D (D1, the lockstep 17→18). In B, the rank-1
  fault is the pin whether it is read as the target relocated or as a new fault.

**The credits.** Chaz re-matched each of the 30 C1-ledger items (§6.4) and A (g) to Bob's C2 words, under C1's
preconditions:
- a credit exists only in his text;
- a counter-fault is recorded beside it and does not cancel it;
- (g) needs the dominant pedal, the peak over it and a real cadence;
- (i) needs the bass on beats 1 and 3 and the bass as a line of its own.

Every quotation is in `output\c2\read\adjudication.md` §3.

| Item | A · E major | B · F minor | C · E♭ major | D · F♯ minor |
|---|---|---|---|---|
| (a) key over a tonic pedal | kept | kept | kept (C4, the run without D, beside it) | kept |
| (b) the opening comes back | re-credited: *"It comes back at bar 29 as a frame"* | kept (descriptive) | kept: *"a neat mirror of the opening fall"* | kept: *"make a sensible frame"* |
| (c) bass on a fixed beat, fixed register | kept | kept | re-credited: *"one 12-note mould (bass, then x y z \| x y z y \| x z y z)"* | kept |
| (d) one shape held, re-voiced | re-credited: *"The figure keeps the same shape whatever the chord"* | re-credited: *"the harmony just changes underneath the same shape"* | re-credited: *"all resolved correctly by step"* | kept |
| (e) a fixed voice against a walker | kept | re-credited: *"Figure B (10-14) rocks across the strings around the held note Ab3"* | kept (9–13): *"Bars 9-13 give true contrast."* | kept (9–13) |
| (f) summit by a run | kept: *"a proper dominant approach"*; *"the surge is the piece's best-prepared moment"* | kept: *"The peak is saved and it arrives."* | kept | kept (21) |
| (g) dominant pedal, peak, real cadence | **NEWLY credited**: *"The structural cadence is at 26-27: the dominant held from bar 23 resolves, with the bass falling B2 to E2, onto a root-position tonic."*, and *"a cadential 6/4"* | kept, and *"a proper cadential 6/4 (17-20)"* | kept, and *"V, I6/4 twice, then V"* | kept (18–22) |
| (h) an open string against the walker | — | — | — | kept: *"Bars 9-13 use the open A string as a ringing pedal."* |
| (i) bass as its own line, beats 1 and 3 | re-credited: *"It is a good, directed bass, the best-written line in the piece."* | — | — | kept: *"This is the best-composed line in the piece (high confidence)."* |
| **Credited** | **8 of 8** | **7 of 7** | **7 of 7** | **9 of 9** |

**31 of 31.** Predicted: 27 to 30 of the 30, with A (g) still missing (P ≈ 0.7).
- **A (g) is credited: a prediction miss in the favourable direction.**
  - A correlate, not a traced cause: C2's arrival drew I I (27–28), where C1's took ii (*"Bar 25 adds a plagal
    colour over the E pedal"*).
  - He names the I⁶₄ at 24.
- **The at-risk rows all stay credited:**
  - A (f): *"It is approached well."* became *"a proper dominant approach"*.
  - A (i) and D (i): the new routes are themselves credited. *"Bars 18-20: the bass rises chromatically"*; *"climbs
    chromatically A#2-B2-C#3-D3 through B minor and D major"*.
  - B (d), C (d) and D (d): re-credited or kept.
- The two non-ledger sentences at risk: B's long line is kept (*"Eb4 (12-15), E4 (17-18), F4 (19), then Ab4 (20)"*),
  and D's lift is credited by new words (*"The top strand climbs over the whole piece"*).
- **L5, item (i):**
  - not refuted, with the scope as in C1: a line across bars;
  - nearest yet: D, *"The implied strands are clearly separated, with the bass on the strong beats and three upper
    strands that never merge into one"*;
  - against it: *"The figure never states a line."*;
  - *"Heard as 2 melodies"* is in no read. E credits a melody over the legs, 19–26 only: *"It is the only stretch
    where a melody comes out of the figuration"*.

**Six C1 credited sentences are lost** (§6.3's *"no credited sentence lost"* fails):

| Pair · item | C1 | C2, at the same bars |
|---|---|---|
| B (e) | *"Bars 11-15 are the best passage."* | the same notes (now 10–14; §11.3 "K") are B's TOP fault: *"Five bars of treading water."* |
| B (d) | *"Shared notes stay put and the others move by step … not a jump."* | *"Here they freeze in bars 12-14 and 17-18"*, and the augmented seconds at 16→17 and 5→6. The predicted cause, the 7→8 leaps, did not occur in this stream (each rank ≤ 2 semitones) |
| B (g) | *"bar 16 returns at bar 18 (dominant - tonic six-four - dominant)"* | approach path V V i (registered at risk, P .110): *"Bar 18 repeats bar 17 exactly"* |
| A (b) | *"… bar 24 is bar 2, so the listener hears the piece come home."* | the arrival 27–28 = 2 is inside A1 |
| A (f) | *"The return is earned."* | *"the piece ends by repeating its opening rather than having earned a close."* |
| A (d) | *"Chords connect smoothly … (for example 2->3: G#->F#, E->D#)."* | the same motion as A1's evidence: *"The only movement in 2-6 is a neighbour-note rocking (G#-F#, E-D#) over a bass that does not move."* |

**L7, re-read as §6.1 requires before V1.1's C1 law.** The arrival's re-sounding of the statement's bars is faulted
in all four reads and credited in none. The head's return with the final rise is credited as the frame in three: A,
C and D.

**The COPIED adjudication** (§7.14, fixed before the read). **0 COPIED namings.** Unlike C1, every read fills
`copied[]`, and every entry is labelled a resemblance by Bob:

| Pair | Named | Ours / source bars | His words | On the list? | Adjudication |
|---|---|---|---|---|---|
| A | BWV 1009/1 | 1–2 / *"about 1-3"* | *"family resemblance only, not a copy"* | yes, transposed (head class) | RESEMBLANCE: < 4 bars |
| A | BWV 1007/1 | 2–6 / 1–4 | *"different chords (I-V-I-V-I here, I-IV-V-I there) and a different figure"* | no | RESEMBLANCE: not one-to-one; plan denied |
| B | BWV 846, BWV 1007/1 | 3–7 / 1–4 | *"The notes, the figure and the bar-by-bar chord plan all differ"* | yes, transposed (1007/1 1–6's plan) | RESEMBLANCE |
| C | BWV 1009/1 | 1–2 (and 24–25) / 1–2 | *"Family resemblance only, NOT a copy."* | yes, transposed (head class) | RESEMBLANCE: < 4 bars |
| C | BWV 846 | 2–23 / *"no bar-for-bar correspondence"* | *"Method only, NOT a copy"* | no | RESEMBLANCE: no mapping |
| D | **BWV 1007/1** | **2–5 / 1–4 (four bars, one-to-one)** | *"Family resemblance, not a copy. Both use the stock tonic-pedal opening plan (I - IV6/4 - dominant over the pedal - I, bass on beats 1 and 3), but the notes, figure, key and mode are all different, and ours departs from the plan at bar 6."* | **yes, transposed** (C1's near-miss) | **RESEMBLANCE** (below) |
| D | BWV 846 | 2–8 / 1–7 | *"The chords, pattern and destination all differ"* | no | RESEMBLANCE |

- B's read stands. Its one landmark, M3 15 against 1010/1 13, is not named: he calls bar 15 *"the best moment"*.
- C's naming is not COPIED, so the A♭ major 1012 alternate is not composed.
- **D's entry is the nearest approach in any cello read, and it is RESEMBLANCE.**
  - It is the first `copied[]` entry to map four bars one-to-one on a listed entry, and he affirms a shared plan bar
    for bar.
  - §7.14 filters Bob's COPIED namings. It never promotes one he labels a resemblance. Asked the D-b question, he
    answered *"Family resemblance, not a copy."*
  - *"the stock … plan"* is the rule's own *"outline/layout is borrowed"*.
  - He denies the notes and the figure in the same sentence. The HARD gate, which needs contour AND roots, passes the
    passage by design.
  - It is ledger L1's watch item, and the operator is told (§9.2). Whether the G♯ minor alternate would draw the same
    statement path is not measured.

**The landing rule (§6.3), as measured.**
- **(a)** The violin screen: `output\c2\screens\regfix.log`, 24 of 24 files, 0 bytes, against master `f25217ab5`. It
  ran on `2ba0fbcc4` plus exactly the two tracked files `349538489` commits. The committed tip itself was not
  re-screened. That is the orchestrator's check at any landing.
- **(b) Holds.**
- **(c) FAILS:**
  - **1 of 4 FIT**, where at least 3 are required;
  - no read's TOP fault is a stop-9 category, and no read names a COPIED passage;
  - the C2+ clause fails independently: the target is gone in C only, six credited sentences are lost, and new faults
    rank above the target in A and D, with B's rank 1 the pin.
- **(d) Holds, with this record:** "1 of 4 FIT", "31 of 31", every prediction miss below.

**The instrument's variance, measured on identical notes** (the session's note, for the operator). F minor's pin
passage is note-identical in C1 and C2 (§11.3 "K": the same pin, walker and path, re-barred 11–15 → 10–14). C1's
blind reader called it *"Bars 11-15 are the best passage"*; C2's blind reader, on the same notes, ranks it first among
the faults: *"Five bars of treading water."* One blind read per piece is the §7.11 protocol, and the landing rule
counts its verdicts; the FIT count held at 1 of 4 while the FIT piece changed (F minor → E♭). The rule is kept as
registered, and no piece is re-read: re-reading after a verdict is the re-draw the protocol forbids. Whether the gate
should read each piece more than once is a change to register before a read, and it is the operator's to rule.

**Hard stops (§11.3's read list).** None fired.

| Stop | Result |
|---|---|
| 1 frame lines, bars, notes | Held (`compare_c2.txt`) |
| 2 fixed bars, M2, summit, departures, range | Held: 69 fixed bars, 8 M2 bars, 11 departures, T..apex |
| 3 checker, exits | Held: 0 errors; every exit 0 |
| 4 anti-copy | Held: 0 HARD; LANDMARK lines exact |
| 5 COPIED | Held: 0 COPIED namings |
| 6 composes | Held: one per pair; no alternate; no redraw |
| 7 a stop-9 category as a TOP fault | Held: each checked below |
| 8 the tree | Held. The tip `349538489` is the registration's text-only correction: no `.py`, test or cello data changed; §11.3's 11 registered blocks are identical at both commits; the tree is clean; `common.constants` resolves under it; anti-copy ran on `canonical.db` |
| 9 the violin | Held on the last screen (landing (a)) |

**Stop 7, the TOP fault only**, each checked against its strongest case:
- **A:** *"A two-bar treadmill."* It is repeats, none of the four categories. He finds the frame: *"the frame works"*.
- **B:** *"Five bars of treading water."*
  - Strongest case: one figure for the whole middle.
  - Rejected: the middle is 8–16, and he names two figures in it, *"Figure A (3-9, 15-22)"* and *"Figure B
    (10-14)"*. His `key` field places every region.
- **C:** *"Whole bars repeated literally"*. It is repeats, and the read is FIT.
- **D:** *"slides down a semitone onto C# as one block: a gear slip"*.
  - Strongest case: a lurching bass.
  - Rejected: the bass moves one semitone, D3 → C♯3, and the fault is the parallel motion of every rank. The
    category's lineage is a bass leap. He finds the frame: *"make a sensible frame"*.

**The prediction against the outcome.**
- **Hits:**
  - every gate;
  - COPIED 0, with D the likeliest;
  - A and D NOT FIT;
  - A1 and A2 at ranks 1 and 2;
  - B's key clauses gone;
  - D's sequence and second key credited;
  - the locksteps named in A and D;
  - no ledger item lost.
- **Misses:**
  - **B was predicted FIT (P ≈ 0.75) and is NOT FIT.**
  - **C was predicted NOT FIT and is FIT.** The count, 1, matches the expected 1.15. The piece is the wrong one.
  - A (g) is credited.
  - Four credited sentences registered K or unregistered are lost: B (e), A (b), A (f), A (d).
  - B (d)'s loss has another cause than the predicted one.
  - D's lift is credited.
  - The target is not gone in B.
  - The confirmation is refused in A and D.
  - A's *"no minor-key region"* stays (*"There is no minor-mode passage"*).
  - No sequence is named in A or C.
  - C's lurch is not a fault.
  - D1 is rank 3, not 1.
  - The approach copies are not named.
  - The chord-tone template is named in all four, not D alone.
  - Eleven faults were not predicted at all (A4, A7, B1, B3, B4, B6, C3, C4, D5, D6, D8), and five only in part
    (A5, B5, C1, D3, D7).

**Chaz's next-stage call.**
- **The plurality top fault is "Mechanical, bars copied"**: rank 1 in A and C.

  | Row | Rank-1 fault in | Also named in |
  |---|---|---|
  | Mechanical, bars copied | **A, C** | B2, B4, D4 (4 of 4; mean rank 2.0) |
  | Stasis in the pin bars | B | A2, C6, D3 (4 of 4; mean rank 3.0) |
  | The lockstep into the pedal (§11.2) | D | A3 |
  | Every note a chord tone; one template | — | A7, B3, C3, D2 |

- **Its two named causes, at Bob's bars.** Every copy he names is exact (21 of 21, `copies_c2.txt`):
  - **The arrival re-sounds the statement's bars:** A 27, 28; B 21, 22; C 22, 23; D 22, 23. That is 8 bars, in all
    four reads.
    - The arrival row in `frame.yaml` `sections` is the statement's kind, `passage: fall, bass: tonic`.
    - `lengths.arrival: 2` is `door: provisional`.
    - `solo_line_passage_ranks.fall_voicing` gives a passage's first bar the close voicing, `(bass,) + found[0]`, and
      every later bar the least-motion voicing (`refit.fall: least_motion`). So an arrival opening on I over T writes
      the statement's first bar.
  - **A held fall re-sounds a bar in its own run:** the statement's A 4, 5, 6; C 4, 5; D 5; the approach's B 18 and
    C 20. That is 8 bars, in three reads. `fall_voicing` is a pure function of the chord and the bar before, so a root
    path that repeats a root repeats the bar.
  - **The head's return** (A 29; B 23–24; C 24; D 24) is designed (Q4, L7), and is credited as the frame in A, C and
    D. **Keep it.**
- **Its candidates are §6.1's row:** the violin V1.1 laws C1 (*"the close copies nothing but the return"*) and RET
  (held-run returns), stated as cello records, and §7.17's measured R (`least_motion_fresh`).
- **Before any C3 build:**
  1. Audit V1.1b's laws (paused V1.1; never on a branch), and §7.17's R measurement.
  2. Resolve one named conflict. R keeps Bach's adjacent repeats legal (13 of 20, 3 pieces), and Bob names three
     adjacent repeats (C 3 = 4, 19 = 20; B 17 = 18). His sentence is the spec.
  3. Guard C, the FIT piece: its 9–13, its 14–17 and its frame.
  4. Guard every sentence credited in §3 of the adjudication.
- **The rejected targets, and the harm of each:**
  - **The pin's stasis.** It is aimed at B's top fault only. It puts (e) at measured risk in all four and (h) in D.
    §7.17's P: *"D (e) false by construction; fails 9 of 102 placements as specified"*. It leaves A's and C's rank-1
    copies.
  - **The lockstep.** It re-opens S5b, measured and refused (apex − 1 spent in minor 40 of 40; the (d) guard failed at
    the seams; it caused the major approach copy), and it fixes one rank-1 fault.
- **Told to the operator:**
  - A copies stage leaves B's rank 1 (the pin) and D's rank 1 (the lockstep), and A's eleven-bar tonic stall. On the
    reads' own words it reaches at most 2 of 4, so it is predicted not to land.
  - The NOT FIT pieces carry three different rank-1 faults, and the chord-tone template is in all four. One fault
    per stage needs at least two more stages after C3 before 3 of 4 is in reach, against §6.5's budget.

Evidence (`output\c2\read\`):
- `compose\` (the four pairs' outputs, `exits.txt`, `tip_sha.txt`, `tip_status.txt`, `anticopy_*.txt`);
- `compare_c2.py` → `compare_c2.txt`;
- `mutate_c2.py` → `mutate_c2.txt`;
- `copies_c2.py` → `copies_c2.txt`;
- `bob\piece_A.note` … `piece_D.note` and `bob_key_PRIVATE.txt`;
- `adjudication.md` (Chaz, with Bob's four reads quoted);
- the prediction, `output\c2\build\prediction_c2.txt`, written first;
- the violin screen, `output\c2\screens\regfix.log`.

## 12. C3 -- the copies: the walk's holds per pedal, and the fresh entry (2026-09-25)

**Status: built through its third commit on `s/cello-c2`, measured (§12.2) and REGISTERED (§12.3, commit 4); no
registered pair is composed.** The one compose per pair comes next, then the checker, the anti-copy gate, the blind Bob
reads with the COPIED question, and Chaz (§6.2). The prediction is about 0.9 of 4 FIT, so C3 is not expected to land
and stays on `s/cello-c2` as C2 did.

### 12.1 The study and the design

**The target** is the C2 read's *"Mechanical, bars copied"* (§11.4): the 18 incidental exact copies at Bob's bars, 16
of them named -- the arrival re-sounding the statement (A 27, 28; B 21, 22; C 22, 23; D 22, 23), a lone walk hold (B 18;
C 4 and 20), returns inside the statement (A 4, 5, 6; C 5; D 5), and the major approach re-sounding M1's landing bar
(A 23, C 18, unnamed).

**The study** (`output\c3\study\`): `V1_copies_code.md` traces every copy class to the code that writes it (a hold in
the walk re-sounds a fall bar, because a fall holds ONE figure; `least_motion` enters every passage on the close
voicing, so the arrival re-sounds the statement's first bar); `V2_bach_repeats.md` reads Bach's repeats n/n with bars --
W1 an adjacent literal repeat only in the echo-pair pieces (0 in the 219 bars of 1007/1, 1008/1, 1009/1, 1011/1 bars
1-26), W2 a chord held into the next bar takes another figure 12 of 12, W3 one literal return inside a held run, over
the home dominant (1009/1 57 = 55), W5 returns re-voiced by a strand walking across the pedal, W6 the arrival after a
home-dominant pedal of three bars or more re-sounds the statement in 0 of 5.

**Two designs, three critics, one judge** (`output\c3\design\`): E1 (`E1_constraint\`) -- `hold: never` in the walk and
a fresh entry on the fall's first bar; E2 (`E2_line\`) -- a planned line through each fall (`lines.rise`/`fall`) and a
per-root walk cut. The critics (`critique_chaz.md`, `critique_lessons.md`, `critique_preserve.md`) found each design's
fatal: E1's `never` fails the repo's walk-variety law at 6 of 36 gate placements (97-98 distinct walks of 200); E2's
line is witnessed bar by bar by no two pieces and its only door is the `line.*` class the operator's R3 dropped; and
E1's carry order enters the arrival on the approach's tonic six-four over T, re-bassed (1.62-1.73 bars a piece). **The
judge's synthesis** (`SYNTHESIS.md`) builds E1's surface with two corrections -- the entry nearest the CLOSE voicing,
and "heard" tested on the three upper strands over ANY bass -- and E2's legal walk cut (P11) re-keyed on each pedal's
own root: `pedal_holds`. Refused, element by element: SYNTHESIS §14.

**What it is predicted to do** (SYNTHESIS §0, §6, §12, conditioned on each C2 read's walk): 10 of the 18 copies go
with certainty -- all 8 arrival copies and 2 of the 3 lone holds (B 18, C 20) -- and about 7.9 remain (A 4, 5, 6 and
23; C 4 = 3, the V V hold `never_on_root` keeps, C 5 = 2, C 18; D 5 = 2); no new copy class; the statement bars stay
note-identical to the reads with P ≥ .956. About 0.9 of 4 FIT; P(3 or more of 4) ≈ .01.

**What the goal requires that C3 does not address** (SYNTHESIS §13): the statement returns (A's treadmill is certain;
the one measured route, a directed register plan, sits inside R3's dropped class, so its scope for the cello is the
operator's question), the approach = M1 copies, B's pin stasis, the lockstep into the pedal (A3, D1), the chord-tone
stencil in all four reads, and *"no melody on top"*.

### 12.2 As built (commits 1-3 of SYNTHESIS §10)

| Commit | What |
|---|---|
| 1 `79b5cfa38` | the walk's `unheld` roots and `pedal_holds` (§5.4 G13), inert: both slices state V1's `once` on every pedal |
| 2 `71648e2dd` | the fresh-entry machinery (§5.4 G14), inert: `FALL_REFITS`, the strand test, the rank state; the cello still `least_motion` |
| 3 | the cello's values, the census's copy laws with their must-rejects, the expectation file restated to the measured numbers, these docs |

**The records** (the cello's; the violin states V1's, `violin_prelude.md` §11.16):
- `frame.yaml` `pedal_holds: {statement: never_on_root, dominant: never, close: never}` (MANDATORY, one rule per
  `pedals` record): witnesses BWV 1007/1, 1008/1, 1009/1, 1011/1 bars 1-26 (W1, W2), and `door: sentence, ruled:
  goal-2026-09-24, clause: "while the harmony changes under it"` for the derived part (lessons §2). Over the dominant
  and in the close no hold enters a guarded fall bar; over the statement's tonic pedal no hold of the tonic enters (a
  held V still may: C 4 = 3, registered). A fall over a free bass names no pedal and keeps V1's guard.
- `passages.yaml` `refit.fall: least_motion_fresh_entry`: witnesses BWV 1007/1 41-42, 1008/1 46-48, 1009/1 61-68, 1012/1
  74-89 (W6), beside the kept sentence door (`re-voiced bar by bar`, which still carries least motion on every later
  bar, Chaz fix 2). A fall passage's first bar takes the close voicing unless an earlier fall bar sounded its three
  upper strands over any bass; then, among the voicings whose strands no earlier fall bar sounded, the one nearest the
  close voicing (the same ties); over the home dominant the close voicing (the waiver). On the frame's rows it bites
  the arrival only.

**The code** (SYNTHESIS §4): `BarRule.unheld`, `bar_rules(unheld=)`, `draw_walk(unheld=)` and `FrameWalkView.unheld`
required (no default anywhere); `step` refuses a hold on an unheld root (0 statements); `solo_line_frame_keys.walk_guards`
the one definition of `(guarded, unheld)` the placement search and the placed plan read, each rule mapped explicitly;
the loader holds `pedal_holds` to the `pedals` names and to `PEDAL_HOLDS`; `bar_rules` refuses an unheld bar outside
`guarded` and one a static pedal's forced `HOLD` enters (Chaz minor). `solo_line_passage_ranks.FALL_REFITS`, whether a
re-fit remembers the strands sounded, is the one predicate the surface and the loader read (Chaz fix 3);
`fall_voicing(heard=)` holds strands, refuses (L030) naming the passage, the chord and the bass when none is unheard;
the rank state is `(local, heard)`, `_barred` bars the heard strands on a passage's first bar off the home dominant (no
L028 tag, Chaz fix 6). No new trace line: `L1 Surface` prints one voicing per bar as before. **The census's copy laws**
(`tests\solo_line_passage_fixtures.py`, declared per genre by the expectation file's `census_laws`; the cello declares
all three, the violin none): `fresh_entry` -- no fall passage's first bar off the home dominant sounds strands an
earlier fall bar sounded; `close` -- from the cadence bar to the return no fall bar re-sounds an earlier fall bar,
exactly or over another bass (V1.1b's C1 in its strand form); `pedal_holds` -- no guarded bar is entered by a hold its
pedal's COMMITTED rule refuses. Each ships its must-reject on a non-registered placement (E major 3/4 early 1 M3+M4):
the tip's records break `fresh_entry` and `close` (the arrival = the statement), E1's carry order (the arrival on an
approach bar's strands over T) breaks `close`, and the walk on `once` breaks `pedal_holds`.

**Restated, none weakened:** the cello's expectation file to the measured numbers (the gate's 36 placements, 28,656
walks = realisations, C2's 103,128; the registered paths; each registered arrival's first bar, the only fixed bar
whose notes moved, the bar sets unchanged; the `lands` fixture, 588 of 1,708 walks), and `solo_line_seam_test`'s check
of the committed values (the cello's `refit.fall` is the fresh entry now, the violin's `least_motion`).

**Measured on the built tree** (SYNTHESIS §11, every number in `output\c3\build\measurements.md`; no registered pair
composed -- the exact walk census, E1's exact and read-conditioned enumerations, and content streams 1-40 with the
compose stream excluded):

| M | Measure | Result |
|---|---|---|
| M2 | walks A / B / C / D; statement, approach, arrival paths | 700 / 1,100 / 588 / 1,100; 25/22/21/22, 7/9/7/9, 2/3/2/3 -- E2's P11 exactly |
| M2 | the walk-variety law over the 36 gate placements | minimum 121 distinct of 200, none ≤ 100: byte-identical to E2's run |
| M2 | the conditioned section paths on the reads | identical to the lessons critic's `cond_E2.txt` |
| M3 | the cello 24-tonic census with the middle axis | 204 placed, 12 refused, 54 on #1, 12,510 skipped, placement lines = the tip's; walks = realisations = 171,372; the copy laws on every realisation, 0 hits, 0 L030; 1,217 sampled lines, 0 errors, 0 warnings (the tip 102) |
| M4 | incidental exact copies per line (tip) | A 2.85 (4.88), B 2.10 (4.00), C 2.62 (4.72), D 1.95 (3.92); the arrival 0 in all four (1.73-1.82) |
| M4 | arrival bars exact / re-bassed (of 80 per placement) | 0 / 0 in all four |
| M4 | paired with the P11 walk + `least_motion` | only arrival bars move, 80 of 80 per placement; notes moved 3.8-4.7%; the (d) guard holds at 40 of 40 changed arrival pairs |
| M4 | leaps over an octave per arrival (largest) | 11 / 7 / 7 / 11 (26); the tip's surface 3-4 (19) |
| M4 | block motion at the arrival | A .50, B .12, C .40, D .07 |
| M4 | `check_piece` on the 160 lines | no faults |
| M5 | per piece, every walk weighted | copies A 2.577, B 2.009, C 2.328, D 2.009; guard 1.168 / 2.563 / 2.154 / 2.563; apex − 1 B and D .127; parallels 2.00; the arrival's top T+24 and the summit's leading tone stepping up into it, 1.000 in all four |
| M5 | conditioned on each read | GONE: A 27, 28; B 18, 21, 22; C 20, 22, 23; D 22, 23. STAY: A 4, 5, 6, 23 (1.0); C 18 (1.0), 5 = 2 (.996), 4 = 3 (.987); D 5 = 2 (.956). NEW (existing classes): B 19 = 17 (.268), 6 = 4 and 7 = 3 (.030); C .004 each; D 20 = 18 (.068), 6 = 2 (.044), 5 = 4 (.032), 4 = 2 (.012). Guard 1.000 / 3.030 / 2.013 / 3.052; B apex − 1 at 19 .186. Likeliest pieces: A only 27-28 change (P .808), D only 22-23 (P .891) |
| M5 | the arrival's first bar, certain | A 27 E2 · B2 G♯3 E4; B 21 F2 · C3 A♭3 F4; C 22 E♭2 · B♭2 G3 E♭4; D 22 F♯2 · C♯3 A3 F♯4 |
| M6 | P(the statement opens `I IV V I`), the L1 watch | A .037, B .143, C .093, D .143 (tip .043 / .143 / .073 / .143) |
| M7 | M008 by the repo counter | +35 statements over twelve modules, every module ≤ 80 (the largest `solo_line_walk` 78), every function ≤ 30; lawcheck exit 0 |
| M8 | the violin | 24 of 24 files 0 differ against master at every commit; the 24-tonic census 72 / 64 / 402 / 3,012,450 / 3,380,520, line for line; the vacuity probe (`pedal_holds.dominant: never`) moves 12 of 24 files |
| M9 | every must-reject and must-accept of SYNTHESIS §10 | as required (the gates of commits 1-3) |
| M10 | twelve non-registered probes, tip -> built | every compose exit 0 and 0 errors; warnings 2 -> 0; copies 65 -> 35; parallels 24 -> 24; anti-copy HARD 0 -> 0; landmark lines identical |

**Against the synthesis's predictions** (§6, §7): every §6 number is met (the walks, the paths, the conditioned copies
and their P, the guard, B's .186, the arrival bars); §7's streams too but C's copies per line, 2.62 against ≈ 2.4, and
the L1 plan in A, .037, below the tip's .043 where §7 put it between the tip's and E1's.

**Departures from the spec** (each small; none a redesign):
1. `solo_line_frame_keys` is 59 statements, not ≤ 56: `walk_guards` and its explicit rule map `_refused` (4 + 3) and the
   four rule constants. `solo_line_passage_ranks` 33, not 32 (the `Strands` alias).
2. `walk_guards(spans, passages, pedal_holds)`, not `(spans, pedal_holds)`: the pedal's own pitch is the passage's
   pinned bass, which the spans do not carry; a pedal fall over a free bass refuses.
3. `FrameWalkView.unheld` names only bars that refuse some root (each value non-empty), so a bar has one
   representation; `FrameRules.__post_init__` also holds every pedal a section names to a rule, the check that
   typed rules built past the loader (the census's doctored `replace`) meet, with its own must-reject
   (`tests/solo_line_frame_rules_test.py::check_typed_rules_silent_on_a_sounding_pedal_refuse`, each genre).
4. **The violin's `pedal_holds` door cites `goal-2026-09-25`** (the build's rule: a new door cites this stage's
   delegation), not SYNTHESIS §3.1's `goal-2026-09-23`; its note says it restates V1's guard. The cello's interim
   record at commit 1 was the same. The cello's record at commit 3 keeps the synthesis's `door: sentence, ruled:
   goal-2026-09-24`: a sentence door's clause must be verbatim in its ruling, and only goal-2026-09-24 quotes the
   texture sentence.
5. The copy laws are the test harness's (`census_under`, `copy_laws`), declared through a new expectation table,
   `census_laws`, and a new must-reject kind of the same name; E1's carry order, never built, is refused through a
   doctored voicing on a fixed walk.
6. The gate draws no registered pair's compose stream before the registration: `tests/solo_line_passage_test.py` is
   not run (it runs after commit 4), the passage census's sampled lines skip the four registered gate indices, and the
   reach test runs as `output\c3\build\tools\reach_unregistered.py` (its own check, those four lines and the three
   alternates' skipped). The census tool keeps back the alternates' compose streams too, so it samples 1,217 lines,
   not 1,220.

**What followed:** commit 4, the registration and prediction (§12.3), before the one compose per pair (SYNTHESIS §10,
§12: the per-pair tables of §6, the prediction, the landmark lists with M6's probabilities, §8-§9's risks). After it,
`tests/solo_line_passage_test.py`, which builds the registered pairs on their compose streams, joins the gate.

### 12.3 Registration and prediction (before any compose)

This section was written on `s/cello-c2` at `a537c8cce`: C3's three build commits and their review fix (§12.2). It was
written **before any note of a registered pair exists under C3**. Nothing composed E 1002, F minor 1006, E♭ 1012 or F♯
minor 1002: no `tools/compose.py` run and no compose stream on the built tree. Their placements were read through the
engine only on content streams other than the compose stream (`engine_line`, which calls `build_spans` and
`draw_walk`): `output\c3\build\tools\expect_cello.py` on streams 1-200 for the expectation file's registered bars,
and the streams 1-40 of §12.2's measurements (the registration check's D1, correcting this sentence's first text).
**The disclosures, each checked against `output\c3\`:**
- **A♭ major 1012 was composed as a probe during C2**, as §11.3 records: among D2's design probes, and among S5's and
  S5a's non-registered probes, the last on C2's built tree.
  - **Nothing has composed it since.** No `.note` of it exists under `output\c3\`. The C3 build kept its compose
    stream back: its census tool, `reach_unregistered.py` and its probe lists all leave it out.
  - Its compose stream, and F♯ major 1002's and G♯ minor 1002's, was drawn in memory, counts only (errors and
    warnings), by the C3 study's and designers' 24-tonic censuses on their own trees. These are `study\census\`
    (`cello_base.txt`, `cello_R.txt`, `cello_R3.txt`), `design\E1_constraint\census\`, `design\E2_line\census\` and
    `design\critique_preserve\census\`: the alternates' `lines 6` rows.
  - None of those censuses ran on the built tree, and no note of any alternate was written or read.
  - Its C3 surface is therefore unknown, and its one READ stays blind (§7.14).
- **The registered pairs.** E2's designer ran `tests/solo_line_passage_test.py` once on E2's variant tree
  (`design\E2_line\design.md` §5.9), and the test builds the four pairs' compose streams in memory.
  - No file was written.
  - One failure message showed C's bar 22 beginning `D#2 D#4`: the bass T and the arrival's top T+24, which are certain
    in every outcome and fixed below.
  - The study's and designers' censuses kept the four pairs' compose streams back (their `lines 5` rows), and so did
    the C3 build (§12.2, departure 6).
- **After this commit `tests/solo_line_passage_test.py` joins the gate.** It computes the four compose streams in
  memory, asserts laws and writes nothing. This registration read none of them. So did two runs of the post-commit
  gate (`output\c3\build\gate\c4post\`; the build log discloses both): `tests/solo_line_passage_reach_test.py` and
  the passage census's four registered sampled-line ids [3, 10, 22, 24], each building the four pairs' compose
  streams through `engine_line` and writing nothing; neither draws an alternate (registration check D3).

It is §11.3's method, run on C3's tree. The evidence is in `output\c3\build\registration\`: `register.py` →
`registration.txt`, `registration.json`, `draw_lines.txt`; `check_expect.py` → `check_expect.txt`; `seams.py` →
`seams.txt`; `probes.sh` → `probes\`; `compare_probes.py` → `compare_probes.txt`. What ran:

1. **The draw lines.** `draw_line(drawn_frame(...))` for seeds 1000–1199 in each mode, written to a file first. Each
   pair's seed and its probes were then read from that text alone.
2. **The L1 Frame lines, as a compose prints them.** The resolved brief and the compose's scoring went through the
   Form's `body_bars` and `plan_spine`, which writes the draw and placement lines and draws nothing. The harness's
   `place` was asserted to print the same lines.
3. **The census.** The exact walk census (`forward`, `section_paths`) and `surface_census`, which holds the surface
   laws and C3's three copy laws (`fresh_entry`, `close`, `pedal_holds`) on every realisation, the twin a fifth lower.
4. **The FIXED bars, exactly.** The surface census's own dynamic programme ran over walk state × colour × rank state,
   with C3's rank state `(local, heard)` from `START`, each bar written by the built `bar_surface`. A bar is FIXED when
   it has exactly one writing. Nothing was sampled. `check_expect.py` then held the result, by MIDI, to the expectation
   file's `registered.bars` (content streams 1–200) and to C2's registration.
5. **The landmark lists, derived.** The committed `landmark_hits` ran on `plan_spine`'s lines plus an `L1 Surface`
   line of each departure's first bar: the one voicing every realisation writes there. Since C3 a rank state also
   carries the strands heard, which vary; the voicing is its first half.
6. **The landmark lists, TAKEN from probes.** For each pair and each alternate, the next two seeds of the same key that
   draw the same frame (metre, timing, head and middle) were composed ONCE each, with `read_compose.sh`'s own command:
   14 NON-registered probes. The anti-copy CLI ran on each (`SERENDA_CORPUS`, `canonical.db`). `compare_probes.py`
   then held each probe to the derived values: its five L1 Frame lines with the seed aside, its departures' `L1
   Surface` entries, every fixed bar note for note by MIDI (the summit as emitted), its `Faults:` line, and its
   LANDMARK lines, exactly.

**Verdict: every item is registered, and the probes confirm it (14 of 14, 0 differences; `check_expect.txt`, 0
differences).** Landmarks are frame-determined: the two probes of every pair and every alternate print the same
LANDMARK lines. Four things were found, each predicted by §12.2:
- **The frame is C2's.** Every pair's and alternate's five L1 Frame lines, departures and LANDMARK lines are §11.3's,
  verbatim. So are the fixed-bar SETS, the bars and the notes.
- **One fixed bar per piece moved:** the arrival's first, by the fresh entry. That is A 27, B 21, C 22 and D 22 (and
  in the alternates F♯ 27, A♭ 22, G♯m 22).
- **The walk is smaller:** 700 / 1,100 / 588 / 1,100 walks (C2: 2,508 / 3,710 / 2,376 / 3,710). The paths are 25/22/21/22
  in the statement, 7/9/7/9 in the approach and 2/3/2/3 in the arrival (§12.2 M2).
- **The checker is quieter:** 0 warnings on all 14 probes. In C2, 4 of the 14 probes carried one `bar_shape_repeat`.

**Pre-registration.** Each pair's seed is the lowest ≥ 1000 whose draw line has its whole C2 combination, read from
the draw lines alone. The next two such seeds are its probes. The alternates' probes are found the same way. They are
C2's seeds: the draw does not read the walk.

| Pair | Combination | Seeds drawing it | Probes | Alternate's probes |
|---|---|---|---|---|
| A · E | major 4/4 late 1 M3+M4 | **1002**, 1020, 1024, 1027, 1036 | E 1020, 1024 | F♯ 1020, 1024 |
| B · F minor | minor 3/4 early 2 M3 | **1006**, 1015, 1040, 1060, 1064 | Fm 1015, 1040 | — |
| C · E♭ | major 3/4 early 1 M3+M4 | **1012**, 1014, 1022, 1026, 1032 | E♭ 1014, 1022 | A♭ 1014, 1022 |
| D · F♯ minor | minor 4/4 early 1 M3+M4 | **1002**, 1009, 1020, 1024, 1025 | F♯m 1009, 1020 | G♯m 1009, 1020 |

**The four pairs, registered:**

| | A · E major 1002 | B · F minor 1006 | C · E♭ major 1012 | D · F♯ minor 1002 |
|---|---|---|---|---|
| Frame draw | 4/4, late, head 1, middle **[M3, M4]** (the legs) | 3/4, early, head 2, middle **[M3]** (one key) | 3/4, early, head 1, middle **[M3, M4]** | 4/4, early, head 1, middle **[M3, M4]** |
| Bars / notes | 30 / 471 | 25 / 295 | 25 / 295 | 25 / 391 |
| Placement | #181 (147 skipped); T E2, D B2, apex G♯4 | #6 (5 skipped); T F2, D C3, apex A♭4 | #1; T E♭2, D B♭2, apex G4 | #1; T F♯2, D C♯3, apex A4 |
| Walks = realisations | **700** (C2 2,508) | **1,100** (3,710) | **588** (2,376) | **1,100** (3,710) |
| Key regions | I E 1–6 · I E 7–11 · V B 12–18 · vi C♯m 19–20 · IV A 21–22 · I E 23–30 | i Fm 1–7 · III A♭ 8–14 · iv B♭m 15–16 · i Fm 17–25 | I E♭ 1–6 · V B♭ 7–13 · vi Cm 14–15 · IV A♭ 16–17 · I E♭ 18–25 | i F♯m 1–6 · III A 7–13 · iv Bm 14–15 · ♭VI D 16–17 · i F♯m 18–25 |
| Pins | home stopped E3, walker B2 A2 G♯2 F♯2 E2; M2 stopped B3, walker F♯3 E3 D♯3 C♯3 B2 | M2 stopped A♭3, walker E♭3 D♭3 C3 B♭2 A♭2 | M2 stopped B♭3, walker F3 E♭3 D3 C3 B♭2 | M2 **open A3**, walker E3 D3 C♯3 B2 A2 |
| Root paths | statement 25, home 1 (I II I V I), M1 / M3 / M4 V I, M2 2 (I II I II I, I II I V I), approach 7, arrival 2 (I II, I V) | statement 22, M1 / M3 V I, M2 2, approach 9, arrival 3 (I II, I IV, I V) | statement 21, M1 / M3 / M4 V I, M2 2, approach 7, arrival 2 (I II, I V) | statement 22, M1 / M3 / M4 V I, M2 2, approach 9, arrival 3 (I II, I IV, I V) |
| Range | E2–G♯4 (T–apex) | F2–A♭4 | E♭2–G4 | F♯2–A4 |
| Fixed bars | 1, 2, 7–16, 19–23, 26 (summit), 27, 29, 30 | 1, 2, 3, 8–12, 15, 16, 17, 20 (summit), 21, 23, 24, 25 | 1, 2, 7–11, 14–18, 21 (summit), 22, 24, 25 | 1, 2, 7–11, 14–18, 21 (summit), 22, 24, 25 |
| Varying bars (distinct writings) | 3 (4), 4 (4), 5 (7), 6 (7), 17 (2), 18 (2), 24 (3), 25 (5), 28 (2) | 4 (4), 5 (6), 6 (6), 7 (7), 13 (2), 14 (2), 18 (4), 19 (5), 22 (3) | 3 (4), 4 (4), 5 (5), 6 (7), 12 (2), 13 (2), 19 (3), 20 (5), 23 (2) | 3 (4), 4 (6), 5 (6), 6 (7), 12 (2), 13 (2), 19 (4), 20 (5), 23 (3) |

The approach's paths, as the walk's tokens: in major `V I II`, `V I IV`, `V I V`, `V I VI`, `V II I`, `V II V`, `V III
I`; in minor `V I II`, `V I IV`, `V I V`, `V I VI`, `V II I`, `V II V`, `V IV I`, `V IV V`, `V VI V`. No note sounds
below T in any pair. Colour is inert: realisations = walks.

**The L1 Frame lines each compose must print, verbatim** (derived by `plan_spine`, never by a compose; §11.3's, unchanged):

```
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 30 bars
L1 Frame placed: cello_prelude seed 1002 in E, T E2 D B2 apex G#4; candidate #181 (147 skipped on an empty bar)
L1 Frame keys: I E bars 1-6 | I E bars 7-11 | V B bars 12-18 | vi C#m bars 19-20 | IV A bars 21-22 | I E bars 23-30
L1 Frame pedals: I bars 2-6 | V bars 23-26 block apex | I bars 27-28
L1 Frame passages: statement bars 2-6 fall over E2 | home bars 7-11 pin stopped E3, walker below B2 A2 G#2 F#2 E2 | M1 bars 12-13 fall over a free bass | M2 bars 14-18 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | M3 bars 19-20 fall over a free bass | M4 bars 21-22 fall over a free bass | approach bars 23-25 fall over B2 | arrival bars 27-28 fall over E2

L1 Frame draw: cello_prelude seed 1006 minor, 3/4, timing early, head 2; head 2 | statement 5 | M1 2 | M2 5 | M3 2 | approach 3 | summit 1 | arrival 2 | return 2 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1006 in Fm, T F2 D C3 apex G#4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i Fm bars 1-7 | III Ab bars 8-14 | iv Bbm bars 15-16 | i Fm bars 17-25
L1 Frame pedals: I bars 3-7 | V bars 17-20 block apex | I bars 21-22
L1 Frame passages: statement bars 3-7 fall over F2 | M1 bars 8-9 fall over a free bass | M2 bars 10-14 pin stopped G#3, walker below D#3 C#3 C3 A#2 G#2 | M3 bars 15-16 fall over a free bass | approach bars 17-19 fall over C3 | arrival bars 21-22 fall over F2

L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1012 in Eb, T D#2 D A#2 apex G4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Eb bars 1-6 | V Bb bars 7-13 | vi Cm bars 14-15 | IV Ab bars 16-17 | I Eb bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over D#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped A#3, walker below F3 D#3 D3 C3 A#2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over A#2 | arrival bars 22-23 fall over D#2

L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1002 in F#m, T F#2 D C#3 apex A4; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: i F#m bars 1-6 | III A bars 7-13 | iv Bm bars 14-15 | bVI D bars 16-17 | i F#m bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over F#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin open A3, walker below E3 D3 C#3 B2 A2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over C#3 | arrival bars 22-23 fall over F#2
```

The departures' `L1 Surface` entries are the same on every realisation, and are §11.3's. Each is the V⁶₅ over the
leading tone, and each decides that departure's landmark:
- A `12 A#2-F#3-C#4-E4 | 19 C3-G#3-D#4-F#4 | 21 G#2-E3-B3-D4`
- B `8 G2-D#3-A#3-C#4 | 15 A2-F3-C4-D#4`
- C `7 A2-F3-C4-D#4 | 14 B2-G3-D4-F4 | 16 G2-D#3-A#3-C#4`
- D `7 G#2-E3-B3-D4 | 14 A#2-F#3-C#4-E4 | 16 C#3-A3-E4-G4`

**Every bar the placement fixes** (the exact census: every realisation writes it alike). Pitches are the house's one
sharp spelling of MIDI (`midi_name`, one name per MIDI number; `registration.json` holds the numbers), with the beats run
together. The summit is shown AS EMITTED (in minor the speller raises its 6th and 7th). The expectation file's
`registered.bars` equal these bars, the summit aside. M2's last two bars and the arrival's second bar have one writing
per root path, and every writing is listed. **(C3)** marks the one fixed bar whose notes differ from §11.3's:

- **A · E major 1002:**

  ```
   1 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
   2 E2 G#3 E3 B2 G#3 E3 B2 E3 E2 E3 B2 E3 G#3 B2 E3 B2
   7 B2 E3 G#3 E3 G#3 E3 B2 E3 B2 E3 G#3 E3 G#3 E3 B2 E3
   8 A2 E3 F#3 E3 F#3 E3 A2 E3 A2 E3 F#3 E3 F#3 E3 A2 E3
   9 G#2 E3 B3 E3 B3 E3 G#2 E3 G#2 E3 B3 E3 B3 E3 G#2 E3
  10 F#2 E3 B3 E3 B3 E3 F#2 E3 F#2 E3 B3 E3 B3 E3 F#2 E3
  11 E2 E3 B3 E3 B3 E3 E2 E3 E2 E3 B3 E3 B3 E3 E2 E3
  12 A#2 E4 C#4 F#3 E4 C#4 F#3 C#4 A#2 C#4 F#3 C#4 E4 F#3 C#4 F#3
  13 B2 D#4 B3 F#3 D#4 B3 F#3 B3 B2 B3 F#3 B3 D#4 F#3 B3 F#3
  14 F#3 B3 D#4 B3 D#4 B3 F#3 B3 F#3 B3 D#4 B3 D#4 B3 F#3 B3
  15 E3 B3 C#4 B3 C#4 B3 E3 B3 E3 B3 C#4 B3 C#4 B3 E3 B3
  16 D#3 B3 F#4 B3 F#4 B3 D#3 B3 D#3 B3 F#4 B3 F#4 B3 D#3 B3
  17 C#3 B3 E4 B3 E4 B3 C#3 B3 C#3 B3 E4 B3 E4 B3 C#3 B3    (M2 I II I II I)
  17 C#3 B3 F#4 B3 F#4 B3 C#3 B3 C#3 B3 F#4 B3 F#4 B3 C#3 B3    (M2 I II I V I)
  18 B2 B3 D#4 B3 D#4 B3 B2 B3 B2 B3 D#4 B3 D#4 B3 B2 B3    (I II I II I)
  18 B2 B3 F#4 B3 F#4 B3 B2 B3 B2 B3 F#4 B3 F#4 B3 B2 B3    (I II I V I)
  19 C3 F#4 D#4 G#3 F#4 D#4 G#3 D#4 C3 D#4 G#3 D#4 F#4 G#3 D#4 G#3
  20 C#3 E4 C#4 G#3 E4 C#4 G#3 C#4 C#3 C#4 G#3 C#4 E4 G#3 C#4 G#3
  21 G#2 D4 B3 E3 D4 B3 E3 B3 G#2 B3 E3 B3 D4 E3 B3 E3
  22 A2 C#4 A3 E3 C#4 A3 E3 A3 A2 A3 E3 A3 C#4 E3 A3 E3
  23 B2 D#4 B3 F#3 D#4 B3 F#3 B3 B2 B3 F#3 B3 D#4 F#3 B3 F#3
  26 B2 C#3 D#3 E3 F#3 G#3 A3 B3 C#4 D#4 E4 F#4 G#4 F#4 D#4 B3    (summit)
  27 E2 E4 G#3 B2 E4 G#3 B2 G#3 E2 G#3 B2 G#3 E4 B2 G#3 B2    (C3: the fresh entry, E2 . B2 G#3 E4)
  28 E2 F#4 A3 C#3 F#4 A3 C#3 A3 E2 A3 C#3 A3 F#4 C#3 A3 C#3    (arrival I II)
  28 E2 D#4 F#3 B2 D#4 F#3 B2 F#3 E2 F#3 B2 F#3 D#4 B2 F#3 B2    (arrival I V)
  29 E4 C#4 B3 G#3 B3 A3 G#3 F#3 E3 C#3 B2 G#2 B2 A2 G#2 F#2
  30 E2 G#2 B2 E3 G#3 B3 E4
  ```

- **B · F minor 1006:**

  ```
   1 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
   2 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
   3 F2 G#3 F3 C3 G#3 F3 C3 F3 G#3 C3 F3 C3
   8 G2 C#4 A#3 D#3 C#4 A#3 D#3 A#3 C#4 D#3 A#3 D#3
   9 G#2 C4 G#3 D#3 C4 G#3 D#3 G#3 C4 D#3 G#3 D#3
  10 D#3 G#3 C4 G#3 C4 G#3 D#3 G#3 D#3 G#3 C4 G#3
  11 C#3 G#3 A#3 G#3 A#3 G#3 C#3 G#3 C#3 G#3 A#3 G#3
  12 C3 G#3 D#4 G#3 D#4 G#3 C3 G#3 C3 G#3 D#4 G#3
  13 A#2 G#3 C#4 G#3 C#4 G#3 A#2 G#3 A#2 G#3 C#4 G#3    (M2 I II I II I)
  13 A#2 G#3 D#4 G#3 D#4 G#3 A#2 G#3 A#2 G#3 D#4 G#3    (M2 I II I V I)
  14 G#2 G#3 C4 G#3 C4 G#3 G#2 G#3 G#2 G#3 C4 G#3    (I II I II I)
  14 G#2 G#3 D#4 G#3 D#4 G#3 G#2 G#3 G#2 G#3 D#4 G#3    (I II I V I)
  15 A2 D#4 C4 F3 D#4 C4 F3 C4 D#4 F3 C4 F3
  16 A#2 C#4 A#3 F3 C#4 A#3 F3 A#3 C#4 F3 A#3 F3
  17 C3 E4 C4 G3 E4 C4 G3 C4 E4 G3 C4 G3
  20 C3 G#3 A#3 C4 D4 E4 F4 G4 G#4 G4 E4 C4    (summit, emitted; written C3 G#3 A#3 C4 C#4 D#4 F4 G4 G#4 G4 E4 C4)
  21 F2 F4 G#3 C3 F4 G#3 C3 G#3 F4 C3 G#3 C3    (C3: the fresh entry, F2 . C3 G#3 F4)
  22 F2 E4 G3 C3 E4 G3 C3 G3 E4 C3 G3 C3    (arrival I V)
  22 F2 F4 A#3 C#3 F4 A#3 C#3 A#3 F4 C#3 A#3 C#3    (arrival I IV)
  22 F2 G4 A#3 C#3 G4 A#3 C#3 A#3 G4 C#3 A#3 C#3    (arrival I II)
  23 F4 C#4 C4 F4 C4 A#3 G#3 C4 G#3 G3 F3 G#3
  24 F3 C#3 C3 F3 C3 A#2 G#2 C3 G#2 C3 A#2 G2
  25 F2 G#2 C3 F3 G#3 C4 F4
  ```

- **C · E♭ major 1012:**

  ```
   1 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
   2 D#2 G3 D#3 A#2 G3 D#3 A#2 D#3 G3 A#2 D#3 A#2
   7 A2 D#4 C4 F3 D#4 C4 F3 C4 D#4 F3 C4 F3
   8 A#2 D4 A#3 F3 D4 A#3 F3 A#3 D4 F3 A#3 F3
   9 F3 A#3 D4 A#3 D4 A#3 F3 A#3 F3 A#3 D4 A#3
  10 D#3 A#3 C4 A#3 C4 A#3 D#3 A#3 D#3 A#3 C4 A#3
  11 D3 A#3 F4 A#3 F4 A#3 D3 A#3 D3 A#3 F4 A#3
  12 C3 A#3 D#4 A#3 D#4 A#3 C3 A#3 C3 A#3 D#4 A#3    (M2 I II I II I)
  12 C3 A#3 F4 A#3 F4 A#3 C3 A#3 C3 A#3 F4 A#3    (M2 I II I V I)
  13 A#2 A#3 D4 A#3 D4 A#3 A#2 A#3 A#2 A#3 D4 A#3    (I II I II I)
  13 A#2 A#3 F4 A#3 F4 A#3 A#2 A#3 A#2 A#3 F4 A#3    (I II I V I)
  14 B2 F4 D4 G3 F4 D4 G3 D4 F4 G3 D4 G3
  15 C3 D#4 C4 G3 D#4 C4 G3 C4 D#4 G3 C4 G3
  16 G2 C#4 A#3 D#3 C#4 A#3 D#3 A#3 C#4 D#3 A#3 D#3
  17 G#2 C4 G#3 D#3 C4 G#3 D#3 G#3 C4 D#3 G#3 D#3
  18 A#2 D4 A#3 F3 D4 A#3 F3 A#3 D4 F3 A#3 F3
  21 A#2 G3 G#3 A#3 C4 D4 D#4 F4 G4 F4 D4 A#3    (summit)
  22 D#2 D#4 G3 A#2 D#4 G3 A#2 G3 D#4 A#2 G3 A#2    (C3: the fresh entry, D#2 . A#2 G3 D#4)
  23 D#2 F4 G#3 C3 F4 G#3 C3 G#3 F4 C3 G#3 C3    (arrival I II)
  23 D#2 D4 F3 A#2 D4 F3 A#2 F3 D4 A#2 F3 A#2    (arrival I V)
  24 D#4 C4 A#3 G#3 G3 F3 D#3 C3 A#2 G#2 G2 F2
  25 D#2 G2 A#2 D#3 G3 A#3 D#4
  ```

- **D · F♯ minor 1002:**

  ```
   1 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
   2 F#2 A3 F#3 C#3 A3 F#3 C#3 F#3 F#2 F#3 C#3 F#3 A3 C#3 F#3 C#3
   7 G#2 D4 B3 E3 D4 B3 E3 B3 G#2 B3 E3 B3 D4 E3 B3 E3
   8 A2 C#4 A3 E3 C#4 A3 E3 A3 A2 A3 E3 A3 C#4 E3 A3 E3
   9 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3 E3 A3 C#4 A3
  10 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3 D3 A3 B3 A3
  11 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3 C#3 A3 E4 A3
  12 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3 B2 A3 D4 A3    (M2 I II I II I)
  12 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3 B2 A3 E4 A3    (M2 I II I V I)
  13 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3 A2 A3 C#4 A3    (I II I II I)
  13 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3 A2 A3 E4 A3    (I II I V I)
  14 A#2 E4 C#4 F#3 E4 C#4 F#3 C#4 A#2 C#4 F#3 C#4 E4 F#3 C#4 F#3
  15 B2 D4 B3 F#3 D4 B3 F#3 B3 B2 B3 F#3 B3 D4 F#3 B3 F#3
  16 C#3 G4 E4 A3 G4 E4 A3 E4 C#3 E4 A3 E4 G4 A3 E4 A3
  17 D3 F#4 D4 A3 F#4 D4 A3 D4 D3 D4 A3 D4 F#4 A3 D4 A3
  18 C#3 F4 C#4 G#3 F4 C#4 G#3 C#4 C#3 C#4 G#3 C#4 F4 G#3 C#4 G#3
  21 C#3 D#3 F3 F#3 G#3 A3 B3 C#4 D#4 F4 F#4 G#4 A4 G#4 F4 C#4    (summit, emitted; written C#3 D3 E3 F#3 G#3 A3 B3 C#4 D4 E4 F#4 G#4 A4 G#4 F4 C#4)
  22 F#2 F#4 A3 C#3 F#4 A3 C#3 A3 F#2 A3 C#3 A3 F#4 C#3 A3 C#3    (C3: the fresh entry, F#2 . C#3 A3 F#4)
  23 F#2 F4 G#3 C#3 F4 G#3 C#3 G#3 F#2 G#3 C#3 G#3 F4 C#3 G#3 C#3    (arrival I V)
  23 F#2 F#4 B3 D3 F#4 B3 D3 B3 F#2 B3 D3 B3 F#4 D3 B3 D3    (arrival I IV)
  23 F#2 G#4 B3 D3 G#4 B3 D3 B3 F#2 B3 D3 B3 G#4 D3 B3 D3    (arrival I II)
  24 F#4 D4 C#4 A3 C#4 B3 A3 G#3 F#3 D3 C#3 A2 C#3 B2 A2 G#2
  25 F#2 A2 C#3 F#3 A3 C#4 F#4
  ```

On each C2 read's own walk (M5, conditioned; §12.2), the arrival's second bar is: A ii (.867) or V; B V (1.000); C ii
(.867) or V; D V (1.000).

**What the fixed bars make certain** (`seams.txt`; every item is two fixed bars, or one fixed bar against every
writing of its neighbour). Each is compared at the read like a fixed bar, never "read against the prediction":
- **Unchanged from §11.3**, and certain as there:
  - every middle key confirmed at the bar line, V⁶₅ over the leading tone then the tonic on its root, 11 of 11;
  - the unit's recurrence, and M4 = M3 moved;
  - the lockstep into the dominant pedal (A 22→23, B 16→17, C 17→18, D 17→18), the two implied parallels per piece;
  - every bass seam;
  - summit → arrival −19 in all four; arrival → return +15 or +17 (A, C), +16 or +17 (B, D);
  - the top line through the middle.
- **The copies.** The designed ones remain: the return is the head (A 29 = 1, B 23–24 = 1–2, C 24 = 1, D 24 = 1). **The
  major approach copy** remains too: A 23 = 13 and C 18 = 8. **Nothing else is certain.** The arrival's first bar now
  equals no bar; in C2 it was A 27 = 2, B 21 = 3, C 22 = 2 and D 22 = 2. No two adjacent fixed bars are identical.
- **The arrival's first bar is new material.**
  - Its three upper strands were sounded by no earlier fall bar, over any bass (census law `fresh_entry`, every
    realisation).
  - From the cadence bar to the return, no fall bar re-sounds an earlier fall bar, exactly or over another bass (law
    `close`).
  - Its top is T+24 in all four (A E4, B F4, C E♭4, D F♯4). The summit's leading tone (A D♯4, B E4, C D4, D E♯4) lies
    a semitone under it, in its register (M5: 1.000 in all four).
  - Inside it the figure crosses from T to T+24: 11 leaps over an octave per 4/4 arrival and 7 per 3/4 arrival, the
    largest 26 (M4; C2's surface 3–4, the largest 19).
- **The tops at the arrival:** A 27 E4, 28 F♯4 (ii) or D♯4 (V); B 21 F4, 22 E4 (V), F4 (iv) or G4 (ii°); C 22 E♭4,
  23 F4 (ii) or D4 (V); D 22 F♯4, 23 E♯4 (V), F♯4 (iv) or G♯4 (ii°).

**The landmark lists**, TAKEN from the probes: each pair's two non-registered probes print exactly these lines,
and every report also prints `NO LANDMARK ROWS: BWV 1006/1`. They are the tool's hits in the §10.1 unit (role, our
bars, source, source bars), the exact LANDMARK lines the CLI must print for the composed pair (hard stop 4 below). The
derived lists (`register.py`) are the same. The last column is M6's L1 watch: P(the statement opens `I IV V I`,
1007/1 1–6's plan), over every walk and on the C2 read's own walk.

| Pair | LANDMARK lines (exact) | Against §11.3 | Probes | L1 watch: all walks / the read's walk |
|---|---|---|---|---|
| A · E | `LANDMARK home ours 7-11 BWV 1012/1 22-29`; `LANDMARK M4 ours 21-21 BWV 1012/1 7-7` | unchanged | E 1020, 1024: equal | .037 / 0 (`I V I V I`, P 1.000) |
| B · F minor | `LANDMARK M3 ours 15-15 BWV 1010/1 13-13` | unchanged | Fm 1015, 1040: equal | .143 / 0 (`i V ii° V i` .970, `i V iv V i` .030) |
| C · E♭ | `LANDMARK statement ours 2-6 BWV 1010/1 1-9, 82-87`; `LANDMARK M1 ours 7-7 BWV 1010/1 13-13`; `LANDMARK approach ours 18-21 BWV 1010/1 81-81`; `LANDMARK arrival ours 22-23 BWV 1010/1 1-9, 82-87` | unchanged | E♭ 1014, 1022: equal | .093 / .008 (`I IV V I vi`) |
| D · F♯ minor | `LANDMARK M1 ours 7-7 BWV 1012/1 7-7`; `LANDMARK M2 ours 9-13 BWV 1012/1 12-15`; `LANDMARK M4 ours 16-16 BWV 1007/1 6-6` | unchanged | F♯m 1009, 1020: equal | .143 / **.956** (`i iv V i VI`, the C2 read's own) |

Each list is frame-determined. It reads only the L1 Frame lines and the departures' fixed first bars, and C3 changes
no plan, no pedal pitch and no departure. The arrival's new voicing is no landmark: a tonic pedal's landmark is its
pitch. Section 6.5 (ii) counts ANY entry of a piece's list, in pitch or transposed. Each piece's full list is
therefore its in-pitch rows above plus §11.3's C1 and C2 entries, unchanged. The watch column's one large value is D:
its statement keeps the C2 read's `i iv V i VI` with P .956. That is the four bars Bob mapped one-to-one onto 1007/1 1–4
in C2 and called *"Family resemblance, not a copy"* (§11.4).

**The pre-registered alternates, re-measured without composing them.** Their fixed bars and note counts are registered
in the gitignored `output\c3\build\registration\registration.json`, pinned here by its SHA-256 `b100ab05c4194e55af8818dc0dadd30c304b058b865c54f425a23936b195c085`; the
COPIED branch checks an alternate against that file only while its hash matches (the registration check's D4). They are §11.3's alternates. Each shares its
pair's seed and mode, so it draws the same frame and middle. They are used only by the COPIED branch below: each is
composed once and read once. Their landmark lists are TAKEN from their probes, like the pairs':

| If Bob names COPIED on | Alternate | Draw | Placement | Walks (C2) | Bars | Range | Arrival's first bar (moved) | In-pitch landmarks (exact CLI lines; both probes) |
|---|---|---|---|---|---|---|---|---|
| A · E major | **F♯ major 1002** | major 4/4 late h1 [M3, M4] | #271 (216 skipped); T F♯2, D C♯3, apex A♯4 | 700 (2,508) | 30 | F♯2–A♯4 | 27 F♯2 · C♯3 A♯3 F♯4 | none (F♯ 1020, 1024) |
| C · E♭ major | **A♭ major 1012** | major 3/4 early h1 [M3, M4] | #1; T G♯2, D D♯3, apex C5 | 588 (2,376) | 25 | G♯2–C5 | 22 A♭2 · E♭3 C4 A♭4 | **`LANDMARK M3 ours 14-14 BWV 1008/1 6-6`** (A♭ 1014, 1022), unchanged since §11.3 |
| D · F♯ minor | **G♯ minor 1002** | minor 4/4 early h1 [M3, M4] | #6 (5 skipped); T G♯2, D D♯3, apex B4 | 1,100 (3,710) | 25 | G♯2–B4 | 22 G♯2 · D♯3 B3 G♯4 | none (G♯m 1009, 1020) |
| B · F minor | **none** | — | — | — | — | — | — | a COPIED naming of an entry on B's list ends C3's read for B |

Their five L1 Frame lines are §11.3's, verbatim (derived by `plan_spine`; each alternate's two probes print them with
the seed aside):

```
L1 Frame draw: cello_prelude seed 1002 major, 4/4, timing late, head 1; head 1 | statement 5 | home 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 30 bars
L1 Frame placed: cello_prelude seed 1002 in F#, T F#2 D C#3 apex A#4; candidate #271 (216 skipped on an empty bar)
L1 Frame keys: I F# bars 1-6 | I F# bars 7-11 | V C# bars 12-18 | vi D#m bars 19-20 | IV B bars 21-22 | I F# bars 23-30
L1 Frame pedals: I bars 2-6 | V bars 23-26 block apex | I bars 27-28
L1 Frame passages: statement bars 2-6 fall over F#2 | home bars 7-11 pin stopped F#3, walker below C#3 B2 A#2 G#2 F#2 | M1 bars 12-13 fall over a free bass | M2 bars 14-18 pin stopped C#4, walker below G#3 F#3 F3 D#3 C#3 | M3 bars 19-20 fall over a free bass | M4 bars 21-22 fall over a free bass | approach bars 23-25 fall over C#3 | arrival bars 27-28 fall over F#2

L1 Frame draw: cello_prelude seed 1012 major, 3/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1012 in Ab, T G#2 D D#3 apex C5; candidate #1 (0 skipped on an empty bar)
L1 Frame keys: I Ab bars 1-6 | V Eb bars 7-13 | vi Fm bars 14-15 | IV Db bars 16-17 | I Ab bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped D#4, walker below A#3 G#3 G3 F3 D#3 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over D#3 | arrival bars 22-23 fall over G#2

L1 Frame draw: cello_prelude seed 1002 minor, 4/4, timing early, head 1; head 1 | statement 5 | M1 2 | M2 5 | M3 2 | M4 2 | approach 3 | summit 1 | arrival 2 | return 1 | final 1; 25 bars
L1 Frame placed: cello_prelude seed 1002 in G#m, T G#2 D D#3 apex B4; candidate #6 (5 skipped on an empty bar)
L1 Frame keys: i G#m bars 1-6 | III B bars 7-13 | iv C#m bars 14-15 | bVI E bars 16-17 | i G#m bars 18-25
L1 Frame pedals: I bars 2-6 | V bars 18-21 block apex | I bars 22-23
L1 Frame passages: statement bars 2-6 fall over G#2 | M1 bars 7-8 fall over a free bass | M2 bars 9-13 pin stopped B3, walker below F#3 E3 D#3 C#3 B2 | M3 bars 14-15 fall over a free bass | M4 bars 16-17 fall over a free bass | approach bars 18-20 fall over D#3 | arrival bars 22-23 fall over G#2
```

The alternates' departures are §11.3's: F♯ `12 C3-G#3-D#4-F#4 | 19 D3-A#3-F4-G#4 | 21 A#2-F#3-C#4-E4`, A♭ `7
D3-A#3-F4-G#4 | 14 E3-C4-G4-A#4 | 16 C3-G#3-D#4-F#4`, G♯m `7 A#2-F#3-C#4-E4 | 14 C3-G#3-D#4-F#4 | 16 D#3-B3-F#4-A4`.
Each alternate's two probes print its L1 Frame lines, its departures, its fixed bars and its LANDMARK lines exactly.
The G♯m summit, bar 21, is not in the harness's summit table, so `compare_probes.py` checked 15 of its 16 fixed bars.
Bar 21 was read by eye in both probes as the expected emitted form, E♯ and F𝄪 raised (`D#3 F3 G3 G#3 …` in the sharp
spelling).

**The COPIED adjudication, fixed before the read (§7.14's, unchanged).** Chaz counts a naming as COPIED only when Bob's
`copied[]` maps source bars one-to-one onto ours for **4 or more consecutive bars**, as the same notes or as the same
passage plan bar for bar (the HARD gate's own length). A naming with no bar mapping, a mapping shorter than 4 bars, or
*"the outline/layout is borrowed"* is RESEMBLANCE under D-b. It is recorded in the ledger with its bars and is never
a stop. §7.14 filters Bob's COPIED namings; it never promotes one he labels a resemblance (§11.4, D). The consequences:
- **A COPIED naming whose source bars are on the piece's list** (any entry, in pitch or transposed): that piece is
  replaced by its alternate, composed once and read once, and the other three reads stand.
- **A COPIED naming off the list** means the copy instruments failed: stop and re-analyse the landmark rule, with no
  redesign.
- **Two or more COPIED namings:** C3 stops and reports.
- **B has no alternate.** A COPIED naming of an entry on B's list ends C3's read for B: B is recorded COPIED, and
  §6.3 (c) fails (*"no read names a COPIED passage"*), so C3 does not land.
  - That includes B's one landmark, M3 15 against 1010/1 13, which is ONE bar. To count as COPIED, Bob must map four
    consecutive bars, for instance 1010/1 13–16 onto our 15–18. Otherwise it is RESEMBLANCE.
  - C2's reader called bar 15 *"the best moment"* (§11.4).

**Credited items at risk.** These are the C2 read's 31 items (§11.4: the C1 ledger's 30 and A (g)), restated from
SYNTHESIS §8 and §6.4's C3 rows for the stage as built and measured (M5, conditioned on each C2 read's walk). K means
kept by construction: the bars it names are note-identical to the read with P ≥ .95, or the item is the figure, the
pins or the frame. R means at risk as worded.

| Piece | Items | Status | Guard / why |
|---|---|---|---|
| A | (a), (b), (c), (d), (e), (i) | K | bars 1–24 are the read's with P 1.000. Bar 25 moves at .067, and 27–28 with certainty. (b)'s *"It comes back at bar 29 as a frame"* is the designed return |
| A | (f) *"a proper dominant approach"*; *"the surge is the piece's best-prepared moment"* | K | the approach `V I ii` is the read's, P .933; the summit is a fixed bar |
| A | (g) *"onto a root-position tonic"*, *"a cadential 6/4"* | **R** | the arrival is `I ii` (.867), C1's shape when (g) was missing (correlated, not traced). Bars 23–27 keep the pedal, the six-four at 24 and the bass B2 → E2 |
| B | (a), (b), (c), (d), (e) | K | the statement is the read's with P .970. The pin and walker are identical. (d)'s *"the harmony just changes underneath the same shape"* is the figure |
| B | (f) *"The peak is saved and it arrives."* | **R** | apex − 1 at bar 19, P .186 (`V i ii°`, ii° voiced to G4 under A♭4). It is the pre-existing class, .099 → .127 over all walks. A ceiling record is on the do-not-re-propose list |
| B | (g) *"a proper cadential 6/4 (17-20)"* | **R** | the approach is redrawn: `V VI V` (.268) sounds no six-four; `V i x` (.732) sounds it at 18 |
| C | (a) *"confirmed at bar 3"*, (b), (c), (d) (*"bars 2-3"*), (e), (f) | K | the statement is the read's with P .987. Bars 7–17 and the frame are fixed or the read's with P 1.000, including the credited 9–13 and 14–17 |
| C | (g) *"V, I6/4 twice, then V"* | **R** | "twice" was the named hold 19 = 20, which cannot recur. The pedal, the peak and the cadence are untouched |
| D | (a) through (i) | K | only 22–23 change, with P .891. The statement (.956) keeps (d)'s *"A-B-G#-A, F#-F#-E#-F# and C#-D-C#-C# in bars 2-5"*. The open-A3 pin 9–13, the summit (21) and the cadence (21→22) are fixed; the approach is the read's with P .932 |

- **The (d) guard.** At every changed bar pair it holds 40 of 40 changed arrival pairs (M4). On the reads' walks the
  guard failures are A 1.000, B 3.030, C 2.013 and D 3.052, against the reads' 1, 3, 2 and 3 (M5).
- **Two credited sentences are not ledger items.** B's long line (*"Eb4 (12-15), E4 (17-18), F4 (19), then Ab4
  (20)"*) is at risk as worded: bar 18's top is F4 on every conditioned path. D's climb (*"The top strand climbs over
  the whole piece"*) is kept: the tops change at 22–23 only, below the summit.
- **L7 is REMOVED:** the arrival's bar 1 no longer equals the statement's bar 1. C2 faulted it in 4 of 4 reads and
  credited it in 0 of 4.

**The registered risks** (SYNTHESIS §9, each measured on the built tree; §12.2):
1. **The arrival's leaps.** The open entry voicing crosses from T to T+24 inside the figure: 11 leaps over an octave
   per 4/4 arrival and 7 per 3/4 arrival, the largest 26, against C2's surface at 3–4, the largest 19 (M4). This is
   D6's class (*"every figure jumps from the lowest string to the highest"*). P(named) ≈ .25 in 4/4 and ≈ .15 in 3/4;
   P(ranked above the copies) is low. It is the price of refusing the re-bassed arrival.
2. **B's apex − 1 at 19**, P .186: the (f) row above.
3. **C's F4 ceiling strengthened.** The approach's bar 20 tops F4 (.872), and the arrival's ii tops F4 at 23. This is
   C5's class, rank 5 in C2. P(named) ≈ .3.
4. **Block motion at the arrival's I → ii.** All three upper strands step up over the held tonic: A .50 and C .40 of
   pairs, B .12 and D .07 (C2's surface .33 / .15 / .33 / .10). It is near A3's words (*"sliding the whole chord shape
   up a tone"*), without the bass. P ≈ .15.
5. **The statement returns and C 4 = 3 stay.** A's rank 1 (*"A two-bar treadmill"*, 2–6) is unchanged, and C1 is
   reduced to 3–4. They are out of every legal reach measured: a walk ban on returns refuses 144 of 144 paths;
   re-voicing costs the guard or D (d); a register plan is R3's class.
6. **Parallels** stay at 2.00 per piece: the lockstep's two.
7. **The violin:** 0 bytes predicted. Any byte is a stop (stop 7 below).

**Watch items** (not rows, and not stops; each is read against its bars):
- **D's 1007/1 row and the L1 line.** D keeps its statement with P .956: the four bars C2's reader mapped onto 1007/1
  1–4 and called a resemblance. M4 16 still sounds 1007/1 6's C♯3 → D in pitch. The two are ten bars apart, so neither
  is four consecutive mapped bars. The operator is told (§9.2).
- **C on 1010/1's cadences.** C's statement, M1, approach and arrival are four in-pitch 1010/1 rows. Its middle adds
  1010/1's 25→27 and 17→19 cadences in 1010/1's own key (§11.3), unchanged.
- **D's 1012/1 order.** M1 7–8 (E⁷/G♯2 → A) runs straight into the open-A3 pin 9–13: 1012/1 7 → 12–15, at its pitch.
- **A's two pins a fifth apart** (A2 in C2: *"note for note"*): 14–18 = 7–11 + 7.
- **The arrival's re-voicing (new).** It enters on strands the piece has not sounded (W6's class, `refit.fall`'s
  witnesses), open-spaced from T to T+24. Its leaps and its I → ii block rise are risks 1 and 4.

**The prediction** (written first, as `output\c3\build\prediction_c3.txt`, which states the same in prose). It is the
SYNTHESIS §12 form for the stage as built. Every §6 number was met on the built tree (M5), so the per-piece odds are
the judge's, unchanged. "Certain" is a fixed bar; every other P is conditioned on the C2 read's own walk.

| Piece | Faults that go | Faults that remain | New faults Bob may name | Verdict |
|---|---|---|---|---|
| **A** · E, 30 bars; 27–28 change for certain, bar 25 with P .067 (.808 is the single likeliest piece: the approach V I ii with the arrival I ii) | A1's second clause, *"Bar 2 then comes back unchanged at bars 27 and 28"* (27 = 2 and 28 = 2 gone, certain) | **A1** rank 1 at 2–6: 2 = 4 = 6 and 3 = 5 (P 1.000), *"it goes round the same two chords"*. **A2**, the pins a fifth apart. **A3**, the lockstep 22→23. A4, the bare fifths at 11 and 18. A5, no root-position V. A6, the climax one step up. A7, the chord-tone stencil. 23 = 13 (certain; unnamed in C2) | the arrival's leaps (11 over an octave); the I → ii block rise (.50); A (g) at risk | **NOT FIT**, P ≈ 0.07 |
| **B** · F minor, 25 bars; the approach redrawn (four paths ≈ .25 each), the arrival `i V` (1.000) | **B4**, *"Bar 18 repeats bar 17 exactly"* (certain). **B2**, *"The close is assembled from spare parts"*, reduced to the designed return (21 = 3 and 22 = 4 gone) | **B1** rank 1, the pin 10–14 (*"Five bars of treading water."*: the same notes C1's reader called *"the best passage"*). B3, one chord per bar broken one way. B5, the augmented seconds. B6, the summit a flourish | apex − 1 at 19 (.186); 19 = 17 (.268, the waived return over the home dominant); no six-four on `V VI V` (.268); 6 = 4 and 7 = 3 (.030 each); the arrival's leaps (7) | **NOT FIT**, P ≈ 0.2 |
| **C** · E♭, 25 bars; 20, 22 and 23 change for certain, 3 with P .013 and 5–6 with P .004 (.746 is the single likeliest piece) | **C1**'s 19–20 and 22–23 (certain). **C2**, *"The close is second-hand"*, reduced to the head's return | **C1** at 3–4 (4 = 3, P .987) and 5 = 2 (.996). **C3**, the mould. C4, the run without D. C6, the drumming B♭3. 18 = 8 (certain; unnamed) | the F4 ceiling strengthened (20 tops F4 at .872; 23's ii tops F4); the I → ii block rise (.40); the arrival's leaps (7); C (g)'s *"twice"* gone | **FIT**, P ≈ 0.5 |
| **D** · F♯ minor, 25 bars; only 22–23 change (P .891) | **D4**, the pasted close, reduced to the head's return (22 = 2 and 23 = 4 gone). **D8** addressed: the summit still falls E♯4 → C♯4 inside its bar, but the arrival's top is now F♯4, a semitone above the E♯4 in its register (SYNTHESIS §6: *"This answers Bob's D8"*) | **D1** rank 1, the lockstep 17→18 (*"a gear slip at the piece's hinge"*). **D2**, the stencil. **D3**, the pin 9–13, *"never confirmed"*. 5 = 2 (.956). D5, the pedal on C♯3. D6, the string crossings. D7 | the arrival's leaps (11); 20 = 18 (.068); 6 = 2 (.044) | **NOT FIT**, P ≈ 0.12 |

- **The copies at Bob's bars**, conditioned on each read's walk:
  - **Gone, certain:** 10 of the 18 incidental copies. These are all 8 arrival copies (A 27, 28; B 21, 22; C 22, 23;
    D 22, 23) and 2 of the 3 lone holds (B 18, C 20).
  - **Remaining (SYNTHESIS §6):**
    - A 4 = 2, 5 = 3 and 6 = 2 (1.000);
    - C 4 = 3 (.987) and 5 = 2 (.996);
    - D 5 = 2 (.956);
    - the unnamed approach copies A 23 = 13 and C 18 = 8 (certain).

    That is about 5.94 of the 16 Bob named, and about 7.9 of all 18.
  - **New copies** come only from existing classes: B .33, D .16, C ≈ .01 and A 0 per piece. The designed return
    stays.
- **Expected FIT ≈ 0.89** (.07 + .2 + .5 + .12), matching SYNTHESIS §12's ≈ 0.9. **P(3 or more of 4) ≈ .022**, with the
  four estimates taken as independent: exactly 3 is .0215 and all 4 is .0008. SYNTHESIS §12 wrote ≈ .01; the registrar
  recomputed it, and the landing verdict does not change.
  - These are judgements from measured bars. Each piece gets one blind read.
  - The C1 → C2 flip on identical notes (§11.4, B's pin) sets the noise.
  - C2's prediction had the count right and the pieces wrong.
- **The gates.**
  - Checker: 0 errors and **0 warnings** (1,217 sampled census lines and 14 of 14 probes: 0 of each).
  - Anti-copy: 0 HARD, and LANDMARK lines equal to the lists above.
  - **COPIED: 0 predicted**, every naming RESEMBLANCE; P(any COPIED) ≈ 0.1. The likeliest is D (its statement kept,
    the four-bar 1007/1 mapping), then C (1010/1), then B (1010/1 13).
- **Credits: 27 to 31 of the 31 re-credited.** The four R rows above are the likeliest losses. COPIED: 0 expected.
  Under the L1 watch, D keeps its RESEMBLANCE plan with P .956, and C draws 1007/1's plan with P .008.
- **The C2+ conditions (§6.3), read on the same four pairs against §11.4:**
  - The target, *"Mechanical, bars copied"*, is reduced in all four and gone in none. A keeps A1 at 2–6, C keeps C1 at
    3–4, and B and D keep the designed head's return, which C3 designed to keep. So even at FIT, the clause "the
    target fault gone" is predicted to fail in A and C.
  - No credited item is lost by mechanism. Four are at risk as worded.
  - The likeliest new fault ranked above the target is the arrival's leaps (named at P ≈ .15–.25; as rank 1, low).

**The landing arithmetic, and the session's decision.** §6.3 (c) lands a stage only if Bob rates at least 3 of 4 FIT.
C3 is predicted to reach about 0.9 (C the likeliest), with P(3 or more) ≈ .02, so it is predicted NOT to land. As in
C2, the session decided before the compose, under the /goal (goal-2026-09-25, *"Make sensible decisions yourself"*).
The session's decision is: ***"C3 lands only if the rule holds, else it stays on s/cello-c2."*** The rule is §6.3's
(a)–(d), with its C2+ clause read on the same four pairs against the C2 read (§11.4). The predicted outcome is
therefore:
- C3 stays on `s/cello-c2`;
- the renders are delivered anyway (`d:\downloads\serenda\`, the new pieces alone, never an A/B);
- the next stage opens on the read's plurality top fault. Predicted: A's statement treadmill (A1, whose one measured
  route, a directed register plan, sits inside R3's dropped class and is the operator's question), B's pin stasis (B1),
  or D's lockstep (D1).

§6.5's *"the same top fault surviving two landings"* cannot fire, because C2 did not land. Chaz's C2 arithmetic still
holds: at one fault per stage, 3 of 4 FIT is at least two stages away, which is for §6.5's budget and the operator. A
ruling by the operator to land C3 over the rule would be his; this record would then be quoted in that commit
unchanged.

**Hard stops for the read** (§11.3's list, adapted; stop, record, re-analyse, never tune a knob). They are numbered so
that **item 9 is §7.14's hard stop 9, the stop-9 category** that §6.3 (c) names: "stop 9" means the same thing in both
lists. §11.3 listed that category as its item 7 and the violin as its item 9; here the two are swapped.
1. **The frame lines.** A registered compose whose `L1 Frame draw`, `placed`, `keys`, `pedals` or `passages` line
   differs from the lines above, verbatim; or whose bars or notes differ (A 30 / 471, B 25 / 295, C 25 / 295,
   D 25 / 391).
2. **The fixed bars and the copy laws.** Any of the following:
   - any fixed bar other than its notes above, by MIDI, the arrival's first bar included;
   - an M2 last-two bar or an arrival second bar that is none of its registered writings;
   - a summit other than its emitted bar;
   - a departure's `L1 Surface` entry other than above;
   - a note outside T–apex, or an apex that is not the unique maximum;
   - **a copy law broken in the composed piece**: an arrival first bar whose strands an earlier fall bar sounded; a
     fall bar from the cadence bar to the return that re-sounds an earlier fall bar, exactly or re-bassed; a guarded
     bar entered by a hold its pedal's rule refuses. Each law holds on every realisation, so a break is a surprise.

   The certainties listed above are fixed bars, so they fall here too.
3. **The checker.** Any checker error; a compose that exits non-zero (the backstop, or an engraving refusal).
4. **The anti-copy gate.** An anti-copy HARD hit; LANDMARK lines other than the registered ones; or a
   `NO LANDMARK ROWS` line naming anything but `BWV 1006/1`.
5. **COPIED.** A COPIED naming off the piece's list; a second COPIED naming.
6. **Composes.** A second compose of a registered pair (the read's compose script refuses a directory that exists); a
   redraw; an alternate composed outside the COPIED branch, or twice.
7. **The violin.** Any violin byte at the read's tip: the six-piece screen, 24 files, against master.
8. **The tree.** Any of the following ends the read:
   - the read's tip is not this registration's commit (any code change re-opens the registration);
   - the tip is dirty;
   - `common.constants.__file__` is not under the tree;
   - a DB-backed anti-copy run skipped.
9. **The stop-9 category, as any read's TOP fault** (§7.14's hard stop 9): a new figure every bar, one figure for the
   whole middle, a lurching bass, or a frame Bob cannot find. C3 changes the arrival's voicing and the walk's holds and
   reaches none of the four directly.
   - The likeliest routes are the unchanged bass seams: C's E♭2 → A2 at 6→7, which C2's reader credited as *"bold but
     carried by its resolution"*, and A's E2 → A♯2 at 11→12, inside his rank-5 fault in C2.
   - The arrival's leaps are the figure's, over a held T. They are D6's class, not a bass.
   - P ≈ 0.05 over the four reads.

**What the read compares against this section:**
- each composed trace's five L1 Frame lines, verbatim, and its departures' `L1 Surface` entries;
- every fixed bar, note for note by MIDI, and each M2 last-two bar and arrival second bar against its writings;
- the summit, as emitted;
- the copy laws on the composed notes;
- the range;
- the bars and notes;
- `Faults: 0 error(s)`;
- the CLI's LANDMARK lines, exactly.

The credits, the faults and the verdicts are read against the prediction above. Every miss is recorded and never
relabelled.

```yaml
# cello_prelude_passage.md S12.3: the C3 registration, before any note of a pair exists under C3 (s/cello-c2 a537c8cce).
# `cli` = the exact LANDMARK lines tools/analysis/anticopy_cli.py must print (hard stop 4); every report also prints
# `NO LANDMARK ROWS: BWV 1006/1`. `fixed` = the exact fixed bars (the summit included); their notes are the blocks
# above and tests/fixtures/passage/cello_prelude.yaml `registered.bars` (equal, by MIDI). `moved` = the fixed bars whose
# notes differ from S11.3's (the fresh entry). The draws, placements, departures and `cli` are S11.3's, verbatim.
schema_version: 1
registered:
  - {pair: A, key: E, seed: 1002, draw: major 4/4 late h1, middle: [M3, M4], bars: 30, notes: 471,
     placement: {candidate: 181, skipped: 147, T: E2, D: B2, apex: G#4}, walks: 700, range: [E2, G#4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 26, 27, 29, 30], summit: 26, moved: [27],
     departures: '12 A#2-F#3-C#4-E4 | 19 C3-G#3-D#4-F#4 | 21 G#2-E3-B3-D4',
     cli: ['LANDMARK home ours 7-11 BWV 1012/1 22-29', 'LANDMARK M4 ours 21-21 BWV 1012/1 7-7'],
     alternate: {key: 'F#', seed: 1002}}
  - {pair: B, key: Fm, seed: 1006, draw: minor 3/4 early h2, middle: [M3], bars: 25, notes: 295,
     placement: {candidate: 6, skipped: 5, T: F2, D: C3, apex: G#4}, walks: 1100, range: [F2, G#4],
     fixed: [1, 2, 3, 8, 9, 10, 11, 12, 15, 16, 17, 20, 21, 23, 24, 25], summit: 20, moved: [21],
     departures: '8 G2-D#3-A#3-C#4 | 15 A2-F3-C4-D#4',
     cli: ['LANDMARK M3 ours 15-15 BWV 1010/1 13-13'],
     alternate: none}
  - {pair: C, key: Eb, seed: 1012, draw: major 3/4 early h1, middle: [M3, M4], bars: 25, notes: 295,
     placement: {candidate: 1, skipped: 0, T: D#2, D: A#2, apex: G4}, walks: 588, range: [D#2, G4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 24, 25], summit: 21, moved: [22],
     departures: '7 A2-F3-C4-D#4 | 14 B2-G3-D4-F4 | 16 G2-D#3-A#3-C#4',
     cli: ['LANDMARK statement ours 2-6 BWV 1010/1 1-9, 82-87', 'LANDMARK M1 ours 7-7 BWV 1010/1 13-13',
           'LANDMARK approach ours 18-21 BWV 1010/1 81-81', 'LANDMARK arrival ours 22-23 BWV 1010/1 1-9, 82-87'],
     alternate: {key: Ab, seed: 1012}}
  - {pair: D, key: 'F#m', seed: 1002, draw: minor 4/4 early h1, middle: [M3, M4], bars: 25, notes: 391,
     placement: {candidate: 1, skipped: 0, T: 'F#2', D: 'C#3', apex: A4}, walks: 1100, range: ['F#2', A4],
     fixed: [1, 2, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 24, 25], summit: 21, moved: [22],
     departures: '7 G#2-E3-B3-D4 | 14 A#2-F#3-C#4-E4 | 16 C#3-A3-E4-G4',
     cli: ['LANDMARK M1 ours 7-7 BWV 1012/1 7-7', 'LANDMARK M2 ours 9-13 BWV 1012/1 12-15',
           'LANDMARK M4 ours 16-16 BWV 1007/1 6-6'],
     alternate: {key: 'G#m', seed: 1002}}
alternates:
  - {key: 'F#', seed: 1002, replaces: A, bars: 30, placement: {candidate: 271, skipped: 216, T: 'F#2', D: 'C#3',
     apex: 'A#4'}, walks: 700, range: ['F#2', 'A#4'], moved: [27], cli: []}
  - {key: Ab, seed: 1012, replaces: C, bars: 25, placement: {candidate: 1, skipped: 0, T: 'G#2', D: 'D#3', apex: C5},
     walks: 588, range: ['G#2', C5], moved: [22], cli: ['LANDMARK M3 ours 14-14 BWV 1008/1 6-6']}
  - {key: 'G#m', seed: 1002, replaces: D, bars: 25, placement: {candidate: 6, skipped: 5, T: 'G#2', D: 'D#3',
     apex: B4}, walks: 1100, range: ['G#2', B4], moved: [22], cli: []}
```

### 12.4 The C3 read (2026-09-26)

**Verdict: C3 does NOT land. Bob rated 3 of 4 FIT, and all 31 release items are credited.** E♭ major, F minor and F♯
minor are FIT; E major is NOT FIT.
- The count holds for the first time in three stages. Landing condition (c) fails on its C2+ clause, on all three
  of its conditions:
  - the target is gone in one piece (F♯ minor);
  - five C2 credited sentences are lost (none of the 31 items is), each on bars or a figure C3 left unchanged;
  - new faults rank above the target in F minor and, on one reading, in E♭.
- No hard stop fired, and no read names a COPIED passage, so no alternate was composed.
- Under the session's decision (§12.3, *"C3 lands only if the rule holds, else it stays on s/cello-c2."*), C3 stays
  on `s/cello-c2`, with C2 under it, and the renders are delivered anyway.
- **Chaz's call for the next stage is the statement's returns over the tonic pedal**: rank 1 in E and E♭, and named
  in all four reads. Its one measured legal route is R3's dropped class, so it opens with the operator's ruling.
- **Also for his ruling: whether to land C3 over the rule**, as C1 was (§7.18). Chaz's choice is to land it, on the
  fault-level evidence rather than the count. See the end of this section.
- The prediction is left as registered (§12.3). Where the outcome differs, it is recorded here and never relabelled.

In this section A–D are the registered pairs (A = E 1002, B = F minor 1006, C = E♭ 1012, D = F♯ minor 1002), never
Bob's letters.

**What ran.** `output\c2\tools\read_compose_c3.sh` ran on `s/cello-c2` at `0f6199c2e`, the registration commit. That
commit is the docs-only correction of `909727f81` (the registration check's D1–D4), made before the compose. The
script refuses any other tip and a directory that exists. It composed each registered pair exactly once, from a clean
tree, then ran the anti-copy CLI on `canonical.db`:

| Pair | Metre | Bars | Notes | Checker | Anti-copy (HARD; LANDMARK lines) |
|---|---|---|---|---|---|
| A · E major 1002 | 4/4 | 30 | 471 | 0 errors, 0 warnings | 0; `home ours 7-11 BWV 1012/1 22-29`, `M4 ours 21-21 BWV 1012/1 7-7` |
| B · F minor 1006 | 3/4 | 25 | 295 | 0 errors, 0 warnings | 0; `M3 ours 15-15 BWV 1010/1 13-13` |
| C · E♭ major 1012 | 3/4 | 25 | 295 | 0 errors, 0 warnings | 0; the four 1010/1 lines (statement 2–6, M1 7, approach 18–21, arrival 22–23) |
| D · F♯ minor 1002 | 4/4 | 25 | 391 | 0 errors, 0 warnings | 0; `M1 ours 7-7 BWV 1012/1 7-7`, `M2 ours 9-13 BWV 1012/1 12-15`, `M4 ours 16-16 BWV 1007/1 6-6` |

- **The registration check: 0 mismatches.** `output\c3\read\compare_c3.py` parses every registered value from this
  document's text at `0f6199c2e` and makes 316 checks. It found 0 mismatches and 0 document inconsistencies.
  - **From §12.3:**
    - the L1 Frame lines;
    - the departures' `L1 Surface` entries;
    - every fixed bar by MIDI (69), including the one moved bar per piece, the arrival's first;
    - the 12 multi-writing bars, each on a registered writing and on the path its trace's harmony took;
    - the summits as emitted;
    - the bars and notes;
    - the range, with the apex the unique maximum;
    - the `Faults:` lines and the LANDMARK lines;
    - §12.3's own certainties: the −19 and the return leap, the copies that stay, the arrival's first bar equal to no
      bar, its top at T+24 over the summit's leading tone, and the tops at the arrival.
  - **From §11.3, which §12.3 declares unchanged:** the 11 V⁶₅ → I confirmations, the units, M4 = M3, the four
    locksteps, the 19 bass seams and the top lines through the middle.
  - **The three copy laws on the composed notes and walk,** under the committed `frame.yaml` record: `fresh_entry`,
    `close` and `pedal_holds`, 12 of 12.
  - **Against its first text and against §11.3.** It parses §12.3 at `909727f81`: all 11 registered blocks are
    identical. It holds §12.3's *"§11.3's, verbatim"* claims against §11.3's text. The fixed bars whose notes differ
    from §11.3's are exactly YAML `moved`: A 27, B 21, C 22, D 22.
  - **It can fail.** `mutate_c3.py` doctored copies of the composes, and 24 of 24 mutations were refused on their
    named checks. These include one per copy law: the arrival's first bar re-sounding the statement (C2's copy), the
    arrival's second bar re-sounding the statement's V, a hold over the dominant pedal, and a hold of the tonic over
    the statement's pedal.
- Every compose and every anti-copy run exited 0, so the backstop was silent. Every piece is engraved. Each report
  prints `NO LANDMARK ROWS: BWV 1006/1`, `0 HARD, 0 flagged` and `7 sources`. `tempo_bpm: 59` is in every `.brief`.
- **The violin screen at the tip** (`output\c2\screens\c3read\`): 24 of 24 files, 0 bytes, at `0f6199c2e` (clean). The
  base is master `1a5f2635a`, exported: the 24 files the tip changes equal master's blobs.
- Range: E E2–G♯4, F minor F2–A♭4, E♭ E♭2–G4, F♯ minor F♯2–A4. No note is below T, and each apex occurs once.
- **The varying bars:**
  - the statements are C2's: A `I V I V I`, B `i V ii° V i`, C `I V V I vi`, D `i iv V i VI`;
  - M2 took `I II I V I` in E and F minor, and `I II I II I` in E♭ and F♯ minor;
  - the approaches took `V I ii` (E, E♭) and `V i VI` (F minor, F♯ minor);
  - the arrivals took `I V` (E, F minor, F♯ minor) and `I ii` (E♭).
- **Against the C2 read's composes,** only these bars moved:
  - A 27–28 (18 of 471 notes, 3.8%);
  - B 18, 19, 21 and 22 (25 of 295, 8.5%);
  - C 20, 22 and 23 (29 of 295, 9.8%);
  - D 22–23 (18 of 391, 4.6%).

  Every other bar is note-identical to the C2 read.
- **The notes hold 13 bars that repeat an earlier bar, down from 23** (`copies_c3.txt`): E 5, F minor 2, E♭ 4, F♯
  minor 2.
  - The 8 incidental ones are exactly the predicted set: A 4, 5, 6, 23; C 4, 5, 18; D 5.
  - The rest are the designed returns.
  - All 10 certain removals happened, and no new copy appeared.

**Bob's four blind reads.** One reader per piece, by the §7.11 protocol: `workflow/bob.md` and one `piece_X.note`,
each byte-identical to its compose. The key (`output\c3\read\bob_key_PRIVATE.txt`) is shuffled from the registration's
order: piece_A = C, piece_B = B, piece_C = D, piece_D = A. His reads are stored verbatim as
`output\c3\read\bob\reads_c3.json`.

| Pair | His letter | C2 | **C3** | His one sentence |
|---|---|---|---|---|
| A · E major | D | NOT FIT | **NOT FIT** | *"Great opening sweep, then it sits on E rocking back and forth, plays the same thing again in B, and only really goes somewhere in the last few bars before it stops."* |
| B · F minor | B | NOT FIT | **FIT** | *"A tidy little F-minor prelude that arpeggiates its way to A-flat and loiters there too long, then finds its feet with a lovely turn to B-flat minor and a run to the top before the opening falls home again."* |
| C · E♭ major | A | FIT | **FIT** | *"A tidy broken-chord study in E-flat that idles for its first five bars, then finds its feet, climbs to a proper peak and bows out with the scale it began with."* |
| D · F♯ minor | C | NOT FIT | **FIT** | *"Pleasant enough and it knows where it's going, but it's the same arpeggio every bar, with a stuck rocking patch in the middle, until one scale near the end finally lifts it."* |

**His top three faults per pair**, in his ranking and words, mapped to §12.3's prediction and §6.1's rows:

| Pair | # | Bars | Bob's words | Predicted | §6.1 row |
|---|---|---|---|---|---|
| A | 1 | 2–11 | *"Ten bars on the tonic."* … *"they repeat exactly: bar 2 = bar 4 = bar 6, and bar 3 = bar 5."* | C2 A1, rank 1 | Mechanical (+ pin stasis) |
| A | 2 | 14–18 | *"Bars 14-18 are bars 7-11 moved up a fifth, note for note."* | C2 A2, rank 2 | Mechanical |
| A | 3 | 2–28 | *"The figure never changes."* … *"Both figures use chord tones only"* | C2 A7 | "No melody on top" / devices |
| B | 1 | 10–14 | *"The middle stalls (high confidence on the facts, medium on the effect)."* | C2 B1, rank 1 | Stasis in the pin bars |
| B | 2 | 3–9, 15–19, 21–22 | *"The surface is a harmonic exercise"* … *"On a melodic instrument this sounds like keyboard arpeggiation laid out on the cello."* | C2 B3 | "No melody on top" / devices |
| B | 3 | 16–17, 5–6 | *"There is an augmented second in the figure's strands."* | C2 B5 | — (the lockstep seam, named as a line) |
| C | 1 | 2–6 | *"The opening stalls for five bars."* … *"Bar 4 repeats bar 3 note for note and bar 5 repeats bar 2 note for note, so bars 2-5 go ABBA."* | C2 C1's 3–4 and 5 = 2, now rank 1 | Mechanical (+ statement stasis) |
| C | 2 | 17–18 | *"IV to V is a block shift"* … *"the parallels are audible, not hidden."* | **not in C's row**; the lockstep is registered certain (§12.3 risk 6) | — (§11.2's lockstep; S5b refused) |
| C | 3 | 2–23 | *"The figure uses only chord tones."* … *"bar 18 repeats bar 8 note for note."* | C2 C3; 18 = 8 predicted to stay unnamed | "No melody on top" / devices (+ Mechanical) |
| D | 1 | 2–8, 14–20, 22–23 | *"The arpeggio figure never changes."* | C2 D2 (C2 D1 was predicted rank 1) | "No melody on top" / devices |
| D | 2 | 9–13 | *"The middle gets stuck."* … *"After the arrival at bar 8, A major never gets a dominant"* | C2 D3 | Stasis in the pin bars |
| D | 3 | 17–18 | *"All four implied voices slide down a semitone together"* | C2 D1, at rank 3 | — (§11.2's lockstep) |

- **The statement's returns lead A and C.** The copy class is named in all four: A1–A2; B5 (the unvaried reprise);
  C1, C3 and C4; D6 (bar 1's octave cell, *"which is mechanical"*).
- **The pin's stasis leads B** and is named in all four: A1's 7–11, B1, C7, D2.
- **The chord-tone stencil leads D** and is in all four: A3, B2, C3, D1.
- **The lockstep** is A4, C2 and D3. B names its seam as the augmented second, B3.

**The rest of his faults, against the prediction:**
- **Predicted and seen:**
  - A4 (the lockstep 22→23) and A5 (*"The climax is too weak."*);
  - B5 (*"The close is a tag rather than a cadence"*: C2 B2 reduced to the designed return);
  - C4 (the close; *"bar 24 repeats bar 1 exactly"*), C5 (the run without D) and C7 (the drumming B♭3).
- **Not predicted:**
  - A6: the hollow fourths at 10 and 17. This is C2 A4's class, predicted at 11 and 18;
  - A7: *"it will engrave wrong"*, **refuted**: the `.ly` spells `bis,` (B♯2). The `.note` column is the house's one
    sharp name per MIDI number;
  - A8: the final note on beat 2.5;
  - B4: *"The chords are thin or unclear."*, at 11 and 13, note-identical to C2 and unfaulted there;
  - B5's clause, the leading tone gone after 22;
  - C4's clause *"the close has no dominant at all"*: the arrival's `I ii`, *"Bar 23 is ii4/2 over the tonic pedal"*;
  - C6: *"it is a jolt, not a line"* at 6–7. This is §12.3 stop 9's likeliest route, at rank 6 with low confidence;
    C2 credited it;
  - D4: *"The high point, A4, is a single semiquaver"*, on unchanged notes C2 credited;
  - D5: the false relation at 20–21;
  - D6: bar 1's octave cell;
  - D7: *"spells the leading note F3/F4 where it should be E#"*, **refuted**: the `.ly` spells `eis`.
- **Predicted and NOT seen:**
  - the arrival's leaps (P named ≈ .25 in 4/4, ≈ .15 in 3/4), in no read: A and D have 10 over an octave, B and C 6;
  - the F4 ceiling strengthened, which is a clause of a credit in C (*"though it lies only a step above the usual
    ceiling"*);
  - the I → ii block rise, not named in C and not drawn in A;
  - C2 A4 at 11 and 18, and C2 A5;
  - C2 B6, where the summit is credited instead (*"so the arrival is earned"*);
  - B's apex − 1 at 19, 19 = 17 and the missing six-four, none of which occurred;
  - D5, D6 and D7 of C2.

**The target, "Mechanical, bars copied", before (§11.4) and after:**

| Pair | Before | After | Outcome |
|---|---|---|---|
| A | C2 A1: *"A two-bar treadmill."* … *"Bar 2 then comes back unchanged at bars 27 and 28"*; C2 A2 | A1: *"bar 2 = bar 4 = bar 6, and bar 3 = bar 5."*; A2: *"Bars 14-18 are bars 7-11 moved up a fifth, note for note."*; 27–28 described *"in a higher voicing (top E4/D#4)"* | arrival clause gone; **NOT gone** (ranks 1–2) |
| B | C2 B2: *"The close is assembled from spare parts."*; C2 B4: *"Bar 18 repeats bar 17 exactly"* | B5: *"the piece ends with a literal replay of bars 1-2"* … *"the reprise is not varied at all."*; 21–22 described as a return *"in wider spacing"* | reduced to the designed return, rank 5; **NOT gone** |
| C | C2 C1: *"Whole bars repeated literally, note for note, with the bar next to them."*; C2 C2: *"The close is second-hand."* | C1: *"so bars 2-5 go ABBA."*; C3: *"bar 18 repeats bar 8 note for note."*; C4: *"bar 24 repeats bar 1 exactly, not reshaped to close"* | 19–20 and 22–23 gone; **NOT gone** (rank 1) |
| D | C2 D4: *"The return is pasted, not composed."* | No copy fault. The return is credited: *"frames the piece and makes the close sound planned"*; *"Inside the opening, bar 5 repeats bar 2 exactly."* is description | **gone** |

- **Bob describes the fresh entry as a re-voiced return, never as a copy.** B: *"in wider spacing, with F4 and E4
  on top instead of Ab3 and G3"*. D: *"with its top moved up to F#4 and E#4"*.
- **What stays was registered out of C3's reach** (§12.3 risk 5):
  - the statement returns (A 4–6, C 5, D 5);
  - C 4 = 3, the held V that `never_on_root` keeps;
  - the approach copies A 23 = 13 and C 18 = 8.
- **Why a returning root repeats its bar.** `solo_line_passage_ranks.fall_voicing` (memoised) gives every bar after a
  passage's first the least-motion voicing from the bar before, and its `heard` guard bars a passage's first bar only.
  Least motion is reversible, so a root path that returns to a root writes that root's bar again.
- **New faults above the target:**
  - **in B:** B4, rank 4, at note-identical bars, above B5 at rank 5;
  - **in C,** if C1 is read as statement stasis and not as the target: C2, the lockstep, new to C's reads, above C3's
    18 = 8. Read as the target, C1 is rank 1 and the clause fails on "gone" instead;
  - **in D:** none above rank 4, the target's former place.

**The credits.** Chaz re-matched each of the C2 read's 31 items (§11.4) to Bob's C3 words, under C1's preconditions,
unchanged. Every quotation is in `output\c3\read\adjudication.md` §3, checked verbatim by `quotes_c3.py`.

| Item | A · E major | B · F minor | C · E♭ major | D · F♯ minor |
|---|---|---|---|---|
| (a) key over a tonic pedal | kept | kept | kept (C5, the run without D, beside it) | kept |
| (b) the opening comes back | kept: *"You can hear the frame, and it closes the piece on itself."* | kept, now evaluative: *"The frame works."* | kept: *"The frame is clear."* | kept, upgraded: *"frames the piece and makes the close sound planned"* |
| (c) bass on a fixed beat, fixed register | kept: *"an isolated bass on beats 1 and 3"* | kept | kept, and beat 1 is named: *"beat 1 is the bass"* | kept |
| (d) one shape held, re-voiced | kept: *"Every seventh falls by step in the top voice"* | kept: *"Common tones hold, sevenths fall as they should"* (C1's lost content restored) | kept: *"could come from a textbook"* | kept: *"most chord changes move smoothly"* |
| (e) a fixed voice against a walker | **re-credited, descriptive only**: *"alternates the bass and an upper note around a drone pivot (E3, later B3)"* | kept: *"This is the best-shaped line in the piece."* (B1 at the same bars) | kept: *"Bars 9-13 change the texture for real."* | kept |
| (f) summit by a run | kept: *"the climax sits well, late in the piece"* | kept: *"so the arrival is earned"* | kept | kept: *"Bar 21 is the best moment"* (C1's superlative restored) |
| (g) dominant pedal, peak, real cadence | kept: *"A perfect cadence from B2 to E2 lands at bar 27."* | kept, with *"a neighbour 6/4 (bar 18)"* | kept: *"the cadential six-four in 19"* (once; *"twice"* gone, as registered) | kept |
| (h) an open string against the walker | — | — | — | kept: *"the held A3 is the open A string"* |
| (i) bass as its own line, beats 1 and 3 | kept, narrowed: *"The bass has real direction from bar 18 to 23"* | — | — | kept: *"The lowest line is a real line, not just roots."* |
| **Credited** | **8 of 8** | **7 of 7** | **7 of 7** | **9 of 9** |

**31 of 31.** Predicted: 27 to 31. All four at-risk rows are credited:
- A (g): the arrival drew `I V`, so the risk case did not arise;
- B (f): apex − 1 at 19 did not occur;
- B (g): `V i VI` writes the six-four at 18;
- C (g): *"twice"* went, as registered.

B's long line is kept as re-worded: *"Ab3 (bar 3) to Db4 (8) to Eb4 (12-15) to F4 (18-19) to Ab4 (20)"*. L5, item (i),
is not refuted, with the scope as in C1: a line across bars. *"Heard as 2 melodies"* is in no read.

**One credit is contradicted on the notes.** B (d)'s *"there are no parallel fifths or octaves anywhere"* is false at
16→17. The lockstep is in the notes, certain: the bass and middle rank go A♯2/A♯3 → C3/C4, and the bass and lower
rank A♯2/F3 → C3/G3 (`compare_c3.txt`). He names those bars as the augmented second, B3. The FIT piece carries the
lockstep that A, C and D fault.

**Five C2 credited sentences are lost** (§6.3's *"no credited sentence lost"* fails). Four are on note-identical bars;
B (e) judges a figure C3 did not change:

| Pair · item | C2 | C3, at the same bars |
|---|---|---|
| A (e) | *"Bars 7-11 and 14-18: the bass lines are directed, walking scale degrees 5-4-3-2-1 down to their tonics."* | silent on "directed"; *"Its two long descents are the same line transposed."* (7–18 note-identical) |
| A (i), in part | *"It is a good, directed bass, the best-written line in the piece."* | narrowed: *"The bass has real direction from bar 18 to 23"*; *"It has none in bars 2-6."* |
| B (e) | *"The string crossing is idiomatic cello writing throughout."* | reversed, medium confidence: *"On a melodic instrument this sounds like keyboard arpeggiation laid out on the cello."* |
| C (d) | *"A rising augmented fourth to A2 (bar 7), which is bold but carried by its resolution up to Bb2 (bar 8)."* | reversed, low confidence: *"it is a jolt, not a line. Low confidence that a listener hears it as a fault."* (6–8 note-identical) |
| D's lift, in part | *"The top strand climbs over the whole piece: A3/B3 in bars 2-6, D4 at 7, E4 at 11 and 14, G4 at 16, A4 at 21."* | narrowed: *"The build-up is G4 in bar 16 and a plateau around F#4 in bars 17-20."* |

**The COPIED adjudication** (§7.14, fixed before the read). **0 COPIED namings.** Every read fills `copied[]`, and Bob
labels every entry a resemblance:

| Pair | Named | Ours / source bars | His words | On the list? | Adjudication |
|---|---|---|---|---|---|
| A | BWV 1009/1 | 1–2 / 1–3 (approx.) | *"Family resemblance, NOT a copy."* | yes, transposed (head class) | RESEMBLANCE: < 4 bars |
| A | BWV 1007/1 | 2–6 / 1–4 | *"Genre resemblance, NOT a copy."* … *"Different notes, different plan."* | no | RESEMBLANCE: not one-to-one; plan denied |
| B | none; BWV 846, 1007/1, 999 as relatives | 3–9 / *"none matched"* | *"family resemblance / method: the pedal-point, one-chord-per-bar arpeggio prelude. NOT a copy."* | — | RESEMBLANCE: no mapping |
| C | BWV 1009/1 | 1–2 (and 24–25) / 1–2 | *"Family resemblance only, not a copy."* | yes, transposed (head class) | RESEMBLANCE: < 4 bars |
| C | BWV 846, BWV 1007/1 | 2–6 and 22–25 / 846 1–4 and 32–35, 1007 1–4 | *"Method and genre only, not a copy."* … *"None of the notes match, and the plan does not follow either piece bar for bar."* | no | RESEMBLANCE: notes and plan denied |
| D | **BWV 1007/1** | **2–5 / 1–4 (four bars, one-to-one)** | *"Not a copy. It is the genre's most common opening: a tonic pedal under I, IV6/4, V over the pedal, I, one chord per bar. Here it is in the minor, with a different figure and different notes. The same plan opens many preludes."* | **yes, transposed** | **RESEMBLANCE**, as in C2 |
| D | BWV 1009/1 | 1 (and 24) / 1–2 | *"Not a copy, a family resemblance only"* | yes, transposed (head class) | RESEMBLANCE: < 4 bars |

- **B's read stands.** Its one landmark, M3 15 against 1010/1 13, is not named: he calls 15 *"the best colour in the
  piece"*.
- **C's naming is not COPIED,** so the A♭ major 1012 alternate is not composed. C's 846 entry maps 22–25 onto 32–35,
  four bars onto four. He denies both the notes and the plan, and what he lists is the rule's *"the outline/layout is
  borrowed"* class.
- **D's entry repeats C2's,** at the same bars, for the second read running. It was predicted as the likeliest naming:
  D kept its statement, P .956.
  - §7.14 filters Bob's COPIED namings and never promotes one he labels a resemblance.
  - *"the genre's most common opening"* is the borrowed-outline class.
  - He denies the notes and the figure in the same sentence.
  - It is ledger L1's watch item, and the operator is told (§9.2). Two consecutive blind readers have now named the
    same four-bar plan.

**The landing rule (§6.3), as measured.**
- **(a)** The violin screen: `output\c2\screens\c3read\`, 24 of 24 files, 0 bytes, at `0f6199c2e` against master
  `1a5f2635a`. The violin census tests were not run by this read. That is the orchestrator's check at any landing.
- **(b) Holds.**
- **(c) FAILS**, on its C2+ clause:
  - **3 of 4 FIT**: the count holds;
  - no read's TOP fault is a stop-9 category, and no read names a COPIED passage;
  - the C2+ clause fails on all three conditions. The target is gone in D only, five credited sentences are lost, and
    new faults rank above the target in B (and C on one reading).
- **(d) Holds, with this record:** "3 of 4 FIT", "31 of 31", every prediction miss below.

**Hard stops (§12.3's read list).** None fired.

| Stop | Result |
|---|---|
| 1 frame lines, bars, notes | Held (`compare_c3.txt`) |
| 2 fixed bars, writings, summit, departures, range, copy laws | Held: 69 fixed bars, 12 multi-writing bars, 11 departures, T..apex; `fresh_entry`, `close` and `pedal_holds` 12 of 12 on the composed notes and walk |
| 3 checker, exits | Held: 0 errors, 0 warnings; every exit 0; every piece engraved |
| 4 anti-copy | Held: 0 HARD; LANDMARK lines exact; DB-backed |
| 5 COPIED | Held: 0 COPIED namings |
| 6 composes | Held: one per pair; no alternate; no redraw |
| 7 the violin | Held: 24 of 24, 0 bytes at the tip |
| 8 the tree | Held: the tip is the registration commit `0f6199c2e`, clean; `common.constants` resolves under it; anti-copy ran on `canonical.db`. `909727f81` → `0f6199c2e` moved no registered value |
| 9 a stop-9 category as a TOP fault | Held: each checked below |

**Stop 9, the TOP fault only**, each checked against its strongest case:
- **A:** *"Ten bars on the tonic."* It is stasis and repeats, none of the four categories. He finds the frame: *"You
  can hear the frame"*.
- **B:** *"The middle stalls"*.
  - Strongest case: one figure for the whole middle.
  - Rejected: he names three figures in 8–16, the main figure, *"Bar 10 inverts the idea"* and *"Bars 11-14 switch to
    a pivot figure"*.
  - He finds the frame: *"The frame works."*
- **C:** *"The opening stalls for five bars."* It is in the statement, not the middle, and it is repeats. He finds the
  frame: *"The frame is clear."*
- **D:** *"The arpeggio figure never changes."*
  - Strongest case: one figure for the whole middle.
  - Rejected: he names the middle's second figure, *"Bars 9-13 switch to a four-note cell"*. His bars are the fall
    passages, which is the stencil class.
  - He finds the frame: *"It is a satisfying frame"*.
- The registered likeliest route, C's E♭2 → A2 at 6→7, is C6: rank 6, low confidence.

**Global stops (§6.5): none.** An outcome registered at P ≈ .022 occurred, and that is a prediction miss, not a
surprise stop: every value compared exactly held, as in C1 and C2.

**The prediction against the outcome.**
- **Hits:**
  - every gate, including 0 warnings;
  - all 10 certain copy removals;
  - the remaining copies exactly the predicted 8, and no new copy;
  - every piece's draw on its conditioned path (A 27–28 only, C the .746 piece, D 22–23 only, B's statement kept);
  - A NOT FIT and C FIT;
  - A1, A2 and B1 at their predicted ranks;
  - C2 B4, B2, C2, D4 and D8's clause gone or reduced;
  - COPIED 0, with D the likeliest naming;
  - 31 of 31, with all four R rows credited;
  - the C2+ clause failing in A and C;
  - no stop-9 TOP fault.
- **Misses:**
  - **B was predicted NOT FIT (P(FIT) ≈ .2) and is FIT.**
  - **D was predicted NOT FIT (≈ .12) and is FIT.**
  - The count is 3, against an expected 0.89 and P(3 or more) ≈ .022. C3 does not land, but on its C2+ clause, not on
    the predicted count.
  - A's arrival took `I V` (P .133).
  - D1 is rank 3, not 1.
  - C's lockstep is named at rank 2, off C's row.
  - C 18 = 8, predicted to remain unnamed, is named.
  - C's 6→7 is faulted, where C2 credited it.
  - C2 B6 is gone, and C2 A5, D5, D6 and D7 are not named.
  - C2 A4 is moved to 10 and 17.
  - Seven faults were not predicted at all (A7, A8, B4, D4, D5, D6, D7), and five only in part (A6, B5's clause, C2,
    C4's clause, C6).
  - The arrival's leaps, the F4 ceiling and the I → ii rise are not named.
  - Five credited sentences are lost, at bars or a figure C3 did not change. None was predicted.
  - The new faults above the target (B4; C2 on one reading) were not predicted.
  - The target is gone in D, where the prediction said *"gone in none"*. This miss is in the favourable direction.

**Chaz's next-stage call.**
- **The plurality top fault is the statement's returns over the tonic pedal**: rank 1 in A and C, and A's is the one
  NOT FIT piece's.

  | Row | Rank-1 fault in | Also named in |
  |---|---|---|
  | Mechanical: the statement's returns | **A, C** | A2, B5, C3, C4, D6 (4 of 4) |
  | Stasis in the pin bars | B | A1 (7–11), A6, C7, D2 (4 of 4) |
  | The chord-tone stencil | D | A3, B2, C3 (4 of 4; mean rank 2.25) |
  | The lockstep into the pedal (§11.2) | — | A4, C2, D3 |

- **Its cause.** `fall_voicing`'s least motion is reversible, and `heard` guards only a passage's first bar. So a
  statement root path that returns to a root writes its bar again. `pedal_holds.statement: never_on_root` refuses holds,
  not returns.
- **It cannot be built under the delegation.** §12.3 risk 5 measured every legal reach:
  - a walk ban on returns refuses 144 of 144 paths;
  - re-voicing costs the (d) guard or D (d);
  - a directed register plan is R3's dropped class.

  **The stage opens with the operator's ruling on R3's class for the cello.** It moves the statements of three FIT
  pieces, where their (a), (c) and (d) credits live. A2 (the pins a fifth apart) is a second cause in A, so A may stay
  NOT FIT.
- **If he refuses R3: the pin stasis** (B's rank 1 two reads running; §6.1's witnessed candidate).
  - Harm: the pins are credited in all four now. C: *"The ear notices the new colour at once."*; D (h): *"Bars 9-13
    are proper cello writing"*; B: *"This is the best-shaped line in the piece."*
  - Harm: §7.17 measured *"D (e) false by construction; fails 9 of 102 placements as specified"*.
- **The rejected targets:**
  - **The stencil.** Rank 1 in the FIT D only; no witnessed candidate; the soprano/passing-note class is the
    operator's; it touches every fall bar.
  - **The lockstep.** Rank 1 nowhere; it re-opens S5b, measured and refused.

**The landing question, for the operator.**
- **For landing C3 by ruling** (it lands C2 with it):
  - master's cello is C1, read 1 of 4 on these pairs; the branch's tree reads 3 of 4, with 31 of 31;
  - every change C3 made at its own bars removed a fault Bob had named;
  - every failing C2+ condition fails at bars or a figure C3 did not touch;
  - the violin is 0 bytes.
- **Against:**
  - the 3 of 4 is not attributable to C3 with confidence (below);
  - the branch carries C2's lockstep into the pedal (M4 → approach, a seam C1 did not have), named in A, C and D at
    ranks 2–4. Master's implied-parallel count is not measured here.
- **Chaz's choice: land by his ruling,** on the fault-level evidence, not the count.
  - The harm of not landing: two unlanded stages on one branch, each later read compared against an unlanded
    "before", and a rebase distance that grows.
  - The harm of landing: a count one more read may not reproduce, and the lockstep on master.
  - A landing still needs §6.3 (a)'s violin census tests at the rebased tip.

**The three-stage evidence, for the operator.**
- **The record,** one blind read per piece per stage:
  - C1: 1 of 4 FIT (F minor);
  - C2: 1 of 4 (E♭);
  - C3: 3 of 4 (E♭, F minor, F♯ minor).

  E major has never been FIT.
- **The same notes draw different verdicts:**
  - **F minor's pin,** note-identical across all three stages:
    - C1: *"Bars 11-15 are the best passage."*
    - C2: *"Five bars of treading water."* (rank 1, NOT FIT)
    - C3: rank 1 again, with *"medium on the effect"*, and FIT.
  - **F♯ minor** flipped to FIT with 18 of 391 notes moved, all in 22–23. The lockstep went from C2's rank-1 *"a gear
    slip at the piece's hinge"* to rank 3 on identical notes.
  - **E♭'s 6→7,** identical, went from *"bold but carried by its resolution"* to *"a jolt, not a line"*.
  - **E♭'s 18 = 8,** in both composes, is named only in C3.
- **The count is reachable, but mostly by the draw:**
  - it was reached once, against a registered P ≈ .02;
  - at the pooled rate, 5 FIT in 12 reads (p ≈ .42), independent reads pass 3 of 4 about .20 of the time with no
    change at all;
  - a stage that lifted every piece to p = .6 would pass only about .48 of the time.
- **The full rule has not been met, and a one-cause stage cannot meet it on this evidence:**
  - every re-read loses credited sentences (C2 six, B (e) among them on notes identical to C1's; C3 five, all on bars
    or a figure C3 did not change);
  - new faults appear on note-identical bars;
  - *"the target fault gone"* in all four fails wherever the target has instances the stage leaves by registered
    construction.

  As written, no stage lands without his ruling. That is how C1 landed.
- **Chaz's choice, if he wants the gate to be a gate:** read the C2+ clause at the bars the stage changed, and take
  the count from two or more independent blind reads per piece.
  - The harm of keeping the rule: every landing becomes a ruling.
  - The harm of more reads alone: the read cost multiplies, and the C2+ clause still fails on reader variance at
    untouched bars.
  - The harm of the bar-scoped clause alone: the count stays one draw per piece, about 1 in 5 of a pass on no change.

Evidence (`output\c3\read\`):
- `compose\` (the four pairs' outputs, `exits.txt`, `tip_sha.txt`, `tip_status.txt`, `anticopy_*.txt`);
- `compare_c3.py` → `compare_c3.txt`;
- `mutate_c3.py` → `mutate_c3.txt`;
- `copies_c3.py` → `copies_c3.txt`;
- `quotes_c3.py` → `quotes_c3.txt`;
- `bob\piece_A.note` … `piece_D.note`, `bob\reads_c3.json` and `bob_key_PRIVATE.txt`;
- `adjudication.md` (Chaz, with Bob's four reads quoted);
- the prediction, `output\c3\build\prediction_c3.txt`, written first;
- the violin screen, `output\c2\screens\c3read\`.

### 12.5 The landing, by his ruling (2026-09-28)

**He ruled "stop. land current state."** C2 and C3 land together on master over the rule's unmet C2+ clause, as C1
landed (§7.18); §11.4's and §12.4's verdicts are not relabelled. His ruling answers §12.4's landing question (Chaz's
call: land). The next stage and the gate stay owed: the statement's returns over the tonic pedal (reachable only by R3's
dropped class, his to reopen), and whether a piece is read once or more.

Carried from the C3 build review, and CLEARED as the next session's first commit (master `6c5aea948`, 2026-09-28):
three documentation nits, none moving a note.
- The docstrings of `solo_line_passage_engine.py` (`build_spans`) and `solo_line_frame_walk.py` (the module's head)
  listed the walk's conditioning without `unheld`. Both now name all four, and `solo_line_frame_walk.py` says that
  `solo_line_frame_keys.walk_guards` defines `unheld`, over its `guarded_bars`.
- `PEDAL_HOLDS` named both the hold rules (`solo_line_frame_keys.py`) and the census law `pedal_holds` in
  `tests/solo_line_passage_fixtures.py`. The test-side name is now `HOLDS`, beside `FRESH` and `CLOSE`; the rules keep
  `PEDAL_HOLDS`, the name §12.2 cites.
- `violin_prelude.md`'s R3 record stated in the present tense a RISE rule no committed generator implements. It now
  says so: the V1.1b journal records RISE built in that session's own tree, in no ref.

The violin screen at that commit: 24 of 24 files, 0 bytes, against master `36ff486d5`, exported with
`common.constants` asserted under the export.

## 13. C4 -- the statement's returns: a register plan for the cello, under RISE (2026-09-28)

### 13.0 The rulings (2026-09-28, verbatim answers to the questions put to him)

- **The stage.** Asked *"C4, the next cello stage: what should it target?"*, with §12.4's three options, he answered
  **"Reopen R3, fix returns"**. So R3's dropped class, a directed register plan (the `line.*` records, violin §11.16),
  is reopened FOR THE CELLO ONLY, and the target is the statement's returns over the tonic pedal (§12.4, Chaz's
  next-stage call). The violin stays under R3.
- **The gate.** Asked how a stage should be read, he answered **"Both changes"**: the count from two or more
  independent blind reads per piece, majority FIT, and the C2+ clause read only at the bars the stage changed. §6.3
  states it, from C4 on.
- **RISE.** R3 had two halves: it dropped the `line.*` records, and it put in the RISE rule. C3's one measured register
  plan (E2's `lines.rise`) breaks RISE in 78 of 90 statement paths (SYNTHESIS §2). Asked *"Does RISE bind the cello's
  new register plan?"*, he answered **"RISE binds the cello"**: over a tonic pedal no rank may rise one scale step
  twice running. If no RISE-compliant plan removes the returns, the session stops and reports before building.
- **RISE, as held (the session's reading, so that either reading of the ruling is met).** The record's prose,
  *"holds in between are allowed"*, reads two ways (Chaz's `rise_check.py`: STRICT, where a hold breaks the run, and
  HOLDS-SKIPPED, V1.1b's measured `rise3`, where it does not). C4 holds the stricter: over the tonic pedal, no upper
  rank makes two step rises (+1 or +2 semitones, and the harmonic minor's augmented second, one scale step) with
  nothing but holds between them. V1.1b's broader DIRECTED reading (no rank's whole run only rising) is not the wording
  he answered, and it is measured and reported, not held.

So the door of any C4 record may cite the ruling `op-2026-09-28`, quoted in the rule file's `rulings:` header, beside
or instead of two-piece witnesses (§5.4, S7.0).

### 13.1 The study

The study had four parts: S1, the code and the harness; S2, Bach's returns over a held pedal; S3, the target and the
ledger at the statement bars; and a completeness critic, who re-measured every disputed fact and filled the
feasibility gap. Every number below was measured on exports of master `6c5aea948`, and nothing was composed. The files
were deleted with the branch (§13.3); this section is their record.

**Why the statement repeats.** A statement bar after the first is plain least motion from the bar before
(`solo_line_passage_ranks.fall_voicing`); `heard` guards only a passage's first bar. So 26 of 26 holds and 116 of 143
returns re-sound (the 27 exceptions all pass through ii). Over the admitted paths, 23/25, 19/22, 18/21 and 19/22 statements
re-sound a bar. If the walk's conditioning is left alone, the registered recompose draws the C3 read paths with
certainty: A `I V I V I`, B `i V ii° V i`, C `I V V I vi`, D `i iv V i VI`.

**The target in the notes.** A 4 = 2, 5 = 3, 6 = 2; C 5 = 2 and the held V 4 = 3 (inside Bob's rank-1 *"ABBA"*); D
5 = 2; B none. **RISE, as held (§13.0), already fails in B**: its lowest rank runs C3 C3 D♭3 E3 F3 over bars 3-7, and D♭3
→ E3 is the harmonic minor's augmented second (Bob's C3 B3). So B's statement is in C4's scope too. A, C and D pass
every reading.

**Bach** (S2, `canonical.db` read-only). In the family's 9 held tonic pedals a chord returns twice at distance (1007/1
bar 4, 1010/1 bar 9), and both returns are re-voiced; no tonic pedal re-sounds a bar at distance 2 or more (0 of 9).
1007/1 1-3's inner strand D3 E3 F♯3 is the only family RISE break. No Bach tonic pedal's top rises by step twice
running (7 of 7). Bach never lifts every rank by a fourth or more into a fresh voicing (0), and never returns a chord as
a uniform transposition of its earlier voicing (0).

**Feasibility (the critic, independently of S1).** A plan exists on all 90 admitted statement paths, under every RISE
reading. It re-sounds no statement bar (holds included), keeps the close voicing as the first bar, keeps the arrival
note-identical, and holds L030 and the census law `close` in all 3,488 walks. It is causal: a bar needs only its own
chord and the past. So §13.0's stop does not fire. **CORRECTED by the design round (§13.2): this holds only with block
lifts allowed. Under decision 2 below, which refuses them, no lawful statement exists on 6 of the 90 registered paths
(and 276 of 4,620 census paths, in every placement), though on none of the four read paths.** **Its costs:**
- **The (d) guard.** It fails at 1 or 2 statement barlines of 4 on every path, never 0: two voicings of one triad
  differ by a chord-tone interval somewhere.
- **The tonic budget.** I has exactly 4 voicings over T under the apex, and the approach's cadential I⁶₄ sounds the
  fourth in about 90% of walks. So a copy-free statement with three tonic bars must sound the approach's upper strands
  over T 18-20 bars before it: a RE-BASSED coincidence, forced on A's certain path.
- **The cheapest plans use two moves Bach never makes at a return:** a block lift of every rank by a fourth or more
  (whose parallel fifths Bob named in C3, C2's *"the parallels are audible"*), and a transposed return.
- **On the certain read paths**, with block lifts and transposed returns refused and the re-bassed coincidence allowed,
  the (d) failures go A 0 → 3, B 2 → 3, C 0 → 1, D 1 → 2. With re-bassing refused as well, A has no plan.
- No simple record-shaped rule is enough. The natural greedy rules either break the arrival's L030 or `close`, or
  dead-end on 1-2 three-tonic-bar paths per placement.

**The session's decisions for the design (under his rulings; told to him):**
1. **The target is every statement re-sound, holds included.** C's 4 = 3 is inside Bob's rank-1 *"ABBA"*.
2. **Refused as moves:** a block move of every upper rank one way by a fourth or more, and a transposed return. Bach
   has 0 of each, and the first writes parallel fifths.
3. **Allowed, and registered as a risk:** a statement voicing sounding again over ANOTHER bass outside the statement
   (the approach's I⁶₄). It is forced for E major. It is a different chord function 18-20 bars later, and no census
   law, backstop or Bob read has named the class.
4. **Kept by construction:** the statement's first bar (the close voicing) and the arrival, note for note. So C4's
   changed bars are the statement's later bars.
5. **Not in scope:** the harmony device Bach uses at the tonic's first return (its seventh added, 1007/1 4, 1009/1 83,
   1010/1 3). It changes the walk, not the register, which is not what he reopened, and 1007/1 1-4 is the L1 watch
   passage.

### 13.2 The design round (2026-09-28): the statement planned whole, and a question owed to him

The round had a brief and a selection criterion, both written before any design; two designs, E1 (a causal record,
bar by bar) and E2 (the statement planned whole), each prototyped and measured; three critics (Chaz, lessons and
rulings, preservation); and the judge's synthesis, the build specification. Those files were deleted with the branch
(§13.3); what follows is their record.

**The fixed policy is infeasible on some paths.** No statement is at once copy-free, RISE-clean and free of block
lifts, with the first bar and the arrival kept, on 276 of the 4,620 census statement paths (every placement has some).
On the registered placements that is 6 of 90 paths: `I ii I V I`, `i ii° i V i` and `i iv i V i`. None of the four read
paths is among them. Four independent derivations agree path for path. The certificate is two bars: the pre-dominant is
left with only its close voicing, and the returning tonic then has none. §13.1's feasibility sentence is corrected
above.

**The judge's decision:** build E2's mechanism. At the statement's first bar the surface chooses one lawful sequence for
the whole statement over the grid's chords: the fewest tops at apex − 1 (E1's key, which keeps B's credited long
line), then the fewest (d) failures, then least motion. The census enumerates it exactly with section state. It gets
a new mandatory per-pedal record, `pedal_plans`: the cello states `{statement: whole, dominant: bar_by_bar, close:
bar_by_bar}`, and the violin states `bar_by_bar` on every pedal (byte-identical, census line for line). The census adds
the laws `returns`, `rise` and `planned_exception`. It was measured on the judge's prototype: 0 re-sounds and RISE 0 on
every registered walk and every census realisation; every bar outside the statement note-identical; the violin 24 of
24 files at 0 bytes; M008 +95 statements over 4 modules, none above 76. E1's causal record is refused: its close entry
is unsafe everywhere, and on C it re-voices the credited bar 3 and adds re-bassed pairs.

**The certain read paths, as predicted** (changed bars; (d) failures, with C3 in brackets):
- A `I V I V I`: bars 3-6; 3 of 4 (0). A +10 soprano leap. The approach's I⁶₄ re-sounds bar 4's strands over B2 (4~24).
- B `i V ii° V i`: bars 4 and 6 only (the two V voicings swap); 4 of 4 (2). The RISE break is cured and the long line
  kept, but a falling augmented second (4→5) and a new parallel fifth (6→7) stay.
- C `I V V I vi`: bars 4-6; 1 of 4 (0). Bar 3 (*"confirmed at bar 3"*) is untouched. No re-bassed pair.
- D `i iv V i VI`: bars 5-6; 2 of 4 (1). The return rises in block with a parallel fifth (4→5), forced under every
  design; this is the class Bob named twice in D. The exit seam into bar 7 now holds.

**The judge's prediction** (a judgement, majority of three reads): P(FIT) A .06, B .35, C .72, D .43; expected 1.56 of
4; P(3 or more) ≈ .13; P(land) ≈ .02-.04. The target goes with certainty in A, C and D. A cannot be the fourth FIT piece:
its *"Ten bars on the tonic"* is the pedal plus the frame's home pin, and its *"rocking"* is the walk.

**STOP 0: the build was to wait for his answer to Q1.** On the 276 paths one thing must give:
- **(a)**, the judge's recommendation: the statement enters high and falls (1010/1 1-9's device), with no voice moving
  more than 4 semitones;
- **(b)**: one block shift of every voice by a fourth or fifth, the first bar kept;
- **(c)**: the walk stops drawing those progressions. That is a harmony change, which he did not reopen, and it is not
  measured.

Neither (a) nor (b) changes a note of the four read paths. Paused here by his instruction (2026-09-28), and Q1 was
never answered.

### 13.3 Shelved (2026-10-05)

**He ruled "shelve it"**, after a summary that set out the judge's odds and the 2026-10-01 process-weight ruling.
Nothing was built: no code, record or test of C4 reached any branch. Under `workflow/git_sop.md`'s parked-work rule
(*"archiving is just creating debt. either we address or delete"*), the branch `s/cello-c4`, its worktree and its
evidence are deleted. So is the C2/C3 evidence folder, which was kept only for C4. This document is the record.

**Why it would not land.**
- The judge put P(land) at about .02-.04, with an expected 1.56 of 4 FIT under a majority of three reads.
- E major cannot be FIT on this target. Its rank-1 *"Ten bars on the tonic"* is the pedal plus the frame's home pin on
  I, and its *"rocking between the same two chords"* is the walk. A statement voicing reaches neither.
- The cure costs smoothness wherever it works. The (d) guard fails at 1 or 2 more barlines per statement. B keeps a
  falling augmented second and gains a parallel fifth. D's return rises in block with a parallel fifth, the class Bob
  named twice in D.

**What a later attempt must start from:**
1. **Under the fixed policy, no lawful statement exists on some paths.** The policy is copy-free, RISE as held, no
   block lift, the first bar and the arrival kept. It fails on 276 of 4,620 census paths (`I ii I V I`, `i ii° i V i`,
   `i iv i V i`), so Q1's three exits stand: the entry moves high and falls (1010/1's device, the judge's choice), one
   confined block lift, or a walk cut.
2. **The tonic budget is 4 voicings over T under the apex,** shared with the approach's I⁶₄. A copy-free statement with
   three tonic bars forces a re-bassed coincidence with the approach.
3. **C4 depended on C3's `pedal_holds.statement: never_on_root`.** Under V1's `once` the budget fails 10 of 144
   registered paths.
4. **The measured mechanism** was the statement planned whole, at its first bar, over the grid's chords: fewest tops
   at apex − 1, then fewest (d) failures, then least motion, with section state in the census. A bar-by-bar causal
   record (E1) was refused: its close entry was unsafe in every placement, it added unforced re-bassed copies (P .83
   against .18), and on E♭ it re-voiced the credited bar 3. **Do not re-propose E1's causal record** (§6.4).
5. **What the target needs that a voicing cannot give:** the harmony device Bach uses at the tonic's first return,
   its seventh added (1007/1 4, 1009/1 83, 1010/1 3). That is a walk change he has not reopened, and 1007/1 1-4 is the
   L1 watch passage.

## Evidence index

**The evidence folders named in this index and in the sections above no longer exist.** They are C1's session
scratchpad, `output\c2\` and `output\c3\` (kept in `serenda-wt\_archive\cello-c2` until C4 was shelved), and C4's
`output\c4\`. The text of §7-§13 carries every number they held; a path below is a citation of where a number was
measured, not a file to open.

**C3** (§12; `output\c3\`): the study `study\` (`V1_copies_code.md`, `V2_bach_repeats.md`, `journal\`); the designs
`design\E1_constraint\`, `design\E2_line\`, the critiques `design\critique_chaz.md`, `critique_lessons.md`,
`critique_preserve.md` with their evidence, the judge's `design\SYNTHESIS.md` and `design\judge\`; the build
`build\build_log.md`, `build\measurements.md` (M1-M10) and its raw outputs `build\m\`, `build\lines\`,
`build\census\`, `build\probes\`, `build\gate\`, the tools `build\tools\` (`gate.sh`, `reach_unregistered.py`,
`census24.py`, `expect_cello.py`, `c3_expect.py`, `vprobe.sh`); the registration (§12.3) `build\registration\`
(`register.py` → `registration.txt`, `registration.json`, `draw_lines.txt`; `check_expect.py` → `check_expect.txt`;
`seams.py` → `seams.txt`; `probes.sh` → `probes\`, 14 non-registered probes composed once each with their anti-copy
reports; `compare_probes.py` → `compare_probes.txt`, 14 of 14 equal) and `build\prediction_c3.txt`, written first.

**The C2 registration** (§11.3; `output\c2\build\registration\`, and `output\c2\build\prediction_c2.txt` written
first):
- `register.py` → `registration.txt`, `registration.json`, `draw_lines.txt` (the L1 Frame lines through `plan_spine`,
  the exact fixed bars, the landmark lists, the alternates);
- `seams.py` → `seams.txt` (the leaps and the bass at every seam with a fixed side; the tops);
- `probes.sh` → `probes\` (14 non-registered probes composed once each, and their anti-copy reports);
- `compare_probes.py` → `compare_probes.txt` (14 of 14 equal);
- `probes_keysig\` (the G♯ minor probes after `f35c20ac7`).

**The read** (commit 8, §7.16; `scratchpad\c1\`): `prediction_c8.txt` (written first); `compose\` (the four pairs'
outputs, `log_*.txt`, `anticopy.txt`); `compare_c8.py` → `compare_c8.txt`; `bob\piece_A.note` … `piece_D.note`,
`bob_c1_key_PRIVATE.txt`; `adjudication.md` (Chaz; Bob's four reads quoted); `render_README.md`.

**The registration** (commit 7, §7.15; `scratchpad\c1\`): `prediction.txt` (written first); `preregister.py` →
`draw_lines.txt`, `registration.txt`; `placements.py` → `placements.txt`, `placements.yaml`; `compare.py` (against the
expectation file and §7.13's lists).

**This revision** (`scratchpad\design\reviser\`; prototype `reviser\tree` = `S\tree` plus three dormant switches
(`WALKER_ENTRY`, `FREE_BASS`, and the variant slice `cello_r1`), run through `reviser\run.sh`, which asserts that
`common.constants` resolves under the export before any script runs):
- `scripts\patch_entry.py`, `patch_rise.py` (the dormant switches); `scripts\m1_probe.py` (M1's bass line and top);
  `scripts\lessons_probe.py` (the lessons critic's probe); `scripts\census.py` (M's, plus an all-keys mode for the
  violin);
- `out\registered_final.txt`, `probe_final.txt`, `census_gate_final.txt`, `anticopy_final.txt` (the registered gate);
- `out\violin_census_all24.txt` (the violin's 24-tonic census on the generalised engine);
- `out\probe_entry_third.txt`, `registered_entry_third.txt`, `late_third.txt` (the walker-entry alternative);
- `out\probe_rise.txt`, `m1_rise.txt`, `m1_base.txt`, `census_gate_rise.txt`, `census_all24_rise.txt` (the rising free
  bass);
- `out\census_gate_r1.txt` (the half-bar pin cycle: the backstop fires);
- `out\late_fifth.txt`, `alternates.txt`, `alternates2.txt` (late majors; the pre-registered alternates).

**The critics:** `critique_lessons.md` (+ `L\lessons_probe*.txt`, `replacements_*.txt`); `critique_chaz.md` (+
`chaz\out\`: `bach_real_today.txt`, `bach_check_f3.txt`, `bach_check_cello.txt`, `census_gate.txt`,
`census_all24.txt`, `registered.txt`, `violin_base`, `violin_tree`, `weave_base`, `weave_tree`, `cello_c1`; 
`chaz\closure.py`, `g2_check.py`, `g2_patch.py`, `roundtrip.py`, `m008.py`); `critique_preserve.md` (+ `preserve\`: `base`,
`c1`, `c3`, `out\violin_*`, `out\cello_*`, `scripts\screen.sh`).

**The synthesis** (`scratchpad\design\S\`; prototype `S\tree` = M's `tree`):
- `scripts\patch_third.py` → the G8 `member: third` prototype (env `DEP_THIRD`);
- `scripts\census.py` (M's) → `out\census_gate_base.txt` (M's records), `out\census_gate_third.txt` (G8),
  `out\census_all24_third.txt` (all tonics, 3 m 40 s);
- `scripts\sweep_diff.py` → `out\sweep_diff.txt` (M's sweep vs G8: identical walks, realisations, identical-bar weight);
- `scripts\registered.py` (M's) → `out\registered_fsm.txt`, `out\registered_third.txt`;
- `scripts\anticopy.py` (M's) → `out\anticopy_gate.txt`;
- `scripts\clock_invariant.py` → `out\clock_invariant.txt` (G2 vs M's invariant on the must-rejects);
- `scripts\m008.py` (A's) → `out\m008.txt`.

**The music design** (`scratchpad\design\M\`): `M_music.md`; `frame.yaml`, `passages.yaml`, `_population.yaml`;
`scripts\patch_engine{,2,3,4}.py`, `patch_violin.py`, `violin_screen.sh`, `place_all.py`, `census.py`,
`registered.py`, `variant.py`, `reg24.py`, `spacing{,2}.py`, `bach_reg.py`, `bach_check.py`, `heads44.py`;
`out\violin_before`, `violin_after{,2,3,4}`, `violin_census_proto.txt`, `place_all24.txt`, `census_all24.txt`,
`registered.txt`, `engine.diff`.

**The architecture design** (`scratchpad\design\`): `A_arch.md`; `A_arch\coords_probe.py` → `coords_probe_out.txt`;
`A_arch\m008.py`.

**The study** (`scratchpad\study\`): `A_violin_anatomy.md` (+ `scripts\cello_place.py`, `cello_bars.py`,
`summit_fill.py`), `B_cello_corpus.md` (+ `scripts\lib.py`, `scan.py`, `frame.py`, `idiom.py`, `hold.py`, `dumps\`),
`C_cello_ear_rulings.md` (+ the transcript scripts), `D_code_map.md` (+ `imports.py`, `reach.py`, `trim.py`,
`orphans.py`), `E_gates_coordination.md` (+ `closure.py`).
