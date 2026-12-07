# Spec: fingerprints W7 — the subject frame (the double gate measured, a rung per length, the length drawn)

**Status (2026-09-22):** PARTLY BUILT. Option 1 as ruled and done 2026-09-21 is on `master`: the
alignment gate's TAIL clause is relaxed (`6093bbd7f`; `algorithmic_fingerprints.md` §4 W7), beside
the certifier fixes #0500, #0509, #0511 (`e255c0bb4`) and #0519 (`911f170dc`) and #0497's draw
repair (`74bd3d04d`: the blind draw reads both manifest spans).
On 2026-09-22 none of it reached a composed note: compose reads the manifests, and all six
`subject_prizes.yaml` then dated from `fd28ee68f` (2026-09-17). Against the live certifier they
differed by **1,546 stretto offsets** (406 recorded, 1,756 live: 1,448 gained, 98 lost —
`workflow/todo.md`), and the three 2-bar frames held one prize between them (charter §4 W7).
[Current, re-read 2026-12-07: the library has since been re-swept on the live certifier — all six
frames re-swept and re-layered (`6ced6e124`, 2026-10-07), then rebuilt by the meter-agnostic sweep
(the test11 run, promoted `2fd55c4da` and `be6217363`, 2026-11-30) — and now holds 13 frames (3/4,
4/4 and 6/8 at one and two bars, 12/8 at one bar, the two 4/4 line frames, and four 3-voice frames)
under `data/counterpoint/subjects/`. Compose still reads each frame's `subject_prizes.yaml`
(`subject_source_dcp`), so the certifier fixes above now reach composed notes; the 1,546-offset and
one-prize figures are the 2026-09-22 measurement and were not re-taken. The pipeline the frames now
come from is `data/counterpoint/subjects/_readme.md` § "Current sweep".] §2–§9 are NOT built. **Ruled 2026-09-22** (`algorithmic_fingerprints.md` §5.1), in this order: the
certifier's parallel-unison admission (duetto G/1007 bar 23) is FIXED first (item 5); then the
six-frame re-sweep runs NOW, not after W4, a second sweep accepted if W4 later moves the legal set
(item 3); Bob ranks the demos across inventions and duetti and the operator receives the winners'
renders (item 4 — replaces the operator's blind ranking in §7 and §11). §6's length series is
answered by the thin-genre rule (item 8); whether the invention's close owes a stretto is decided
after the re-sweep (item 7). §2, §3's deeper sweeps, §4 and §10 rest on the double-gate premise
refuted 2026-09-21 (a note at each). Original status: specification, nothing built (2026-09-18),
session S5. The common contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.
`counterpoint_solver_legal_set.md` and `data/counterpoint/subjects/_readme.md` are the live subject
authority.

**Rulings (2026-09-18, approved):** option 1 then option 2 as the standing rule — deeper complex
sweeps of the 2-bar frames with the double gate measured per gate, the criteria decision made on those
numbers; then a genre-declared rung PER LENGTH, throwing at source when the frame has none (L021),
never a runtime step-down; and every imitative genre draws its subject length from its slice through
`brief_resolver_subject_length` (the duetto and sinfonia from their own promoted tables, ruling 5).
[2026-09-22: option 1's measurement found the 2-bar zero was neither the answer gate nor sweep
depth but the alignment gate's tail clause, which was relaxed (`6093bbd7f`; charter §4 W7, option 1).
The duetto's and sinfonia's tables: `algorithmic_fingerprints.md` §5.1 item 8 — a genre draws its
OWN mined table where its evidence suffices, else the `inventions` table as a proxy declared in its
genre YAML.]

**What the extraction corrected (read before anything else):**
1. There is no `--frame` flag. The frame is the tuple (`--metre`, `--length-bars`, `--harmonic-rhythm`,
   `--voices`, `--invertible`) of `tools/dcp/dcp_subject_search.py`; `--configs` runs a SKELETON campaign
   (`subject_dcp_campaign.run_campaign` hard-codes `skeletons=True, seeds=0`), the wrong mode for
   prize-mining — the committed sweeps are seed sweeps (`tools/dcp/dcp_resweep_all.cmd`).
2. R6's "4,151 / 1,407 invertible" are `invertible_all_three`; `invertible_subjects` are 4,264 and
   4,270. The mirror gate is not the starving one (`with_inversion_stretto` 61/62/3 against
   `with_stretto` 3/3/2).
3. Step 0 item 9 is NOT measurable from any committed artefact: `viable_stretto_offsets` `continue`s
   past the answer evaluation whenever the self evaluation fails and returns only the self result; no
   header tally separates the gates; the manifest lists 500 rows. The measurement is a sweep-side
   tally (§2), not a re-rank.
4. "Throwing at source when the frame has none" already exists (`subject_source_dcp_select.py`
   rung-pool assert). What does not exist is a rung PER LENGTH: `intricacy` is one scalar per genre,
   and the resolver refuses any rung above `ordinary` on `invertible: false`.
5. Only `invention.yaml` carries `subject_length_source`; `duetto.yaml` and `sinfonia.yaml` pin
   `subject_length_bars: 1`; no `data/mined/duetti/` or `sinfonias/` `subject_length.yaml` exists
   (S0's T1 makes them). [2026-09-22: both exist since `b5c6baace`, re-mined `f6e59269d`: duetti
   `bars: {1: 1, 2: 1, 8: 1}`, sinfonias `bars:` empty. Neither genre YAML names a
   `subject_length_source` yet.]
6. The blind-ranking builder lives in a pruned worktree's `output/` (untracked), not under `tools/`;
   `dcp_render_entry.py`'s names are not blind; `_readme.md` documents a `--stem` flag that does not
   exist; `subject_demo.py` recomputes the mirror-stretto sections WITHOUT `subject_alteration` while
   the manifest row passes it (a minor prize may demo a different mirror set than it records).
   [2026-09-23: the demo half is fixed, and `--stem` now EXISTS -- built rather than struck from
   the readme, beside `--committed`, the in-place refresh a renderer change owes (§7).]

**Responsibility:** the per-gate tally in the sweep (§2); the deeper sweeps and their promotion (§3);
the criteria decision procedure with both mechanisms ready (§4); the rung per length (§5); the length
draw for every imitative genre (§6); the blind-ranking tool under `tools/` and the demo-fidelity fix
(§7); the duplicated constants and the stale throw message (§8); tests; docs.

**Prerequisites:** S0's T1 promoted for `duetti` and `sinfonias` (§6 only). W4 landed or not: a
sweep's `provenance.json` `git_rev` says whether the beat-octave law (W4 §4.4) was in the solver;
the index's build order runs the deeper sweeps AFTER W4 when the sessions are sequential, so the
committed rows are certified under the same legal set the campaign ends with. [2026-09-22:
superseded — the re-sweep runs NOW, before W4, and a second sweep is accepted if W4 moves the legal
set (`algorithmic_fingerprints.md` §5.1 item 3). §6's T1 promotion is answered by §5.1 item 8.]

---

## 1 · Scope

### 1.1 In scope

`subject_generator/subject_dcp_stretto_offsets.py` (unchanged contract; a sibling adds the per-gate
read), a new `subject_dcp_stretto_gates.py`, `subject_dcp_search.py` (74/80: at most 2 statements
here; the rest in the sibling), `subject_dcp_report.py` (51/80: the three header lines in
`_emit_header`, +3), `subject_dcp_report_survivor.py` (76/80: the two new row blocks in
`_emit_offsets`, +2 → 78; `_MANIFEST_PRECISION` and the row emitter live HERE), `subject_dcp_promote.py`
(`_SWEEP_COUNT_KEYS`), `subject_dcp_result_rank.rung_of` and `subject_source_dcp_select._meets_intricacy`
(the twin, one test holds them equal), `brief/brief_resolver.py` (grandfathered at 90; new logic goes
in a new module), `brief/brief_keys.py`, `common/domain_brief.py`, `data/genres/{duetto,sinfonia,
invention}.yaml`, `tools/dcp_blind_demos.py` (new), `midi/subject_demo.py`, docs.

### 1.2 Out of scope, deliberately

- The joint product (retired by blind ranking 2026-09-15; promotion refuses `product: joint`).
- The stretto criteria's constants (`STRETTO_MIN_QUALITY`, `_MIN_OVERLAP_CHECKS`, `_SEMITONE_COST`,
  the consonance sets, the richness weights) — python literals that the index's "thresholds are
  data" clause would move under `data/` (the prelude-voices branch's finding on python tables of
  thresholds, pending integration and renumbering); they move ONLY if the criteria ruling (§4)
  changes one of them, and then all of them, in one commit.
- The 3-voice frame's sweep depth (its units are the layered sweep's; 199 admitted at 2 bars); it is
  re-swept for the tally only.
- Any subject SELECTION heuristic (the operator's ear ranks; `_rank_key` is unchanged). *(Superseded
  2026-09-29 by operator rulings R5 and Q2, `docs/Tier3_Design/subject_quality_first.md` P8: the key is
  renamed `_capability_key` and now chooses only which countersubject a subject keeps; the library lists
  its subjects quality first -- fault-free before faulted, then head class, note count and sweep order --
  so the rung no longer orders subjects.)*

---

## 2 · The per-gate tally — `src/subject_generator/subject_dcp_stretto_gates.py` (new)

> [2026-09-22: NOT BUILT, and its premise is REFUTED. The double gate (self against answer) was not
> what starved the 2-bar frames: `_follower_onsets_aligned` refused 88.5 % of the 1-bar frame's and
> 97.2 % of the 2-bar frame's candidate delays before either gate judged a vertical
> (`algorithmic_fingerprints.md` §4 W7 "The fact (R6)", and §9). `tools/research/probe_stretto_gate.py`
> (`6093bbd7f`) already censuses the self / answer / mirror passes read-only. Whether this sweep-side
> tally is still wanted is unsettled.]

```python
@dataclass(frozen=True)
class StrettoGates:
    self_offsets:   tuple[OffsetResult, ...]     # every candidate delay viable subject-vs-subject alone
    answer_offsets: tuple[OffsetResult, ...]     # every candidate delay viable subject-vs-answer alone
    both_offsets:   tuple[OffsetResult, ...]     # == viable_stretto_offsets(...) (the self results at delays viable on both)
    @property
    def self_only(self) -> int: ...              # len(self) - len(both)
    @property
    def answer_only(self) -> int: ...
def stretto_gates(*, subject_degrees, subject_durations, answer_degrees, answer_durations, metre, key,
                  subject_alteration=None, answer_alteration=None) -> StrettoGates
    """The two gates evaluated INDEPENDENTLY over the same candidate grid (_leader_onsets, the
    half-span bound), each through evaluate_stretto_offset with the alterations viable_stretto_offsets
    passes. `both_offsets` is asserted equal to viable_stretto_offsets(...) on the same inputs -- the
    tally never redefines the prize."""
```
`evaluate_pair` stamps `DcpSubjectResult.stretto_gates: StrettoGates | None = None` (one statement)
and keeps `stretto_offsets = gates.both_offsets`. `write_dcp_manifest`'s header gains, beside
`with_stretto:`, the lines `with_self_stretto:` and `with_answer_stretto:` (the count of results with
a non-empty list of each), and `with_both_stretto:` equal to `with_stretto:` (named so the reader
sees the identity); `_SWEEP_COUNT_KEYS` gains the three plus `with_inversion_stretto` and
`invertible_subjects` (the extraction's missing provenance). Each row emits `self_stretto_offsets:` and
`answer_stretto_offsets:` beside `stretto_offsets:` (`subject_dcp_report_survivor._emit_offsets`,
at `_MANIFEST_PRECISION`); `pair_from_survivor`
ignores the two new row keys (the pair's `stretto_offsets` stays the both-gated list — the deploying
side and the attestation are unchanged until §4 rules).

---

## 3 · The deeper sweeps and their promotion

> [2026-09-22: the DEEPER sweeps are superseded in substance — option 1's measurement found the
> 2-bar zero was neither the answer gate nor sweep depth (charter §4 W7). What stands is the
> six-frame re-sweep and promotion on the live certifier, ruled NOW (`algorithmic_fingerprints.md`
> §5.1 item 3, after item 5's certifier fix); not run. The committed rows are still `fd28ee68f`'s.]
> [2026-12-07: the re-sweep has run — `6ced6e124` (2026-10-07, all six frames), then the
> meter-agnostic test11 sweep promoted 2026-11-30 (status line). The recipe below is the
> 2026-09-18 seed-sweep record; the current commands are `data/counterpoint/subjects/_readme.md`
> § "Current sweep".]

From the main checkout (the library is committed data; `_readme.md` § "Historical re-sweep after 2026-09-17"):

```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --length-bars 2 --seeds 400 --seed-base 0 --out output\resweep\4-4_2bar_bar_2v
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --length-bars 2 --seeds 400 --seed-base 0 --invertible false --out output\resweep\4-4_2bar_bar_2v_line
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src output\resweep --dest data\counterpoint\subjects
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --voices 3 --length-bars 2 --out output\resweep3
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src output\resweep3 --dest data\counterpoint\subjects
```
In THAT order: the 3-voice sweep layers onto the COMMITTED 2-voice invertible frame
(`subject_dcp_layered` reads `LIBRARY_ROOT / <frame> / subject_prizes.yaml` and asserts "sweep +
promote the 2-voice invention frame first" — `tools/dcp/dcp_resweep_all.cmd` and `_readme.md` fix the
same order), and `output\resweep3` is promoted by its own command. **No finalize step:** a complete
run names every row itself (`write_top_n` → `survivor_stem` for every ranked survivor, `prize_*` /
`subject_*` by `is_prize`), and promotion admits a prizeless, fully-named frame (`_refuse_unfinalized`
refuses only unnamed rows — the committed `4-4_2bar_bar_2v` has `prize_count: 0` and 500 named
`subject_*` rows); `finalize_manifest` belongs only after a KILLED run and throws on a prizeless
manifest — running it here only throws. `--seed-base 0` keeps the existing rows' seeds inside the
deeper sweep (the seeds 0–99 compose the same subjects; the LISTED set may change because rank
depends on the pool — `_readme.md` already records this). **The 1-bar frames, two cases** (the
sweep's provenance `git_rev` records which ran): with W4 NOT landed, a re-sweep on the same seeds
lists byte-identically and the tally is free; with W4 landed first (the index's order), the
countersubjects re-solve under the new law, the 1-bar frames' LISTED rows DO move (the 2026-09-17
re-sweep kept 144 of 500 for the same reason), the invention's and duetto's drawn subjects change, and
§7's blind ranking must cover the 1-bar frames too. Timings recorded in `_readme.md`.

**The numbers go into the campaign doc §3 item 9** per 2-bar frame: `with_self_stretto`,
`with_answer_stretto`, `with_both_stretto`, `with_inversion_stretto`, `invertible_all_three`,
`prize_count`, and the same for the 1-bar frames as the control.

---

## 4 · The criteria decision — the procedure, with both mechanisms ready

> [2026-09-22: never asked. Its prediction and both options rest on the double-gate premise refuted
> 2026-09-21 (see §2's note).]

**Prediction (falsifiable):** on the 2-bar 2v frame `with_self_stretto` is at least an order of
magnitude above `with_both_stretto` (3) — the answer gate starves the frame — OR it is within a factor
of two of it — the self gate starves it and no deeper sweep or criteria change on the answer side
helps. Whichever holds, the number is written before the ruling is asked.

**Ruling asked on the numbers (one of):**
- (a) **Keep the double gate.** No code change beyond §2; the 2-bar frames' ladder tops at
  `tour_de_force` where a self-and-answer stretto exists, else `rich`; §5 declares the rung.
- (b) **The self gate defines "stretto" for the rung; the answer stretto is a separate capability.**
  ONE commit changes every reader of the both-gated list: `rung_of` and `_meets_intricacy` read
  `self_stretto_offsets` (the row key); `is_prize` likewise; `evaluate_pair`'s stamping (§2's
  `stretto_offsets = gates.both_offsets` becomes the self list); `result_from_survivor`
  (`subject_dcp_render.py`, which rebuilds `DcpSubjectResult.stretto_offsets` from the row and is
  what `finalize_manifest` and `dcp_rerank_manifest` name rows through — left out, the sweep names by
  the self list while the finalizer recomputes from the both list and refuses the first row whose
  rung differs); `GeneratedSubjectPair.stretto_offsets` carries the SELF list and
  `pair_from_survivor` reads the row's `self_stretto_offsets`; a new `answer_stretto_offsets` field on
  the pair (`common/domain_subject.py` 77/80 — fits) is what the exhibition may deploy for a stretto
  whose follower is the ANSWER (W2's ledger reads it where the schedule's stretto is answer-led;
  `device_attest` owes it only when the pair carries it) — built INLINE in the
  `GeneratedSubjectPair(...)` call of `pair_from_survivor` (that function is exactly 30/30: a new
  local is a violation). The manifest header criterion comments (`_CRITERION_INVERTIBLE`) and
  `subjects/_readme.md` § prize definition state the new gate.
Under (b) the committed frames are RE-SWEPT to re-list (a changed rung query is re-listed only by a
sweep: `finalize_manifest` preserves every row body and stamps only null stems, `_names`
REFUSES a named row whose rank changed, and `dcp_rerank_manifest.py` writes nothing). *(2026-09-29:
`_subject_names` no longer exists. Its check is `_names`, over BOTH spans -- the `subjects:` span by
position, the `prizes:` span at `prize_ranks` (a listed prize's ranked copy, else its name's `NN`,
which must lie beyond the listed span), because under the quality-first order a grail's place in the
prize span is not its rank; `data/counterpoint/subjects/_readme.md` § 2 · finalize.)* Under (a)
nothing re-lists. No third option is built.

---

## 5 · The rung per length — `intricacy_by_length`

Genre YAML (grammar: a mapping of positive int bars → a member of `INTRICACY_LEVELS`):
```yaml
# duetto.yaml
intricacy: grail                    # the rung when no per-length entry applies (the 1-bar frame today)
intricacy_by_length: {1: grail, 2: tour_de_force}   # W7 (2026-09-18): the rung PER DRAWN LENGTH; a length absent here reads `intricacy`
```
- `brief_keys.py`: `intricacy_by_length` registered (#0380); `grammar.md` § `intricacy` gains the
  sibling; `data/genres/_readme.md` likewise.
- New `src/brief/brief_resolver_intricacy.py`: `resolve_intricacy(*, merged: dict, brief: dict,
  subject_length_bars: int) -> str`: the brief's `--intricacy` pins; else `intricacy_by_length
  [subject_length_bars]` when the key is present in the mapping; else `intricacy`; the result asserted
  in `INTRICACY_LEVELS`; a mapping with a non-int key or a non-rung value refuses naming the genre
  file. `brief_resolver.py` (grandfathered at 90; NEVER grows) changes at net zero, measured
  directly since lawcheck will not gate it: after the `journey` local, hoist
  `subject_length_bars: int = resolve_subject_length(merged=merged, brief=brief, seed=journey.seed,
  declared=genre.knobs.subject_length_bars)` (+1; today that call sits inline in the
  `ResolvedBrief(...)` construction); replace the TWO statements that read `intricacy` today (the
  assignment and its `INTRICACY_LEVELS` assert, which moves into the new module) with the single
  `intricacy: str = resolve_intricacy(merged=merged, brief=brief, subject_length_bars=subject_length_bars)`
  (−1); pass `subject_length_bars=subject_length_bars` into `ResolvedBrief`. `_resolve_invertible` is
  UNCHANGED: it already receives the `intricacy` local, so its refusal (a rung above `ordinary` on
  `invertible: false`) reads the resolved rung by construction — an invention line frame at 2 bars can
  only ever declare `ordinary`/`solo`; the invention declares no mapping.
- The draw is unchanged: `_select_row` throws when the frame has no row at the resolved rung
  (message extended to list `grail`: "ordinary < rich < tour_de_force < grail"). A declaration, never
  a step-down. The `sinfonia` declares `intricacy_by_length` only after its 2-bar 3v frame promotes at
  a rung above `ordinary`; until then it stays undeclared (`ordinary`).
- The attestation stays consistent by construction (`device_attest` owes schedule ∩ certification): a
  `tour_de_force` row has no mirror offsets so `owed_mirror` is False; W2's ledger builds from the
  row's certified set. `duetto.yaml`'s `deploy_mirror_stretto: true` needs no change; its comment
  says a 2-bar draw exhibits what the row certifies.

---

## 6 · The length drawn by every imitative genre

> [2026-09-22: the series question is ANSWERED by `algorithmic_fingerprints.md` §5.1 item 8 — a
> genre draws its OWN mined table where its evidence suffices, else the `inventions` table as a proxy
> DECLARED in its genre YAML (duetti `{1: 1, 2: 1, 8: 1}`, sinfonias empty). Not built:
> `duetto.yaml` and `sinfonia.yaml` still pin `subject_length_bars: 1` with no source.]

After S0's T1 has produced and the operator has seen `data/mined/duetti/subject_length.yaml` and
`data/mined/sinfonias/subject_length.yaml` (ruling 5: promoted only then): `duetto.yaml` gains
`subject_length_source: duetti`, `sinfonia.yaml` `subject_length_source: sinfonias`, and both KEEP
`subject_length_bars: 1` beside it with the invention's own comment ("what a reader without the draw
sees"): `ImitativeModel.resolve_knobs` refuses a genre file without a positive-int
`subject_length_bars` at genre load, before any draw, and `resolve_subject_length` pins only on the
BRIEF's key — once a source is named the genre literal is the declared fallback the draw overrides
at resolve time (as `invention.yaml` already does). `resolve_subject_length` is unchanged (it already
validates the folder name and draws by `bars:` shares with `SEED_SUBJECT_LENGTH_SALT`). A drawn
length whose frame has no row at the resolved rung throws at
draw time naming the frame and the rung — the operator sees it on the first compose, which is the
design (L021). The invention keeps `subject_length_source: inventions` (4:2).

**Consequence stated:** the duetto composes on a 2-bar subject for the share T1 measures; the
exhibition (W2) then has the tail zones (W6) and whatever the 2-bar row certifies.

---

## 7 · Blind ranking — `tools/dcp_blind_demos.py` (new, ≤ 80) and demo fidelity

> [2026-09-22: BOB ranks, across inventions and duetti; the operator receives the winners' renders
> (`algorithmic_fingerprints.md` §5.1 item 4). Not built: no `tools/dcp_blind_demos.py`.
> 2026-09-23: demo fidelity is BUILT, in two halves. The mirror sections read the pair's certified
> `inversion_stretto_offsets` instead of recomputing them (`10cf610bf`), which supersedes passing
> `subject_alteration` to a recompute. And in both the direct and the mirror stretto the LEADER plays
> `counterpoint.stretto_tail.lead_line` -- its statement, then cs1's tail over the follower's
> overhang -- the line the composer plays and the certifier judges, where it used to stop at its
> statement and so could sing a stretto the composed piece fails (`prize_Am_71_05`). The triple
> demo's strettos stay statement-only: the sinfonia composes through the weave, whose stretto has
> no tail. The committed library is refreshed to it (`tools\dcp\dcp_render_entry.py --committed`, which
> replaces a demo only where its `.mid`/`.note`/`.yaml` moved): exactly the 2-voice rows with a
> stretto moved and nothing else did -- 1-bar 382/382, 1-bar line 63/71, 2-bar 20/20, 2-bar line
> 0/20, both 3-voice frames 0 (272, 20). `--stem`, which `_readme.md` documented and the tool
> lacked, is BUILT rather than struck from the readme. Blind Bob on two refreshed demos passed the
> direct stretto's tail and refused the MATERIAL the demo now exposes -- the mirror stretto's tail,
> a pairing's held strong-beat fourth, the exchanges it inverts into -- recorded with the evidence
> in `algorithmic_fingerprints.md` §4 W7 and owed there.]

```
.venv\Scripts\python.exe tools\dcp_blind_demos.py --manifest data\counterpoint\subjects\4-4_2bar_bar_2v\subject_prizes.yaml --manifest data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --per-mode 5 --span prizes --seed 1000 --out d:\downloads\serenda\w7_blind --key output\w7_blind_key.csv
```
Frames are ARGUMENTS (M010); `--span prizes|listed`; rows drawn per mode with `random.Random(--seed)`
(the draw of WHICH rows — not the music); rendered through `pair_from_survivor` +
`subject_writer_midi.write_mid` at `--tempo 110`; file names `secrets.token_hex(3) + ".mid"`,
shuffled; the key CSV (`file,manifest,stem,seed,home_mode,subject_degrees,subject_pitch_levels,gesture`)
written OUTSIDE the listening folder (the tool refuses a `--key` inside `--out`). The protocol of
`sg_engaging_subjects_solution.md` §4.6, now repeatable. Listening condition: harpsichord,
Werckmeister III, A4=415.

**Demo fidelity first:** `midi/subject_demo.py` passes `subject_alteration=pair.subject_alteration`
to `viable_inversion_stretto_offsets` in both places (the sweep/manifest already do), so a minor
prize's demo shows the mirror set its row records. `_readme.md`'s `--stem` line is corrected to the
real `--prizes/--ranked` flags. [2026-09-23: superseded as written -- the mirror set is READ, not
recomputed, and `--stem` was built instead (the note above).]

---

## 8 · Housekeeping in the same commit

- `_RICH_DISTANCES` and `_WEAVE_VOICE_FLOOR` are defined twice: `subject_source_dcp.py` defines both
  and reads NEITHER (their only readers are in `subject_source_dcp_select.py`, which has its own
  definitions) — the two dead definitions and their comments are DELETED; nothing is imported.
  [Done at the parts core's K10 (nvoice_parts.md S10.6 item 124), where `subject_source_dcp_select.py`'s own
  `_WEAVE_VOICE_FLOOR` also went: its arch gate keys on the frame manifest's line count, `WEAVE_LINE_COUNT`.]
- `tools/dcp/dcp_frames.yaml` header ("the invention's subject frame") corrected: the invention draws
  the line frame.
- `domain_brief.py` `invertible` comment ("No line frame is built yet") and `grammar.md:241-245`
  corrected: two line frames are promoted.
- `docs/Tier4_Specs/subject_library.md` and `subject_generator.md` deleted per their own banner
  (superseded, "scheduled for deletion after Stage G"); every reference to them repointed to
  `counterpoint_solver_legal_set.md`.

---

## 9 · Tests

- `tests/subject_dcp_stretto_gates_test.py` (new): `both_offsets == viable_stretto_offsets(...)` on
  the plumbing fixture (`[1,1,1,1]` / `[1,5,1,3]` in 3/4 and a 4/4 pair); a subject viable self-alone
  but not answer-alone (authored: the answer's altered 5th makes the overlap dissonant) counts in
  `self_only`; the independent-oracle idiom of `tests/inversion_stretto_test.py`.
- `tests/subject_dcp_report_test.py`: the three new header tallies; `tests/subject_dcp_promote_test.py`
  / `subject_dcp_provenance_test.py`: the new provenance keys.
- `tests/subject_dcp_search_test.py::check_rung_of_agrees_with_the_committed_row_query` extended over
  the per-gate capability combinations (under ruling (b): the self list drives the rung; the answer
  list does not).
- `tests/brief_resolver_intricacy_test.py` (new): the mapping resolves by length; a length absent
  falls to `intricacy`; `--intricacy` pins; must-reject a non-int key, a non-rung value, a rung above
  `ordinary` resolved on `invertible: false`.
- `tests/subject_source_dcp_test.py`: the empty-rung throw names all four rungs.
- `tests/subject_length_draw_test.py`: a second genre's table through `mined_bar_shares` (idiom
  unchanged).
- `tests/dcp_blind_demos_test.py` (new): the key is refused inside the listening folder; the file
  names carry no rank/mode/seed; the same `--seed` draws the same rows.
- `tests/duetto_devices_test.py`: a `tour_de_force` row makes `owed_mirror` False (already the
  contract; pinned).
- `tests/compose_intricacy_flag_test.py` unchanged (the roster-genre idiom).

---

## 10 · Predictions

> [2026-09-22: the first two bullets rest on §2's tally and §3's deeper sweeps, whose premise is
> refuted (see §2's note).]

- The tally header on every frame: `with_both_stretto == with_stretto` (identity); on the 1-bar 2v
  frame `with_self_stretto >= 93`.
- The 2-bar 2v frame after 4× seeds: `invertible_subjects` ≈ 4 × 4,264 (the composed-subject count
  scales with units); the prize count is whatever it is and is recorded; `prize_count > 0` is NOT
  predicted.
- Duetto G/1 after §6 (seed 1 draws 1 or 2 bars by the duetti table): the trace's `L1 Subject` line
  names the frame and the rung; the external re-assessment runs on it (index §4).

---

## 11 · Gate and docs

The index matrix (duetto and invention cells; the sinfonia's 1-bar draw unchanged until its table
promotes); the tests above; lawcheck `--new-only`; M008 measured on `subject_dcp_search.py` (≤ 80
after its two statements), `brief_resolver.py` (no growth), the new modules; the blind ranking is the
ear gate for the subjects the frames now list (the operator ranks; the key is read after) [2026-09-22:
Bob ranks, the operator receives the winners' renders — `algorithmic_fingerprints.md` §5.1 item 4]. Docs:
`counterpoint_solver_legal_set.md` §12 (item 4's ladder lists all five rungs; the per-length rung;
the gate tally; ruling (a)/(b) recorded), §20 (the deeper sweep under the span law);
`subjects/_readme.md` (sweep table and frame bullets re-numbered from the new `provenance.json`; the
tally section; the `--stem` correction; the campaign-mode note; the rule that a complete sweep names
its own rows and `finalize_manifest` is for killed runs only); `duetto_genre.md` §1.4 (moved refs),
§2.3 and §5 title (stale 2-bar/16-grail/`prize_C_65_00`
text replaced by the live frame facts), §4.2 (the attestation on a lower rung); `brief_resolver.md`
(the two resolvers); `grammar.md` (`intricacy_by_length`, the `invertible` comment);
`data/genres/_readme.md`; `duetto.yaml`/`sinfonia.yaml` comments (line 54's "the 2-bar frame carries
only major grails today" removed); `sg_engaging_subjects_solution.md` §6/§8 (the length draw for every
imitative genre; the repeatable blind tool); `subject_dcp_stretto_offsets.py` / `subject_dcp_search.py`
docstrings and `_CRITERION_*` comments if ruling (b); `algorithmic_fingerprints.md` §2 R6 (the
corrected counts and `with_inversion_stretto`), §3 item 9 (the numbers), §4 W7 (the settled design);
#0468's Resolution cross-referenced.

---

## 12 · Hard stops

- A rung stepped down at runtime, anywhere.
- `rung_of` and `_meets_intricacy` changed in different commits, or `is_prize` diverging from them.
- A frame promoted with `product: joint`, unnamed rows, or a manifest whose `both` tally differs from
  `with_stretto`.
- A criteria constant moved to data without the others.
- The listening folder holding the key.
