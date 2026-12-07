# Algorithmic fingerprints — the campaign

> **Note (2026-12-07):** this is the campaign's record. Its last live item, the key plan (§5.1 item 33),
> was abandoned on 2026-10-02 (`key_plan.md` S9) and its long-subject residue settled on 2026-10-05
> (`long_subject_invention_form.md`); the status lines below are dated and stand as history. Since then:
> the praeludium genre was deleted on 2026-11-25 (commit `d762c8905`), so its rows in the F3 table, §4 W4
> and the §6 matrix name a genre that no longer composes; `toccata` is now `capriccio` and `organ_trio` is
> `trio`; since 2026-11-24 the invention composes in two, three or four voices, and its two-voice setting
> owes `deploy_exchange: [8, 10, 12]` (`data/genres/invention.yaml` `voice_count_settings`, commit
> `3bf51f8ae`), which supersedes the `[8]` quoted in §4 W2 and §5.1; findings #0411, #0414 and #0496,
> listed as open in §4 W8 and §8, closed `superseded` on 2026-09-23 (`workflow/findings/archive/`); the
> canons reopened on 2026-11-24 (`canon_engine.md` §11.14), and `canon/canon_free_line.py` now carries
> the canon's `solve_voice` call; the Step 0 mining tools live under `tools/research/`. The modules,
> constants and data keys the "as built" paragraphs name (the W1 layout settle, W2's ledger, W3's seam
> grades, W4's `beat_octaves` and `metric_parallels`, W7's stretto tail) are in the tree as described.

**Status (2026-09-24), superseding the stale clauses below:** W3's imitative arm LANDED on `master` (`a28b64fbf`, `e061a8b3c`; `s/w3-seams` pruned); W6 §3, §3.3 and §3.4 LANDED (the sequence panel steps per bar, its halves follow the model, a delivering link closes on V). W6 §3.5 (the link's texture, item 4) is still OWED: two attempts were built and refused by blind Bob -- Stage A's planned texture and the operator's thematic-link pivot -- and the question they isolate (what realises a link's non-sequenced half) is the operator's (`fingerprints_w6_episodes.md` §3.5.R). [Answered: links become shorter (§5.1 item 20), designed with the key plan (item 33, 2026-09-28).] Outstanding repairs landed with them: O3 (the far point's area reserves the pile it owes), O1 (the free tail is never re-seated), O4 (zone skeletons keep the certified countersubject's contour).

**Status (2026-09-22): PARTLY BUILT, NOT complete** (the completion audit and its unblocking
rulings are §5.1). Step 0 is measured (session S1, `b5c6baace`), re-mined on the 2026-09-21 corpus
by #0523 (`924f55268`, `f6e59269d`); §3 carries the numbers with their populations, and §9 records
what they refuted. **W1 + W2 are built and on `master`** (`d757106fb`, S2b `68437bdce`,
2026-09-19) but have NOT passed their gate (§5.1 item 2). **W7** has only option 1, the stretto
gate's tail clause (`6093bbd7f`); [2026-09-23: the certifier now judges the rendered window and all six frames are re-swept and promoted under it and W4's law -- §4 W7 Outcome].
**W8** is partly built (§4 W8). **W3 and W6 are not built.** [2026-09-23: **W4's imitative arm is
built** (session S4) and ON `master` (`ae50be6d1`, 2026-09-23), released as ruled; its prelude arm waits for S1.0. **W3's imitative arm is built but PARKED** on `s/w3-seams` (`34fd1d113`): blind Bob refused it at its own seams (§4 W3 Outcome).] **W5** is closed by #0521's
direction ruling (`wontfix`, 2026-09-21), with residue (§4 W5). No campaign gate has run (§6: no
genre matrix, no external re-assessment). The cello-prelude ruling is MADE (#0523, 2026-09-21: solo
strings are excluded and the `preludes` slice is 96 works again, §3.0) and the corpus freeze was
granted 2026-09-21 (#0405); the numbers stay PROVISIONAL only until the one rebuild still owed
(§5.1 item 10).

Seeded by the external 25/30 assessment of
`publish/001_Duetto_G_Major_Harpsichord` (its `assessment.md`), read against that piece's `.trace`,
`.note` and `.brief`, the live designs (`planner_authority.md` + `_rejected`, `duetto_genre.md`,
`interior_cadence_confirmation.md`, `register_authority.md`), the mined invention slice
(`data/mined/inventions/`), the corpus's Tier-2 statement of Bach's four Duetti (BWV 802–805,
`canonical.db`), and the blind Bob reads on file for the invention, the prelude and the sinfonia.
**Operator direction (conversation, 2026-09-18; logged): the duetto's problems are present across
all of Sérenda; the solution is general, not duetto-specific.** The duetto is the repro and the
external ruler; the work is on the shared layers.

**v2 is the plan after an adversarial pass** (three independent refuters — code roots, rulings and
refusals, corpus facts — 2026-09-18). §9 records what they refuted so it is not re-proposed. Every
number below that survived carries its population; every one that did not is gone.

---

## 0 · Verdict

**The five marks the assessor withheld are five properties of shared layers, and every one has
already been named, independently and blind, on another genre.** Each root is a fixed number or an
index clock deciding a musical event — what D018 and `planner_authority_rejected.md` §3 forbid —
or a gate that is absent at every seat, or a seat that reads a register centre per span. The
assessor's own diagnosis is the charter: *"the machinery needs to become less visible … make
rhetorical irregularity a first-class constraint rather than concentrating on contrapuntal legality."*

A genre is "reached in the plan" when the shared module plans it and "reached in sound" when that
plan is what the listener hears. The sinfonia is the case that splits: its entries, treatments and
grid come from the imitative planner, but its body is woven (`driver.py`: "episodes are woven into
the body … no adaptive episode render"), and #0411 records that the planned journey never sounds.

| # | Fingerprint | Layer (ontology) | Shared root | Reached in the plan | Reached in sound | Named blind on |
|---|---|---|---|---|---|---|
| F1 | The form is a clock: entry, 2-bar episode, entry … | 1 Rhetorical / 4 Metric | the development grid constant; three generic index clocks; one duetto-only clock | invention, duetto, sinfonia | invention, duetto (sinfonia: the entry grid only) | duetto (assessor); invention C/1000 ("clockwork entries every three bars", Bob, #0346 and #0394); the weaver anchors' 12 entries / 8 episodes in 29 bars |
| F2 | The peak is one device repeated, not a build | 1 / 5 Thematic | `treatment_for`: every entry in the tension band takes the tightest device; the peroration adds one more | invention, duetto, sinfonia | invention, duetto | duetto (3 mirror strettos + a peroration stretto); invention C/1000 ("stretto collapsing into octave doubling in bars 24, 27 and 33") |
| F3 | Arrivals are not experienced; one cadence per piece | 2 Tonal | one applied-dominant slot per seam, grading unbuilt (two sibling passes) | prelude, praeludium, invention, duetto, sinfonia | prelude family, invention, duetto (sinfonia: #0411) | duetto (assessor); invention Dm/1000 `chord_not_stated` at 9, 18, 24, 27 (#0467); the prelude's "nothing lands" (Bob, #0404) |
| F4 | Octaves the checker cannot see: consecutive beats, by arpeggiation, by contrary motion | 6 Textural | `is_parallel_perfect_pair` is note-to-note and contrary-exempt; it is the one predicate at 20 call sites in 18 modules, so every seat is blind the same way | every genre | every genre except the woven body (its own gate at hard kinds) | duetto 23/26/28/32; invention ("bare octaves on 34 of 64 strong beats", "downbeats 10–17 eight in a row", "contrary-motion octaves 17–22", #0466/#0346); invention E/1126 (#0465); prelude ("octave doubling of see-saw figures", preludes2 panel) |
| F5 | Register decided per span | 6 Textural | `episode_planner_octaves._assign_octaves` (octave nearest the span's register centre) over `_compute_register`; entries seat alone (#0466) | every imitative genre; the register-authority campaign's scope for the rest | same | invention (#0466 ×3); invention/duetto/sinfonia (#0481, 16 of 200 pieces); prelude/toccata close (#0407); every final (#0417); duetto F♯1 at 5/17/41 (cause unmeasured, §2 R5) |
| F6 | The subject has no fingerprint | 5 Thematic | every 2-bar frame holds 0 prizes (complex product: 3, 3 and 2 subjects with a self-stretto), so a genre wanting a longer subject falls to 1 bar or to a non-grail row | duetto (forced to 1 bar), invention (2-bar line frame: 0 prizes), sinfonia (1-bar only) | same | duetto (assessor: "structurally useful, not distinctive") |
| F7 | Episodes are the same vocabulary re-run | 5 / 6 | four zone skeletons exist but only two are viable on a 1-bar subject; three carriers alternated by index; no sequence longer than the grid's gap | invention, duetto | invention, duetto (the sinfonia's episodes are the weaver's) | duetto (assessor); the woven sinfonia (#0411's Bob reads); the prelude's own cured instance (§13 cell-variety unit, the precedent) |

Order of work: **Step 0 (measure) → W1 + W2 (form) → W3 (arrivals) → W4 (octaves) → W7 (subject
frame) → W6 (episodes)**, with **W5 (register)** as its own drain in parallel and **W8 (the weave
sounds the plan, #0411)** as the sinfonia's arm. W6 follows W7 because the episode zones are unviable
until the subject is longer (§2 R7). The gate is a genre matrix (§6), not one piece.

---

## 1 · The assessor's claims, verified on the duetto's data

Read against the `.note` (pitches, offsets), the `.trace` (plan lines) and the `.brief`.

| Claim | Verdict | Evidence |
|---|---|---|
| Entry / 2-bar episode alternation "over and over" | **TRUE, literal** | Entries at bars 1, 2, 3, then 6, 9, 12 … 42, 43. All 14 episodes are exactly 2 bars. |
| Episodes "behave similarly" | **TRUE, and it is a clock** | `L2e` lines: certified exchange / compound carrier alternating for all 14; the skeleton alternates kopfmotiv / inverted kopfmotiv in lockstep. |
| Mirror stretto "an operation, not a rhetoric" | **TRUE** | Bars 30, 33, 36: `mirror_stretto delay=1/4` three times, octaves flip-flopping `{1:2,0:3}` / `{0:4,1:3}` / `{1:2,0:3}`; then bar 43 `stretto delay=1/4` (the peroration branch) — four tight devices, one certified offset. |
| Parallel octaves at 23, 26, 28, 31–32, the close | **TRUE for 23, 26, 28, 32** | Bar 32: B4/B3 → F♯5/F♯3 → A4/A3 on beats 1, 2, 3 (contrary octaves, then octaves with one passing note between). Bar 23 beat 1→1.5: D5/D3 → A5/A3. Bar 26 beats 2→3: C6/C4 → F♯5/F♯3. Bar 28 beat 1→1.5: F♯5/F♯3 → B4/B2. The checker reports **no** `parallel_perfect`: outside D013's definition by design. |
| "We don't experience arrival at D / Bm" | **TRUE, measurable** | `chord_not_stated` at bars 18 and 27, the arrival bars. All four seams carry the same one-slot pivot (`no cadence`). |
| Only one cadence | **TRUE** | `1 cadences`; interior cadences zeroed (D017); the pivot is the only confirmation. |
| F♯1 → E6 | **TRUE** | F♯1 in the bass at bars 5, 17, 41 (beats 2.25 / 4.25, inside the exchange episodes' figuration); E6 at bars 10 and 25. |
| Subject triadic | **TRUE** | `prize_C_3_03`: degrees `[5,1,3,5,5,1]`, `harmonic_skeleton: ['I']`, 6 notes, 1 bar. |

The invention's blind read (Bob, invention C/1000, 2026-09-15, in #0346 and again in #0394) lists
the same five without having seen the duetto or the assessment: clockwork entries every three bars;
bare octaves on 34 of 64 strong beats; stretto collapsing into octave doubling at 24, 27, 33;
contrary-motion octaves at 17–22; unprepared sevenths held across beat 3 in the entry bars. That is
the generality claim, stated by the notes.

---

## 2 · The roots, one cause each (Chaz)

**R1 — the imitative form is a clock, four times over.**
`entry_planner_grid.DEVELOPMENT_EPISODE_GAP_BARS = MIN_EPISODE_BARS` (2): one re-entry every
`subject + 2` bars from the end of the exposition to the recap
(`entry_planner_spans._append_development_entries`). The key-arrival jitter (±2) *snaps to this
grid* since #0468 (`entry_planner_alignment`): arrivals move onto entries, entries never move. The
other seed-varied inputs to the form are the subject length (the invention draws 1 or 2 bars) and
the woven lead schedule; neither moves the period. Then the clocks: **three generic** —
`_select_skeleton` (`episode_index % len(_SKELETON_CYCLE)`), `_plan_one_episode`
(`gap_idx % 2` → which voice leads), `treatment_for` (`dev_index % INVERSION_DEV_PERIOD`, recorded
debt in `workflow/todo.md`) — and **one duetto-only**, `_exchange_and_compound` (`gap_idx % 2` →
exchange vs compound), gated on `DeviceSchedule.implied_polyphony` and **ear-approved as an
interleave on 2026-08-24** (`duetto_genre.md` §9.3). Its `lawcheck: L028` markers are self-authored
(commit 7df7ab98), not rulings. The comment grounding the constant quotes a **mean** ("BWV 775/780
~1 entry per 3 bars"). The constant is legitimately a *feasibility bound* (a gap under 2 bars has
fewer than 2 knots); D018 keeps the bound and forbids the decision. The model reads none of the
mined device grammar, although `data/grammars/device_schedule/inventions.yaml` is promoted; only the
prelude family (`schedule_type`) walks a grammar.

**R2 — the peak is a band, not a build.** `treatment_for` returns the tightest admitted device for
every development entry with tension ≥ `STRETTO_DEV_TENSION` (0.75). Under the `arch` curve (Freude;
the default affect of invention, duetto and sinfonia, and a minor `--home-key` keeps the affect) that
is positions 0.56–0.83 of the span — the 56–83 % band, three or four entries; under `calm` it never
fires, under `episodic` for ~7 %. The peroration branch then returns a stretto whenever the pair
admits one (duetto bar 43). The duetto design's ordered build (`duetto_genre.md` §2.2) was never
built (§8: "no bespoke sequencer"); the invention has no build either. **And the curve itself is
debt:** `arc_planner.plan_arc` interpolates over `bar / (total_bars − 1)` and
`climax_placement.CLIMAX_LATEST_END = 0.75` is a fraction of the span — the R1 / L028 constructions
`planner_authority_specs.md` already lists against `STRETTO_DEV_TENSION` ("the curve they read is
itself f(bar / total_bars)"), whose replacement (the rhythm plan) was refused 2026-09-15.

**R3 — arrivals are one slot; two sibling passes.** Under `pivot_seams` the prelude family's pass
re-stamps the **whole-bar** proto of the outgoing bar and only fifth-up seams (a non-fifth arrival is
left unvoiced), before the B3 half-bar clock splits it in duple metres; the imitative pass re-stamps
the **second half-bar** proto and voices every seam. `device_schedule` always passes `pivot_seams`;
invention, duetto and sinfonia pass `confirm_key_seams: true`; `prelude_arch` (single key) passes
nothing. The graded confirmation `interior_cadence_confirmation.md` §4.4 deferred is unbuilt for all
of them, its mapping pinned by that doc's §5 and its ear gate closed by the 2026-09-15 skip ruling.
For the sinfonia the pivot is planned and not sounded (#0411).

**R4 — beat-level octaves have no gate anywhere.** `is_parallel_perfect_pair` judges two
*consecutive common-offset verticals* in similar motion; contrary motion is exempt and a passing note
between two octaves breaks the pair. It is L017's single source: `find_pair_parallels` (note lists,
no metre parameter, called on short windows) at 10 sites, and the four-pitch predicate itself at 10
more (`solver_pair`, `render_seams`, `render_free_tail_seam`, `render_knots_decouple_rules`,
`render_repetition_lines`, `gait_walk_line`, `spun_suspension`, `surface_companion`,
`corpus_check`) — 18 modules. The counterpoint solver re-encodes the same rule in CP-SAT
(`law_parallels.add_parallel_perfect`); the weaver gates only through `check_piece` at
`PAIR_GATE_HARD_KINDS`. So the octave→octave on consecutive beats is invisible to the whole system at
once, and the carriers make it likely (`_COMPOUND_PATTERNS` root↔fifth swings; the spun support on
one triad). `solver_costs_pairwise` already prices `direct_perfect_cost` and
`perfect_on_strong_cost`.

**R5 — register is decided per span; the F♯1 cause is unmeasured.** The general seat is
`episode_planner_octaves._assign_octaves` ("first note: octave nearest register centre") over
`_compute_register` (the arc's band at the span's bar), per rep, per entry — every imitative genre.
The register-authority campaign owns the class (#0466 entries and reps seat alone; #0481 figure above
compass; #0407 close approach; #0417 final bass drop). The duetto's `seated_at_interval` does take
the **lowest** clean octave in `_LIFT_SEAT_OCTAVES`, but for the LIFTED countersubject, which must
stay above the subject — an upper-voice, duetto-only instance. The F♯1s are the bass's figuration
inside its planned register at bars 5/17/41; which of `_compute_register`, `_assign_octaves` or the
carrier's candidate ranking puts the band there is Step 0 item 11. [2026-09-22: measured and CLOSED
-- the certified exchange carrier's falling figure from a B2 seat; it does not reproduce on
`master` (lowest note D2); §3.9.]

**R6 — the 2-bar frames have no prizes, and it is the product, not the instrument.** From
`provenance.json`: `4-4_2bar_bar_2v` 81,108 pairs / 4,151 invertible / **3** with a self-stretto /
0 prizes; `_line` 85,050 / 1,407 / 3 / 0; `_3v` 3,991 / 199 admitted / 2 / 0. The 1-bar invertible
frame (the duetto's): 92,722 / 4,094 / 93 / **33** grails; the invention draws the 1-bar **line**
frame (13 prizes). The stretto certifier probes every leader onset up to half the subject's span
against both the delayed copy and the tonal answer (`subject_dcp_stretto_offsets`), so the grid
scales with the subject; the retired joint 2-bar frame had 161 prizes from 398,762 pairs because "a
joint subject is bent until it strettos; a complex subject is composed first and never bent"
(`subjects/_readme.md`). The zero is the composed product under the double gate.

**R7 — the episode alphabet is bounded by the subject.** `_SKELETON_CYCLE` holds four zone
skeletons (kopfmotiv, kadenz, inverted kopfmotiv, fortspinnung; `kadenz` and `fortspinnung` are the
subject's tail), each with the concurrent countersubject as its lower line; `_zone_viable` needs ≥2
subject and ≥2 countersubject notes per zone, which a 6-note 1-bar subject fails for the tail — so
the duetto shows two sources, and the invention's 1-bar seeds the same. The carriers are certified
exchange / compound / plain arpeggio then the transform loop; `augment` exists and is admitted only
at `scope: extended` with ≥4 reps (the duetto qualifies; invention and sinfonia are `medium`).
`spun_suspension` is a live **prelude realizer** carrier (12 callers) that no episode module can
reach; #0381 is about `RootPin`, not the chain. The mined sequence device runs 3–5 bars where the
detector's floor is 3 (`detect_seq.SEQ_MIN_BARS`); the grid never gives an episode more than 2.

---

## 3 · The Step 0 measurements — MEASURED 2026-09-18 (session S1)

**Provenance.** Four slices re-mined on the 2026-09-17 `canonical.db`
(`load/quantise/select/pin/decorate @2.0.0@2026-09-17T15:23:02`, `interpret 3.0.0@2026-09-17`);
every artefact below states its own population and caveats. **[2026-09-22: the committed artefacts
now carry `@2.0.0@2026-09-21T16:14:30`** — re-mined by #0523 on the rebuilt corpus (`preludes` in
`924f55268`; `inventions`, `duetti`, `sinfonias` in `f6e59269d`); `walk_panels.yaml` carries its
grammar's 2026-08-03 stamp. The `preludes` rows in §3.3–§3.5 below are the 2026-09-18 102-work
reading; the artefacts now hold the 96-work one (e.g. `beat_verticals` 35 works measured, not 40;
raw interior cadences 462, not 463) — read the artefact, not the table.] The tools are
`tools/research/mine_{subject_length,entry_spacing,beat_verticals,interior_cadence,sequence_spans,episode_material,walk_panels}.py`,
each taking `--slice` as an argument (M010) with a pure core under `src/analysis/`. The stale
2026-08-03 figures this section used to quote are gone.

**Numbers here are PROVISIONAL until the last rebuild** (the specs' §6 rule; a rebuild invalidates
every id-carrying artefact). The corpus freeze was granted 2026-09-21 (#0405: *"This is the CORPUS
FREEZE ruling"*); one rebuild is still owed — the nine #0474-repaired cello movements re-split, then
the rebuild #0473 forces — and the S1 chain re-runs after it (§5.1 item 10). Everything is
re-runnable: one command chain plus seven tools.

### 3.0 What the regeneration itself said

| slice | selected / barrable | against §2.2's expectation |
|---|---|---|
| `inventions` | 15 / 15 | as expected |
| `preludes` | **102 / 102** | expected 97 / 96 — see below; **96 / 96 since #0523** (2026-09-21) |
| `duetti` | 4 / 4 | as expected |
| `sinfonias` | 15 / 15 | as expected |

**The prelude slice grew by six, and it matters.** The 2026-09-17 rebuild split the cello suites, so
`--genre prelude --max-actuators 4` now also selects **BWV 1007–1012**, six CELLO preludes, beside
the 96 keyboard/lute ones (measured, not inferred: `added` is exactly those six, `dropped` is empty;
the 97th of the old run was its one unbarrable movement). They are not distinguishable by texture —
their encodings carry two actuators like the keyboard ones. Consequences: W3's prelude cadence table
would pool six one-instrument works with 96 keyboard ones, and `tools/research/mine_cello_prelude_arc.py`
reads `data/mined/preludes/{break_grammar,prelude_interior_cadence,prelude_journey}.yaml` as its
**keyboard reference**, which regenerating would put the cello preludes inside their own comparator.
**So those three files and `register_frame.yaml` were deliberately LEFT on the 2026-08-03 stamp**,
visibly stale rather than silently contaminated, and every new artefact names the six in its
`caveats:`. **Whether the prelude slice should exclude them is an operator ruling, owed before W3's
prelude arm.** [2026-09-22: RULED 2026-09-21 (#0523, `implemented`): *"EXCLUDE SOLO STRINGS"* — the
exclusion sits in the slice descriptor, and the slice is the same 96 works as before the split
(`924f55268`). `break_grammar.yaml` and `prelude_journey.yaml` are re-mined on the 2026-09-21 stamp;
`prelude_interior_cadence.yaml` is still on 2026-08-03; `{preludes,inventions}/register_frame.yaml`
hard-stopped in #0523's re-mine and is ruled regenerated (§5.1 item 9).]

The mined device grammar is unmoved by the rebuild: `inventions.yaml` still states `D.modulate` 2
(2–4), `D.pedal` 4, `D.sequence.down` 3 (21 runs, 3–5), `D.sequence.up` 3 (12 runs, 3–4), `D.solo` 1
(9 runs, 1–2), `D.trade` 20 (ground, 12–54), and `invention_journey.yaml` regenerated
byte-identically apart from its stamp. `git status data/grammars` is empty: nothing was promoted.

### 3.1 Item 8 first — the subject length, and the instrument that could measure it

`data/mined/<slice>/subject_length.yaml`. **The ONSET method the campaign inherited (voice B's entry
after voice A, read off the notes) measures the inventions and almost nothing else**, and that is a
property of the repertoire, not a bug: it measured 6 of 15 inventions, **3 of 4 duetti and 0 of 15
sinfonias**. In every sinfonia the low actuator sounds at offset 0 and a second enters a 16th or an
8th later (the anacrusis pickup), so the first-onset gap is under a beat; and BWV 802 is refused by
the method's own `a_silent` test because its top voice states the subject and then RESTS while the
bass answers — a fugal exposition, which a test built for the inventions' continuous countersubject
reads as a solo handover.

**So a second instrument was built: the corpus's own head-to-answer distance (`tTheme`).** It agrees
with the onset method EXACTLY on all six inventions the latter can measure (1/2, 2, 3/4, 3/4, 3/4,
9/8 whole notes), which is why it is trusted where the first is silent, and it carries an
`overlaps_head` flag for the case it must not be trusted at all (an answer beginning inside the head
is a stretto or a mislabelled accompanied opening, not a distance: BWV 778, 784, 794, 797).

- **Inventions.** `bars: {1: 4, 2: 2}` from the same six works — the P1 census reproduced exactly, and
  the map `brief_resolver_subject_length` draws from is unchanged.
- **Duetti (item 8, answered).** By the corpus's own instrument, in bars of each movement's metre:
  **BWV 802 = 6 (3/4), BWV 803 = 17.25 (2/4), BWV 804 = 2.125 (12/8), BWV 805 = 8 (2/2)**; none
  overlaps its head. "Four bars and more" holds for three of four. BWV 803's 17.25 bars is an
  outlier — the detector's first stated answer is far into the piece — and **W7 must weigh it rather
  than average it.** The onset method's own three (2, 3/8 and 8 whole notes) disagree with it for
  802 and 804 and are the weaker reading.
- **Sinfonias.** 14 of 15 carry a stated answer (BWV 789 none), 2 of those overlap. The 12 usable
  distances run **0.875 to 15.6 bars** — no central value worth quoting, which is itself the finding:
  a sinfonia's subject length is not one number.
- **`bars:` counts ONLY the onset measurements**, so the duetti's is `{1: 1, 2: 1, 8: 1}` and the
  sinfonias' is empty. Neither is fit to draw from. **W7's ruling owes which series a genre draws.**
  [2026-09-22: answered by §5.1 item 8 — its own table where the evidence suffices, else
  `inventions` as a proxy declared in the genre YAML.]

### 3.2 Item 2 — entries, their spacing, and where the piles actually sit

`data/mined/<slice>/entry_spacing.yaml`. Populations are stated apart: `exact` (the corpus's exact
head restatements — `head`, `answer`, `ritornello`, and `subject` at 0.85) and `all` (those plus the
contour `subject` rows at 0.5). **The hand-check verdict (§4.2.1 of the spec) is `exact` for every
slice**, and the artefacts record it as `population_ruling`. The classes are defined against each
movement's OWN subject: `pile` ≤ subject, `stretch` ≥ 2 × subject, `link` between.

| slice | works measured | exact histogram (bars: 0–0.5 / 0.5–1 / 1–2 / 2–3 / 3–5 / 5–8 / 8+) | per-work median gap p10/p50/p90 |
|---|---|---|---|
| inventions | 13 (2 refused: no stated length) | 2 / 6 / 10 / 15 / 8 / 7 / 14 | 1 / 2.83 / 6 bars |
| duetti | 4 | 4 / 0 / 6 / 2 / 1 / 4 / 13 | 1 / 8 / 15 bars |
| sinfonias | 12 (3 refused) | 0 / 1 / 5 / 5 / 9 / 3 / 10 | 2.25 / 4.81 / 13.9 bars |

On the `all` population the inventions' median gap falls to 1.6 bars and the mass moves under half a
bar (192 of 373 gaps), which is what a contour row is: a head shape inside running figuration.
**BWV 773's ~2-bar string is reproduced exactly** (2.0, 2.25, 2.0, 2.06, 0.25, 3.44, 2.25, 2.0, 2.06,
0.25, 3.44, 2.0), and 776/778/779/780/784 carry ≤ 8 exact entries each — both the predictions this
campaign made before the tool existed. **The D018 claim stands as stated and no wider**: there is no
period shared across the slice, and BWV 773 runs one.

**THE PILE IS AN EXPOSITION PHENOMENON** — and read against each station's own share of the
slice's bars, the denominator without which a station count means nothing:

| slice | piles by station (exposition / middle / far_point / return) | that station's share of bars |
|---|---|---|
| inventions | 13 / 5 / **2** / 3 | 0.137 / 0.572 / **0.083** / 0.209 |
| duetti | 2 / 4 / **0** / 0 | 0.060 / 0.840 / **0.030** / 0.070 |
| sinfonias | 12 / 1 / **0** / 1 | 0.125 / 0.644 / **0.080** / 0.151 |

Across the three slices **2 of 43 piles sit at the far point**, against ~3.4 expected at the base
rate; the exposition holds 27 of 43 on 12 % of the bars. BWV 802's piles at bars 18–21 and 46–49 —
the v2 charter's own warrant — are reproduced exactly by the tool, and both sit at the `middle`
station, not the far point.

**READ THIS WITH §4 W1's settled §S1 (session S2, 2026-09-19): the "~3.4 expected" comparison is
CONFOUNDED and must not be quoted alone.** 27 of the 43 piles ARE the movement's own exposition —
a chain of entries one subject-length apart is what an imitative exposition is — so pooling them
with the interior piles guarantees the exposition looks enriched and every other station depleted.
Against the **16 interior** piles and each station's share of the NON-exposition bars the
distribution is flat: middle 10 (11.67 expected), return 4 (3.06), **far point 2 (1.27)**. And the
placement law this was read against (`climax_placement.py`, quoting the deleted 2026-08-04
dossier) names **three interchangeable** peak devices — a stretto pile-up, a diminution wave, a
raw density surge — of which T2 can see only the first. **The far point is neither confirmed nor
refuted as the pile's seat; what IS established is that an interior pile is OPTIONAL (11 of 29
works), station-indifferent, and small (sizes `{2: 8, 3: 2, 4: 5, 5: 1}`).** §9 carries both rows.

**The `link` class is nearly empty in the exact population** (6 gaps in the inventions, 6 in the
duetti, 4 in the sinfonias), because for a subject of length *s* the link band is the open interval
(*s*, 2*s*) — one quarter-note wide for a half-note subject. W1's "link population the engine blends"
has no corpus ground at `exact`; on `all` it is populated. **W1 answered the definition question in
§4's settled §S2 (S2, 2026-09-19): `links_in_ground` is not the population, twice over — it is an
ONSET-TO-ONSET distance (one subject-length longer than the episode W1 draws) and the `link` CLASS
is a one-subject-wide window, five of whose six invention values fall below `MIN_EPISODE_BARS`. The
settled population is the positive `gap − subject` series over the ruled population, of which the
`link` class is the low tail.** [2026-09-23, the layout settle (§4 W1, fact 6): its UNIT is the
subject length (SL), not the bar — `(gap − subject) / subject`, each over the work's own subject,
rendered at the piece's subject as `int(L × entry_bars + 1/2)`. On the inventions it is 0.25 /
3.25 / 9.0 SL at p10 / p50 / p90, against 0.5 / 4.5 / 13.7 bars; read in bars, BWV 777's 12- and
14-bar links (3 and 3.5 lengths of its 4-bar subject) became 12 and 14 lengths of a 1-bar one.]

Two caveats the artefacts carry and a reader must weigh. Same-offset rows in two actuators are merged
as ONE entry (37 merges in the inventions, 7 in the sinfonias, 2 in the duetti). And a station is read
off `tKeyArea` rows stated at BAR granularity, so a movement opening with a one-bar home area has a
one-bar exposition — the detector's resolution, not a form claim.

### 3.3 Item 3 — W4's ceiling: beat-level octaves, measured

`data/mined/<slice>/beat_verticals.yaml`, over the TWO-ACTUATOR movements of each slice, on the
metre's own beat. A beat where either voice rests is OPEN and stays out of every denominator.

| slice | works | octave-beat share p10/p50/p90 | downbeat-octave share | consecutive-octave share |
|---|---|---|---|---|
| inventions | 15 | 0.043 / **0.105** / 0.136 | 0.042 / 0.088 / 0.118 | 0.0 / **0.0** / 0.029 |
| duetti | 4 | 0.040 / **0.060** / 0.060 | 0.010 / 0.037 / 0.079 | 0.0 / 0.008 / 0.014 |
| preludes (2-voice subset) | 40 | 0.0 / **0.063** / 0.195 | 0.0 / 0.056 / 0.167 | 0.0 / 0.0 / 0.009 |

**Bach sounds an octave on about a tenth of the sounding beats of an invention** — the prediction
that no piece measures zero is met — **and he reaches a second octave a beat later, with the voices
moving, 11 times in 1,379 consecutive pairs (0.8 %).** The split of those beat-to-beat octaves is the
part W4's predicate has to get right:

| slice | held (one sonority) | oblique | similar | contrary | consecutive pairs |
|---|---|---|---|---|---|
| inventions | 26 | 2 | 2 | 7 | 1,379 |
| duetti | 6 | 1 | 3 | 0 | 715 |
| preludes (2-voice) | 35 | 9 | 3 | 3 | 4,353 |

Two things follow. The `held` class — neither voice moved — is the majority of every slice's
beat-to-beat octaves and is **one sonority, not a fault**; a metric predicate that counted it would
report a fault on a tied note. And **contrary motion is the commonest MOVING case in the inventions
(7 of 11)**, which is exactly the class D013 exempts by design and the class the duetto's bar 32 is
made of. W4's ceiling is the per-piece p90 of the moving share: **2.9 % (inventions), 1.4 % (duetti),
0.9 % (preludes)** — not a mean, and not zero.

### 3.4 Item 4 — interior cadences, raw, cleaned, and by station

`data/mined/<slice>/interior_cadence.yaml`. Four hygiene passes, each counted: duplicate rows, rows
closer than two bars (keep the stronger), rows within one bar of an exact entry, rows inside a
detected sequence.

| slice | raw rows | cleaned rows | raw median/piece | cleaned median/piece | hygiene (dup / spacing / entry / sequence) |
|---|---|---|---|---|---|
| preludes | 462 | **219** | 3 | **2** | 39 / 88 / 67 / 49 |
| inventions | 17 | 9 | 1 | 1 | 0 / 0 / 7 / 1 |
| duetti | 48 | 25 | 3 | 1 | 0 / 4 / 9 / 10 |
| sinfonias | 38 | 19 | 1 | 1 | 0 / 3 / 12 / 4 |

The prediction — preludes well under 338 cleaned, median 1 — is met. **The type mix is not.**
[2026-09-23: the preludes row is the 96-work slice #0523 restored (the six cello preludes excluded,
`924f55268`): 462 raw, 219 cleaned (the by-station counts unchanged), cleaned median 2 with 18 of 96
at zero, near-entry 67. So the median half of the prediction no longer holds; the 219 half does.]

**THE CORPUS REBUILD CHANGED THE PRELUDE CADENCE VOCABULARY, and the pinned W3 grading rests on the
superseded one.** Over the SAME 96 works, the old artefact holds 338 rows at IAC 50 % / HC 28 % /
**PAC 7.4 %**; today's holds 462 at IAC 36.6 % / **PAC 32.3 %** / HC 20.6 %. Every old row survives —
the 124 additions are almost all PAC at strength 5 (BWV 806 went from one interior row to four, BWV
810 from none to four). The interpret pass is the same version; its INPUT changed. This is a
measurement, not a judgement about which reading is better, and it is recorded here because
`interior_cadence_confirmation.md` §5's mapping ("PAC is the minority; the IAC/HC pair is the
vocabulary") was derived from the superseded mix. **W3 re-derives its grade table from the cleaned
series here, and the six cello preludes must be ruled on first.** [2026-09-22: ruled — excluded,
#0523, §3.0.]

By station, on the cleaned series, the stations are not equally served: the preludes put PAC 64 /
IAC 47 / HC 21 in the middle, PAC 21 / HC 13 / IAC 6 at the return and only PAC 8 / IAC 7 / HC 3 at
the far point; the inventions state 7 PACs in the middle and nothing at all at the exposition or the
far point; the duetti IAC 14 / PAC 8 / HC 1 in the middle and nothing at the far point. **Across the
three imitative slices the far point earns 4 interior cadences, all of them in the sinfonias** (PAC 3,
HC 1), and the preludes add 18 — the same shape as the pile finding, from a different instrument.
[2026-09-23: this sentence read "across all four slices ... 4"; the preludes' own far point is 18.]

### 3.5 Item 5 — how much the detector's three-bar floor hides

`data/mined/<slice>/sequence_spans.yaml`, the same search at `min_bars` 2 and 3.

| slice | runs at floor 3 (down / up) | runs at floor 2 (down / up) | of which 2 bars long |
|---|---|---|---|
| inventions | 21 / 12 | 99 / 100 | 78 / 88 |
| duetti | 17 / 9 | 87 / 62 | 70 / 53 |
| sinfonias | 21 / 9 | 117 / 89 | 96 / 80 |
| preludes | 198 / 113 | 1,230 / 989 | 1,032 / 876 |

Floor 3 reproduces the mined grammar exactly (21 and 12 runs for the inventions, 3–5 and 3–4 bars),
which cross-validates the whole chain. **Five of every six constant-root-motion runs are two bars
long** — but a two-bar run is ONE repetition of a root step, a progression that may or may not be
heard as a sequence, and the artefact says so. Read it as the ceiling on how many short sequences
there could be, never as a count of sequences Bach wrote. The per-direction step histograms are in
the artefact (`D.sequence.down` in the inventions: 40 runs at −1, 30 at +3, 29 at −2) and are what
W6's sequence-interval draw reads.

**`in_sequence` is read at floor 3, not floor 2, and that is measured**: at floor 2 the flag
SATURATES — all twelve of BWV 772's exact entries sit inside a two-bar run — because this music is
made of constant root motion. The spec's `min_bars=2` for that predicate is corrected in §9.

### 3.6 Item 6 — what an episode is made of

`data/mined/<slice>/episode_material.yaml`, over the two-voice movements with a stated subject length.

| slice | episodes | upper: head / tail / cs / free | in a sequence | held episodes | mirrored-bar share | held-beat share |
|---|---|---|---|---|---|---|
| inventions | 89 (13 works) | 0 / 11 / 0 / 78 | 33 | 18 (20 %) | **0.083** | 0.068 |
| duetti | 40 (4 works) | 0 / 2 / 0 / 38 | 15 | 4 (10 %) | **0.009** | 0.042 |

Three readings, in order of how much weight they carry.

1. **`head` is zero BY CONSTRUCTION and is not a finding.** The corpus defines an episode as the
   ABSENCE of the head from the whole texture, so an exact head restatement inside one is excluded
   before the mine sees it. The informative column is `tail`: **12 % of invention episodes spin the
   subject's tail at an exact match.**
2. **The `free` share is an upper bound, and a large one.** The match is exact over SEMITONE
   intervals, and Bach spins the subject through DIATONIC sequence, which shifts them. A diatonic
   matcher is W6's to specify; this mine must not invent one.
3. **The mirrored-bar share is the number against the standing ruling.** `episode_planner_build`
   keeps the follower's rhythm schedule mirrored ("deliberately, operator ruling 2026-09-15"). Bach
   mirrors the two voices' duration multiset in **8.3 % of invention episode bars and 0.9 % of duetto
   episode bars.** W6 owes an answer to that, and the ruling owes a re-reading.

The pooled `held_bass_steps` (inventions: −2 and +2 eight times each, −12 six times, +1 five) are the
direction of the bass under a held voice — W6's chain progression reads them. They are SIGNED
SEMITONES, not diatonic steps: a diatonic step needs the local key, which the core is not given.

### 3.7 Item 7 — how many panels a walk yields

`data/mined/<slice>/walk_panels.yaml`, 50 compose seeds per length target on the promoted grammar,
driven from `seed + SCHEDULE_RNG_SALT` (the stream `plan_devices` draws) without `forbid_start` and
without the gather pass.

Inventions at 45 target bars: 36 distinct device paths in 50 walks; **panels per walk 2–11**, and
**SEQUENCE panels per walk 1 / 2 / 3 in 42 of 50 walks** (20 / 14 / 8). Panel spans 3 bars in 111 of
204 panels. Ground residual 12–40 bars, median ~35.

**The charter's "one ground block with two or three panels" was a claim about the SEQUENCE class and
is met there; it is refuted for the all-device count**, which includes the per-bar points `D.imitate`
and `D.solo`. Both counts are now written, and W1's prediction must name which it means (§9). **W1
answered in §4's settled §S3 (S2, 2026-09-19): NEITHER.** W1 classes `D.imitate` as GROUND and
`D.modulate` / `D.pedal` / `D.solo` as panels, so its own count sits between the two mined keys —
derivable from `panels_by_device` as a mean of 3.3 per walk at 45 target bars, range 2–8. For the
preludes the same grammar yields 0–13 panels and 0–7 sequence panels at the same targets.

### 3.8 Item 10 — the tension band each affect curve puts above `STRETTO_DEV_TENSION`

Arithmetic over `data/rhetoric/tension_curves.yaml` at the piecewise-linear crossings of 0.75. For
the record only: W2 stops reading the curve for devices.

| curve | positions ≥ 0.75 | share of the span |
|---|---|---|
| `arch` (invention, duetto, sinfonia default) | 0.5625–0.825 | 0.262 |
| `cumulative` | 0.745–1.0 | 0.255 |
| `dramatic` | 0.21–0.5 | 0.290 |
| `episodic` | 0.719–0.792 | 0.073 |
| `calm`, `dance` | never | 0.0 |

### 3.9 Still owed

- **Item 9** (the 2-bar frames' stretto gates, per gate) — **ANSWERED by W7 (`6093bbd7f`,
  2026-09-21)**: the zero was `_follower_onsets_aligned`, which refused 88.5 % / 97.2 % of the
  1-bar / 2-bar frames' candidate delays before a vertical was judged (§4 W7, §9);
  `tools/research/probe_stretto_gate.py` is the per-pass census. The sweep-side tally of
  `fingerprints_w7_subjects.md` §2 is not built.
- **Item 11** (which seat puts the duetto's bass band at F♯1) — still unanswered (W5 closed without
  it); **ruled MEASURED, §5.1 item 11**: fixed if a defect, closed if it is Bach's.
  [2026-09-22, measured (§5.1 item 11): in the published duetto G/1
  (`publish/001_Duetto_G_Major_Harpsichord`, 2026-09-17) the F♯1 notes (MIDI 30) at bars 5, 17 and
  41 are the second bar of three two-bar episodes realised by the certified exchange carrier: the
  bass figure B2 F♯2 E2 B1 F♯1 falls 17 semitones in half a bar from a B2 seat. It does NOT
  reproduce on `master` (`4680697a4`): today's duetto G/1 has its lowest note at D2 (MIDI 38).
  Bach's floor over BWV 772-805 (`canonical.db`, `vNoteStrict`) is B1 (MIDI 35), and the Duetti's is
  C2-D2, so the published F♯1 sat five semitones below anything Bach wrote: a defect, since
  repaired. Item 11 is CLOSED; W5's ruling 2 is answered by §5.1 item 8.]
- **The operator's ruling on the six cello preludes in the `preludes` slice** — **MADE 2026-09-21**
  (#0523: excluded; §3.0).
- **The corpus freeze** — **granted 2026-09-21** (#0405). One rebuild and the S1 re-run are still
  owed (§5.1 item 10); until then every number above is provisional.

---

## 4 · The work

Each item: goal · mechanism · what the goal needs that the mechanism does not address (CLAUDE.md
§ *Designing*) · corpus ground · prediction · gate · docs · ruling. Analysis first, prediction on
paper, **one** confirming compose per matrix cell (§6), then the five-seed distribution test. New
modules are technique-named and inside M008's cap; every change is additive — a retired constant or
clock is replaced by a drawn decision in the same commit, never by a gap.

### W1 — One form engine: the imitative development is placed by causes, not by a period  *(F1)*

**Goal.** Every entry has a musical cause; episodes are as long as the panel that carries them; no
two seeds share an entry grid; one engine for every genre (A002).

**Mechanism.** The tree has two drawn-form engines: the prelude's **device walk**
(`device_schedule_walk.walk_schedule` over a promoted grammar with `span_bars_of`) and the cello
prelude's drawn model plan. The imitative model reuses the walk's two pure pieces — `walk_schedule`
and `span_bars_of` — and adds what the walk lacks: **fixed points** (a walk conditioned on the
journey's arrivals and its far point; the prelude's walk derives its journey *from* the walk, a
fifths chain at each `D.modulate`, and the imitative journey comes from the brief and is not a
fifths chain, so the two must be reconciled, not merged). The walk sizes the **panels** — the
sequences, modulate, pedal and solo blocks, spans from the mined `span_bars` spread — and states one
**ground** block. [2026-09-23: true only since the layout settle, below. Until then the layout read
ONE number per device, the spread's median, so every panel sounded its floor; now each panel is its
departing statement plus a span DRAWN from the slice's mined run-length histogram
(`panel_layout.yaml`'s `span_runs`, whose `median_low` is `span_bars`).] **Inside the ground, entries are placed by causes, never by a drawn gap**: each
key arrival places an entry (the journey); each panel's onset and end places one (a sequence departs
from a statement and lands on one); the far point places a **pile** (entries one subject-length
apart, BWV 802 b18–21; the placement law from Step 0 item 2); the tonic return places the peroration.
Between causes there is no entry. The measured gap distribution (Step 0 item 2) is then the **D018
distribution test** the composed seeds are held to — the ruler, not the generator (rejected §3
refuses a per-piece random draw of which bars get an event). The three generic clocks retire with
the grid: which voice leads, which skeleton, which carrier follow from the block's device (a
`D.sequence` on the tail led by the voice that just stated the subject; a `D.modulate` on the head;
the compound carrier where the walk places `D.solo`-class relief); the inversion's placement becomes
drawn from Step 0 item 2 (the `todo.md` item). The duetto-only exchange/compound interleave is an
**ear-approved rotation** (2026-08-24); W1 replaces it with a device-driven choice and **asks for that
ruling explicitly**. `MIN_EPISODE_BARS` survives as the renderer's feasibility bound only. Each
imitative genre names its slice (`inventions` for the invention; the duetto and sinfonia their own
once mined and promoted, or `inventions` by explicit proxy ruling — never a silent default).

**What the goal needs that this does not address.** The tension curve stays `f(bar / total_bars)`
(R2's debt) for the register frame; W1 stops the form reading it but does not replace it. The woven
sinfonia takes this plan and does not sound it (W8).

**Corpus ground.** §3: the plateau histogram and the per-piece lists (no shared period); the
grammar's ground + ~2 panels; the duetti's piles and long residual spans (hypothesis, Step 0 item 2).

**Prediction (derived, to be re-derived after Step 0 item 7).** Duetto G/1: same journey
(G–D–Em–Bm–G), same 45+2 bars; entries = 2 (exposition) + 4 (arrivals) + 2–3 (far-point pile) + 1
(peroration) + ~2 (panel seams) ≈ 11–12, down from 17; two to three panels of 3–5 bars and short
links elsewhere; no two of seeds 1000–1004 share the entry list, and the five-seed gap histogram
sits inside Bach's (Step 0 item 2). Invention C/1000: "clockwork" leaves Bob's read. Sinfonia
anchors: their bodies change and are **read fresh** (Bob, Chaz, ear) — never diffed, never
re-baselined (E008). **Risk named:** a seed whose subject cannot fill a 5-bar panel refuses (L030);
that is the signal, never a shorter panel.

**Gate.** §6 matrix; blind Bob on the development of one seed per genre; Chaz reads each trace's
walk against the grammar (a transition absent from the corpus is a defect) and the entry causes
against the journey. **The operator's ear on whole pieces before merge** (a form redesign, not a
correction). [2026-09-22: superseded by §5.1 item 2 — the gate is a blind Bob read of the FORM on
one duetto and one sinfonia; W1 has been on `master` since 2026-09-19.]

**Docs (same commit).** `planner_authority.md` §9; `planner_authority_specs.md` §16.2 (the D018
audit: the constant retired) and its L028 inventory; `planner_authority_measurements.md` §3's
entries for the period; `docs/Tier4_Specs/entry_planner.md` (the grid period, `INVERSION_DEV_PERIOD`);
`duetto_genre.md` §2.2 and §9.3 (the interleave replaced); `episode_planner_skeleton.py` and
`episode_planner_build.py` docstrings; #0033; `todo.md`'s L028 item closed.

**Ruling.** (1) The imitative development takes the walk with fixed points; each genre's slice. (2)
The Device E odd/even interleave, ear-approved 2026-08-24, is replaced by the device-driven choice.

**Settled design — session S2, 2026-09-19 (written before code, spec index §5.1).**

**S1 · The placement law, re-derived.** §3.2's headline — *the far point does not attract the
pile* — is **overstated in two independent ways, and the measurement refutes neither W1's
mechanism nor W2's.**

1. *It pools two different objects.* **27 of the 43 piles ARE the movement's own exposition.** A
   chain of entries one subject-length apart is what an imitative exposition is, and 27 of the 29
   measured works carry one (all but BWV 803 and BWV 804, which carry no pile at all). The engine
   already builds that chain (`_append_exposition_entries`, bars `1 + i * entry_bars`). Against a
   base rate over bars the exposition station is therefore guaranteed to look hugely enriched and
   every other station depleted — the comparison is confounded, not informative. The object W1 and
   W2 place is the **interior** pile, and there are **16** of those. Read against each station's
   share of the NON-exposition bars they are flat:

   | station | interior piles | expected at its own share of interior bars |
   |---|---|---|
   | middle | 10 | 11.67 |
   | return | 4 | 3.06 |
   | far point | **2** | **1.27** |

   The far point sits at 1.6× its base rate on n = 2 — which is nothing. Not an attractor; not a
   repellent either. (Per slice: inventions 5 / 3 / 2 against 6.62 / 2.42 / 0.96; duetti 4 / 0 / 0
   against 3.57 / 0.30 / 0.13; sinfonias 1 / 1 / 0 against 1.47 / 0.34 / 0.18. Derived from
   `per_work.<work>.piles` — `[size, lo, hi, station]` per run — against `station_bar_shares`.)

2. *It tests one of three interchangeable devices.* The placement law W1 and W2 inherited is
   `climax_placement.py`'s, and that module carries the deleted 2026-08-04 dossier's words
   verbatim: *"PLACE the intensity peak at or just after the tonal far point using one of three
   interchangeable devices — a stretto pile-up of entries, a diminution wave (currency halves), or
   a raw density surge"*, and *"the devices themselves are generic; the placement contract is the
   reusable law"*. S0's T2 sees only the first of the three, and only over exact head
   restatements. A far point realised by a diminution wave or a density surge is invisible to it.
   **T2 could not have confirmed the law and did not refute it.**

**What the numbers DO establish, and W1/W2 honour:**

- **L-P1 — the exposition is the pile** (27 of 29). Already built; nothing to place.
- **L-P2 — an interior pile is OPTIONAL and uncommon.** 11 of 29 works carry one: none in 18, one
  in 8, two in BWV 777 and BWV 781, four in BWV 802. **A development with no pile at all is
  Bach's majority case.**
- **L-P3 — no station attracts it** (the table above).
- **L-P4 — it is small.** Interior sizes `{2: 8, 3: 2, 4: 5, 5: 1}`; mode 2, and every size ≥ 4
  comes from BWV 781 or BWV 802, the two densest imitative fabrics in the set.

**The settled law.** The far point keeps the exhibition pile, with its warrant restated: not
"Bach piles entries there" (which nothing available can measure) but **the engine owns ONE climax
concept** — the tonal far point that `climax_placement.fifths_distance` already computes and
`CLIMAX_PANEL_BARS` already widens — **and the entry pile is the one of the dossier's three peak
devices this engine can state as an entry event.** The corpus permits it: interior piles occur at
every station at that station's own rate, the far point included. Two corrections follow and are
built:

- **the pile exists only when the ledger owes pile combinations** (W2's `pile_floor() > 1`). A
  piece whose ledger owes none takes a plain `arrival` entry at the far point — L-P2's majority
  case, and already the invention line frame's norm.
- **`draw_pile_size` draws from the INTERIOR series, never the pooled one.**
  `pooled.<ruled>.pile_sizes` is 63 % exposition by construction, so drawing from it is drawing
  from the exposition. The interior series is derived exactly from the committed artefact
  (`per_work.<work>.piles` filtered on `station != "exposition"`), pooled over the three imitative
  slices: `{2: 8, 3: 2, 4: 5, 5: 1}`. No re-mine.

**S2 · The link population — `links_in_ground` is not it, twice over.** The spec's
`development_links.load_link_populations` reads `per_work.<work>.links_in_ground`. Read against
`entry_spacing_report._stations`, that key is **every gap classed `link`, as an ONSET-TO-ONSET
distance** — not the free material between two statements, and not "in a ground block" (nothing in
the artefact knows where the ground blocks are; the name is a misnomer).

1. **It is one subject-length too long.** A trade cell is `[entry: entry_bars][link: L]`, so the
   corpus quantity W1 wants is `L = gap − subject`, not `gap`. Drawing the gap would make every
   episode one whole subject longer than measured — a 2× error on the duetti (subject 6–8 bars).
2. **The `link` CLASS is a one-subject-wide band and is unrenderable below a 2-bar subject.** By
   definition `subject < gap < 2 × subject`, so `0 < L < subject`. The inventions' six values are
   L = 0.33, 0.33, 0.5, 1.0, 1.5, 2.25 bars — **five of six below `MIN_EPISODE_BARS = 2`.** The
   duetti's six (2.08–5.0 bars) are all renderable only because their subjects are 4–8 bars.
   Normalised by the subject, the pooled 16 values are roughly uniform on (0, 1): the class
   carries no shape, because it is a window, not a mode.

**The settled population.** `next_link` draws from **the POSITIVE `gap − subject` series over the
ruled population** — every class, the piles' zeros and negatives excluded — in bars, floored at
`MIN_EPISODE_BARS`. That is exactly "the free material between two consecutive statements", it
subsumes the `link` class as its low tail, and it is populated for every slice: inventions n = 30
over 10 works (p10 0.50, p50 5.50, p90 14.0, max 19.0), duetti n = 15 over 4 works (1.88 / 6.75 /
17.5 / 24.0), sinfonias n = 15 over 6 works (0.25 / 5.00 / 13.3 / 29.5). `HULL_BLEND_K = 3` fits
every slice's member count. **Risk named:** a long draw inside a ground block yields FEWER cells
there (BWV 775 puts 19 bars between two exact statements; BWV 782 states its subject exactly twice
in the whole movement). That is the corpus, not a bug — in this engine the long material is the
panels' — and §8's distribution test is the ruler. [2026-09-23, corrected by the layout settle
below (fact 6, LS2.3): the population is in SUBJECT LENGTHS, not bars, and it is no longer floored.
A value that renders under `MIN_EPISODE_BARS` at the piece's subject is outside the population
there and is left out — `max(floor, …)` had turned the below-floor third of the draws into exactly
the floor period — and a work with no renderable value is not a blend member. The definition, the
hull blend and the one stream stand. The ruler is now `planner.development_ruler`, not §8's bin
envelope.]

**S3 · Which panel count W1's prediction means (§3.7's owed answer): NEITHER mined key.** W1
classes `D.imitate` as GROUND (`GROUND_DEVICES`), so `panels_per_walk` (2–11) over-counts; it
classes `D.modulate`, `D.pedal` and `D.solo` as panels, so `sequence_panels_per_walk` (1–6, mode
1) under-counts. W1's own count is derivable from the committed `panels_by_device` as a mean: at
45 target bars, `(59 + 52 + 33 + 13 + 8) / 50 = 3.3` W1-panels per walk, bounded below by
`sequence_panels_per_walk` and above by `panels_per_walk`. **W1's prediction therefore names a
mean of 3.3 W1-panels, range 2–8**, and the confirming compose reports the realised count per
cell. The per-walk distribution of W1's own class is not in the artefact and is not re-mined here
(every number is provisional until the corpus freeze).

**S4 · The journey reservation needs no new `plan_spine` keyword.** §4.7 proposes threading `pair`
(or `entry_bars`) through `plan_spine` so the jitter can take W1's three bounds — five signature
edits across four models the ruling never named. **`ResolvedBrief.subject_length_bars` is already
on the brief `plan_spine` receives**, and it is the key the DCP subject-library frame is indexed
by, so `_entry_bars(pair) == brief.subject_length_bars` by construction. The imitative model
overrides `plan_spine` and reads the brief; `imitative.build_spans` ASSERTS the identity naming
the fix, so the assumption is falsifiable rather than silent. `base.plan_spine` and the other
three overrides are untouched. [2026-09-23, **the O3 fix**: the pair IS now threaded —
`plan_spine`, `journey_bounds` and `minimum_body_bars` take it on every model. The reservation
gained the far point's PILE: its area holds `pile_opener - minimum` more bars, exactly what
`lay_out` demands of it, and the pile is the pair's certified strettos, which no brief field
carries. Sinfonia C/1 had refused all 64 walks: its 21-bar body sat on the uniform floor and its
Em far point got 3 bars against a 4-bar pile opener. Floor now 22, journey C@1 G@7 Am@10 Em@13
C@17, development areas 3/3/3/4/3. Spec §4.7, §4.7a; `composition_model/imitative_reservation.py`.]

**S5 · Predictions (falsifiable, before the confirming compose).**

- **Duetto G/1 and G/1000–1004.** Journey G–D–Em–Bm–G unchanged in KEY (L017); arrival BARS move
  under §4.7's reservation. Walk: one `D.trade` ground plus 2–8 W1-panels (mean 3.3). Development
  entries: 4 arrivals + 1–2 panel_start/panel_end + the far-point pile (2, drawn, floored at
  `ledger.pile_floor()`) + trades from the ground's cells + 1 peroration — **8–13, down from 17**.
  Every episode ≥ 2 bars. No two of seeds 1000–1004 share the entry-bar list.
- **Invention C/1000 (1-bar and 2-bar).** No exchanges (no `duetto:` block), `stretto: optional`,
  `invertible: false`: the ledger holds the inversion and at most one self stretto, so
  `pile_floor() == 1` on most rows and **there is no pile** — L-P2's majority case. Bob's
  "clockwork entries every three bars" leaves his read because the ground's links are drawn, not
  a period.
- **Sinfonia.** Entries and treatments change; the body is read fresh, never diffed (E008).
- **Matrix.** Error-clean counts not below the pre-W1 counts. A seed refusing on "block too short"
  or "the walk gave fewer panels than the exhibition owes" is REPORTED with its journey — the
  refusal is the signal, never a shortened link or a dropped cause.

**Outcome — session S2, 2026-09-19 (BUILT, uncommitted on `s/fingerprints-s2`).** [2026-09-22: on
`master` since 2026-09-19 as `d757106fb`, with S2b's `68437bdce`.]

Built as settled above, with ONE spec claim found false at the first compose and corrected in
place (§9's S2 table carries it): **§4.2's `device_schedule_geometry.tile` cannot lay out a fixed
journey.** It allocates proportionally over the whole run, so the ground (mined span 20 against a
~30-bar target) takes two thirds of the development and the panels are compressed into the tail;
it then splits a chunk at every required boundary, so an arrival near a chunk's end leaves a
two-bar block. Every block must hold a statement and its episode and the arrivals are fixed at
least that far apart, so an eight-bar arrival gap admits exactly ONE chunk edge — and **64 draws
of invention C/1000 were rejected, every one for a two-bar block.** The prelude's tiler is
proportional BECAUSE a prelude derives its journey from its own walk. `planner.development_tiler`
replaces it with W1's brief in its own words: each ARRIVAL SEGMENT takes a share of the walked
PANELS at their MINED spans, and the GROUND takes the residual. [2026-09-23: that layout rebuilt
the retired grid and is superseded by the layout settle below — panels at DRAWN spans, the walk
spread over the key areas by a divisor rule, the ground sized by its cells, and a ruler.]

The walk is CONDITIONED, and all three conditions are properties of the draw, never repairs of
it: it must carry a ground block (the promoted grammar does not guarantee one — `D.sequence.down
D.modulate` is a legal walk), it must give the exhibition at least as many exchange-capable panels
as it owes, and its layout must leave every block able to hold a statement and an episode.

**Confirmed (one compose per cell, read against the predictions):**

| cell | result |
|---|---|
| duetto G/1 | 47 bars. `L1 Exhibition: [exchange@8 bars 13-14, exchange@10 bars 16-17, inversion bar 18, exchange@12 bars 23-24, mirror_stretto@1/4 bar 29, stretto@1/4 bar 43]` — **six combinations, each once, at their stations**, as predicted. Walk drawn in **2 attempts** (predicted 1–3). Pile 2 entries at the far point (Bm). 12 errors, all `range` on the soprano in bars 46–47 and **byte-identical to master's** — the close's register, untouched by W1/W2 |
| invention C/1000 (1-bar) | 37 bars, **0 errors**, 2 warnings. Walk = one ground + 3 panels; entries caused 2 + 5 + 1; links 2/3/4/2/4/3 bars — **not a period**; `pile=0` (the line frame's ledger owes none — the corpus's majority case) |
| invention C/1000 (2-bar) | 37 bars, **0 errors**, 6 warnings |
| sinfonia C/1000 | 31 bars, **0 errors, 0 warnings** |

**The prediction that MISSED, reported rather than trimmed:** §S5 predicted 8–13 entries for the
duetto, down from 17. The realised count is **16** — 2 exposition + 4 arrivals + 4 panel causes +
4 trades + 1 pile + 1 peroration. The count is not the win and the prediction should not have
claimed it: the ground's trade cells and the panel causes together place about as many entries as
the old grid did. What changed is that every one of them has a REASON, the spacing is drawn
(2–5 bars, not a fixed 2), and no combination is exhibited twice.

**Matrix, invention keys C/G/Am/Dm x seeds 1000–1002, against master `b5c6baac`: error-clean 8 of
12 BEFORE, 9 of 12 AFTER, and master's one HARD ABORT is gone.**

| | master `b5c6baac` | W1 + W2 |
|---|---|---|
| error-clean | 8 | **9** |
| hard aborts (#0472's episode-crossing gate) | 1 (Am/1000) | **0** |
| cells with errors | G/1002 (12), Am/1002 (1), Dm/1002 (1) | G/1002 (12), Am/1002 (1), Dm/1002 (1), **G/1000 (2)** |

The one regression is **G/1000, 0 → 2 errors, both `literal_repeat`** — a five-event cell looped
three times across bars 31–32 in both voices. That is the same defect Bob names below (the link
episodes spin the same skeleton), caught here by the checker instead of by ear, and it is W1's to
answer. #0472's abort did not go away: it is seed-and-geometry dependent, it moved twice during
this session as the layout changed, and its evidence is recorded in that finding.

**Gate:** 1394 targeted tests green (the planner, episode, entry, invariant, brief, device, canon
and weave modules), including the new `exhibition_ledger_test`,
`plan_invariants_{development,exhibition}_test`, `development_layout_test` and
`development_distribution_test` — the last being D018's falsifiable half: **five seeds, pairwise
different entry grids, every gap-bin share inside Bach's per-work envelope.** `lawcheck --new-only`
clean, `validate.py` 453 findings, every touched module re-measured under M008.

**Chaz — one defect found and fixed.** Chaz reads each trace's walk against the promoted
grammar's own transitions, and an adjacency the corpus never carries is a defect. The first
layout kept only the walk's PANELS and prepended one ground per segment, which produced
`D.sequence.down → D.sequence.down` and `D.trade → D.modulate` — both count ZERO in
`inventions.yaml`. Corrected: each segment takes a CONTIGUOUS slice of the walk, so every seam
inside a segment is a transition the walk drew. The trace now prints `walk=[...]` and
`blocks=[...]` APART, because only the first is the grammar's: two block seams are the journey's,
not the grammar's — where an arrival cuts a ground in two, and where a segment opening on a panel
is given the ground its arrival is stated by. Re-checked on duetto G/1: **every walked transition
is in the grammar and the opener is in its start distribution.**

**Bob — blind, on invention C/1000 (2-bar subject, error-clean): NOT FIT.** Three causes, and only
two of them are W1's:

1. **Register fusion — NOT W1's, and the loudest fault.** *"No voice in this piece owns a register
   band"*: at the final tonic statement the subject and its partner sit a semitone to a minor third
   apart for a whole bar, and in the middle there is nothing below E4 for two bars. Bob's own root
   cause is exact — one partner of an entry is transposed and the other is not. That is the
   register authority (W5 / #0466), untouched here.
2. **The episodes do not differ — W1's regression.** *"Neighbouring episodes are distinguished
   mainly by transposition, which is not difference."* The retired `_SKELETON_CYCLE` rotated the
   source by episode index: a clock, and W1 was right to kill it — but the device-driven
   replacement gives EVERY ground link the same preference list, so consecutive links spin the
   same skeleton. **W1 traded a clock for a constant.** The fix is not to restore the rotation but
   to condition the link's material on something audible (the entry it answers already reaches
   `skeleton_for` as `previous_entry`; W6's countersubject-led sources are the designed home).
3. **Literal pastes — W1 makes an existing defect more likely.** Bars 3–4 recur note-for-note at
   17–18 and 9–10 at 28–29: two entries in the same key, same lead, similar register seat produce
   identical bars. W1 puts MORE entries in the home key than the grid did (the ground's trade cells
   sit where the ground sits), so the collision rate rises. The seat is deterministic in
   `(bar, key, treatment, lead)` and nothing downstream notices the repeat.

Bob's verdict stands as the gate: **not fit to audition, so the operator's ear is not asked yet.**
What he confirms in passing is that the FORM reads: the exposition is clear, the tonal plan is
*"real and audible as key change"* with a registral apex answering bar 5, and the entry spacing is
*"not mechanical in its arithmetic"* — the clock is gone. What he refuses is the surface it is
realised on.

**Owed before the ear:** items 2 and 3 above; #0472's crossing gate; and Bob on the duetto and
sinfonia once the invention is fit. [2026-09-22: #0472 is `implemented` (`8dafccadb`); the gate is
now §5.1 item 2.]

**Outcome — session S2b, 2026-09-19 (the two defects that blocked the audition).**

Bob's items 2 and 3 above, root-caused before any code. Item 1 (register fusion) is W5's and was
left alone. A THIRD root surfaced and is answered here because it blocked the gate; S2 had
attributed it to item 2 and that attribution is wrong (§9's S2b table).

**Defect 2 — the episodes do not differ. ROOT: the device is a constant, not a condition.** Most
gaps in a development are LINKS and every link carries the same device, so `preference_for` gave
every one of them `_HEAD_FIRST` and every one spun the kopfmotiv. Invention C/1000's seven episodes
used three zones, four of them the head; G/1000's eight used ONE. What differs gap by gap is the
two SEAMS — the statement the episode answers and the statement it delivers — and both are audible.
`preference_for(*, device, seams: GapSeams)` reads them in four ordered rules (W1 spec §4.8): an
inversion TOUCHED on either side keeps the inverted material (W1 had the backward half of that rule
only, and the forward half is exactly what separated bars 11–12 from bars 19–20); a gap DRIVING
INTO a key arrival spins out on the fortspinnung — the travelling episode; a gap DEPARTING one, and
a two-voice panel, settle on the kadenz; anything else answers the head with the head. No rotation
was restored: nothing here reads an index.

Invention C/1000 (2-bar), predicted before the compose and confirmed exactly:

| gap | seam | zone before | zone after |
|---|---|---|---|
| 7–8 | plain link | kopfmotiv | kopfmotiv |
| 11–12 | delivers the bar-13 inversion | kadenz | **inverted_kopfmotiv** |
| 15–16 | answers the bar-13 inversion | inverted_kopfmotiv | inverted_kopfmotiv |
| 19–20 | drives into the bar-21 arrival | kadenz | **fortspinnung** |
| 23–27 | between two arrivals | kopfmotiv | **fortspinnung** |
| 30–31 | departs the bar-28 arrival | kopfmotiv | **kadenz** |
| 34–35 | dominant prep | kopfmotiv | kopfmotiv |

Both pairs Bob named are broken, and all four zones now sound where three did.

**Defect 3 — two entries seat identically. ROOT: the seat search has no memory.** The seat is
deterministic in `(bar, key, treatment, lead)` and that is correct (A005/D010), but
`_search_anchor_grid` returns the FIRST of its 36 delay × lead-drop × CS-anchor candidates that
renders perfectly, and that candidate does not depend on the bar. New `planner.entry_seat_ledger`:
the seat identity is `(local_key, lead_voice, treatment, delay, octaves)` — everything that fixes
the rendered pitches — and it is the LAST term of the grid's key, below every quality term, and a
condition of the early return. A GENERATOR, not a guard (D010): the repeat is never rendered and
then detected, it is never chosen. It never trades quality for novelty, so a piece with no clean
alternative keeps its seat (L021) **and says so in a warning naming the bar**.

The CAUSE mapping §4's Bob note suggested (`trade` vs `panel_end` seating differently) was
REJECTED: a cause is not audible as an interval, and no measurement maps causes to spacings, so it
would be an invented recipe. The ledger is W2's own exhibition law — each once, in order — applied
to the seat.

Result on invention C/1000: bars 17–18 stop being bars 3–4. **Bars 28–29 are still bars 9–10**, and
the warning says why: at bar 28 exactly one of the 36 seats renders cleanly, because the register
band leaves the grid no freedom to spend. **That residual is #0466 / W5, measured — not seat
choice**, and it is recorded in that finding as its falsifiable half.

**Defect 4 — `literal_repeat`, and S2's attribution of it was wrong.** S2 recorded G/1000's two
`literal_repeat` errors as "the same defect Bob names (the link episodes spin the same skeleton)".
They are not. `select_transform` rule 2 was *never the same transform as the previous one*, and over
rule 7's STATIC weight ranking that IS a 2-cycle: excluding one name returns the same
highest-weighted candidate every other repetition. G/1000's bars 31–32 ran
diminish_two / diminish_one / diminish_two / diminish_one under constant figures — a 5-event cell
three times. A zone change would have altered the cell and left the period. The rule's intent was
variety, not "differ from the last one"; it is now a LEDGER over the admissible set, placed AFTER
the augment gate and the tension preference (a ledger over the RAW set exhausts into the
scope-gated augments, empties the list and lands on the "original" fallback — found and corrected
at the first run). Period 2 → period 4, and the cell no longer triples.

**Confirmed (one compose per cell, against the predictions):**

| | master `b5c6baac` | S2 `d757106f` | S2b |
|---|---|---|---|
| error-clean of 12 | 8 | 9 | **9** |
| hard aborts (#0472) | 1 | 0 | **0** |
| cells with errors | G/1002 (12), Am/1002 (1), Dm/1002 (1) | those three **+ G/1000 (2)** | **those three only** |

**S2's one regression is gone and nothing got worse.** Warnings are flat overall (101 → 103 across
the twelve) and move both ways; every new one is `chord_not_stated`, the thin-two-part class
(#0314) — a different skeleton zone sounds different chord tones, so the count is zone-sensitive.
Duetto G/1: 47 bars, 12 errors / 2 warnings, **identical to S2** (the close's soprano range,
untouched). Sinfonia C/1000: 31 bars, 0 errors, 0 warnings — unchanged, because the weave does not
sound the plan (W8).

**Gate:** 2008 targeted tests green, including `development_distribution_test` (D018's falsifiable
half) and three new falsifiable modules — `episode_material_seams_test` (every check falsifiable
against the old constant), `rhythm_transform_variety_test` (the 2-cycle is the must-reject) and
`entry_seat_ledger_test` (which PINS the defect: two entries in the same situation share a seat
without the ledger). `lawcheck --new-only` clean, `validate.py` 453, every touched module
re-measured under M008 (`entry_planner_build` 75/80, `select_transform` 30/30 unchanged).

**Nine PRE-EXISTING test failures were surfaced and drained** (operator ruling: *"'I didn't
introduce this' is no excuse not to fix it"*), all test-stale, none code-regressed: four asserted
the composition grid as the literal `1/16` after `LEGAL_GRID` became 1/32 (`cell_transforms_test`,
`notation_source_test` — both now read the constant); six asserted a refusal message that no longer
exists, one of whose cases (`""`) is not a traversal at all but the ABSENCE of a source and now has
its own must-not-reject check (`subject_length_draw_test`); and one pinned minuet seed 42, whose
final cadence is drawn per seed (#0346) and now draws an IAC on `final_ninth` that signs no
ornament, so the render contract had nothing to sound (`render_outputs_test`, re-pointed at a seed
that draws the `cadential-trill` tell, with the precondition asserted so the next draw change fails
loudly).

**Bob — blind, on the same cell (invention C/1000, 2-bar, error-clean): STILL NOT FIT, and the
gate is NOT cleared.** Report: `output/bob_s2b_invention_C_1000_2bar.md`. He was asked S2's three
questions verbatim so the two readings are of the same piece.

**Defect 2 is RETRACTED by name, in his words.** *"Neighbouring episodes are **not** the same
thought at a different pitch. Credit where it is due."* He tested every episode bar against every
other for transposed repetition and found none, and he names the seven devices apart. The seam
conditioning did what it was built to do.

But he refuses the episodes on a ground he did not raise in S2 and which is NOT the material
choice: *"they do not go anywhere"* — none of them cadences, lands or even slows; two are holding
patterns; and above all **they weigh the same as the entries**, 10–12 semiquaver attacks a bar
throughout. *"Differing in FIGURE while identical in DENSITY, register span and articulation is
surface variety, not real variety."* His evidence is bars 23–26, the one passage that thins to 5–6
attacks a bar and *"immediately the most convincing passage in the piece"*. **That is W6's** (the
episode alphabet and one episode that breathes) and it is the operator's own standing note that
surface variety is not real variety.

**Defect 3 is NOT retracted, and its root is now measured rather than argued.** Bars 17–18 are no
longer bars 3–4 (the ledger moved that seat), but he finds three pastes: bars 28–29 = bars 9–10,
bar 18's bass = bar 4's bass, and bars 32–33 = bar 1–2's upper voice under bar 5–6's bass. His own
root cause is exact and it is not the seat search: *"Invertible counterpoint means the lines may
swap; it does not mean a line may be reused at an unrelated transposition without checking what it
now sits against"* — the bar 5–6 bass sat a tenth under a subject at G5, and under a subject at G4
it runs one to four semitones away for eleven consecutive positions. His fix: *"its counterpoint
has to be RE-SOLVED against the register it now occupies."*

**So the seat ledger was necessary and is not sufficient, and the session's own warning proves
which.** It spends the grid's freedom where freedom exists and refuses to degrade where it does
not; at bar 28 it logs that exactly one of 36 seats renders cleanly. **Every surviving paste is a
place where the register left nothing to choose between — #0466 / W5, recorded there with this
evidence.** Defect 3 does not close until the register authority lands, and no amount of choosing
closes it first. [2026-09-22: that direction was abandoned 2026-09-21 — #0466 `superseded` into
#0521, #0521 `wontfix` (`03696a944`) — so this closure condition cannot be met as written. §5.1
item 13 homes the register FUSION (Bob's item 1) on #0414; the pastes are not among its five, and
open #0496 still points them at the closed #0466.]

**What Bob raises that is new, with its owner (none of it this session's, none of it re-derived
here):**

| his fault | owner |
|---|---|
| *"The piece never breathes"* — no rest over a semiquaver and no interior arrival in 37 bars | **UPHELD, and it was not D017's fault.** Ruled by ear the same day: the invention is NOT a continuous genre, and D017's "light, not breaking the flow" had never been implemented. #0490 built the compliant gesture and the invention now takes carried interior arrivals |
| the register peak is at bar 5 of 37, and the spacing runs 0–24 semitones with no principle | **W5 / #0466** — the same root as the pastes |
| no stretto anywhere, *"at the close all but obligatory"* | **W2 / W7**: the invention line frame's ledger owed none (`stretto: optional`, `pile_floor() == 1`), which §4 W1's S5 predicted and the corpus permits. **SUPERSEDED 2026-09-22 (#0496 axis 1):** the operator re-opened exchange and mirror stretto for the invention, reversing 2026-08-16, so the genre declares a device schedule and every seed's ledger now holds the octave exchange its frame certifies; `pile_floor()` rises above 1 wherever the drawn row certifies a mirror stretto (52 of the frame's 512 committed rows). `stretto: optional` was never the gate on any of this -- `exhibition_ledger._add_self_strettos` refuses only `stretto: none`. Whether the CLOSE should owe one regardless is still W2's to answer (decided after the W7 re-sweep, §5.1 item 7) |
| the close DECELERATES — quavers three bars out, no prepared dominant, no 4–3, no trill | **W3** (arrivals that land) and `unified_close.md` |
| the tonal answer's head opens on a leap and outlines a tritone where the subject stepped | the answer mutation (`543e4a29`). Bob said it in S2 too, in the same words. Not W1's, and it is his second-oldest unanswered complaint |
| bars 15 and 30: the bass chatters 12–14 notes against 5–7 above | the episode's lead hand-off against its figuration density — **W6** |

**RULED 2026-09-19, by ear, on the D017 question Bob forced.** The audition was
`invention C/1000` (2-bar) composed with `continuous_flow: false` — harpsichord, Werckmeister III,
A4=415, temperament verified — delivered at `d:\downloads\serenda\invention_joints\`. It landed two
light interior cadences, bar 20 (G) and bar 27 (Dm), both 1-bar `comma` gestures at strength 3.
Operator: **"Yes, but lighter than this. The arrival is right but a bar of 4 attacks is too much of
a stop. Keep them and make the gesture thinner — the motor should THIN, not HALT."**

**So the invention is NOT a continuous genre, and Bob's loudest fault is upheld.** It wants an
audible interior arrival. What it does not want is the arrival this engine can currently build:
`cadence_render_pipeline` stamps BOTH voices from the drawn template, so the bar becomes two
lockstep minims — 4 attacks against 18 either side. That is the same breach of D017's own *"light:
barely audible and not breaking the flow"* that the 2026-07-12 "anvil" was; the fix then shortened
the template, which made the halt briefer without making it lighter, and `continuous_flow: true` on
the imitative genres has been a workaround for the breach ever since rather than a claim about the
genre. **D017 is unchanged — it was never honoured.**

The corpus is on Bob's side twice: `interior_cadence.yaml` puts a lower-bound mean of 1.13 interior
cadences on an invention movement (max 3, overwhelmingly PAC, usually at the `middle` station) with
its own caveat that the detector misses the two-part inventions' known midpoint cadence; and
`episode_material.yaml` measures the thinning device the ruling asks for — **18 of 89 invention
episodes (20%) hold one voice while the other attacks.** One voice holds, the other keeps running.

**#0490** owns the build: the interior arrival carried by the running surface rather than stamped
over it, the attack rate roughly halving instead of falling by four fifths. `continuous_flow` comes
off the invention only after it lands. This is W3's neighbourhood (arrivals that land) and W6's (the
episode that breathes); it is ahead of both in the queue now, because the ear has ruled on it.
[2026-09-22: #0490 is `implemented` (`4a85b118f`, 2026-09-19): `invention.yaml` carries
`continuous_flow: false` and `carry_interior_cadence: true`.]

**Gate status: 1 and 2 met, 3 half-met, 4 not reached.** The checker is clean (G/1000 restored, no
cell worse), `development_distribution_test` is green, Bob retracts the episode-material defect by
name and refuses the seat defect. **The ear is still NOT to be asked.** The next item is not a
parameter on anything built here: it is the register authority, which now has a bar-by-bar witness.
[2026-09-22: the register authority is NOT the next item — its direction was abandoned 2026-09-21
(#0521 `wontfix`, §4 W5); of what this outcome sent it, §5.1 item 13 homes the register fusion on
#0414, and the pastes stay unowned (Defect 3 above). W1/W2's gate is now §5.1 item 2 (a blind Bob
read of the FORM on one duetto and one sinfonia; the operator's 2026-09-19/20/22 hearings are not
taken as it), NOT RUN as of `4680697a4`.]


**Settled design -- the layout settle, 2026-09-23 (written before code).**

The gate read (§4 W2, *Gate read*) failed the FORM of duetto G/1 and sinfonia C/1000 on one sentence, and that sentence is the spec. After the exposition *"the subject returns in G every three bars, like a clock striking"*. Chaz's root was confirmed line by line on `master` `8dce373cd` and on a freshly recomposed trace. W1's layout rebuilds the retired grid in four ways:

- **Every panel is its floor.** `development_tiler._admits`/`_fill` size a panel `max(entry_bars + MIN_EPISODE_BARS, bars_of(d))` from ONE median. All 35 panels in the 15 composed pieces are exactly `entry_bars + 2`, so every sequence sounds for 2 bars, one below the corpus's floor of 3.
- **Each panel carries one entry.**
- **The walk is front-loaded.** The greedy `_devices_per_segment` fills the first key area first. It took 4 of 5 walked devices in duetto G/1, and 26 of 35 and 15 of 19 over the five-seed panels. That area is the home key, at 34-38 % of the body.
- **The ground is split equally, and `trade_cells` draws a link and then overwrites it.**

This settle stays inside W1. It changes nothing in the key planner and nothing in the exhibition ledger, so it pre-empts neither pending ruling: (a) where the tightest stretto goes, and (b) the key planner's station shares. The corpus is used as a diagnostic, to say which shapes are real. The ruler is Bob's sentence made falsifiable. Neither is a ratio to hit (operator, 2026-09-19).

**LS1 · The corpus facts it rests on.**

Populations:
- inventions: 15 works / 508 bars;
- duetti: 4 works / 369 bars;
- sinfonias: 15 works / 544 bars.

Entry measures use only the works with a stated subject length: 13 / 4 / 12.

How the facts were read:
- **Key areas** come from `tKeyArea`, read HELD. An arrival is the onset of an area of `MODULATE_MIN_BARS` (2) or more bars in a new key. The raw reading is reported beside it.
- **The reading is coarse.** 38-48 % of raw areas are one bar long.
- **Every sequence count is a lower bound**, because the detector's floor is 3 bars.
- **The scratch mine** that measured these reproduces the committed `sequence_spans.yaml` runs and `entry_spacing.yaml` exact gaps with 0 mismatches. It is committed below as `tools/research/mine_panel_layout.py`, so every number the layout reads can be regenerated.

1. **Bach puts his sequences where the bars are.**
   - Floor-3 run starts by third of the development: 10 / 8 / 7, 6 / 8 / 11, 6 / 10 / 9.
   - The first held development area holds 8 of 22 runs on 0.308 of the bars, 2 of 25 on 0.087, and 5 of 23 on 0.244.
   - Nothing is front-loaded.
2. **No key area holds three: 0 of 174.**
   - Interior held areas carrying 0 / 1 / 2 sequence runs: 36 / 20 / 1 (57 areas), 28 / 19 / 3 (50), 46 / 19 / 2 (67).
   - Counting D.modulate, D.pedal and D.solo detections as well, two areas reach three. Neither has three renderable disjoint panels:
     - BWV 774: two one-bar solos;
     - BWV 780: a D.modulate detected inside a sequence's own bars.
3. **After the exposition, the home key holds no device of its own: 8 of 8.**
   - 12 runs start in the opening home area across the 34 works.
   - 8 are TRANSITIONS: they end on the bar before the first held arrival, or cross it. There is one per work: BWV 776, 777, 778, 779, 781, 788, 793, 801.
   - 4 lie under the exposition's own statements: 776 b3, 777 b3, 780 b1, 805 b4.
   - None stays in the home key.
   - Per slice: transitions 5 / 0 / 3; under the exposition 3 / 1 / 0; home-only 0 / 0 / 0.
   - D.modulate (3 / 2 / 8) and D.pedal (1 / 0 / 0) occur only in development areas.
   - 26 of the 34 works put nothing there at all.
4. **The mined span is the sequence alone.**
   - Floor-3 runs: {3: 26, 4: 5, 5: 2} (33 runs), {3: 21, 4: 3, 5: 2} (26), {3: 23, 4: 5, 5: 1, 6: 1} (30). 77-81 % are exactly three bars.
   - The grammar's own detection (inventions) gives D.sequence.down {3: 17, 4: 2, 5: 2}, D.sequence.up {3: 9, 4: 3}, D.modulate {2: 2, 4: 1}, D.pedal {4: 1}, D.solo {1: 6, 2: 3}. These are the runs whose `median_low` is `span_bars`.
   - An exact entry starts in the run's first bar in only 3 of 30, 4 of 26 and 4 of 24 runs.
   - No exact statement sounds anywhere in the run in 16, 11 and 11 of them.
   - A contour row sounds in the first bar in 24, 18 and 24.
   - So "a panel is its mined span" put the departing statement INSIDE the span, and the sequence was cut to 2 bars.
5. **Bach never writes three equal gaps longer than a subject: 0 of 29 works.**
   - Measured in subject lengths (SL). No work has 3 or more consecutive equal entry gaps of 1.25 SL or longer, at any tolerance up to ±1/4 SL.
   - This holds on the ruled `exact` population (28 / 15 / 13 such gaps) and on `all` (38 / 49 / 20).
   - The longest such run is 2: BWV 772, 773, 788 and 798 at ±1/4; BWV 773 alone at tolerance 0 (5.0 SL twice).
   - The equal runs he does write are 1 SL or shorter: exposition chains and piles (BWV 772's exposition, 781 b14, 802 b18 and b46, and 798's exposition at 1.04 SL).
6. **The link depends on the subject's length.**
   - The positive `gap - subject` series (inventions, n = 30 over 10 works) is 0.5 / 4.5 / 13.7 bars at p10 / p50 / p90, but 0.25 / 3.25 / 9.0 SL. BWV 777's 12- and 14-bar links are 3 and 3.5 lengths of its 4-bar subject.
   - Drawn in bars for a 1-bar subject, they become 12 and 14 SL.
   - All 12 long draws in the five traced cells came from works with 2-4-bar subjects, and every one was then overwritten.
   - At a 1-bar subject, 20 of the 30 values render at or above `MIN_EPISODE_BARS`; at 2 bars, 24 do.
   - BWV 785's single value renders at neither.
7. **Where W1 is narrower than Bach: recorded here, not changed.**
   - A third of his sequences cross a held arrival: 11 / 33, 6 / 26, 14 / 30. That is at chance (sliding each run over its movement gives 11.1 / 9.2 / 9.9). W1's panel never straddles an arrival.
   - He marks a held arrival with an EXACT entry within -1..+2 bars in only 16 / 72, 14 / 54 and 19 / 82 cases (contour rows: 54 / 72, 34 / 54, 62 / 82). W1 states every arrival with a full statement (`EveryArrivalStated`).

**LS2 · The four changes.** Each one replaces a constant or a clock with a draw or with a rule read from data, in the same commit (§4's rule).

1. **A panel is its departing statement plus a DRAWN span.**
   - **Size.** Block = `entry_bars + s`. `s` is drawn from the grammar slice's mined run-length histogram for that device, restricted to lengths `>= MIN_EPISODE_BARS`.
   - **Conditioned, never clamped.** D.solo always draws 2. A sequence draws 3/4/5 at 17:2:2.
   - **The draw.** One `rng.choices(lengths ascending, weights=counts)` per walked panel, in walk order.
   - **The salt: `SEED_FORM_SPAN_SALT = 479`**, new, in `constants_form.py`.
     - None of the existing salts is free: 457/461/463 are W1's, 467/469 are reserved for W6, and 733 for W3.
     - 479 is unused in `src/`, below the 601 axis floor, and clear of `seed` and `seed + 1`.
     - It is one stream per piece, continued across attempts (A005).
   - **When it is drawn.** Inside the attempt loop, after the ground and exchange conditions, so the fit check and the fill read the same numbers.
   - **Where it is read.** From `data/mined/<slice>/panel_layout.yaml` (`span_runs`). The loader REFUSES any device whose `median_low` differs from the promoted grammar's `span_bars`: the two artefacts describe one population, or neither is trusted.
   - **Unchanged.** `ScheduleGrammar.bars_of` and `bars_of_grammar` stay the MEDIAN. They price the walk's length (`walk_schedule`), which the prelude shares.
2. **The walk is SPREAD across the key areas by the mined measure.** Exact rule, in order:
   - **Caps.**
     - An area's SEAT is `(len(area) - opener) // minimum`, with `minimum = entry_bars + MIN_EPISODE_BARS`. It is how many of the smallest panels the area can hold beside its opening ground.
     - `opener = minimum`, except at the far point when the ledger owes a pile, where it is `pile_floor * entry_bars + MIN_EPISODE_BARS` -- plus `MIN_EPISODE_BARS` per extra WAVE where the pile's strettos cannot run back to back without an entry opening a claim late (`planner.pile_waves`, operator ruling 2026-09-28; `fingerprints_w1_form.md` §4.7c).
     - An area's cap is `min(seat, area_max)`.
     - The HOME area is the development's first, always in the home key. Its cap is `min(seat, home_max)` when the walk's first panel is a `D.sequence.*`, and 0 otherwise.
     - `area_max` (2, fact 2) and `home_max` (1, fact 3) are read from `panel_layout.yaml`.
     - The same loader refuses `home_only != 0`, because that is the premise of the home rule.
   - **Apportion (divisor, D'Hondt).**
     - Each walked panel in turn goes to the area that would have the most bars per panel once it holds it: `len(area) / (panels_there + 1)`, among areas still below their cap.
     - Ties go to the LATER area.
     - If no area has room, the draw is rejected: *"the key areas cannot seat this walk"*.
     - Fact 1 says Bach's sequences fall in proportion to the bars. The divisor form states that for a count without scaling by a fraction of a total (L028). The later tie-break leans away from the home key, which Bach leaves empty in 26 of 34 works.
   - **Slice.**
     - The walk is cut in order. A panel goes to the first area, from the current one onward, that still has quota left.
     - When an area's quota fills, the pointer moves on, so the grounds walked after it OPEN the next area.
     - Leading grounds stay in the home area.
     - Every seam inside an area is therefore a walked transition (Chaz's S2 rule, kept).
     - By construction, the home area's panel is its LAST block. It ends on the bar before the first arrival: fact 3's transition.
   - **Fit.**
     - An area whose slice opens on a panel first gets `ground_of(walk)` (kept).
     - The divisor rule ranks contiguous partitions that fit the actual drawn panel lengths. It keeps its preferred partition whenever that partition fits.
     - The length-targeted walk stops extending after it has a ground and the next prefix cannot fit even at the shortest authored panel lengths. The normal seeded span draw still follows.
     - The draw is rejected unless every area can hold `sum(panel bars) + opener + minimum x (its other grounds)`.
   - This replaces `_devices_per_segment` (the greedy fill) and `_admits`.
3. **Drawn links set the ground's block sizes.** Inside an area the panels keep their drawn bars, and the ground blocks share the rest by their CELLS:
   - **Every ground block but the area's LAST is ONE cell.**
     - The cell is the arrival or trade statement, or the far point's pile.
     - Its link is drawn, then capped by the room that leaves each later ground its minimum: `link = min(L, room)`. A long draw fills the room; it is not redrawn.
     - When `room == MIN_EPISODE_BARS`, nothing is drawn.
   - **The area's last ground holds cells while another one fits.**
     - `L` is kept when `L <= room - entry_bars - MIN_EPISODE_BARS`.
     - Otherwise that draw ENDS the block, and the cell's link is the remainder.
     - Where the room admits only one value (`room < entry_bars + 2 x MIN_EPISODE_BARS`), nothing is drawn.
   - **The link population is fact 6's, in SUBJECT LENGTHS.**
     - `(gap - subject) / subject` over the ruled population, rendered as `int(L x entry_bars + 1/2)`.
     - Only values `>= MIN_EPISODE_BARS` bars are kept. A value below the floor is outside the population at this subject; it is never pushed onto the floor with `max(floor, ...)`. That clamp turned the below-floor third of the draws into exactly the floor period.
     - A work with no renderable value is not a hull member.
     - The positive-gap definition, the hull blend (k = 3, weight <= 0.5) and the single stream (461) are S2's and unchanged. Only the unit is corrected.
   - **A pile of n is n entries.**
     - The first n - 1 cells abut, and the n-th draws its link.
     - Today the n-th cell ALSO abuts, so the next cell's entry lands on the pile. Duetto G/1's traced `pile=3` sounds four entries at bars 28-31 (the fourth a `trade`); invention C/1001's `pile=2` sounds three at 20-22.
     - This is an off-by-one in `trade_cells`, fixed here because this change rewrites that loop.
   - The result: one undrawn remainder per AREA, not one per block. This replaces `_fill`'s equal split (lines 165-174) and `trade_cells`' draw-then-overwrite (lines 137-143).
4. **The ruler rejects a period, both as a test and as the draw's fifth condition.**
   - **Statistic.**
     - Take the plan's whole entry list (exposition, development, peroration) and express the gaps in subject lengths.
     - A RUN is a sequence of consecutive gaps above `1 + 1/4` SL, each within 1/4 SL of the run's first gap.
     - Gaps at or below `1 + 1/4` SL are exempt. That band is the mine's own `pile` class (gap <= subject) widened by the tolerance. An exposition chain or a pile IS equal spacing, and Bach writes both.
     - The 1/4 SL tolerance is a mechanism parameter (D018). It is the widest tolerance at which fact 5 does not change.
   - **Bound: data, never a literal.**
     - The bound is Bach's longest run over the genre's slice. It is computed at load time from the committed `entry_spacing.yaml` (ruled population, each work's gaps over its own subject) by the SAME function.
     - It is 2 on `inventions`, which every imitative genre walks (explicit proxy, ruling 5).
     - A slice promoted later brings its own bound. The duetti's would be 1, from four works.
   - **Journey runs are named, not hidden.**
     - A gap is FORCED when it runs from the first bar of a development area shorter than `2 x minimum` to the next arrival (or the peroration), with no entry between. Such an area can seat its arrival cell and nothing else.
     - A run whose gaps are all forced belongs to the JOURNEY. No draw of W1's can move an arrival, so it is traced (`journey`) and never conditioned.
     - Every other run is W1's.
   - **The fifth condition.**
     - A draw is accepted only when its W1 runs are within the bound.
     - D018 allows a measured zero (0 of 29 works) as a hard rule. This condition has the same shape as the four W1 already draws under, all from the seed (A005).
     - Why a condition and not only a test: the paper model (LS6) shows that the settle's own draws, left unconditioned, still coincide into a W1 run of 3 or more in 4 of 21 inventions, 3 of 19 duetti and 2 of 21 sinfonias.
     - The causes are lumpy per-work link populations (BWV 773's are {4, 4} SL) against panels that are 4 bars long at a 1-bar subject 81 % of the time.
     - A test alone would therefore fail on real seeds and ship a clock Bob would hear.
   - **Test.**
     - It lives in `tests/development_ruler_test.py`.
     - Its must-reject fixture is the failed duetto's own list: bars 1 2 3 6 9 12 15 18 22 25 28 29 30 31 34 38 43 at a 1-bar subject. The gaps are 1 1 3 3 3 3 3 4 3 3 1 1 1 3 4 5: a W1 run of 5.
     - It replaces the bar-bin envelope check, which admitted that list (the 2-3 bin at 0.571 against p90 0.667). Bins in bars compared with Bach's bars, across his subjects of 1/2 to 6 3/8 bars, were never commensurate.
     - The [2.5, 3.5) SL share and the floor-period share remain DIAGNOSTICS that the confirming compose reports. They are never gates.

`_rotate_panel_off_far_point` is deleted. Every area opens on a ground block, and the far point is always an area's first bar, so the rotation can never fire. `lay_out` asserts that invariant instead.

**LS3 · Modules, functions, M008.** Counts are `check_m008._statement_lines`; each function is capped at 30.

| module | now | change | budget |
|---|---|---|---|
| `common/constants_form.py` | 28/80 | adds `SEED_FORM_SPAN_SALT: int = 479` | 29 |
| `analysis/device/extract_span_bars.py` | 43/80 | extract `span_runs(*, pieces, members) -> dict[str, dict[int, int]]` (the run histograms `mine` already builds, minus ground and point markers); `mine` takes its medians from it | <= 50 |
| `analysis/form/panel_layout.py` | new | pure core of the mine (facts 1-3) | <= 80 |
| `tools/research/mine_panel_layout.py` | new | the tool | measurement tool, `# lawcheck: M008` opt-out allowed |
| `planner/development_panels.py` | new | `PanelCorpus`, `load_panel_corpus`, `draw_panel_bars` | <= 50 |
| `planner/development_spread.py` | new | `panel_caps`, `apportion`, `slices` | <= 50 |
| `planner/development_tiler.py` | 64/80 | `lay_out` returns area skeletons plus the fit check; delete `_devices_per_segment`, `_admits`, `_fill`'s equal split; keep `segments_of`, `ground_of` | <= 60 |
| `planner/development_ground.py` | new | `realise` returns blocks and cells | <= 50 |
| `planner/development_cells.py` | 43/80 | `trade_cells` (pile of n, no forced draw, a draw that ends the block); new `lead_cell`; `pile_size_for` reads the area | <= 60 |
| `planner/development_links.py` | 68/80 | populations in SL, rendered; members filtered; `next_link` loses the clamp | <= 76; if more, move `pile_sizes_interior` to `development_cells` |
| `planner/development_ruler.py` | new | `equal_gap_run`, `forced_gaps`, `bach_bound` | <= 50 |
| `planner/development_draw.py` | new | the five-condition loop, moved out of `_blocks`; per-attempt body `_attempt` <= 30 | <= 75 |
| `planner/development_walk.py` | 38/80 | delete `_rotate_panel_off_far_point`, `pile_seats`, `blocks_fit` (the fit check now owns them); `tile_development` becomes a thin call | <= 30 |
| `planner/development_placer.py` | 76/80, `_blocks` 29/30 | `_blocks` deleted; stamp stations; causes from cells; trace | <= 55 |

Untouched:
- `domain_plan.py` (80/80);
- `device_schedule_grammar_load.py` (80/80);
- `device_schedule_walk.py`, `key_planner*`, `development_grammar.py`, `development_stations.py`, `domain_development.py`, `exhibition_ledger.py`, `imitative.py`;
- every `entry_planner_*` and `episode_planner_*` module.

**LS4 · What stays, kept as it is.**
- **The conditioned walk.** Its four conditions and its single salted stream (457) stay. `WALK_ATTEMPTS_MAX = 64` stays: in the paper model, raising it to 256 rescues none of the settle's refusals, because every one is geometric.
- **The walk's own length accounting.** `draw_walk` / `walk_schedule` / `affordable_devices` (#0495) and the median `bars_of`.
- **`segments_of`**, including an interior cadence owning its own bars.
- **Contiguous walk slices, and a segment opening on a ground block** (Chaz's S2). `walk=` and `blocks=` are still traced separately.
- **The cause vocabulary.** `_causes` / `_ground_cause`: arrival, panel_start, panel_end, pile, trade, peroration.
- **The pile.** It appears only when the ledger owes it; it is placed at the far point. `draw_pile_size` keeps its interior series, floor and ceiling (#0505).
- **The link population's definition**, the hull blend, and the one link stream per piece.
- **The journey reservation** (spec §4.7, §4.7a).
- **W2's ledger and station mapping, whole.** Ruling (a) is not touched.
- **S2b's pieces**: the seam-conditioned material, the seat ledger and the transform ledger.
- **`MIN_EPISODE_BARS`** as a feasibility bound.
- **`plan_invariants_development`.**
- **The distribution test's pairwise-different and causes checks.**

**LS5 · Hard stops.**
1. **The committed mine tool does not reproduce LS1.** That means facts 2-3's counts, or the grammar's span histogram (inventions: sequences per interior area {0: 36, 1: 20, 2: 1}; transitions 5, under the exposition 3, home-only 0). A scratch reading is not a tool's reading.
2. **A span histogram's `median_low` differs from `span_bars`.** Refuse and re-mine; never override.
3. **A composed plan has a W1 run above the bound.** The fifth condition is mis-wired.
4. **A 1-bar cell refuses, or the 2-bar invention refuses more often than LS6 predicts.** Stop. The following are all forbidden: a shortened panel, a relaxed cap, a dropped exchange, a raised `WALK_ATTEMPTS_MAX`, and a ruler bound read from anywhere but the data.
5. **A confirming compose's entry list differs from LS6's.** The build departs from this spec. Stop and re-read before a second compose (`way_of_working.md`).
6. **A module is over its LS3 budget**, or `development_placer` or `development_links` goes above 80. Split as LS3 says; never compress.
7. **A 1-bar cell is not E010 error-clean.** It does not reach Bob.
8. **Bob hears a clock made only of forced gaps.** That clock belongs to the key planner (LS8 item 2). It goes on the outstanding list; it is never a reason to retune W1.

**LS6 · Predictions, as numbers to confirm.**

What the paper model is:
- These rules, run over the key planner's own inputs for each seed. The inputs (journey, recap, cadence bars, ledger) were captured at `plan_development` from plan-only runs of `master` `8dce373cd`.
- The walk is drawn by the live `draw_walk`.
- Under the draw order specified in LS2, the lists below are bar-exact.
- They are predictions for the one confirming compose, not fixtures (E008).

Per confirming cell:

| cell | areas (start, tileable bars) | caps -> quota | blocks per area | home area | development entries (with exposition and peroration) | gaps | W1 run |
|---|---|---|---|---|---|---|---|
| duetto G/1 (owes 3 exchanges, pile floor 3) | 3/15, 18/7, 25/3, 28/10, 38/5 | [1,1,0,1,0] = 3 = owed, so forced -> [1,1,0,1,0] | [2,2,1,2,1] = 8 (was [5,2,1,1,1] = 10) | trade + one D.sequence.down at 14-17 into D; 3 entries (3, 10, 14), was 5 | 1 2 3 10 14 18 21 25 28 29 30 33 38 43 (14 entries, was 17) | 1 1 7 4 4 3 4 3 1 1 3 5 5 | 2 |
| duetto C/1000 (owes 3, pile floor 2) | 3/14, 17/11, 28/10, 38/6 | [1,2,2,1] -> [1,1,1,0] | [2,2,2,1] | trade + D.sequence.down at 13-16 | 1 2 3 13 17 20 24 28 29 34 38 44 | 1 1 10 4 3 4 4 1 5 4 6 | 2 |
| invention C/1000, 1-bar (owes 1, no pile) | 3/10, 13/7, 21/7, 29/4 (cadence bars 20, 28) | [1,1,1,0] -> [1,0,1,0]; G/Dm tie at 7 goes to Dm | [2,1,2,1] | trade + D.sequence.down at 9-12 | 1 2 3 9 13 16 21 24 29 33 | 1 1 6 4 3 5 3 5 4 | 1 |
| invention C/1000, 2-bar | 5/8, 13/7, 21/6, 28/4 | -- | -- | -- | **REFUSES**: the owed exchange panel needs 2 + 3 bars beside a 4-bar ground, 9 bars in one area; tally 30 "the key areas cannot seat", 30 "an area cannot hold its slice", 4 "no ground" | -- | -- |
| sinfonia C/1000 (owes nothing) | 4/7, 11/7, 18/6, 24/3 | attempt 1 [trade, seq.down] is rejected by the fifth condition (18, 21, 24 then the forced 24->27 make a W1 run of 3); attempt 2 [trade, imitate] has no panel | [2,1,1,1] | trade + imitate, entries 4 and 8 | 1 2 3 4 8 11 18 24 27 | 1 1 1 4 3 7 6 3 | 1 |

Duetto G/1 in detail:
- **Walk.** Accepted at attempt 3: `[D.trade, D.sequence.down, D.imitate, D.sequence.up, D.modulate]`. Attempt 1 has no ground. Attempt 2 is master's accepted walk, which has four panels, and the areas seat three.
- **Exchanges.** They now land one per key area: @8 on bars 15-17 (G), @10 on 22-24 (D), @12 on 34-37 (Bm). On master all three sat in G, at 7-8, 13-14 and 16-17.
- **Pile.** Exactly 3 entries (28-30).
- **Floor period.** Gaps of exactly 3 bars fall from 8 of 16 to 3 of 13.

The other traced cells:
- Duetto C/1000 and invention C/1000 accept master's own attempt-1 walk.
- Five-seed duetto G/1000-1004: gaps 1 1 10 4 3 4 4 1 5 4 6 / 1 1 10 5 4 6 1 1 4 4 3 6 / 1 1 5 7 4 6 1 3 4 4 5 3 / 1 1 7 3 4 8 1 1 4 4 6 3 / 1 1 13 4 6 5 1 1 3 5 4 3. Attempts 1 / 2 / 7 / 13 / 1.
- Five-seed invention 1-bar C/1000-1004: gaps 1 1 6 4 3 5 3 5 4 / 1 1 6 4 7 1 4 5 3 / 1 1 5 4 4 1 5 9 3 / 1 1 6 4 5 7 4 3 / 1 1 4 5 7 6 3.
- Every one of these lists has a W1 run of 2 or less, and no two share an entry grid.
- The link members change wherever BWV 785 was a candidate.

Over seeds 1 and 1000-1019 per cell (paper model):

| cell | master refused | settle refused | W1 run >= 3, unconditioned | journey runs > 2 | attempts p50 / p90 / max |
|---|---|---|---|---|---|
| invention, 1-bar pinned | 0/21 | 0/21 | 4/21 | 0 | 2 / 4 / 7 |
| invention, length drawn | 1/21 | 2/21 (+1001, a 2-bar draw) | 4/19 | 0 | 2 / 6 / 7 |
| invention, 2-bar pinned | 8/21 | 12/21 (+1000, 1001, 1003, 1010) | 1/9 | 0 | 5 / 14 / 14 |
| duetto G | 1/21 | 2/21 (+1011) | 3/19 | 0 | 3 / 18 / 21 |
| sinfonia C | 0/21 | 0/21 | 2/21 | 5/21 (C/1, 1007, 1012, 1017, 1018) | 1 / 3 / 7 |

The fifth condition costs 0.1-0.5 extra rejected attempts per plan.

Invariants, true on every seed by construction:
- the home area holds at most one panel, and when it holds one, that panel is a sequence ending on the home area's last bar;
- no area holds more than two panels;
- every panel is `entry_bars` plus a span from the histogram (at 1 bar: sequences 4/5/6, modulate 3/5, pedal 5, solo 3);
- no pile has an extra abutting entry.

**LS7 · What ruling (b) would add, and what it would not.**

What (b) adds:
- **The first arrival moves.** At the mined station shares (0.06 / 0.137 / 0.125 of the body) it falls at bar 4 / 6 / 5. W1's own reservation, `first_arrival_min_bar`, then decides: bar 6 for the duetto, 7 for the 1-bar invention, 10 for the 2-bar invention, 7 for the sinfonia.
- **The home area shrinks to one `minimum` area.** Its seat becomes 0, so its cap is 0 by capacity and the home rule never fires. The rule stays correct for when it can fire.
- **The bars move to the middle**, and the divisor spread places the walk there. Under (b) alone, the greedy fill would front-load the second area instead.
- **Fewer gaps are forced.** More middle areas reach `2 x minimum`.
- **The 2-bar invention's 9-bar exchange panel finds an area.** The refusals this settle adds are the evidence (b) is waiting on.

What (b), as posed, does not reach:
- `base_journey` divides the middle evenly (±2 jitter, clamped at `min_area_bars`).
- A body at its length floor therefore still has every area at `min_area_bars`. [2026-09-23: every area but the far point's, which since the O3 fix also holds the pile its ledger owes.]
- The five sinfonia journey clocks are unchanged by (b).
- Bach's interior held areas are not even: p10 / p50 / p90 of 2 / 4 / 9, 2 / 5 / 11, 2 / 4 / 8 bars.

**LS8 · What the goal needs that this does not address.**
1. **The BUILD.** Bob also said *"the middle entries are spaced no closer than the opening ones"*. That is W2's work, under ruling (a). This settle removes the clock; it does not make a build. If Bob refuses the form for lack of a build, that refusal is W2's.
2. **The journey's own period** (LS7). It affects 5 of 21 sinfonia seeds. It is the key planner's; it goes on the outstanding list and is not filed without asking.
3. **The 2-bar invention's owed `exchange@8`** (#0496 axis 1).
   - Master already refuses 8 of 21 two-bar seeds: 6 for "too few exchange panels" under #0495's device cap, and 2 on geometry.
   - The settle refuses 12. Master composed the other four only by rendering a 2-bar sequence.
   - There are three ways out, and none is taken here:
     - ruling (b);
     - the panel departs from the preceding cell's statement instead of its own (fact 4: 3 of 30);
     - a panel crosses an arrival (fact 7).
4. **The arrival statement (fact 7).** In an area shorter than `2 x minimum`, the arrival's full statement fills the whole area.
5. **An alternating period (3, 4, 3, 4)** is not a run of equal gaps, so the ruler does not see it. The floor-period share is reported for it.
6. **`LeadSchedule.lead_for(dev_index)`** still strictly alternates between two voices. It is marked, and kept by the W1 spec §4.6. It was not measured here.
7. **The sinfonia sounds its weave, not this plan** (W8, #0411).
8. **The duetto and the sinfonia read `inventions`** for links, piles, spans and the ruler's bound (ruling 5), unchanged.

**Two counts in the gate read are corrected against the recomposed trace:**
- 8 of the duetto's 16 gaps are exactly 3 bars, not 9.
- 6 of its 7 link draws were overwritten, not 7 of 8. The one kept, at bar 31, drew the 2-bar floor.

(The file-by-file build plan that transcribes LS2-LS3 is the session's; the evidence scripts
that produced LS1 and LS6 are committed as `tools/research/mine_panel_layout.py`.)

**LS9 · The confirming compose, 2026-09-23 (as built, `s/w1-layout`).**
- **LS6 confirmed bar for bar on all five cells.** Duetto G/1: `1 2 3 10 14 18 21 25 28 29 30 33 38
  43`, accepted at attempt 3. Duetto C/1000: `1 2 3 13 17 20 24 28 29 34 38 44`. Invention C/1000
  (1-bar): `1 2 3 9 13 16 21 24 29 33`. The 2-bar invention REFUSES (tally 29 / 30 / 5). Sinfonia
  C/1000: `1 2 3 4 8 11 18 24 27`, attempt 1 rejected by the fifth condition. All four composed
  cells are E010 error-clean.
- **Diagnostics (never gates).** Gaps of exactly 3 bars, which at a 1-bar subject are both the floor
  period and the [2.5, 3.5) SL share: duetto G/1 3 of 13 (was 8 of 16), duetto C/1000 1 of 11,
  invention C/1000 2 of 9, sinfonia C/1000 2 of 8.
- **Refusals match LS6 over seeds 1 and 1000-1019.** Invention (length drawn): the planner refuses
  1001 and 1017, both 2-bar draws. Master refuses 1017 and also 1014, an episode voice crossing in the
  body, which the paper model cannot see. Duetto G: 1011 and 1018.
- **The error-clean count FELL: 16 of 18 inventions and 16 of 19 duetti, against master's 18 of 19
  and 18 of 19 on the same seeds.** W1 §9 predicted no fall. Every new error is a `literal_repeat`
  in an episode. Four of the five sit in a `D.sequence.*` panel realised inside one key area:
  invention C/1 at bar 10, duetto G/1001 at bars 14 and 36, duetto G/1014 at bar 33. The fifth is
  duetto C/1004's 12-bar home-key link, bars 4-15.
  - **Root.** `transposition_for` returns 0 for a same-key gap, so the panel's repetitions stand in
    place. That is W6 §3's stated root, not a W1 defect. It stayed silent on master because every
    panel there was its 2-bar floor. The settle draws Bach's 3-5 bars, and at that length an
    unmoving cell loops.
  - **Owner.** It goes to W6 §3 (`fingerprints_w6_episodes.md`), with these seeds as its
    must-clear set. It is never repaired in W1 by shortening a panel (LS5 item 4).
- **The augment over-charge, fixed in this change.** An intermediate batch of 40 pieces showed a
  second mechanism behind these loops. In a two-voice texture a certified carrier takes every
  non-prep repetition in ONE span, but an augment was charged TWO: augment sounded on 9 of 2097
  repetitions, and the unconsumed span became a free run-on that looped. Longer links grew that
  run-on, and it produced `literal_repeat` in 7 of 17 composed duetti (master: 0 of 20). The planner
  now schedules only the transforms the realising path sounds
  (`episode_planner_schedule.admitted_transforms`, gated on `carrier_texture`, the predicate the
  renderer's carrier branch reads). On that batch, errors fell from 10 to 6.
- **The gate read (§5.1 item 2), blind Bob on the FORM, 2026-09-23: both pieces REFUSED, and the
  clock is gone from both.** Duetto G/1 (piece J): *"The spacing of entries is not mechanical"*. He
  refuses the proportion instead: *"The first 20 bars never leave G and state the subject four times
  at the same pitch level ... That is 43% of the piece standing still."* That is ruling (b)'s
  question (LS7), and LS10 below builds it. Sinfonia C/1000 (piece K): *"every episode is built from
  halves of the subject"* is W8's saturation (#0411), which §5.1 item 2 does not count. *"Nothing
  is closed off between bar 1 and bar 30"*, with no cadence closing a section, is W3's arrivals
  (parked). Neither read names a W1 fault.

**LS10 · Ruling (b), taken 2026-09-23 under the operator's unattended delegation ("if you need
musical opinion, ask Bob; make sensible decisions yourself"), on Bob's refusal above.**
- **The rule.** The journey's first area and tonic return are the grammar slice's MEASURED station
  shares (`entry_spacing.yaml` `pooled.<ruled>.station_bar_shares`). The first area ends at the
  `exposition` share (inventions 0.137) and the return begins at one minus the `return` share
  (0.7913). This replaces the spec's 0.35 / 0.80, for the genres that name a `device_grammar` slice
  (invention, duetto, sinfonia; the latter two read `inventions` under ruling 5).
- **Scope.** Every other model keeps the historical shape: `allocate_key_bars` and `base_journey`
  default to `HISTORICAL_SHAPE`. The route guard (`journey_mode_balance`) measures under the SAME
  shape the executor applies, through one function, `planner.journey_station_shape.journey_shape_for`.
  A guard that estimated 0.35 while the piece was placed at 0.137 would cap bars the piece never
  sounds.
- **Predictions, written before the confirming compose.** The jitter stream does not depend on the
  shape, so each arrival keeps its old offset; W1's clamps are the floor.

  | cell | journey now | predicted |
  |---|---|---|
  | duetto G/1 | G@1 D@18 Em@25 Bm@28 G@38 | G@1 D@8 Em@18 Bm@25 G@38 |
  | duetto C/1000 | C@1 G@17 Dm@28 C@38 | C@1 G@7 Dm@22 C@37 |
  | invention C/1000, 1-bar | C@1 G@13 Dm@21 C@29 | C@1 G@7 (clamped from 6) Dm@18 C@29 |
  | sinfonia C/1000 | C@1 G@11 Dm@18 C@24 | C@1 G@7 (clamped from 5) Dm@15 C@24 |

  - In every cell the home area's seat falls to 0, so it holds no panel.
  - The route draws are unchanged: at a 0.137 first area, a 3-area route with two opposite-mode
    areas measures 0.436, still inside the 0.44 cap, and every route refused before is still
    refused.
  - The walks and bar lists downstream are new draws and are not predicted bar for bar. Invariants
    only: the ruler holds, and every cell is error-clean.
- **Confirmed at the one compose, 2026-09-23.**
  - Duetto C/1000, invention C/1000 and sinfonia C/1000 match the table exactly.
  - Duetto G/1 gives G@1 D@8 Em@18 **Bm@24** G@38. The one-bar miss is the prediction's arithmetic,
    not the build. On the old journey, Bm's jitter draw was -2, and the Em-plus-`min_area` clamp
    raised it to 28; the table read that as a -1 draw. At the true -2 the prediction is 26 - 2 = 24.
  - Every cell's home area holds no panel: quotas [0,1,0,2,0], [0,1,2,0], [0,1,1,0] and [0,0,1,0].
  - The routes are unchanged, and all four cells are error-clean.
  - Duetto G/1's entries are now `1 2 3 8 14 18 24 25 26 29 33 38 43`; its home key holds bars 1-7,
    where it held 1-17.
- **The census improves over seeds 1 and 1000-1019.** Each figure is the error-clean count of the
  pieces composed:

  | genre | master | settle | settle + (b) |
  |---|---|---|---|
  | invention C | 18 of 19 | 16 of 18 | 18 of 18 |
  | duetto G | 18 of 19 | 16 of 19 | 19 of 21 |
  | sinfonia C | -- | -- | 21 of 21 |

  - The duetto now refuses nothing: 1011 and 1018 compose.
  - The invention refuses 1014 (the episode voice crossing master also refuses), 1017 (a 2-bar
    draw) and 1018, a 1-bar geometric refusal (areas [4, 5, 6, 3, 5]). The 2-bar 1001 now composes.
  - The two remaining duetto errors: 1001 bar 36 sits in a same-key `D.sequence.up` panel (W6 §3),
    and 1017 bar 45 is master's own dominant-prep loop. [Both fixed: 1001 by W6 §3; 1017 on
    2026-09-23 by the pedal tail's figure-loop veto, `episode_renderer_v2.md` §4.6a.]
- **The gate re-read (§5.1 item 2), blind Bob on the FORM, with (b): both pieces REFUSED again,
  and both faults he named on master are gone.** Duetto G/1 (piece L): *"The opening is crisp"*.
  The home key no longer stands still and no clock is heard. The refusal moves to the back half:
  *"it peaks at bars 25-27 and then marks time in B minor for ten bars"*. What he heard, and where
  each part goes:
  1. **W1's own residue: a panel departs with a FULL statement.** In the Bm area, the pile's entry
     (24-26) is followed by two panels, each departing with a statement in the same key (29, 33).
     The seat grid then repeats a seat already sounded (the `entry_seat_ledger` warning), so bars 29
     and 33 sound as bars 25 and 24 again: *"a lecturer repeating his last slide"*. Fact 4 says Bach
     departs a run on a head (a contour row starts 24 of 30 runs), almost never on an exact
     statement (3 of 30). This is LS8 item 3's second way out, owed to W1 as its next increment and
     NOT built here.
  2. **W2: no build past the far point.** The only tightening is the far-point pile. The
     peroration's octave stretto a quaver apart sits in the low register, *"bar 1 again with an
     echo underneath"*. That is ruling (a)'s question, and register. [Ruled 2026-09-23: the stretto
     stays at the peroration and its register is fixed (§5.1 item 15).]
  3. **W3: the arrival inversion at bar 8 is buried** (*"goes by unnoticed"*). W3 is parked.
     [Unparked 2026-09-23 by §5.1 items 17 and 18.]

  Sinfonia C/1000 (piece M): bars 8-13 *"run on a treadmill"*, the middle keys *"plateau"*, and there
  are only two real cadences. The first is the weave's saturation (W8, #0411), the second W3. The
  sinfonia sounds its weave, not this plan (LS8 item 7). **The settle and (b) are LANDED as a step**,
  on the W4 precedent: Bob's remaining faults lie outside what the change does, the faults he named
  on master are cured, and the error-clean census stands at or above master's. §5.1 item 2 stays
  NOT MET.
- **One test fixture moved.** `tests/formal_planner_fixtures.make_brief` (a 2-bar subject at the
  body's length floor) now walks one development key area, not two. Under (b) its two middle areas
  were 8 bars each, one short of a sequence panel (2 + 3) beside its 4-bar opening ground. What the
  fixture needs, as it states, is a journey whose areas can seat a walk.

**LS12 · The crossing panel: §5.1 items 25 and 26. Built and REFUSED (2026-09-25); the branch was parked, then DELETED 2026-09-28 (ruling: parked work is addressed or deleted, never archived).** Designed as `fingerprints_w1_form.md` §4.9 on that branch (an owed exchange panel seated across a joint arrival, departing on the head, planned as one sequence and cut into two single-frame halves). Every plan-level prediction held in the census -- the live draw reproduced the paper model on 43/43 cells, sinfonia 21/21 and invention 18 + G/1000 byte-identical, the 8 predicted duetti moved, all 10 moved pieces error-clean -- and blind Bob refused all three he read (C/1018, duetto G/1, C/1013), each naming the crossing. The root, measured: the crossing spins the head's STATEMENT (a quarter or half bar) as its cell, 8-16 statements in 4 bars, where Bach's crossing sequences repeat a unit of about a bar 2-4 times (20/20) -- item 4's cell saturation again, and master's same-key 4-bar episodes carry it too (8 statements in 24 of 38). Also the crossing's own: W3 stamps the new key's dominant before the arrival and the continuing sequence denies it (*"a lurch"*, *"E minor never arrives"*). The next design was the SEQUENCE UNIT -- item 20's shorter links and item 31's 3-bar crossing rest on it; it was built to B6 and DROPPED 2026-09-28 (`fingerprints_w6_episodes.md` §3.6). This paragraph is the record; the branch is gone.

### W2 — The peak is a build: the full certified set, each combination once, in order  *(F2)*

**Goal.** "Why *here*?" answered: for every imitative genre, every certified device × certified
offset is exhibited once along a rising build to the far-point pile, then a release, then the return
and the peroration, which takes the tightest self stretto in a register that is not buried low
(ruling (a), §5.1 item 15) — the standing 2026-08-23 ruling ("every certified combination … each
offset") kept, and the same combination never repeated.

**Mechanism.** An **exhibition ledger** on the plan (the `DeviceSchedule` carrier the duetto threads;
the invention and sinfonia get the same carrier with their own certified sets): the combinations in
build order (`duetto_genre.md` §2.2 rows 5–8 for the duetto; prime → inversion → stretto pile →
return for the invention; the sinfonia's from its weave tables), each taken **once**, including the
peroration's stretto. `treatment_for` reads the next undeployed combination at the entry the walk's
causes place; `STRETTO_DEV_TENSION` retires. **Placement is by journey station, not by curve
fraction**: the far point (the key fact `climax_placement.fifths_distance` already computes) takes
the pile; the tonic return takes the peroration. Where a subject's self- and mirror-offsets coincide
(duetto G/1: both 1/4, quality 1.0) the pile is prime against prime, then prime against inversion, one
subject-length apart. `device_proposals` already returns exactly the planned treatment (no fallback,
ruling 2026-08-24); the `treatment_for` docstring that still says "the table proposes, `_build_entry`
disposes" is drift to fix. The publish attestation (`checker/device_attest`) is unchanged.

**What the goal needs that this does not address.** The arc curve and `CLIMAX_LATEST_END` remain
R1 / L028 constructions; W2 stops placing devices on them and does not rebuild them.

**Corpus ground.** The Art-of-Fugue / Duetti warrant in §2.2; the pile placement from Step 0 item 2;
`climax_placement.py`'s mined law (grounded on the deleted 2026-08-04 dossier with pre-rebuild ids —
re-checked when the slice is regenerated).

**Prediction.** Duetto G/1: the Bm region becomes inversion (arrival), one mirror stretto, the
stacked pile, a 3–5-bar sequence back to G; tight devices 4 → the certified set exactly (one self,
one mirror, plus the peroration). Invention C/1000: strettos 3 → 1 pile + the peroration's.

**Gate.** As W1; Bob on the climax region and the return; the ear before merge.

**Docs.** `duetto_genre.md` §2.1/§2.2 (the "each offset once" reading recorded), §8/§9;
`entry_planner_treatment` docstring; `axes.md` §4 (the arc realised as a build — the #0207 lineage).

**Ruling.** Record only: the full certified set, each combination once (consistent with 2026-08-23
and 2026-08-24). No overturn asked.

**Settled design — session S2, 2026-09-19 (written before code, spec index §5.1).**

**S1 · The station law stands, on W1's restated warrant.** W2's `far_point_pile` station is
unchanged; what changes is why it is there. See W1's settled §S1: §3.2's refutation pooled the 27
structural exposition piles with the 16 interior ones, and it tested one of the three
interchangeable peak devices `climax_placement.py` records. Against the interior bars the far
point is at its own base rate (2 observed, 1.27 expected). The pile stays at the far point because
**the engine owns one climax concept**, and it exists **only when the ledger owes pile
combinations** — which is also Bach's majority case (18 of 29 works carry no interior pile).

**S2 · The exchange capacity is short, and the walk is CONDITIONED rather than the ruling
weakened.** §4.1's refusal ("the exhibition owes n exchanges but the walk gave m panels") is not
rare — it is predicted to fire on roughly half of all duetto seeds, and that is a measurement, not
a guess:

- the duetto owes **3** exchanges (`data/genres/duetto.yaml` `deploy_exchange: [8, 10, 12]`, all
  three certified by a `grail`-rung pair);
- an exchange needs a two-voice MOVING panel, so its hosts are `D.sequence.up`, `D.sequence.down`
  and `D.modulate` only. `D.pedal` holds its bass and `D.solo` sounds one voice — neither can
  exchange, so widening the host set is musically wrong, not merely unruled;
- `data/mined/inventions/walk_panels.yaml` at 45 target bars gives those three devices
  `59 + 52 + 33 = 144` panels over 50 walks — **a mean of 2.88 per walk against 3 owed**. At 50
  target bars it is 3.02. `sequence_panels_per_walk` reaches ≥ 3 in 16 of 50 walks; adding the
  0.66 modulates per walk puts the joint at roughly half.

The three ways out are a longer duetto body (the genre is already at `scope: extended`), a smaller
`deploy_exchange` (which overturns the 2026-08-23 full-set ruling), or **conditioning the walk on
the exhibition's own requirement** — and the third is the one that overturns nothing. It is the
same move W1 already makes for the journey: the walk is drawn with FIXED POINTS, and "the piece
owes three exchange-capable panels" is a fixed point of the same kind.

`walk_development` therefore takes `min_exchange_panels: int` (0 for every genre whose ledger owes
no exchange — the invention and the sinfonia are untouched [2026-09-22: no longer the invention —
since `2194e89a7` (#0496 axis 1) `invention.yaml` declares `deploy_exchange: [8]`, so its ledger
owes one exchange on every seed and `development_placer` conditions its walk on it]) and draws
successive walks from its
ONE salted stream until one carries at least that many `EXCHANGE_DEVICES` blocks, refusing after
`WALK_ATTEMPTS_MAX` with the grammar, the body length and the owed count named (L021 — a
conditioned draw, never a relaxed requirement). The condition is conservative: `tile_development`
may SPLIT a walked device at a journey boundary into several same-device blocks, which can only
raise the realised panel count. The attempt count is traced, so **the confirming compose measures
the conditional rate directly** — predicted 1–3 attempts typically, and a refusal at
`WALK_ATTEMPTS_MAX = 64` is then a 1-in-10⁻¹⁹ event rather than a coin flip.

**S3 · Predictions (falsifiable, before the confirming compose).**

- **Duetto G/1.** Ledger = exchange 8, 10, 12 (`panel`), inversion (`first_arrival`), mirror
  stretto 1/4 (`far_point_pile`), self stretto 1/4 (`peroration`) — six combinations, each once.
  `pile_floor() == 2`, so the far-point pile holds 2 entries: the arrival statement and the mirror
  stretto. `L1 Exhibition` lists six items; `L1 Development` reports the walk's attempt count.
  Tight devices 4 → 2.
- **Invention C/1000.** Line frame, `stretto: optional`, no device schedule: the ledger holds the
  inversion and a self stretto only where the row certifies one — `L1 Exhibition` lists ≤ 2 items,
  `pile_floor() == 1`, **no pile**. The three tension-band strettos Bob heard collapse to at most
  one, at the peroration.
- **Sinfonia.** The plan's treatments follow the ledger; the weave substitutes where its own
  tables cannot certify (W8's territory). Read fresh.
- No `parallel_perfect`-class change is predicted by W2 (that is W4).

**Outcome (status 2026-09-22).** **BUILT, on `master` since 2026-09-19** in `d757106fb` with W1 (the
S2 and S2b outcomes under §4 W1 are W2's too), and extended since by #0505 (`e7d30977d`, the pile's
floor conditions the walk), #0500 (`791a48f78`, a delayed entry's stretto follower completes its
statement), #0526 (`cfaab0bf1`, the pile's stretto follower) and #0496 axis 1 (`2194e89a7`: the
invention declares a device schedule, so its ledger owes exchange@8 on every seed and a mirror
stretto where the drawn row certifies one — S3's invention prediction above no longer holds). **The
gate is NOT met**: it is §5.1 item 2's blind Bob read of the form on one duetto and one sinfonia,
not run as of `4680697a4`. The sinfonia's ledger reaches its plan, not yet its sound (W8). Whether
the invention's close owes a stretto regardless is decided after the W7 re-sweep (§5.1 item 7).

**Gate read -- §5.1 item 2, 2026-09-23: FAILED on both pieces** (blind Bob, form only; duetto G/1
and sinfonia C/1000 composed on `master` `2746bfb92`, the re-swept library). Duetto: *"The piece
never builds. The middle entries are spaced no closer than the opening ones, and the subject is never
turned upside down. The only stretto is a one-bar echo at the octave, an eighth apart, that turns up
after the return has already landed"*; after the exposition the subject returns in G every three bars,
*"like a clock striking"*. Sinfonia: the subject's back half sounds in some voice every half-bar
through the episodes, so *"an entry has nothing to stand out from"*; the one close stretto sits on a
single chord. **Chaz's attribution (traces recomposed bit-identical):** the form failure is **W1's
first, W2's second**; the sinfonia's saturation is **W8's** (#0411's weave: every gap filled with
back-to-back half-bar marches whose cells are the subject's own windows, 30 of 38 episode half-bars),
so §5.1 item 2 does not count it here.
- **The single root -- W1's layout rebuilds the retired grid.** (1) Panel size = its floor:
  `development_tiler._admits`/`_fill` size a panel `max(entry_bars + MIN_EPISODE_BARS, bars_of(d))`, and
  `bars_of` returns ONE MEDIAN per device (sequence 3, modulate 2), so every exchange-capable panel is
  exactly the old period -- and the mined span measures the sequence alone while the block must also hold
  its departing statement, so the sequence rendered is 2 bars, under the corpus minimum of 3. (2) One
  entry per panel (`development_placer._causes`). (3) Greedy front-loading
  (`development_tiler._devices_per_segment`): the first key-area segment took 4 of the walk's 5 devices,
  and it is the HOME key because `key_planner_journey_shape._FIRST_AREA_FRACTION = 0.35` puts the first
  arrival at 38 % of the body against a corpus opening home-key share of 0.06 (duetti) / 0.137
  (inventions) / 0.125 (sinfonias). (4) Ground blocks are split equally and `trade_cells` discards the
  drawn link (6 of 7 overwritten -- corrected by the layout settle's recomposed trace). Result: 8 of this duetto's 16 entry gaps are exactly 3 bars, against
  3-7 % of Bach's gaps in [2.5, 3.5) subject lengths (medians 1.0-1.35, p90 5.3-7.8). The distribution
  test cannot catch it: it runs the invention fixture only, its bins are bars, every p10 is 0.0, and its
  "no two seeds share a grid" check passes a shifted period.
- **W2:** `exhibition_ledger._add_self_strettos` always reserves the BEST self stretto for the
  peroration, so the tightest device always lands after the return and the pile gets the looser
  mirrors -- the charter's W2 Goal says "the tightest as the far-point pile", the spec's §3 step 4 says
  the opposite: **charter and spec conflict**. The bar-18 inversion is masked by its own head in the
  flanking episodes (S2b rule 1) and a counter-line as busy as it; the far-point mirror strettos enter on
  odd sixteenths (7/16, 3/16; ~30 % of the one-bar frames' certified offsets are odd), pushed further
  off the barline by the #0526 slide chain.
- **Owed design work (W1's layout settle, not code yet):** size each panel as its departing statement
  plus a DRAW from the mined 3-5-bar span (and state what the mined span measures); spread the walk
  across key-area segments by a corpus measure of where panels fall relative to arrivals and stations
  (a new mine); let drawn links set block sizes; replace the distribution test with a ruler that
  rejects a period (gaps in subject lengths, all three imitative genres, a run-of-equal-gaps statistic,
  this duetto's gap list as its must-reject fixture). **Two rulings are the operator's:** (a) does the
  tightest certified stretto go to the far point (charter) or the peroration (spec)? (b) may
  `_FIRST_AREA_FRACTION` / `_TONIC_RETURN_FRACTION` become the slice's measured station shares --
  key-planner work every model reads? One measurement is owed before ruling on odd-offset piles: Bach's
  stretto offsets on the beat against off it. [2026-09-23: both RULED. (a) the peroration, with its
  register fixed (§5.1 item 15); (b) taken under delegation and landed (§4 W1 LS10, §5.1 item 16).]

**Ruling (a)'s register fix -- designed 2026-09-23** (`fingerprints_w2_devices.md` §4.4a). A
peroration stretto takes a pinned seat: its leader at the highest level its voice has entered at,
its follower a double octave away, the instrument band still outranking both. Corpus: every
cross-voice octave pile in the inventions stands two octaves apart or wider (8 of 8; BWV 802's
single-octave pair is the duetti's partner), and both return piles' leaders stand at their voice's
highest entry level (2 of 2). Bach's final entries do NOT climb above the opening (9 of 15 at it), so
the lift never exceeds a level the piece has already sounded. **LANDED 2026-09-23** (`s/peroration-register`;
spec §4.4a *Confirmed*): every seat as predicted, 0 errors, and blind Bob hears duetto G/1's peroration
as *"a last word"*, *"heard as the peak"* (FIT). Two residues are the operator's and register cannot
reach them: the 1/8 self stretto of a one-bar subject sounds as an ECHO at any spacing (*"an echo, not a
second voice"*; the 7/16 stretto in Am/1000 is credited as two voices), and the planning band blocks
the lift in three of five cells, where Bob hears *"the opening again"*.

### W3 — Arrivals that land  *(F3)*

**Goal.** The listener experiences each key arrival, and a long continuous piece gets interior
punctuation — within D017 (light, elided, no strength-5 tells, no stamp).

**Mechanism.**
- **(a) Grade every interior seam from a RE-DERIVED table**, not the pinned one: this item first
  read "build the pinned grading (`interior_cadence_confirmation.md` §5)", and §3.4 refuted the mix
  that pin rests on. Each interior arrival draws one grade from the `cleaned.by_station` row of its
  journey station, in the genre's declared slice's `interior_cadence.yaml`, for every genre with
  `pivot_seams`: the prelude family, the invention, the duetto, and the sinfonia (its sound through
  W8). A cadence TYPE is read as the grade it implies:
  - PAC → `approach`, a two-slot `V/dominant-of-incoming → V/incoming` over the outgoing bar;
  - IAC and plagal → `light`, today's single pivot and the floor for an empty station;
  - HC and Phrygian → `dwell`, `V/incoming` held across the bar, the elided half cadence with the
    figure spinning through;
  - deceptive → `deceptive`. An imitative arrival is an entry's tonic, which cannot be turned aside,
    so there it stamps `light`.

  The far point's half cadence is reachable only from the sinfonias' table (PAC 3 / HC 1). The
  inventions' far point is empty, so the invention, and the duetto that borrows its table, land
  there on `light`. For the invention, #0490's carried interior cadences own the bar before most
  arrivals; such a seam is TRACED, not stamped (the cadence is the joint), which leaves about one
  graded seam per seed. For the prelude family, the graded re-stamp acts on the **whole-bar** proto
  before the B3 clock splits it, and `approach` in a triple metre maps to `light`. That is the
  prelude arm, after S1.0. It is still a harmonic-grid inflection: no stamp, no `CadenceSpec`, no
  re-keying. Settled design: `fingerprints_w3_seams.md` D1–D10.
- **(b) Withdrawn.** The v1 rule "an arrival entry plants the root in the bass" contradicts the
  2026-08-07 ruling (`piece_checker_harmony`: hard at structural points only, an interior inversion
  legal, the root planted by the *confirming* cadence — 2 of 26 modulations plant it at the first
  sonority) and the planning order (the grid is planned after entries). The arrival is rooted by
  (a)'s confirmation; the `chord_not_stated` warnings at arrival bars are #0467's tie-break, its own
  finding [2026-09-22: #0467 is `implemented`, `fe0ea91e5`. 2026-09-23: the arrival-bar warnings
  that remain come from the arrival-tonic rule, `harmonic_planner_windows._chosen` (its docstring
  rule 2), not from #0467's tie-break].
- **(c) WITHDRAWN as written (2026-09-21).** `draw_chord_quality: true` for the imitative genres
  was #0384, now CLOSED `superseded`: with the opt-in forced on, invention C/Am, duetto Am and
  sinfonia Am draw **10 sevenths in 768 slots (0.013)**, all ten in the sinfonia, because every
  invention and duetto slot is a half note or shorter and `MIN_SEVENTH_SPAN` (3/4) vetoes them.
  And #0404's regrain is itself refuted: Bach's seventh share is FLAT in span (0.463 to 0.635
  over six bands, 9791 spans), so conditioning the table on length ADDS sevenths. What is left
  is the span gate, which #0404 now owns and which is ear-gated behind the figure work.
  [2026-09-22: #0404 closed `superseded` (`eebf0d2fd`) without carrying the span gate; §5.1 item 13
  homes the `MIN_SEVENTH_SPAN = 3/4` gate on W3. 2026-09-23: W3's imitative arm cannot reach it. The
  gate acts only through a `QualityContext`, which `imitative.py` passes only behind
  `draw_chord_quality`, and no genre sets that. So it rides the prelude arm
  (`fingerprints_w3_seams.md` §11).]

**Corpus ground.** §3: the duetti's cadence rows as a hypothesis, the prelude table's type mix, the
inventions' 0–3 interior rows after #0326; Step 0 item 4.

**Prediction** (rewritten 2026-09-23 against the tables actually read; the full list is the spec's
§5).
- **Duetto G/1** (journey G–D–Em–Bm–G if the before-trace confirms it; the inventions table, the
  duetto's declared proxy):
  - the seam into D carries the two-slot preparation, `Mod D (approach V/II->V/V)`;
  - Em also draws `approach`, `Mod Em (approach V/vi->V/ii)`;
  - Bm is the far point, which that table leaves empty, so it takes the `light` floor, `Mod Bm
    (light V/v)`, unchanged from today;
  - the G return is `approach V/bIII->V/bVI` or `light V/bVI` (deceptive → light), 1 : 1.

  The earlier "the Bm approach a half cadence" cannot be drawn from either the inventions or the
  duetti table.
- **Invention C/1000:** only G@13 is stamped (middle, `approach`, `Mod G (approach V/II->V/V)`). Dm@21
  and C@29 follow carried cadences and are traced, not stamped.
- **Every cell:** the error count is unchanged, and notes move only inside the episode that owns a
  stamped `approach` or `dwell` bar.
- **Prelude C/1000:** the prelude arm. One of its three seams is reachable.

**Gate.** §6 matrix; Bob asked only "where does the music arrive somewhere?"; Chaz checks the grid
slots against the drawn grade; then **the operator's ear**, as §8 of that doc requires.

**Docs.** `interior_cadence_confirmation.md` status header and §4.4/§8 (grading built, ear gate
re-opened); **fix the in-repo misattribution** "the one sanctioned interior arrival, `axes.md` §7"
in `duetto_genre.md` and `interior_cadence_confirmation.md` (§7 says only "subtle, never a heavy
halt"); `cadence_redesign.md` §6.3/§7.6 and `harmonic_journey_spine.md` §2.2 cross-links; genre YAML
comments.

**Ruling.** The two cadence-table rulings were answered by §5.1 item 8, with the bound the building
session stated (spec D1): **a slice's own table suffices when no single work holds more than half of
its cleaned rows**. So the invention grades from `inventions` (BWV 781 holds 2 of 9) and the sinfonia
from `sinfonias` (4 of 19). The duetto grades from `inventions` as a DECLARED proxy, because BWV 803
holds 17 of the duetti's 25 rows. The loader refuses a table past the bound. The grade MAP is
authored, not pinned, and the ear decides it: Bob's since 2026-09-21. Put to the operator at the
commit ask:
- the invention cells' E011 share, about one half-bar per seed and under 2 %;
- whether a seam behind a carried cadence, which is in the outgoing key, should also get its
  V/incoming.

**Status (2026-09-23): IMITATIVE ARM LANDED** (`s/w3-land`, below). It covers the invention, the
duetto and the sinfonia: the draw, the stamp, the `seam_grade` grid field, the graded `Mod` label,
the trace, and the tests. **The PRELUDE ARM is NOT BUILT**; it waits for the n-voice
preludes' S1.0 (§5.1 item 1). Of the two faults §5.1 item 13 homed here, neither is in this build:
- the span gate rides the prelude arm (spec §11);
- "the close DECELERATES" is W3(d), measured before it is designed, in a separate commit (spec §12).

**Outcome — session S3 (imitative arm), 2026-09-23: BUILT, confirmed on paper, REFUSED by blind Bob at
its own seams, PARKED on `s/w3-seams` (`34fd1d113`, based on `fc511092e`).** Built to the settled
design D1-D10 (`fingerprints_w3_seams.md` on that branch): the draw (`seam_grade_draw`, salt 733, the
§5.1 item 8 bound -- a table suffices when no work holds more than half its rows; the duetto borrows
`inventions`, BWV 803 holds 17 of 25), the stamp on an episode-owned seam's two halves, graded
annotation marks, `JOURNEY_STATIONS` / `CORPUS_CADENCE_TYPES` single-homed in `common`, and 15
modules moved onto `MINED_DIR`. 891 targeted tests green. The confirming matrix (17 cells, invention
1-bar and 2-bar, duetto, sinfonia x C/G/Am/Dm at seed 1000, plus duetto G/1) held every prediction:
0 errors; 233 of 11,124 notes moved (2.09 %), EVERY one inside a stamped approach/dwell episode; W1's
cause lines identical; invention C/1000 bar 12 V/II (A C# E) then V/V (D F# A) exactly as predicted.

**Blind Bob** read invention C/1000 (2-bar), duetto G/1 and sinfonia C/1000: NOT FIT all three, each
deciding fault owned elsewhere (the episode bass register, bare-octave downbeats, the woven
sinfonia's fusion). But **Chaz's attribution** (before/after `.note` diffs) finds that W3's own locus
does not pass: of the five stamps that moved notes, Bob FAULTS two and credits one --
- **Invention bar 12 (approach, W3's):** *"the bass goes to F3. Two sixteenths later it is on F#3 ...
  the promise is broken inside a single beat."* The approach's first half names a D-MAJOR target
  (V/II), but with `local_key` C the one alteration channel declares only C# (`alterations_from_chord`,
  chord tones only, L010), so the support voice spells F natural (D minor's collection) and the second
  half's F# reverses it. SYSTEMATIC: every approach into a major key except IV (invention F/F#, duetto
  C/C# and D/D#, sinfonia C/C#).
- **Sinfonia bar 23 (dwell on the woven path, W3 + W8):** the stamp reached the notes only as a
  respelling (B-flat -> B in the drawn block): *"bass leaps a tritone (F2 to B2)"*, *"B diminished"*.
  P6's coupling: on a woven surface the natural that happens to be in the block decides the outcome.
- **Credited, W3's:** sinfonia bar 17's approach -- *"a proper chain of applied dominants (E7 over G#,
  then A7, then D minor), the best harmonic writing in the piece"* -- its one moved note is the G#.
  Bob's two duetto credits (bars 24-25, 27-28) fall on notes identical BEFORE (the old light pivot).
  Also W3's: duetto bar 17's downbeat became a bare octave (one of Bob's 27).

**Parked, not merged -- two questions are the operator's:** (1) **L010**: may an approach's FIRST half
declare the raises of the chord it moves into (V/II in C declares {0, 5}) -- the incoming key's
leading tone, not the half's own tonicised degree's (the shape of the 2026-09-22 melodic-6th
amendment)? Scoped at `harmonic_planner_resolve.py`'s `raised` line, it moves notes only inside
stamped episodes and violates no W3 hard stop; partial (a stepwise-falling F natural survives the
descent clause), and it would move Bob's credited sinfonia bar 17. If refused, the alternative is to
redefine approach as the incoming key's shared pre-dominant then V/incoming -- design work with a
corpus measurement (#0439: Bach ends an interior seam's approach on V of the incoming key in 8 of 57).
(2) **The woven sinfonia**: stamp no first halves there (approach and dwell -> light) until W8 §5 lets
the weave draw against the grid -- costs the one credit, removes the bar-23 class. The W3 prelude arm,
`MIN_SEVENTH_SPAN` and W3(d) (the close) are untouched by this outcome. [2026-09-23: both RULED as
recommended -- (1) ALLOW, (2) light until W8 §5 (§5.1 items 17, 18).]

**Outcome -- the rulings built, 2026-09-23: LANDED** (`s/w3-land`; the parked arm re-based onto `master`
`2ec349827`, the rulings on top; `fingerprints_w3_seams.md` §14). **Q1:** an approach's first half is
marked `leads_into` by the stamp, and the resolve pass declares V/incoming's raises there too, less any
natural its own chord sounds (L010's seam-approach amendment, `laws.md`). **Q2:** the draw record names
its surface (`SeamGrade.woven`), and a woven seam stamps light. At the one compose (13 cells, seed
1000 × C/G/Am/Dm × three genres, plus duetto G/1) every prediction held: the sinfonia is
byte-identical to `master`; Q1 moves 17 of 8,842 notes against the parked arm, each one the incoming
leading tone raised in an approach's first half (invention C/1000 bar 6 F3 → F♯3 among them); the
error count equals `master`'s (12 of 13 clean, the one error `master`'s own dominant-prep loop at
invention G/1000 bar 35). Against `master` the arm moves 2.11 %. **Blind Bob:** invention C/1000 FIT,
its approach credited (*"The chain of secondary dominants ... into bar 7 is clear and well paced"*);
duetto G/1 and Am/1000 NOT FIT on faults on notes identical to `master` (the peroration's octave
shadow, §5.1 item 15; parallel octaves; stagnation; recycled bars). Chaz: every W3 stamp that moves
notes is credited. One fault at a W3 seam belongs to a general class, a direct octave into the entry
after an episode (nothing costs an episode's last vertical against the next entry's first); it is
homed on the link/episode join work (`fingerprints_w6_episodes.md` §3.5).

### W4 — Beat-level octaves get one predicate, a tier, and their own wiring  *(F4)*

**Goal.** No octave→octave on consecutive beats with a passing note between, no contrary octaves,
no bass doubling the treble's root on strong beats beyond Bach's own rate — in every genre.

**Mechanism.** ONE new predicate beside `is_parallel_perfect_pair` — the **metric arm**: two
verticals a beat apart (the metre's beat, `theory.metre_beats`, per metre class) both a perfect
octave/unison class, similar or contrary motion, intervening notes allowed. The note-to-note D013
rule is untouched. **The wiring bill is the spec's**, which corrects this paragraph and governs
(`fingerprints_w4_octaves.md` §1, §4, §9): `find_pair_parallels` and `is_parallel_perfect_pair` are
unchanged and a sibling `find_pair_beat_octaves` carries the class; the call sites are 10 + 9, not
10 + 10, and the **nine** four-pitch seam callers in eight modules (the episode renderer's seams and
`solver_pair._seam_ok`, the joint solve's boundary, among them) are left untouched and named,
because the class is priced where candidates are RANKED; the counterpoint solver gets a CP-SAT law
beside `add_parallel_perfect`; the weaver's gate is W8's. **At the seats the class is PRICED, not
hard**: `perfect_on_strong_cost` is a `SolverConfig` field whose price the two live DP loops inline
(`interval_quality_cost` is on no live path), so those two statements are rewritten in place to add
a new `beat_octave_term` at a new `beat_octave_cost`, above a hidden octave, and the certified
carriers' `rank_seated` sorts by the class; a hard veto at zero would contradict the ceiling and,
under L030, refuse seeds Bach would have written. [2026-09-23, S4 settle: only ONE of those loops
prices episodes — `solve_episode_pair`'s; `_find_path` does not, is not rewritten, and its pricing is
deferred (§9 R5); the carriers rank the pair they SEAT (§9 R8). The settled design below governs.]
The checker reports a new kind
(`beat_octaves`) at **warning** tier; adding a kind changes the ruled tier list (#0396: "the checker
tiers win"; `constants_piece.py`: "promote only on an operator ruling"), so it is a ruling, and
`checker_bach_calibration.md` §5 — which proposed an ERROR above Bach's per-movement ceiling — is
reconciled or superseded in the same commit. Must-reject fixtures are **authored** bars (E008), not
extracts of composed output.

**What the goal needs that this does not address.** The woven sinfonia's own gate (W8).
[2026-09-23, S4 settle: also the Goal's third clause — "no bass doubling the treble's root on strong
beats beyond Bach's own rate". The ruled kind prices CONSECUTIVE moving octaves, never a single
strong-beat doubling; and probably not the homed bare beat-four octave either (§5.1 item 13), which is
a single octave (prediction P7 measures it). Reported to the operator; the kind is not extended
without a ruling (§9 R10).]

**Corpus ground.** Step 0 item 3 (per-piece ceiling by metre class; none exists yet);
`checker_bach_calibration.md`'s method.

**Prediction.** Duetto G/1 bars 23, 26, 28, 32 re-seat with a third or sixth on the second beat;
invention C/1000's strong-beat octave share falls inside Bach's per-piece distribution; the matrix's
error-clean count does not fall (priced, not vetoed); a rep with no clean candidate is refused only
where a hard kind already refuses it. [2026-09-23, S4 settle: the strong-beat octave share is NOT
predicted to fall (§9 R10) — it is read. The settled predictions P1–P12 below supersede this
paragraph.]

**Gate.** §6 matrix: the new warning count per piece against the ceiling distribution; Bob on the
episode bars. No A/B (a correction with corpus ground).

**Docs.** `laws.md` D012 / D013 / E010 (the kind, the tier); `constants_piece.py` `PIECE_WARNING_KINDS`;
`checker_bach_calibration.md` §5; #0396's resolution note; `piece_checker_parallels.py`.

**Ruling.** The new kind's tier (warning) and that the seats price it rather than veto it.

**Settled design — session S4 (imitative arm), 2026-09-23 (written before code, spec index §5.1).**

The spec could not be transcribed as written: ten of its claims were wrong against the code (§9's
S4 table, R1–R10), and each is corrected in place in `fingerprints_w4_octaves.md` by a dated
bracket. Where the spec and this paragraph disagree, this paragraph governs.

**Built — the imitative arm (invention, duetto, sinfonia).**

- **One beat model.** `theory.metre_beats` imports `theory.metre.beat_length` — the one authority
  since #0476 — instead of defining a second (R1), deletes its own `_COMPOUND_GROUP`, and adds
  `is_beat_onset` (`onset % beat_length(metre) == 0`; the bar is a whole number of beats). Values
  are unchanged. `theory/metre.py` (93 statements, grandfathered) is not touched; the spec's
  refused-denominator test has nothing to test and is dropped (R2).
- **One predicate, one home.** `checker.piece_checker_beat_octaves` owns `motion_name` — T3's rule,
  all four names including `held` — and `beat_verticals._motion` delegates to it (R3).
  `is_beat_octave_pair` is two octave-class verticals whose motion is not `held`, so the same octave
  re-struck around a neighbour figure is not a fault. `find_pair_beat_octaves` walks the beat grid
  from the earlier first onset of its two voices (an absolute-onset fragment is phased correctly)
  and is the ONE authority the checker walk and every seat call. `check_piece`, at its 30-statement
  cap, takes the call folded into its existing parallels statement: zero growth (R4).
- **The kind.** `beat_octaves` joins `PIECE_FAULT_KINDS` and `PIECE_WARNING_KINDS` (warning: the
  2026-09-18 ruling). The two emitted-but-unlisted kinds, `masked_resolution` and
  `exposed_second_over_sustain`, are listed; `PIECE_OCTAVE_CLASS` / `PIECE_OCTAVE_SEMITONES` give the
  interval one home. A design addition: an import-time assert makes the tier list a PARTITION of
  `PIECE_FAULT_KINDS` (it fails on master's constants — its must-reject). The spec's prerequisite,
  the cello checker stage (`cello_prelude.md` §8.9), is not built and no live session edits
  `checker/`: W4 proceeds without it under the build-now ruling, and that stage rebases over W4 and
  registers its own kinds in the assert.
- **Priced in the joint pair solve only.** A sibling `episode/solver_costs_beat.py` holds
  `beat_octave_term`, at `beat_octave_cost: 90.0` (above `direct_perfect_cost` 60, below an
  unprepared strong dissonance 120). It fires on every beat -- attacked, or sustained across by
  both voices -- not only `classify_beat`'s strong ones; it tests motion on PITCH LEVELS, because
  degrees wrap an octave leap to no motion;
  and it reads the previous beat's state back along the DP's backpointers, because the pair state
  holds only the previous MERGED onset and a passing note between the beats — the class-defining
  case — would otherwise be invisible (R6). `solve_episode_pair`'s two pricing statements become
  one (`solver_pair.py` 295 → 293). The backpointer read is non-Markov — it prices the best path
  into the state — and Chaz judges it; carrying the last beat's pitches in the state was rejected,
  as it multiplies the state space under the fixed 500-state beam. The term, like `classify_beat`,
  is right only on a beat-aligned grid origin: a cell whose `solve_episode_pair` origin is off the
  beat is a stop (its repair would edit `render_repetition_solve.py`, the drain session's). The dead
  HC7 is retired with the parameters only it read. `interval_quality_cost` and `solver_path.py` are
  unchanged, and the equivalence test is not extended — it covers nothing pairwise (R7).
  [As built, 2026-09-23: the origin check PASSED — both callers lay their grids in the piece's
  ABSOLUTE frame from bar 1's downbeat (`render_repetition_solve.py` through
  `apply_transform(onset_offset=frame.rep_onset)`, not rep-relative as this paragraph's source had
  it; `render_free_tail_voices.py` from `tail_onset`), and no composing path has a pickup bar. A
  #0500 `start_offset` can open a rep off the beat; the term still reads the true beats, and that
  rep's first beat simply has no previous beat inside the solve. No `bisect_right`: `_state_at`
  finds the previous beat's merged position while it walks the backpointers.
  `solver_constraints_hard.py` 56 → 42, `transition_cost` loses `prev_prev_beat_strength`.
  Gate follow-up: the first build priced a beat only where a voice ATTACKED on it, so a beat both
  voices sustain across -- which the checker's sounding walk reads -- went unpriced. The term now
  prices the first beat of each merged position's span `[onsets[p], next onset)`, the last span
  closing at the solve's `end` (the earlier voice's last note end, off the grids' own durations;
  `solver_pair.py` binds it in place of a dead `inf` alias and stays at 293). Consistent, not
  optimal: when a voice attacks twice or more after the previous beat, histories with different
  previous-beat verticals merge at the state extended, and an unpriced twin can be discarded
  before the price is seen -- the same class of approximation as the 500-state beam.]
- **The certified carriers rank the pair they SEAT.** `rank_seated` / `rank_seated_refusing` count
  `find_pair_beat_octaves` over `[subject, lifted or cs]` placed at the rep's onset (its beat phase
  applied) and sort by `(beat_octaves, -score)`; the lift is computed once and carried on
  `SeatedExchange` (R8). An octave-only pair is still seated: priced, never vetoed.
- **The subject law.** `counterpoint.law_beat_octaves` (CP-SAT, beside `add_parallel_perfect`) over a
  new `CellGeometry.beat`, registered in `laws.build_legal_model` and `solve_layered`; it compares
  realised MIDI at the two beats, as the checker does. Built now; integrated into `master` only after
  the W7 re-sweep branch lands (§5.1 items 3, 14). `SUBJECT_CLASS_HARD_KINDS` — it gates
  `episode_exchange._judge`, a seat — stays untouched, as do `TWO_VOICE_HARD_ERROR_KINDS` and
  `PAIR_GATE_HARD_KINDS` (R9).
- **Fix-not-file.** The cello checker-calibration miner's reach tables gain the four kinds its
  `_surface_rows` raises KeyError on, and its YAML is regenerated; `analysis/io/ornament_collapse`
  delegates to `beat_length`. [As built, 2026-09-23: the reach tables are fixed (`final_sonority`,
  `dead_repeat`, `unseated_repeat` run on one voice, `beat_octaves` needs two; `_EXTRA_KINDS` is
  gone, the vocabulary being the tier partition), but
  `data/mined/cello_preludes/checker_calibration.yaml` is NOT regenerated -- and never will be: it and its miner were deleted with the weave on 2026-09-25 (`cello_prelude_passage.md` §5.5), the calibration's record being `tests/analysis/checker_bowed_preludes_test.py` -- so it still lacked rows
  for the four kinds and still shows `in_PIECE_FAULT_KINDS: false` for `masked_resolution` /
  `exposed_second_over_sustain`. Gate follow-up: the tool now passes the engine cello's own open
  strings to `check_piece`, so `dead_repeat` / `unseated_repeat` run on Bach's lines; the
  regeneration is blocked not by the corpus's location but by its generation -- the tool asserts
  its inputs `chains.yaml` and `arc.yaml` share the DB's stamp, both date from the 2026-09-17
  build and `canonical.db` is the 2026-09-21 rebuild, so those two mines are re-run first.]

**Deferred — the prelude arm** (waits for the n-voice preludes' S1.0, §5.1 item 1): the spun
vertical seat, `spun_vertical._first_parallel_free` and its four callers. Its corrections are
recorded in the spec's §4.3; the prelude and praeludium cells are report-only until then.
[2026-09-25: S1.0 is on `master`, and the prelude arm is re-designed as `docs/Tier4_Specs/metric_parallels.md`: the
spun seat would price a METRIC class (similar perfects and contrary octaves on the beat or its first
subdivision, both pitch classes moved), tiered under each ranker's safety keys, in its C2. Its C1,
the checker kind `metric_parallels`, is built; C2 was analysed and NOT built -- every trade the greedy
seat can make buys a fault a listener names, and the cure is span-level planning of the second voice
(its C2 status).]

**Deferred — pricing `_find_path`** (not the imitative arm; it needs the operator's word). It does
not price episodes: both episode `solve_voice` callers are solos, so its pairwise block runs in
production only for `canon_bass` (canons are closed), and pricing it would move notes there (R5). The
other caller R5 named, the dances' development bass (`gait_dev_span`), had had no caller since D3 and
was deleted at the N-voice parts core's K11.

**Not addressed by the ruled kind** (reported; extending the kind is a ruling [2026-09-25: the
fifths half was ruled under the operator's delegation as a SEPARATE kind, `metric_parallels`, not an
extension of `beat_octaves`; `docs/Tier4_Specs/metric_parallels.md` §4]): the Goal's root
doubled on strong beats, and probably the homed bare beat-four octave, a single octave (P7 measures
it). Nor will invention C/1000's strong-beat octave share fall materially (R10).

**Predictions.** One compose before and one after per cell, in the same checkout by the
`git_sop.md` patch recipe, on the `master` that carries the drain session; a surprise is a stop.

- **P1** (calibration, no compose): `corpus_check_cli.py --work-genre invention` tallies
  `beat_octaves:warning` equal to T3's moving count over the same barrable works (T3's 15-work total
  is 11), admissibly off only by BWV 779's three polyphonic beats or an anacrusis phase;
  `parallel_perfect` 16, `voice_crossing` 10, `voice_unison` 5 and the errors unchanged; the duetti,
  if covered, 4.
- **P2**: error count 0 before and after in every cell; no rep's path name changes.
- **P3**: every moved note lies in a bar the trace gives a priced path (joint solve, certified
  carrier, entry-planner seat); every re-seated entry carries fewer `beat_octaves` at its new seat.
- **P4**, prelude C/1000 (control): notes byte-identical; warnings rise by exactly its count.
- **P5**, duetto G/1: bars 23, 26, 28, 32 re-seat exactly where a priced alternative exists; the
  count after ≤ before; the consecutive-octave share (T3's `census` / `shares`) reported against the
  duetti p90 0.0138, not tuned.
- **P6**, invention C/1000, 1-bar subject: the predicate fires at bar 5 beat 1 (contrary) and bar 6
  beat 4 (oblique), not at bar 4 beats 3→4 (`held`); octaves inside a frozen statement do not move;
  the strong-beat share (Bob's 34 of 64) is read, not predicted to fall.
- **P7**, invention C/1000, 2-bar subject: the paper prediction for the six beat-four octaves (bars
  4, 6, 10, 22, 29, 33) is tested; if the kind sees none, the gesture is reported as outside the
  ruled kind, with its seat named.
- **P8**, sinfonia C/1000: the woven body's notes identical (W8's, unpriced); the share reported
  against the inventions' envelope as a proxy declared under §5.1 item 8 — T3 has no sinfonia ceiling.
- **P9**, invention Dm/1000: every octave the solver prices coincides with a checker fault or is a
  raised 6th / 7th (the solver reads degrees, the checker MIDI).
- **P10**: duetto G/1's compose wall time rises by less than a quarter.
- **P11**: the moved-note share is recorded; E011's ear exception applies, since listeners named the
  class (Bob on C/1000's doubling, the assessor on duetto bar 32).
- **P12**, after W7 lands: the committed `subject_prizes.yaml` rows whose pair carries
  `beat_octaves` decide whether the second sweep is owed (none: not owed).

Then Bob blind on one seed per genre's episode bars, and Chaz on the trace against T3 and on the
backpointer read. Left for the operator at the commit gate, not filed: two divergent beat
restatements outside W4 (`extract_countersubject_streams` reads 6/4 as compound;
`mine_cello_prelude_surface` reads 3/8 as compound, against #0476), and whether `_find_path` is
priced. [2026-09-25: that surface miner was deleted with the weave, `cello_prelude_passage.md` §5.5.] [Measured 2026-09-23. `mine_cello_prelude_surface` DELEGATES now: its one beat reader
divides the clock of `census.yaml`'s three preludes, BWV 1007 4/4, 1008 3/4 and 1009 3/4, where the
two rules agree, so no committed `surface.yaml` row moves (the 3/8 part, BWV 1011's fugue, is in no
census). `extract_countersubject_streams` is LEFT: of its 78 movements only BWV 859's 6/4 fugue
diverges, and delegating moves `countersubject_figures.yaml` -- `beats` 420 -> 433,
`beats_crotchet` 244 -> 262, the width-12 bucket (5) folds into the crotchet one, and
`beat_attacks`, `beat_patterns`, `figures_by_attacks`, `skeleton_moves` and `skeleton_turns` all
take BWV 859's crotchets; `strong_attack_verticals`, `note_moves` and the census are unchanged.
That is the operator's call.]

**Status (2026-09-22): NOT BUILT** — no W4 deliverable is on `master` (S0's T3 measurement is the
only W4 material); the build spec is `fingerprints_w4_octaves.md`. §5.1 item 1 decouples it: the
IMITATIVE arm builds now, and only the prelude arm waits for the n-voice preludes' S1.0. §5.1 item
13 homes one fault on it: the bare quarter-note octave on beat four (invention C/1000 bars 4, 6,
10, 22, 29, 33). [2026-09-23: the imitative arm's design is SETTLED (above, before code; §9's S4
table); still not on `master`.] [2026-09-23, as built: the IMITATIVE ARM IS BUILT on `s/w4-octaves`
(session S4) — the beat model, the `beat_octaves` warning and its tier-partition assert, the joint
pair solve's `beat_octave_term`, the carriers' ranking, the CP-SAT subject law, HC7's retirement,
each with authored must-reject fixtures — as the settled design above states, with the as-built
notes in its brackets. Its gate is predictions P1–P12, then Bob blind and Chaz (above). The subject
law reaches `master` only after the W7 re-sweep lands (§5.1 item 14). The prelude arm and pricing
`_find_path` stay deferred; the checker-calibration YAML's regeneration is owed from the main
checkout.]

**Outcome — session S4 (imitative arm), 2026-09-23.** Every prediction held on the confirming
composes (master `fc511092e`, same base both sides): **P1** the checker counts `beat_octaves` 10
over the 14 barrable inventions -- BWV 773 1, 776 1, 777 2, 781 3, 782 1, 784 2, i.e. T3's 11 less
BWV 779, which `corpus_check` refuses (a three-note actuator) -- and every other kind's count is
identical to `master`'s (`parallel_perfect` 15, not the stale 16 the plan quoted); **P2** zero
errors in every cell; **P3** every moved note lies in an episode bar the trace attributes to a
priced path; **P4** prelude C/1000 byte-identical; **P5/P6/P7/P9** `beat_octaves` per piece
before -> after: duetto G/1 5 -> 5 (no priced alternative existed, nothing moved), invention C/1000
1-bar 7 -> 6, 2-bar 5 -> 1, Dm/1000 3 -> 2; **P8** sinfonia C/1000 notes identical, 1 -> 1; **P10**
duetto G/1 composes in 10.6 s against 10.5 s. **P7's paper prediction held too:** the homed bare
beat-four octave (bars 4, 6, 10, 22, 29, 33) is a SINGLE octave, outside the ruled kind, and the
kind does not see it -- reported, not widened.

**Blind Bob (episode bars of invention C/1000, 2-bar):** NOT FIT, and the deciding fault is the
goal clause the ruled kind does not address -- *"the bass keeps landing on the treble's note, an
octave or two octaves below, on strong beats ... on four downbeats in a row"* (bars 24-27), 20 of
74 main beats. Measured on the pieces, main-beat (beats 1 and 3) octave shares are **31-43 %**
(invention C/1000 2-bar 22/70, 1-bar 29/72, duetto G/1 39/90) against Bach's per-work
`downbeat_octave_share` **p90 11.8 %** (median 8.8 %, `data/mined/inventions/beat_verticals.yaml`).
W4 as ruled does not worsen it (2-bar 24 -> 22, Dm 15 -> 14, the rest unchanged). **Released as
ruled** -- corrective, calibrated exactly against Bach, the index marks it not ear-gated, and Bob's
fault lies outside the ruled kind and pre-dates it (the §5.1 item 2 principle: a fault another
item's scope owns does not count against this one). **OPEN, and the next W4 question for the
operator:** the goal's third clause -- strong-beat octave doubling beyond Bach's per-piece rate --
has no predicate or price. Its sources are at least two: the seats, and entries whose subject and
countersubject OPEN on an octave (the duetto read: "each new key's first downbeat is its fifth
doubled at the octave"), which is the subject library's and belongs with the W7 ranking.

### W5 — Register continuity across spans  *(F5; the register-authority drain, own sessions)*

**Goal.** The hands keep a plan across entry/episode seams; no span seats its register alone.

**Mechanism.** The register authority's plan-side ledger (`register_authority.md` §4.2) hands each
span its target; `_assign_octaves` (the general seat), the entry `octaves`, the carriers'
`rank_seated`, and the duetto's `seated_at_interval` choose the clean octave **nearest the ledger's
target** — from the plan, never from realised predecessor notes (the refused realized-feedback route,
rejected §8). #0466 holds the design question (Bach's inter-hand spacing across seams: measure
first), #0481 the compass hold, #0407/#0417 the close. Duetto G/1 goes onto #0466 as a repro with
Step 0 item 11's answer.

**Ruling.** None here; #0466 is queued and that campaign doc governs. [2026-09-22: #0466 is closed
`superseded` into #0521, and #0521 `wontfix` on the operator's direction ruling of 2026-09-21
(`03696a944`): the plan-governed entry seat is dropped from the imitative path, so the Mechanism
above no longer stands there. Status at the end of this section.]

**State, 2026-09-21 — the PLAN side landed; the seat still does not read it.** #0466's second
question is answered: the invention's register script is drawn, solved, validated and traced, and
its only consumer in the tree is a post-render diagnostic. Measured on invention C/1000: the plan
holds the hands **24 semitones apart in every bar** and walks them down through the journey; the
realisation swings its own gap **5 to 36** and misses its own per-bar target by a mean of 7.73
semitones — and 17 of 73 sounding bar-voices had no planned window at all, every one of them a
counter-line, because an entry span placed only its lead. So Bob's *"I hear no plan in the
register"* is true of the notes and false of the plan.

Landed (byte-inert, twelve inventions identical to master): **#0514** — an entry span covers the
PAIR and states the material's real extent instead of the authored `_DEFAULT_REACH` placeholder,
and the apex ceiling is priced where the seat is chosen; **#0517** — the dark imitative regime
reports instead of refusing the seed through a ladder meant for the gating one.

**#0515's first half also landed the same day**: an episode span's window is now the width of the
band its renderers seat into, so 65% of an episode's notes outside the planned window became 35%,
and both span kinds state their seat in one space. Building that window from the episode's own
MATERIAL was tried and refuted (5 semitones against a 9-semitone realised span, 63% outside): the
skeleton does not predict an episode's register, the figuration does. **The unit for an episode is
the band; for an entry, the line.**

**AND THE CORPUS REFUTES W5's OWN PREMISE (#0521, 2026-09-21).** The mined frame has carried the
answer since S0 and nothing read it: `gap_q`, the per-bar distance between Bach's two hands, is
p10 10.8 / p50 18.0 / p90 25.1 over the fifteen inventions, and **master reproduces it inside half
a semitone at p10 and p50** (10.3 / 17.5), missing only at p90 (23.3, 1.8 narrow) and on the
within-piece spread (12.5 against 13.9). Bach's gap swings about fourteen semitones inside one
piece. So "nothing keeps the gap between the hands steady" asks for something he does not do, and
ours is not less steady than his -- while seating the entries from the plan moves p10 and p50
2 semitones WIDER. The root is that the frame mines the JOINT fact and the DP places each voice
from its own MARGINAL. W5's remaining work is #0521's and it has a falsifiable target for the
first time (`tools/research/probe_hand_gap.py` against the slice's own `gap_q`) -- but **the target does
not rank the two candidates**: on the two statistics master misses by most, p90 and the spread,
the plan-seated build is the closer of the two (+1.1 and -0.3 against -1.8 and -1.4). Closing a
1-2 semitone gap on a mined statistic is "chasing statistics, not nice music", so #0521 is now
`assignee: operator` for the direction ruling [2026-09-22: ruled the same day — #0521 closed
`wontfix`, `03696a944`]. And what Bob hears as a gulf is the LINES --
*"the two hands are being written against a shared chord rather than against each other"* --
which is W7's.

No longer blocked on it: **#0518 is CLOSED (2026-09-21).** The certified arpeggio (330 of 356
apportioned episode bar-voices) took its register from the voice's REALISED arrival and
departure pitches, the one seating `register_authority.md` §7 rejects by name; it now takes them
from `driver_spans.planned_stamp_pitches` — the adjacent entry and cadence specs' own statement,
not the DP chain (which covers no duetto and no cadence) — so an episode's window is statable at
plan time and no note moved. The rest of **#0515** is the band's own width, which this does not
touch: the share of episode notes outside the planned band is 21% before and after, because the
band is not what the carrier follows. [2026-09-22: #0515 closed `superseded` (`0f48e1c17`).]
**#0516 is NOT one of them any more** — closed `wontfix` 2026-09-21: the three apexes one hand
carries (the arc's 78, the instrument's tessitura 84, the frame's drawn 85) are three JOBS and
must not be unified, the drawn apex is already bounded by the compass, and the six residual
1-semitone breaches are a marginal edge on a mined number whose ceiling-or-target ruling belongs
to S7.
The S4 pre-code analysis W5 owes — what `_search_anchor_grid` buys besides register — is done and
recorded in #0466.

**Status (2026-09-22): CLOSED by the direction ruling, with residue.** The plan side landed (#0514,
#0517, #0518 — all `implemented` — and #0515's first half, above). The entry seat reading the plan
was built, moved every hand-gap quantile 2-3 semitones WIDER where master already matches Bach's
`gap_q`, and was discarded with the direction (#0521 `wontfix`; the branch was deleted 2026-09-28 and #0520 closed
`superseded` into `register_authority.md` rejected approach 9, §8). Residue: Step 0 item 11 (the duetto's F♯1) is ruled MEASURED (§5.1
item 11); spec ruling 2 (a duetto register slice) is answered by §5.1 item 8; the register fusion
Bob named in S2 is homed on #0414 (§5.1 item 13); W1's Defect 3 (the pastes) has no owner (§4 W1);
the two `register_frame.yaml` hard stops of #0523 are ruled regenerated (§5.1 item 9).
[2026-09-22, measured (§5.1 item 11): in the published duetto G/1
(`publish/001_Duetto_G_Major_Harpsichord`, 2026-09-17) the F♯1 notes (MIDI 30) at bars 5, 17 and 41
are the second bar of three two-bar episodes realised by the certified exchange carrier: the bass
figure B2 F♯2 E2 B1 F♯1 falls 17 semitones in half a bar from a B2 seat. It does NOT reproduce on
`master` (`4680697a4`): today's duetto G/1 has its lowest note at D2 (MIDI 38). Bach's floor over
BWV 772-805 (`canonical.db`, `vNoteStrict`) is B1 (MIDI 35), and the Duetti's is C2-D2, so the
published F♯1 sat five semitones below anything Bach wrote: a defect, since repaired. Item 11 is
CLOSED; W5's ruling 2 is answered by §5.1 item 8.]

### W6 — The episode alphabet, and one episode that breathes  *(F7; after W7)*

**[2026-09-23: §3, the `D.sequence` panel as a sequence, LANDED ahead of the rest of W6.]** W1's
residue needs it: a panel that departs on the subject's head (fact 4) is an ostinato until the
panel steps. The spec's per-statement conversion was refuted, and the unit is the BAR (spec §3.1:
Bach's line follows its root step per bar, measured by `tools/research/probe_sequence_line_step.py`). The
first compose also exposed a latent double transposition in the episode renderer, now fixed. Blind
Bob approves the panels that step and refuses the link episodes. What he names inside §3 is the
next increment, the model repeated as a unit (spec §3.2).

**Goal.** Episodes differ in *character*: sequences on the tail, a countersubject-led episode, and
one held-note / suspension-chain release after the climax — invention and duetto in sound, the
sinfonia through W8.

**Mechanism.** The four zone skeletons already exist; the lever is (i) **subject length** (W7), which
makes the tail zones viable, and (ii) the walk's device choosing among the sources (W1) instead of
the index cycle — plus the countersubject as a **lead** line (today it is every skeleton's lower line,
never the lead). The `D.sequence` panel realised as a genuine 3–5-bar sequence (`transposition_for`,
`EPISODE_DRIFT_CAP_DIATONIC` exist); `augment` admitted on the release for every imitative genre (today
scope-gated to `extended` with ≥4 reps). A suspension-chain release is **new work**: `spun_suspension`
is a prelude-realizer carrier no episode module reaches, so an episode carrier for it is designed,
placed once per piece at the corpus rate (Step 0 item 6). Follower schedules stay mirrored (the code's
2026-09-15 ruling comment) unless Step 0 item 6 says the corpus differs.

**Corpus ground.** `gesture_grammar.yaml` (succession, conversation), `figure_recipes.yaml` (both to
be regenerated), the duetti mine (not in hand); Step 0 item 6.

**Prediction.** Duetto G/1 on a 2-bar subject: episodes name three or four skeleton sources in the
trace; the release names the suspension carrier; Bob describes each episode in different words.

**Gate.** §6 matrix; Bob on whole pieces; **the release texture goes to the operator's ear** on
whole pieces before merge.

**Docs.** `episode/_readme.md`; `duetto_genre.md` §9; #0381 (its scope is `RootPin`, say so).

**Ruling.** Whether the suspension-chain episode is wanted (ear).

**Status (2026-09-22): NOT BUILT**, save two sub-parts absorbed elsewhere and on `master`: the source
chosen by the walked device, then by the gap's seams (W1 `d757106fb`, S2b `68437bdce`), and the
honest fill (#0499, `a001d03e6`). The build spec is `fingerprints_w6_episodes.md`. The Bob form pass
of §5.1 item 2 discharges its prerequisite "the ear has heard S2"; §5.1 item 6 approves #0496 axis 3
(the broken-chord carrier only where the grid chord would go unstated), and W6's §5.2 is reconciled
to it when W6 is built.

### W7 — The subject frame  *(F6; ruling first)*

**Goal.** A subject with a fingerprint for every imitative genre: the length drawn from the genre's
corpus twin (the invention draws 1 or 2 at Bach's 4:2; the duetto and sinfonia are pinned at 1
today, and the standing rule — §5, W7 option 2 — has every imitative genre draw from its slice, or
from `inventions` as a proxy declared in its genre YAML where its own evidence does not suffice,
§5.1 item 8), and a 2-bar row that certifies the devices the genre exhibits.

**The fact (R6) -- MEASURED AND ROOT-CAUSED 2026-09-21; the mechanism stated here was WRONG.**
Every 2-bar frame held 0 prizes, and it was not the double gate, not the offset grid, not the
subject's harmonic span (#0503) and not the strong-beat consonance rule (#0511). It was
`_follower_onsets_aligned`, which refused **88.5 % of the 1-bar frame's candidate delays and
97.2 % of the 2-bar frame's** before a single vertical was judged -- so every account above
concerned a gate that sees at most 3 % of them. The joint product that did stretto was retired
by the operator's blind ranking (2026-09-15) and is not re-proposed.

The gate has two clauses and its docstring stated only one. **Straddle:** a follower note still
sounding at the leader's next attack is refused -- syncopation, and the one shape a FOLLOWER
suspension needs, which is why `lower suspends` is 0 of the 174 strong-beat points the
consonance rule rejects (one gate above #0511's account of the same absence). **Tail:** a
follower onset past the leader's LAST onset was refused because the lookahead returned nothing,
although no attack remained there to be straddled. The tail was a pure LENGTH artefact -- the
leader's final note is a larger share of a short subject, which is why it dominated the 1-bar
frame (60.9 %) and the straddle clause the 2-bar (66.9 %).

**The tail clause is relaxed (operator ruling 2026-09-21).** Straddle and the half-span
tightness bound are untouched. On the rows ALREADY COMMITTED, with no re-sweep, prizes go
**33 / 13 / 0 / 0 / 0 -> 94 / 48 / 4 / 1 / 1** across the five frames: every 2-bar frame off
zero, which is this item's founding problem.

> **CORRECTED 2026-09-21, later the same day (#0496).** That projection was measured before
> #0500 and #0519 landed. Against the LIVE certifier the five frames now hold
> **73 / 43 / 1 / 0 / 0** prizes (and the sixth, `4-4_1bar_bar_3v`, 59 against its manifest's
> 26), so **"every 2-bar frame off zero" no longer holds** -- two of the three are back at
> zero and the third holds one. #0509's lockstep class is the mover: 230 lockstep refusals in
> `4-4_2bar_bar_2v_line`'s self pass alone, a class that did not exist when the line above was
> measured. OFFSETS moved the other way -- the six frames' manifests record 406 stretto offsets
> where the live gate returns 1,756 (1,448 gained, 98 lost) -- because a prize is a conjunction
> of four capabilities and can fall while offsets rise. Both readings are of one gate. The
> re-sweep this obliges is tracked in `workflow/todo.md`. Corroborated on the corpus -- Bach's own duetto
subjects went from 2 of 23 self-delays admitted to 14 of 23, all three now admitting one, and
his invention subjects from 36 of 39 to 38 of 39.

**Why his subjects passed the gate and ours did not: the RHYTHM.** Five of Bach's six measured
invention subjects use exactly ONE note value, and a single-valued subject lands on its own
onset lattice at every delay by arithmetic (those five admit 23 of 23). The operator's
2026-09-15 subject rule requires ours to use at least two values before the close, and the
2-bar frame holds **one two-value row in 500**. Measured on our own rows: 2-value rows get
36.4 % of their delays past the gate and certify 48 of 112; 3-value rows 5.5 % and 44 of 375.
Instruments: `tools/research/probe_stretto_gate.py`, `tools/research/mine_stretto_alignment.py`,
`src/analysis/harmony/stretto_alignment.py`, `data/mined/{inventions,duetti}/stretto_alignment.yaml`.

**Owed next, in order.** (1) A re-sweep and promotion of all six frames -- the manifests record
certified sets the old gate produced and are now stale -- which is **ear-gated**: blind Bob on
the `.note`, then the operator's blind ranking. (2) The straddle rule's zero tolerance: Bach
straddles on ~10 % of his off-grid notes and the gate permits none, and 1,718 of the 2-bar
frame's 2,970 straddle-refused delays straddle exactly ONCE. A budget rather than a veto would
also re-admit the follower suspension #0511 wants; it needs its own corpus read, because what a
STRETTO's straddle rate may be is not what a free texture's is. (3) The subject rule itself --
a subject meant to stretto and a subject meant to sing are being asked for by two rules that
disagree, and the frame may have to declare which it wants. *(ANSWERED 2026-09-29 by operator
ruling R5, "subject quality first; the counterpoint tricks are nice to have, not essential": the
library orders for SONG -- fault-free subjects before faulted, then head class, note count and
sweep order -- and the rung is a genre QUERY, never the order (the duetto still declares grail and
draws every grail from the always-full prize span). Built 2026-09-29:
`docs/Tier3_Design/subject_quality_first.md` P8 and `sg_engaging_subjects_solution.md` §4.8; the
committed frames take the new order at their re-sweep.)*

**Options, for the ruling:**
1. **RULED AND DONE 2026-09-21 -- relax the alignment gate, on the numbers.** The measured look
   at "how many survivors pass each gate alone" is above; the answer was neither the answer-stretto
   gate nor sweep depth. The tail clause is relaxed; the straddle rule's tolerance is item (2) of
   *Owed next* and is a separate corpus read.
2. **A genre-declared rung per frame** — `duetto.yaml` names the rung it draws at 2 bars (`rich`,
   `tour_de_force` or `grail`), throwing at source when the frame has none (L021); the exhibition
   then shows what the row certifies (the attestation already owes schedule ∩ certification, #0370).
   A declaration, never a runtime step-down.
3. **Stay at 1 bar.**
Recommendation: 1 then 2, and every imitative genre draws its subject length from its slice through
`brief_resolver_subject_length` (L029 registry field), as the invention does.

**Gate.** Subjects are ear-chosen: the operator's blind ranking of prize demos
(`sg_engaging_subjects_solution.md`). [2026-09-22: superseded by §5.1 item 4 — Bob ranks the demos,
across inventions and duetti; the operator receives the winners' renders.]

**Docs.** `duetto_genre.md` §2.3 is already stale (it says the 2-bar frame carries 16 grails and
the duetto draws `prize_C_65_00`); `subjects/_readme.md`; `counterpoint_solver_legal_set.md` (the live
subject authority); `duetto.yaml`.

**Ruling.** Which option; the rung per frame.

**Status (2026-09-22): PARTLY BUILT.** Option 1 is built (`6093bbd7f`), and the certifier has
changed four further times since the manifests were swept (#0509, #0511, #0519, #0500). None of it moves a
composed note yet:
compose reads the six `subject_prizes.yaml` manifests, all still dated `fd28ee68f` (2026-09-17),
and they diverge from the live certifier by **1,546 offsets** (1,448 gained, 98 lost;
`workflow/todo.md`). **Ruled 2026-09-22:** the certifier's parallel-unison admission (duetto G/1007
bar 23) is fixed first (§5.1 item 5), then the six-frame re-sweep runs NOW, not after W4 (§5.1
item 3), and Bob ranks its demos (§5.1 item 4). Not built: option 2 (the rung per length), the
duetto's and sinfonia's length draw (its series answered by §5.1 item 8), and *Owed next* (2) and
(3) above.

**Outcome — the certifier fix and the six-frame re-sweep, 2026-09-23 (unattended session).**
- **The certifier's unison admission, root-caused wider than reported.** Duetto G/1007 bar 23
  (`prize_C_74_04`, mirror_stretto@3/8) sounded B3/B3 -> D4/D4 at the leader's JOIN into cs1's tail.
  The certifier judged only the two STATEMENTS' overlap; over the follower's overhang the leader plays
  cs1's tail (#0500), which nothing judged -- not against a mirror follower's inversion, not at the
  metric positions a delay moves it to, not across the join. And the tail's pitch levels (cs1's own
  frame) were appended to the subject's, rendering it in the wrong octaves (D4 B2 C4 for D4 B3 C4).
  `counterpoint.stretto_tail.lead_line` now builds the leader's line once; the planner seats it, the
  renderer emits it, the self and mirror passes judge it (the ANSWER pass keeps the bare statements:
  no treatment renders an answer follower at a delay).
- **One combined sweep, not two.** Run 1 swept under the certifier fix alone; P12 then showed W4's
  subject law (on `master` by then) would refuse 5-10 % of its rows, 25 of 379 prizes among them --
  the second sweep §5.1 item 3 accepted. Rather than pay the ear twice, run 1 served as the
  measurement and run 2 swept all six frames under both. It exposed that W4's law never reached the
  LINE frames (their countersubject is constructed, not solved; 24/549 and 50/500 rows carried a beat
  octave), so the sweep's gate refuses the class for a line frame too
  (`subject_dcp_statement_gate.statement_beat_octaves`) and the two line frames were swept again.
- **The library now:** prizes 382 / 51 / 3 / 0 (2v 1-bar / 1-bar line / 2-bar / 2-bar line; were 33
  / 13 / 0 / 0) and 272 / 2 (3v); stored and live certification agree on every row (0 gained, 0 lost,
  against 1,546); no certified pair carries a beat octave; `fortspinnung_notes` is written, and the
  one-material prizes fall 30 % -> 15 % and 62 % -> 12 % -- the zone-split gate the re-sweep was to add
  is not owed, because the split got better, not worse. 40 of 40 invention seeds compose (38 before;
  run 1 had refused 2 on W1's walk), with the same error kinds and counts and the same four mirror
  strettos.
- **Bob ranked blind** the top six prize demos of each library, shuffled, for the duetto's frame (read
  twice, independently) and the invention's: the top half splits 3-3 in all three reads; the mean ranks
  lean to the OLD library -- old 5.7 / new 7.3 and old 5.8 / new 7.2 (duetto frame; the same two old
  subjects first both times), old 6.3 / new 6.7 (invention frame, a NEW subject first). No loss is
  shown in the top half and the lean is about one place in twelve; this re-sweep is the ruled
  consequence of a correctness fix (*"fix it, and accept re-certification"*, #0519), so it is promoted.
  Bob's demo faults sit on both sides and are the demos' own (the demo still shows statement-only
  strettos, not the compose-time tail). **The lean is that demo infidelity, measured:** the old subject
  Bob ranked FIRST in both duetto reads, `prize_Am_71_05`, loses BOTH its certified strettos (self 1/4,
  mirror 3/8) under the rendered-window certifier -- its demo shows statement-only strettos that sing,
  while a composed piece would sound its companion tail over the overhang, which fails. It is not in the
  new frame. His second, `prize_Am_15_00`, survives as `prize_Am_15_193` with another countersubject.
  So an old demo can show a stretto the composer could not play clean, and the ranking leans old for
  that reason. **Built (W7 §7, 2026-09-23):** the demo's direct and mirror stretto LEADER plays
  `counterpoint.stretto_tail.lead_line` (`midi.subject_demo._stretto_leader`), so a ranking hears what
  composing plays -- `prize_Am_15_193`'s direct stretto leader at 1/2 now sounds for 3/2, its
  statement and then A4 B4 A4 G♯4 of cs1's tail, where the bare statement stopped at 1 (and the
  section's seat, which reads the whole line, puts that leader an octave lower: it opens on E4, an
  octave above its follower's E3, where it opened two octaves above). The triple demo keeps the bare statement, because the
  sinfonia composes through the weave, whose stretto carries no tail. The committed library is
  refreshed in place (`tools\dcp\dcp_render_entry.py --committed`): exactly the 2-voice rows with a
  stretto moved -- 465 demos across the 1-bar, 1-bar line and 2-bar frames -- and nothing else did.
  **Blind Bob on two refreshed demos (2026-09-23) -- the renderer passes, the MATERIAL does not.**
  `prize_Am_15_193`'s direct stretto, tail included, is FIT (*"goes straight on into the tail of the
  countersubject ... no gap and no collision"*). Every refusal is of the certified material, which the
  bare-statement demo had hidden. (1) The MIRROR stretto fails in both demos, in its tail: a ninth
  approached and left by leap at beat 3.5 over the tail's held A2 (`prize_Am_15_193` @3/8, q = 0.64),
  and in `prize_C_11_00` @15/16 a B2 held for 11/16 under C5 minor ninths. The certifier costs any
  weak-beat dissonance as "passing" (`subject_dcp_stretto._check_verdict`; only the tritone is
  fatal) and never asks how it is approached or left. (2) `prize_C_11_00`, the 2-bar frame's top
  prize, is refused in 7 of 9 sections from its own pairing: in its second bar NEITHER voice
  strikes beat 1 or 3, and what sounds across both is a fourth (E5 over a B2 held for a bar), which
  every exchange then inverts into a fifth (@15), a seventh (@10) or a ninth (@12). **Traced and
  fixed (2026-09-23):** the pair's solver judges strong CELLS, held notes included
  (`counterpoint.law_dissonance`), and admitted the fourth as a SUSPENSION because the bass B2
  falls a step to A2 -- at beat 4, three beats later, onto another fourth (D5/A2). The rule never
  asked WHEN. Bach does: of his 111 dissonances held into a strong beat in the two-voice inventions
  and duetti none survives to the next strong beat, and all 53 suspensions resolve before it
  (`data/mined/{inventions,duetti}/held_dissonance.yaml`, `tools/research/mine_held_dissonance.py`); 6 of the
  53 land on another dissonance, so the destination stays ungated. The solver law, the checker's
  R015 and the stretto certifier's suspension admission now bound a suspension by the next strong
  beat, and R015 judges every strong beat both voices sound -- it read attack offsets only, and the
  bar-long B2 here was a checker 'pedal' besides. The six frames are re-swept under it. The stretto
  certifier now judges those accents too (`subject_dcp_stretto_points.held_accent_rejects`: a strong
  beat neither voice strikes must sound an invertible consonance or an admitted suspension); it
  read attack onsets only, and re-ranking the committed 1-bar frame under it cuts the prizes 382 ->
  305 (the suspension bound alone: -> 379). Bob's other stretto complaint, the mirror stretto's
  ninth leapt into and out of at beat 3.5, is NOT a rule: Bach strikes a weak-beat dissonance against
  a held note and leaves it by leap as it came in 4.6% of the inventions' readable cases and 13.3%
  of the duetti's (`data/mined/{inventions,duetti}/weak_beat_leaps.yaml`), so costing it as passing
  matches him; what Bob heard there is harmonic ('two chords at once').
  (3) `prize_Am_15_193`'s exchanges at the 10th and 12th are
  refused too (an unprepared seventh struck on the downbeat; delayed parallel octaves). These are
  W7 §4's criteria question, now with ear evidence rather than a tally: see *Still owed* below.
- **Re-swept under them (2026-09-23, `data/counterpoint/subjects/_readme.md`):** prizes 382 -> 306 (1-bar),
  51 -> 39 (1-bar line), 3 -> 0 (2-bar), 0 -> 0 (2-bar line), 272 -> 211 (1-bar triple, 393 admitted) and
  2 -> 0 (2-bar triple, 189 admitted). The fault Bob named is gone from every frame's demos: no dissonance is
  held through to the next strong beat (master: 6, all in the 2-bar triple), and no unstruck dissonant accent
  goes unresolved in either 2-bar frame (master: 10) or in any 1-bar pair or exchange (master: 10); those left
  sit in the stretto tails and later demo sections. Stored and live certification agree on every row (0
  offsets). One-material prizes are unchanged (16.3 % against 15.4 %). Invention C/1000, G/1005, duetto
  G/1001 and sinfonia C/1000 compose with 0 errors. **Blind Bob refused the MATERIAL again**, not the fix:
  the 2-bar frame's top subject, the 1-bar top prize and the 1-bar triple's top prize are all NOT FIT, for a
  companion displaced by a sixteenth, sour inversions at the 12th, stretto a sixteenth off the beat, stammered
  repeats and no cadence. Two of the three are pairs master's library already holds unchanged, so this is the
  standing refusal of W7 §4's criteria question, not a regression.
- **Still owed (W7):** W7 §4's criteria question, with Bob's second refusal as its evidence. Also owed: option 2 (the rung per length); the duetto/sinfonia length draw (§5.1 item 8
  answers the series); *Owed next* (2) (item (3) answered by R5, 2026-09-29); the imported library under
  `data/counterpoint/imported/` was certified 2026-09-20 and is not re-certified by a frame sweep.
  (Whether the invention's CLOSE owes a stretto is DECIDED, no -- §5.1 item 7.)

### W8 — The weave sounds the plan  *(the sinfonia's arm; #0411)*

W1–W3 reach the sinfonia's plan; #0411 recorded that the weave transports the triple diatonically and
the planned journey never sounded, and the weaver gates only at hard kinds, so W3's pivots and W4's
class do not reach its sound. This is #0411's own campaign (READY, high, in the queue): the woven
body must realise the planned grid and seams, and its gate must read the new kind. Not designed
here — its build spec is `docs/Tier4_Specs/fingerprints_w8_weave.md`; named so the matrix's sinfonia
cells are honest.

**Status (2026-09-22): PARTLY BUILT; #0411 OPEN.** On `master`: the spec's §3 station key
(`2cf1743b8`: each woven block is a real transposition to its station's key), the mint half of §4
(`c00b37ed9`: the weave reads the planner's alteration channel), and the planner/law work that mint
needed — L010's minor-dominant v half (`0f48e1c17`) and its melodic-6th clause (`aefeefb1b`). Not
built: §2 (the sinfonias' Step 0), §4's stated-pivot gate (built and ear-refused 2026-09-23, reverted:
`weaver_algorithm.md` sec 2.5b), §5 (the plan-keyed march), §6 (the recapitulation) and §7 (the gate
reading the grid).

---

## 5 · Rulings — RULED 2026-09-18: approved on all (operator: "approved on all, commit and merge")

Each item below is granted as recommended in §4; the list stays as the record of what was asked.

1. **W1** — the imitative development takes the walk with fixed points, retiring the grid constant
   and the three generic clocks; each imitative genre names its slice; **and** the Device E odd/even
   interleave (ear-approved 2026-08-24) is replaced by the device-driven choice.
2. **W4** — a new warning kind `beat_octaves` (the tier list is ruled), priced at the seats rather
   than vetoed; the ceiling is Bach's per-piece distribution.
3. **W6** — whether one suspension-chain / held-note episode is wanted (ear, on whole pieces).
4. **W7** — the subject frame: deeper sweeps and the double gate on the numbers, a declared rung per
   frame, or stay at 1 bar.
5. **Step 0** — promotion of a duetti (and sinfonias) grammar before any genre names it.
6. **W3(c)** — WITHDRAWN 2026-09-21 (#0384 closed `superseded`; the draw delivers 10 sevenths
   in 768 imitative slots, and #0404's regrain is refuted by the corpus). No ruling owed.
W2 asks for no ruling (the full certified set once each is consistent with 2026-08-23/24 and is
recorded). W3 asks for none (the grading is pinned; the ear decides). The 2026-09-18 direction is
logged so it can be cited.

Granted as recommended: W1 both parts (the walk with fixed points; the Device E interleave replaced
by the device-driven choice); W4 warning tier, priced at the seats; W6 yes, last, after the ear has
heard W1/W2; W7 option 1 then option 2 as the standing rule, with every imitative genre drawing its
subject length from its slice; Step 0 grammars promoted only after the operator has seen the
mine's numbers; W3(c) WITHDRAWN 2026-09-21 (see the item above), so nothing is owed on it.

### 5.1 · RULED 2026-09-22 — the unblocking rulings (operator, on a completion audit)

A read-only audit of every item against its spec, `master` (`4680697a4`), the findings and
`todo.md` found the campaign NOT complete: W1/W2 built but not past their gate; W3, W4, W6 not
built; W7 only its tail-clause relaxation (`6093bbd7f`); W8 partly built; W5 closed by the #0521
direction ruling with residue; no campaign gate run. The operator ruled on everything that held it,
each as recommended:

1. **Decouple W3 and W4 from the n-voice preludes.** Each builds its IMITATIVE arm (invention,
   duetto, sinfonia) now; only its PRELUDE arm waits for the n-voice preludes' S1.0 (which has no
   branch and no session). This replaces the index order that held all of S3/S4 behind S1.0.
2. **W1/W2's gate is a blind Bob read of the FORM**, on one duetto and one sinfonia: do the
   development's entries fall well, and does the peak build? A pass meets the gate; faults another
   item owns (subject, register, episodes, #0411) do not count against it. That pass also discharges
   W6's prerequisite "the ear has heard S2". The operator's 2026-09-19/20/22 hearings are NOT taken
   as the gate (the 09-20 Scarborough piece is the degenerate all-ground shape and never exercised W1).
   [2026-09-23: RUN, and **FAILED** on both pieces -- §4 W2's "Gate read" below. Re-read with the
   layout settle and ruling (b) (§4 W1 LS10): FAILED again, on other faults. NOT MET.]
3. **W7's six-frame re-sweep runs NOW**, not after W4. If W4 later moves the solver's legal set, a
   second sweep is accepted; its ear cost is paid only if prizes move.
4. **Bob ranks the W7 demos** (the 2026-09-21 delegation), across inventions and duetti; the operator
   receives the winners' renders. This replaces the spec's "operator's blind ranking".
5. **The stretto certifier's parallel-unison admission is FIXED before the re-sweep** (duetto G/1007
   bar 23, `mirror_stretto@3/8`: B3/B3 then D4/D4 once the follower sounds complete; recorded in
   `todo.md`). Fix, not file: the re-sweep then runs once, on a correct certifier.
6. **#0496 axis 3 — approved.** The broken-chord carrier is offered only where the rep's ordinary
   realisation would leave the grid chord unstated — the fault it was built for (#0314) — instead of
   whenever the texture is two-voice (`render_repetition.py`'s gate). The cascade inverts. It
   replaces behaviour, and that is ruled; Bob is the gate and no share is a target. W6 §5.2 (the
   release carrier tried FIRST) is reconciled to it when W6 is built. [2026-09-23: BUILT and REFUSED by
   blind Bob -- without the carrier every same-key rep repeats in place (*"the subject's opening
   repeated in place as an ostinato"*), and re-rooting on the walk's half-bar root only "shuffles four
   cells". Parked for W6, then DELETED 2026-09-28 with W6's sequence unit: its cure was W6 §3, a
   sequence whose roots follow one drawn interval (`fingerprints_w6_episodes.md` §3 note, §3.6).]
7. **Whether the invention's CLOSE owes a stretto is decided AFTER the re-sweep**, on how many rows
   of the invention frame then certify one (52 of 512 today). Nothing waits on it meanwhile.
   [2026-09-23, DECIDED after the re-sweep: **NO** -- the close does not owe a stretto; the subject
   decides, as now. On the re-swept line frames 206 of 544 one-bar rows (38 %) certify a stretto and
   only 6 of 500 two-bar rows (1 %): requiring one would leave the 2-bar invention six subjects and
   cut the 1-bar pool by 62 %.]
8. **Thin genres — a standing rule.** A genre draws its OWN mined table where its evidence suffices,
   and otherwise borrows the `inventions` table as a proxy DECLARED in its genre YAML. "Suffices" is a
   design bound the building session states with its rationale. This one rule answers §5 item 5
   (duetti/sinfonias device grammars), W3's two cadence-table rulings, W7 §6's length series
   (duetti `{1: 1, 2: 1, 8: 1}`, sinfonias empty — §3.1), and W5's ruling 2 (a duetto register slice).
   [2026-09-23, W3: the bound stated for the interior-cadence tables (`fingerprints_w3_seams.md`
   D1) is that **a slice's cleaned table suffices when no single work holds more than half of its
   cleaned rows**. What corrupts a categorical mix is one piece dominating it, not a small work
   count. `HULL_MIN_POPULATION` (16) is a hull-fitting floor, and it would make the donor
   `inventions` (15 works) thin too. Verdicts: inventions 2/9 and sinfonias 4/19 suffice; the duetti
   fail it (BWV 803 holds 17/25), so `duetto.yaml` declares `cadence_vocabulary: inventions`. The
   loader enforces the bound. It is W3's bound, for its tables; each other item this rule answers
   states its own.]
9. **The three #0523 HARD-STOP artefacts are regenerated** on the rebuilt corpus —
   `data/mined/inventions/register_frame.yaml`, `data/mined/preludes/register_frame.yaml`,
   `data/mined/sinfonias/weave_grammar.yaml`, all read live at compose time — and Bob gates the
   pieces before commit.
10. **The last rebuild (#0474, #0473).** A session stages the nine re-split cello movements; the
    operator swaps them into his folder by hand; the session then runs the one rebuild #0473 forces
    and re-runs the S1 chain, after which §3's numbers stop being PROVISIONAL. The freeze itself was
    granted 2026-09-21 (#0405: *"This is the CORPUS FREEZE ruling"*).
11. **W5's Step 0 item 11 is MEASURED**: which decision seats duetto G/1's bass at F♯1 (bars 5, 17,
    41). Fixed if it is a defect, closed if it is Bach's. W5's ruling 2 is answered by item 8.
    [Done the same night: a defect, already repaired on `master`; CLOSED, §3.9.]
12. **#0414's anchor seam may be built** in `counterpoint.arpeggiate`: at a rep joint, register
    continuity wins over full chord statement when the figure is truncated. Bob gates. (The
    2026-09-22 instruction was to stop only if the fix had to give the DP the figure; it does not.)
13. **The five unowned faults are homed**, so none is lost and none is filed: the bare quarter-note
    octave on beat four (invention C/1000 bars 4, 6, 10, 22, 29, 33; #0496 "unowned") → **W4**; the
    duetto's isolated single-bar repeat shape (#0496 §3) → **#0496 axis 3**; the register fusion
    Bob named in S2 (§4 W1) → **#0414**; the `MIN_SEVENTH_SPAN = 3/4` span gate left ownerless by
    #0404's closure → **W3**; "the close DECELERATES" (§4 W1's S2b table) → **W3** and
    `unified_close.md`.
14. **Order:** the certifier fix and the W7 re-sweep (items 5, 3, 4) go FIRST. The rest is not ruled.

Also ruled the same day and already on `master`: E011's ear exception (`4680697a4`), which discharges
#0411's leading-tone question. The rulings above that touch open findings (#0496 items 6 and 13,
#0414 items 12 and 13, #0411) are recorded HERE; a parallel drain session was working those findings
when they were given, so it carries them into the findings.

**RULED 2026-09-23 — the questions the gate reads and W3's outcome left open** (operator, answering
AskUserQuestion in the W7 lane's session; relayed to the W1/W6 lane, which records them here). Each
item continues this section's numbering so it can be cited as *§5.1 item n*.

15. **Ruling (a): the tightest self stretto stays at the PERORATION** — the spec's placement
    (`fingerprints_w2_devices.md` §3 step 4; `exhibition_ledger._add_self_strettos` as built) — **with
    its register fixed so it is not buried low.** Bob heard it on duetto G/1 as *"bar 1 again with an
    echo underneath"* (§4 W1 LS10, item 2). W2's ledger is otherwise unchanged; the charter's W2 goal
    line is amended to match. The register fix is owed work, designed before code and gated by Bob.
16. **Ruling (b) was TAKEN ON THE OPERATOR'S BEHALF.** The journey's first area and tonic return sit
    at the slice's measured station shares. This was decided under the unattended delegation of
    2026-09-22/23 (*"if you need musical opinion, ask Bob; make sensible decisions yourself"*), on
    Bob's refusal of the settle's proportion, and LANDED in `ba4d788e6` (§4 W1 LS10). It is recorded
    here as delegated, not as his word, and he may overrule it.
17. **W3 Q1 (L010): ALLOW.** An interior seam's approach may declare, in its FIRST half, the raises of
    the chord it moves into — the incoming key's leading tone, not only its own tonicised degree's —
    at `harmonic_planner_resolve.py`'s `raised` line. Bob's credited sinfonia bar 17 moving under it
    is accepted.
18. **W3 Q2: the woven sinfonia GOES LIGHT.** No approach or dwell first half is stamped on a woven
    surface until W8 §5 lets the weave draw against the grid. The bar-17 credit goes with the bar-23
    class.
19. **The imported library is LEFT AS IS.** `data/counterpoint/imported/` (certified 2026-09-20) is
    not re-certified by a frame re-sweep (§4 W7, *Still owed*).

**RULED 2026-09-24 — the questions the unattended W1/W6 lane left open** (operator, answering
AskUserQuestion; the evidence is `fingerprints_w6_episodes.md` §3.5.R and the log).

20. **Links become SHORTER (W1).** Both link-texture attempts were refused -- the second because one
    cell filled every link half-bar (*"two half-bar cells make 41 statements, about 20 1/2 of 51 bars"*)
    -- and every realiser of a link's non-sequenced half has been refused. Bach's same-key gaps are
    1-3 bars and his long gaps change key; ours run to 10 bars in one key. So the layout changes: a
    same-key link is about 2-3 bars, one short sequence of the subject's cell plus the approach into
    the next entry, with no filler; the longer stretches go to entries and key-changing episodes. W1
    owns the layout; W6's thematic-link machinery (the refused attempt 2, deleted 2026-09-28: runs of the cell,
    exact copies, the approach) is the realiser, without joints. Designed before code; Bob judges the form.
    [2026-09-28: designed WITH the key plan, not alone -- item 33.]
21. **O2 (the per-episode stream overlap) is LEFT AS IS and documented.** In 5 of 21 census duetti the
    11th episode's harmony stream (433 + 10) is the subject-length stream (443): a correlation, not a
    fault, and fixing it would re-roll every approved episode. Recorded in `common/constants_form.py`
    beside the salts.
22. **Invention C/1017: RESERVE THE ROOM.** The key plan reserves one area long enough for the voice-
    exchange panel the ledger owes, as it now reserves the far point's pile (O3, `4acf5b527`); about
    four other inventions move a key arrival by 1-2 bars. [BUILT 2026-09-24 as predicted and REFUSED by blind
    Bob 3/3 (the reserved area is a 10-12 bar stall in one key); parked, then DELETED
    2026-09-28. Items 24-27 below.]
23. **O4 is KEPT** (`3ccb8bd8e`): the episode countersubject keeps its certified contour, landed as a
    correctness repair under E011's "an error is an error" though it moves 0.2% of census notes.

**RULED 2026-09-24, afternoon -- after item 22 was built and refused** (operator, answering four
questions; the evidence is the root-cause + Bach workflow `wf_37ca415e-67e`). Item 22 was built on
its own branch (deleted 2026-09-28) exactly as predicted, and blind Bob refused all three pieces he read (C/1017, C/1018,
C/1012), each for a 10-12 bar stretch in ONE key: the reserved area itself. The root cause is W1's
rule that a panel never straddles an arrival (`fingerprints_w1_form.md` §4.x, *"A panel still never
straddles an arrival"*): an exchange panel seats inside one key area, so the owed exchange can only
replay the area's opening entry in the same key. Bach's exchanges that return 2 or more bars after
their model land in a NEW key, 16/17 in the inventions and 16/19 in the duets. A sequence whose unit
swaps voices carries the key change itself, 4/4 in the duets (ours 0/3). Mid-piece he stays in one
key at most 6 bars, 41/41.

24. **Item 22 is PARKED**, not for master (the branch DELETED 2026-09-28; this section is the record).
25. **W1 drops its never-straddle rule:** a panel may cross a key arrival (fact 7).
26. **The crossing panel departs on the HEAD, built together with the crossing** (LS11, its parked branch
    deleted 2026-09-28, folds in; Bach starts 3/30 sequences on an exact entry).
27. **The duetto KEEPS its exchanges at the 10th and 12th**, although every Bach duet exchange
    re-measured swaps at the octave.

**RULED 2026-09-24, evening -- on the settled crossing design** (`fingerprints_w1_form.md` §4.9.10,
answered by the operator):

28. **Build the crossing NOW, before item 20**, accepting that the link before 5 of its 11 crossings
    grows by 2 bars (to 6-8) until item 20's layout lands.
29. **It lands as a STEP** if Bob passes invention C/1018 and refuses duetto G/1 only for faults
    outside the crossing passage (the LS10 precedent).
30. **Panels that do not cross keep their full opening statement** for now (G/1's same-key replays
    at 29 and 33 stay).
31. **The 4-bar crossing now; Bach's usual 3-bar crossing next**, as its own step: a renderer that
    changes frame inside one episode.
32. **A key-plan design opens after the crossing lands:** more, closer arrivals (Bach stays in one
    key at most 6 bars mid-piece, 41/41; our duetto median is 14), with item 20's shorter links
    designed alongside it. Order: crossing, 3-bar crossing, key plan. [2026-09-29: that order is spent.
    The crossing was refused by blind Bob 3/3 and deleted (§4 W1 LS12), and the sequence unit that item
    20's links and item 31's 3-bar crossing rested on (`fingerprints_w6_episodes.md` §3.6) was DROPPED
    2026-09-28 (*"Delete both"*). The key plan is next, with item 20's links in it (item 33).]

**RULED 2026-09-28 -- item 20, asked again once the crossing and the sequence unit were gone**
(operator, answering the cleanup session's owed-questions sweep; recorded 2026-09-29). As asked: same-key
links shrunk to 2-3 bars make W1's ruler reject about 75% of duetto layouts, and 11 or more of the 21
census duetti accept 0 of 300; the crossing and the sequence unit that item 20 was to follow are both
deleted.

33. **Item 20's short links go *"With the key plan"*.** A same-key link is capped at 2-3 bars only where
    the key plan adds more, closer key changes (Bach stays in one key at most 6 bars mid-piece, 41/41;
    our duetto one-key median is 14). Item 20 is not built on its own. [2026-09-29, in chat: *"Record
    ruling, design later"* -- the key-plan redesign opens after the N-voice K10 restatement lands, in its
    own session, designed before code, with Bob judging the form.]

**Cross-reference, 2026-09-29 -- the invention refusals re-measured on master `0eeb8d980`: LEFT AS FOUND
for item 33** (the inv-refusals cleanup lane; no code changed). The screen covered seeds 1000-1039 in the
drawn key, D and Dm. The invention refuses 1017, 1018, 1023, 1024, 1025, 1027 and 1037 in every key,
and 1003 in Dm as well. Every one of them refuses at the conditioned development draw
(`development_draw.draw_development`) over the exchange@8 the ledger owes (`invention.yaml`
`deploy_exchange: [8]`, #0496 axis 1). The duetto refuses Dm/1004, 1017 and 1034 in the same draw, because
its three owed exchanges do not fit the layout. Duetto Dm/1030 is a different case: it refuses at render
time (`render_finalise._assert_no_episode_crossing`, bar 8), which is outside this family. The two
seeds named in the brief refuse by construction, not by bad luck, so no number of attempts could reach
a layout:
- **1017** (2-bar subject `subject_C_2_76`, body 33, I-V-ii-IV-I; development areas [5, 5, 4, 5, 4]
  tileable bars; `minimum` 4). `affordable_devices` = max(1, 23 // 4 - 4) = 1, so every walk has ONE
  device, but the draw needs two: a ground and the owed exchange-capable panel. The tally shows 59 lone
  grounds and 5 lone panels. No area could seat a panel anyway, because every seat is
  (len - 4) // 4 = 0. An exchange panel needs 8 bars in one area.
- **1018** (1-bar subject `subject_C_4_322`, body 30, I-vi-ii-IV-I; areas [4, 5, 6, 3, 5], or
  [4, 5, 6, 4, 4] in Dm; `minimum` 3). The caps are [0, 0, 1, 0, 0]: one panel, in the 6-bar area, of at
  most 3 bars. Only `D.modulate` at span 2 is that short, because a sequence runs 1 + 3..5. Yet no walk
  can hold both `D.trade` and `D.modulate`:
  - the grammar reaches `D.modulate` only from a sequence, and `D.modulate` goes only to `D.close`;
  - a grounded walk reaches its 23-bar target at the first sequence after the ground's 20 bars.

  The tally is 47 "cannot hold its slice" (the lone sequence), 14 with no exchange panel and 3 with no
  ground. 1023 is the same case (areas [4, 4, 3, 6, 6]).
- **The root is one contract gap.** `imitative_reservation.imitative_journey_bounds` reserves exactly
  what the fit check demands of each key area: the opening ground, the carried cadence bar, the far
  point's pile (O3) and the return. It does NOT reserve the exchange panel the ledger owes, although the
  draw's second condition demands one. So on a body near its floor, with four or five areas, no area
  seats that panel. Closing the gap in the reservation is item 22, *"reserve the room"*. It was built,
  and blind Bob refused it 3/3 on these very seeds. Under W1's layout an exchange area holds its
  opening ground, the panel's own full statement and a span. At 2 bars that is at least 4 + 1 + 2 + 2
  = 9 bars in one key, where Bach holds one key for at most 6 bars mid-piece (41/41). So the refusal
  cannot be cured without changing how the panel is laid out. Items 25-26 (the crossing, departing on
  the head) tried that and were refused, and item 33 owns it now.
- **What item 33's key plan must hold** (arithmetic, not a design):
  - More, closer arrivals under the PRESENT layout make the owed exchange LESS seatable (shorter areas).
    So the key plan cannot land without also changing how the exchange panel sits.
  - On the present fit arithmetic, a panel that departs from its area's opening statement instead of
    its own (LS8 item 3's second way out) costs `entry_bars + span`. At 2 bars with a 3-bar sequence
    that is 5 bars, which 1017's present 5-bar areas already hold; at 1 bar it is 4.
  - The only other way is an exchange that crosses an arrival (fact 7). Neither is built.
- **Not attempted, and why.**
  - A reserved area (item 22, refused).
  - A relaxed cap or a raised `WALK_ATTEMPTS_MAX` (LS5 item 4). Both are also useless here, because the
    two refusals are certain.
  - A dropped exchange (it reverses #0496 axis 1).
  - A redrawn subject or length, which would be a fallback.

**[2026-10-05: OWNED AND CURED by `long_subject_invention_form.md` S7 -- his rulings: a LONG subject (past
the invention's own 1-2 bars) owes no exchange, no mirror stretto and no stretto, and walks one development
key. The 4-bar 003 brief and the 8-bar Scarborough compose; no drawn-length invention moves. Bob refused the 8-bar piece; uncommitted, S8.]**

**Cross-reference, 2026-09-29 -- published 003 refuses in the same draw, at its extreme: a 4-bar subject**
(the publish-audit lane, master `1f2bd51e9`; recorded for item 33, no engine code changed). Published 003
(`scarborough_fair`, invention Dm/1000, the operator's imported subject `import_scarborough4_00`, 3/4, four bars)
was published on 2026-09-20 with `deploy_exchange: []`. Two refusals stood between it and a republish:
- **The first was the republish tooling, and it is fixed.** `publish_folder._brief_dict` passed back the brief's
  metre but not its `subject_length_bars`. The invention's seed draws that length (#0468), so the recompose
  re-drew ONE bar at seed 1000 and refused its own pin: there is no imported library for frame `3-4_1bar`. The key
  is now passed back like the metre, and this reaches Q1's `B/003` too, which reads the same projection. The
  screen moved no note: the other seven composing bundles are byte-identical before and after.
- **The second is this draw, and it is certain.** The body is 41 bars (Dm-Dm-Am-F-Dm), so the development's key
  areas are [7, 6, 6, 6], 25 tileable bars. A 4-bar subject makes `minimum` 4 + 2 = 6, so
  `affordable_devices` = max(1, 25 // 6 - 3) = 1. Every walk therefore carries one device, but the draw needs two:
  a ground, and the exchange@8 panel the ledger has owed since `2194e89a7` (2026-09-22, #0496 axis 1). The tally
  shows 59 lone grounds ("too few exchange panels") and 5 lone panels ("no ground block"). A second device would
  not seat either, because a panel needs 12 bars in one key area: the 6-bar opening ground, the 4-bar statement
  and the shortest mined span of 2. That is twice Bach's mid-piece bound of 6 bars in one key. This is 1017's
  case at its extreme, and `development_walk.affordable_devices` already names it (#0495).
- **What it adds to item 33's arithmetic.** Under the present layout, an exchange panel for a 4-bar subject can
  NEVER sit inside Bach's key-duration bound (12 > 6), however the key plan cuts the areas. The panel that departs
  from its area's opening statement costs `entry_bars + span` = 4 + 2 = 6 bars, exactly the bound. So for this
  subject length it is the only layout of the two named above that fits, and the key plan must provide it (or the
  crossing exchange) before any 4-bar subject, imported ones included, can compose as an invention.
- **Not attempted, beyond the list above.** Restating `deploy_exchange: []` in the republish brief is one: it is a
  RECORDED key (`brief_keys.RECORDED_KEYS`), so `assert_recorded_agree` refuses a value that differs from the
  resolution's; it is never commanded. The other is republishing 003 under another Form. The bundle stays as the
  record of the pre-#0496 piece until item 33 lands, and republishing it then is the operator's call.

**Cross-reference, 2026-10-02 -- item 33's key plan designed, measured and STOPPED for his decision** (lane D,
`docs/Tier3_Design/key_plan.md`, two critique rounds; no engine code changed; the ruler was
`tools/key_stays_ruler.py`, deleted 2026-10-07 with the abandoned plan's other residue).
- **The fault, on a stated ruler.** Our PLANNED development keys (`.trace` `L1 KeyJourney`, 12 inventions and 12
  duetti, seeds 1000-1011): interior areas p50 10 / 13 bars, max 14 / 19, two per piece. Bach's held key areas
  (`tKeyArea` read as `panel_layout` reads it) in his 4/4 inventions: p50 4, p90 8, three per movement. The
  "41/41 within 6 bars" figure above is not reproduced by this ruler (his 4/4 interior areas reach 9 bars; other
  metres 17); its source is not in the docs.
- **Root 1 (the duetto):** the exposition ends on V and `draw_route` puts V, the highest-dwell token, first in the
  development, so `merged_keys` fuses them: 9 of 12 duetti hold one dominant area of 14-19 bars (Bob's G/1001
  "A-minor loop bars 23-40" is this class). **Root 2:** 2-3 development areas split evenly.
- **The simulation** (briefs pinning `key_journey` on the unchanged engine): a Bach-length route lands its areas on
  Bach's (p50 5, p90 8, max 9) where it composes, but composes only 4/12 inventions and 2/12 duetti -- the owed
  exchange panels (#0496 axis 1), each area's slice and the far point's pile do not seat in 4-5-bar areas. Root 1
  alone composes 7/9 (max 19 -> 14). So the key plan cannot land without changing how the owed devices sit, and the
  cheap way (the panel departs from its area's opening statement) does not exist in the code (round 2's FATAL).
- **His decision** (key_plan.md S9): A) the exchange opens an area (a layout design, dry-run first); B) rethink the
  owed exchanges (#0496 axis 1, the duetto's [8, 10, 12]); C) Root 1 only, now; D) pause until W1/W6's episode
  layout is redesigned with it. And Q2 before A or B: thin the invention's cadence at every arrival to Bach's ~1 in
  4-5 (he closes 6 of 27 interior 4/4 areas with a cadence in their key)?
- **His rulings, 2026-10-02, all STOPPED with nothing landed** (key_plan.md S9): C (Root 1) refused 15 Q1 duetti
  including approved D/37; Q2 refused by Bob 2/2 (no breath); A dry-run on Bach-length journeys composed 7/30 duetti
  (3 of 8 distinct plans; G/1000 0/10, C/1000, C/1001, G/1001 refused) and 46/58 inventions -- the criterion (every
  master-composing piece composes) fails. A' (the slice seam fixed, re-dry-run, L021 apart) failed the same way
  (7/30 Q1 duetti, 45/59 inventions): the residue is the owed panels' drawn length (4-5 bars) against Bach-length
  areas, which the caps count at 3. PK (ruled: one packer, the span drawn to fit, within the mined support) composes
  17/30 Q1 duetti and 54/59 inventions but still refuses G/1000 (0/10), C/1000, C/1001, G/1001: the walk, drawn
  before the packing, has no feasible partition; and the fit draw inflates the 4-5-bar spans (37:27:11 against
  Bach's 17:2:2). Bach's run length does not vary with his area's length. **PAUSED (D) 2026-10-02 night** under
  his delegation; a redesign starts from what Bach's short areas hold (key_plan.md S9 end). KB4 unblocked.
- **ABANDONED FOR GOOD 2026-10-02 late** (key_plan.md S9 end; the one-attempt rule, `way_of_working.md` Hard
  stops): FX, inventions only after his "showcase wins" correction (the duetto keeps [8, 10, 12] and its long areas;
  #0496's "fewer" withdrawn for it), composed 54/59 inventions against a criterion of 59; the 5 refuse even owing no
  exchange, so the wall is the walk packed into Bach-length areas. Item 33 has no live design.

**Cross-reference, 2026-09-25 — W4's prelude arm, decided under the operator's delegation** (the
beat-parallels lane; root 3 of the N-voice S1.6 whole-set read, Bob-named). Recorded in full, with
the evidence for each, in `docs/Tier4_Specs/metric_parallels.md` §4, and on the operator's list: fifths enter a metric
class (W4 §1.2 said this was a ruling); the beat's first subdivision is a second grid; similar
perfects are the spine and contrary octaves the partner, both pitch classes moved; the class is a
WARNING kind, `metric_parallels`, reporting only arrivals `parallel_perfect` and `beat_octaves` do not
already name (the partition keyed on the arrival, decision 13);
the spun seat prices it tiered under each ranker's safety keys (superseding W4 §4.3's placement
above every key); the invention/sinfonia/duetto entry reach is kept under E011; Bob's prelude B♭_3
bar 14 shape is priced although Bach writes it (BWV 893); the `check_piece_cli` metre and exit-code
fixes; the window-seam seeding and the census re-mine are dropped.

---

## 6 · Gates, the genre matrix, and the re-assessment

- **Every item**: analysis in this doc first, prediction on paper, one confirming compose per matrix
  cell, then the five-seed distribution test. A surprise is a full stop; a second recompose on one
  change is a full stop (`way_of_working.md`).
- **The matrix** (the shape #0481's 200-piece sweep used): invention 1-bar and 2-bar, duetto,
  sinfonia, prelude, praeludium; keys C, G, Am, Dm; seeds 1000–1004. Reported per item:
  error-clean count before/after (never worse); the new warning counts against the Bach per-piece
  ceiling (W4); the entry-gap list per seed and its histogram against Bach's (W1); the device sequence
  per piece (W2: each combination once); the seam grades (W3). **No byte-identity is an acceptance
  criterion** (E008): a pristine diff of untouched genres (dances, canon) is evidence of the additive
  proof, nothing more; the sinfonia anchors are read fresh, never re-baselined.
- **E010**: zero errors before anything is heard. Warnings reported, never gating.
- **Bob → Chaz**, Bob blind (`.note` + `workflow/bob.md` only), one seed per genre, bars named;
  Chaz reads traces against the plan and the mined tables.
- **The ear.** W4 is a correction with corpus ground: checker + Bob/Chaz, no listening set (the
  2026-09-16 direction, memory-recorded, scoped to corrective fixes). W1, W2, W3 and W6 change the
  form, the arrival rhetoric or the texture: they are **ear-gated on whole pieces before merge**
  (invention, sinfonia, duetto, prelude — not dances), per the standing "don't merge ear-gated
  texture changes" and `register_authority.md` §10 ("Bob-approved is not ear-approved").
  [2026-09-22: the operator delegated the ear to Bob on 2026-09-21 (CLAUDE.md, *Pipeline and
  Evaluation* step 4); W1/W2 merged 2026-09-19 and their gate is now §5.1 item 2.]
- **The external ruler**: re-publish duetto G/1 through the publish procedure (`runbook.md` §4) and
  re-run the same external assessment on the republished bundle (same rubric, same three files:
  `.trace`, `.note`, `.brief`) after W4 and after W7. Seed 1 stays the reference. The operator's ear
  is the final gate.
- Audition condition unchanged: harpsichord, Werckmeister III, A4 = 415, `.flac` + `.mid` to
  `d:\downloads\serenda`.

Reference compose (from a checkout root):

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1 --out output\duetto_g1 --no-pdf --mechanical
```

---

## 7 · What this campaign does not do, and why

- **No more contrapuntal devices.** The assessor: "you already have enough." W2 orders the ruled
  set; nothing extends it.
- **No checker-first fix for the octaves.** A rule that only reports would optimise the checker; the
  seats are the root (R4). The predicate is shared; the wiring is real and listed.
- **No modulus, no per-piece random bar draw, no learned form, no positional multipliers**
  (`planner_authority_rejected.md` §3, §4, §9). W1 places entries by causes and holds the result to
  the measured distribution.
- **No new curve.** The arc's `f(bar / total_bars)` is named as debt and left; devices stop reading
  it.
- **No longer pieces, no per-genre branch.** Lengths stay as ruled; one engine (A002).
- **No interior stamp.** `plan_cadences` stays zeroed for the continuous genres; every confirmation
  is a grid inflection the running figure carries (D017). The invention left that class on
  2026-09-19 (#0490, `implemented`, `4a85b118f`: `invention.yaml` `continuous_flow: false`,
  `carry_interior_cadence: true`), so it plans interior arrivals — carried by the running surface
  (the carried family, `cadence_select.CARRIED_FAMILY`), never stamped.
- **The dances' own instance of F1** (the operator's 2026-06-23 verdict: "all cut from the same
  harmonic and rhythmical model") is the same disease at the harmonic-progression level and is
  **out of this pass by the plan's own scoping**: the operator's 2026-09-15 remark that dances were
  too simplistic to judge concerned a one-note A/B, not form work. The two levers are recorded in
  memory (`surface-variety-is-not-real-variety`).
- **No canon work, no lab work** (closed by ruling).
- **No knob.** Each item replaces a fixed number or a clock with a drawn decision and names its
  population.

---

## 8 · Where the work lives

- This doc is the campaign doc; each item gets a section with its Step 0 numbers, predictions and
  results. `duetto_genre.md` stays the duetto's genre design; `interior_cadence_confirmation.md`
  takes W3; `register_authority.md` takes W5; #0411 takes W8.
- Sessions: Step 0 (1–2, main checkout for the mines) → W1 + W2 (1–2, one worktree, they share the
  walk) → W3 (1) → W4 (1, may run beside W3) → W7 (the sweep any time; the draw rule after the ruling)
  → W6 (1–2). W5 was #0466's own drain (closed 2026-09-21, §4 W5); W8 is #0411's. Each session
  ends at a clean state — tests green, pipeline read, outstanding list empty — then asks to commit.
  [2026-09-22: the certifier fix and the W7 re-sweep go FIRST (§5.1 items 5, 3, 14).]
- Findings kept current in the session that touches them (`way_of_working.md`). **Open** as of
  `4680697a4`: #0411 (W8), #0496 (W2's ledger, W6's carrier cascade — axis 3 approved, §5.1
  item 6 — and W7's re-sweep), #0414 (the rep-joint anchor seam, §5.1 item 12, and the register
  fusion homed there by §5.1 item 13). **Closed** since this list was first written: #0466
  `superseded` (into #0521, `wontfix`); #0467, #0381, #0481 and #0346 `implemented`; #0407 and
  #0417 `superseded`. New findings only for work that deserves its own session.
- **Rescue branches — DELETED 2026-09-28** (ruling: parked work is addressed or deleted, never
  archived). The #0520 finding file, which existed only on the W5 entry-seat rescue, was brought to
  `master` first and closed `superseded` into `register_authority.md` rejected approach 9. The W7
  alignment-gate stash held an unfiled draft behind W7 option 1 (cited by code as `#0522` until
  2026-09-22; master's own #0522 is an unrelated archived finding); W7 landed, and the draft went
  with the stash.

---

## 9 · The adversarial pass, 2026-09-18 — refuted and corrected, so it is not re-proposed

| v1 claim | Verdict | Correction in v2 |
|---|---|---|
| A metric arm on `find_pair_parallels` reaches every seat "with no new wiring" | REFUTED | 10 + 10 call sites [2026-09-22: 10 + 9 per `fingerprints_w4_octaves.md` §9], no metre parameter, a CP-SAT re-encoding, a separate weave gate — the bill is in W4; the class is priced at seats, not hard |
| `seated_at_interval`'s "lowest octave" causes the F♯1 bass | REFUTED | that seat lifts the upper voice; the general seat is `_assign_octaves` over `_compute_register`; the cause is Step 0 item 11 |
| Bach's inter-entry gaps are "bimodal, never periodic" | REFUTED | a 0.5–3-bar plateau with a tail; BWV 773 and BWV 803's blocks run periods; the D018 target is "no period shared across seeds" |
| Per-movement gap figures | WEAKENED | v1 quoted whole notes as bars for 3/8 and 12/8 pieces; v2 states bars by metre, and the mined slice is stale (regenerate first) |
| "Bach's episodes are longer than 2 bars" | WEAKENED | the sequence detector's floor is 3; modulate 2, solo 1; only the sequence class exceeds the gap |
| "36 cadences in BWV 803" | WEAKENED | 36 `degree-arrival` rows with duplicates and 1–2-bar spacing: a hypothesis for Step 0 item 4 |
| An arrival entry plants the root in the bass (W3b) | REFUTED | contradicts the 2026-08-07 ruling (2 of 26 modulations; the confirming cadence roots) and the planning order; withdrawn |
| "Each device once" is ruled 2026-08-24 | REFUTED as cited | 2026-08-24 is a length ruling; 2026-08-23 rules the full set, each offset; W2 keeps both and repeats no combination |
| The Device E interleave is an L028 clock to retire | REFUTED as stated | its markers are self-authored, but the interleave is ear-approved (2026-08-24): W1 asks for its replacement |
| "Placed by arc position" | REFUTED | the arc is `f(bar/total_bars)`, R1/L028 debt; W2 places by journey station |
| Re-baseline the weaver anchors; dance byte-identity as a gate | REFUTED | E008: read fresh, never diffed; pristine diffs are evidence only |
| "Fix the certifier's offset grid" (W7 option 1) | REFUTED, and its correction OVER-CORRECTED | the grid does scale with the subject, so the grid is not the cause -- but "the zero is the composed product under the double gate" is refuted in turn (2026-09-21): the double gate sees 3 % of the delays and `_follower_onsets_aligned` refuses 97.2 % of them. W7's own account of its founding fact was wrong for three days |
| Skeleton sources are two; the tail is new | REFUTED | four zones exist; the tail is unviable on 1-bar subjects, so W6 follows W7 |
| `spun_suspension` is "built and unwired" (#0381) | REFUTED | it is a live prelude carrier; #0381 is `RootPin`; an episode carrier is new work |
| "The one sanctioned interior arrival, `axes.md` §7" | REFUTED | an in-repo misattribution; fixed under W3 |
| "Dances ruled too simplistic to judge" as a standing ruling | REFUTED | a remark about a one-note A/B; the exclusion is the plan's own scoping |
| "No A/B for corrective changes" as a repo ruling | WEAKENED | memory-recorded (2026-09-16), scoped to corrections; form and texture items owe the ear before merge |
| "V earns the occasional PAC" (preludes) | WEAKENED | I earns the same 8; dropped |
| Sinfonia "reached" by F3/F4/F7 | WEAKENED | in the plan, not in sound; W8 named |

**Refuted by the Step 0 measurements themselves (session S1, 2026-09-18).** These are corrections
to the v2 charter and to `fingerprints_s0_measure.md`, made ON THE NUMBERS; the specs are corrected
in the same commit.

| v2 / spec claim | Verdict | What the measurement says |
|---|---|---|
| "the far point places a pile" (W1's entry-cause law, W2's pile placement) | **REFUTED** | 2 of 43 piles across three slices sit at the far point, against ~3.4 expected at its own share of bars; 27 of 43 sit in the exposition on 12 % of the bars. BWV 802's piles at 18–21 and 46–49 — the charter's own warrant — are reproduced exactly and are at the `middle` station (§3.2) |
| the prelude slice is 97 selected / 96 barrable | **REFUTED** | 102 / 102: the cello-suite split put BWV 1007–1012 into `--genre prelude --max-actuators 4`. Nothing was dropped; the old 97th was its one unbarrable movement (§3.0) |
| the prelude interior-cadence mix is IAC 50 % / HC 28 % / PAC 7.4 % | **REFUTED** | over the SAME 96 works the 2026-09-17 corpus states 462 rows at IAC 36.6 % / PAC 32.3 % / HC 20.6 %. Every old row survives; the 124 additions are almost all PAC at strength 5. `interior_cadence_confirmation.md` §5's mapping rests on the superseded mix (§3.4) |
| the onset method measures a subject length for the duetti and sinfonias | **REFUTED** | 3 of 4 duetti, 0 of 15 sinfonias. A sinfonia's low actuator sounds at offset 0; BWV 802's top voice rests under its answer. A second instrument (the corpus's head-to-answer distance) was built and agrees exactly on all six inventions the first can measure (§3.1) |
| the `head` row's span is a usable fallback subject length | **REFUTED** | `interpret_theme.HEAD` is five intervals, so it is six notes by construction and never a subject length. T2 falls back to the head-to-answer distance instead, and refuses a work that has neither |
| `in_sequence` is read at a two-bar sequence floor (spec §4.2, §4.4) | **REFUTED** | at floor 2 the flag saturates: all twelve of BWV 772's exact entries sit inside a two-bar run. Both T2 and T4's hygiene read the DETECT floor of 3 (§3.5) |
| "1–3 panels per walk at 40–50 bars" (spec §6) | **WEAKENED** | true of the SEQUENCE class (42 of 50 walks at 45 bars), false of the all-device count (2–11), which includes the per-bar points `D.imitate` and `D.solo`. Both are written; a prediction must name which it means (§3.7) |
| "the PAC share stays a minority" in the cleaned preludes (spec §6) | **WEAKENED** | a minority of the cleaned rows (PAC 43.4 %, 95 of 219) but the plurality type; it leads the middle, the far point and the return, while IAC leads the exposition (4 to 2). The 32 % is the RAW share, where IAC (36.6 %) leads [2026-09-23: this row read "a minority of all rows (32 %) but the plurality type, and the largest at every station", which mixed the raw share with the cleaned ranking] |
| `episode_material` can measure the head share of an episode | **REFUTED as posed** | the corpus DEFINES an episode as the absence of the head, so `head` is zero by construction. The informative column is `tail` (12 % of invention episodes) and the `free` share is a large upper bound, because the match is exact over semitone intervals and Bach spins diatonically (§3.6) |
| `theory/metre.py` is at 80 statements | corrected | it is 82, grandfathered; untouched either way [2026-09-23: 93 today, measured with `check_m008._statement_lines`; still grandfathered and untouched — S4 table, R1] |

**Refuted by session S2's re-derivation, 2026-09-19 — corrections to §3 and to the S0 spec, made on
the same artefacts.** Recorded so neither the original claim nor its over-correction is re-proposed.

| §3 / spec claim | Verdict | What the re-derivation says |
|---|---|---|
| "the far point does not attract entry piles — 2 of 43 against ~3.4 expected" as a refutation of W1's and W2's pile placement | **OVER-CORRECTED** | The 43 pool two objects. **27 of them ARE the movement's exposition**, which is a pile by construction in 27 of the 29 measured works, and which this engine already builds. Against the **16 interior** piles and each station's share of the NON-exposition bars the distribution is FLAT: middle 10 / 11.67 expected, return 4 / 3.06, far point **2 / 1.27**. The far point is neither attractor nor repellent (§4 W1 settled §S1) |
| T2 can test the charter's far-point placement law | **REFUTED** | The law is `climax_placement.py`'s, quoting the deleted 2026-08-04 dossier verbatim: the intensity peak sits at or just after the tonal far point *"using one of three interchangeable devices — a stretto pile-up of entries, a diminution wave (currency halves), or a raw density surge"*, and *"the devices themselves are generic; the placement contract is the reusable law"*. T2 sees only the first, and only over exact head restatements. **It could not have confirmed the law and did not refute it** |
| the pile's size is drawn from `pooled.<ruled>.pile_sizes` (W1 §4.4) | **REFUTED** | that series is 63 % exposition, so drawing from it draws the exposition. The INTERIOR series, derived exactly from the committed `per_work.<work>.piles` on `station != "exposition"`, is `{2: 8, 3: 2, 4: 5, 5: 1}` pooled over the three imitative slices |
| the pile is placed on every imitative plan | **REFUTED** | **18 of 29 works carry no interior pile at all** (one in 8, two in BWV 777 / 781, four in BWV 802). The pile exists only where the ledger owes pile combinations, and the invention's line frame routinely owes none |
| `links_in_ground` is the trade-link population (W1 §4.3) | **REFUTED, twice** | it is every gap classed `link`, as an ONSET-TO-ONSET distance — **one subject-length longer than the episode W1 draws** (a 2× error on the duetti) — and the `link` CLASS is a one-subject-wide window: five of the inventions' six values (L = 0.33, 0.33, 0.5, 1.0, 1.5, 2.25 bars) fall below `MIN_EPISODE_BARS`. Settled population: the positive `gap − subject` series over the ruled population (n = 30 / 15 / 15). [2026-09-23: in SUBJECT LENGTHS since the layout settle (§4 W1, fact 6), never floored] |
| "1–3 panels per walk" names one of S0's two panel counts (W1 §9) | **REFUTED as posed** | W1's class is NEITHER: it puts `D.imitate` in the ground and `D.modulate` / `D.pedal` / `D.solo` in the panels. Its own count is a mean of **3.3 per walk at 45 target bars** (`panels_by_device`), bounded by the two mined keys |
| the duetto's certified exchange set fits the walk (W2 §4.1's refusal is rare) | **REFUTED** | the duetto owes 3 exchanges and an exchange needs a two-voice MOVING panel, so its hosts are `D.sequence.*` and `D.modulate` alone: **2.88 per walk at 45 target bars, 3.02 at 50** — the refusal would fire on roughly half of all seeds. Settled: the walk is CONDITIONED on the exhibition's requirement (W2 settled §S2), overturning no ruling |
| W1 §4.2 lays the development out with `device_schedule_geometry.tile` and the arrivals as `required_boundaries` | **REFUTED at the first compose** | proportional allocation cannot respect a journey it did not derive: the ground takes two thirds of the span, the panels compress into the tail, and a boundary splitting a chunk near its end leaves a two-bar block. With three arrivals, **64 draws of invention C/1000 were rejected, every one for a block under the minimum**. `planner.development_tiler` lays out per ARRIVAL SEGMENT instead — panels at their mined spans, the ground as the residual — which is W1's brief in its own words. [2026-09-23: that layout rebuilt the retired grid — every panel at its floor, the walk front-loaded, the residual split equally — and the layout settle (§4 W1) replaced it] |
| the promoted grammar always yields a ground block (W1 §4.2's assertion) | **REFUTED** | `D.sequence.down D.modulate` is a legal walk of the inventions grammar. A groundless walk is a REJECTED DRAW, not a defect in the grammar; the assertion becomes the refusal after `WALK_ATTEMPTS_MAX` |
| the development span holds no cadence bar | **REFUTED as of #0490** | it was true of the roster only while every imitative genre was continuous-flow. The invention left that class on 2026-09-19 and its development span now holds two carried interior cadences per seed, so the branch written for the case — a segment stops at a cadence and resumes after it, `ArrivalPrecededByEpisode` counting it as the joint — is live and exercised by every invention cell |
| W1 §4.7 needs `pair` threaded through `plan_spine` | **REFUTED** | `ResolvedBrief.subject_length_bars` is already on the brief `plan_spine` receives, and is the key the DCP frame is indexed by; the identity `_entry_bars(pair) == brief.subject_length_bars` is ASSERTED in `imitative.build_spans` instead. Four models the ruling never named keep their signatures. **[2026-09-23: overtaken for the far point's PILE — the O3 fix threads `pair`, because the ledger is the pair's; the refutation stands for `entry_bars` only.]** |


**Refuted by session S2b's root-cause pass, 2026-09-19.** Corrections to S2's own outcome notes,
made on the composed evidence. Recorded so none is re-proposed.

| S2 claim | Verdict | What the root-cause pass says |
|---|---|---|
| invention G/1000's two `literal_repeat` errors are "the same defect Bob names (the link episodes spin the same skeleton)", and W1's to answer | **REFUTED** | Different root. `select_transform` rule 2 was *never the same transform as the previous one*, and over rule 7's static weight ranking that IS a 2-cycle — bars 31–32 ran diminish_two / diminish_one / diminish_two / diminish_one under constant figures. Changing the skeleton zone changes the CELL and leaves the PERIOD, so the zone fix could not have cleared it. Rule 2 is now a ledger over the admissible set; period 2 → 4 |
| a per-episode "variety ledger" can sit where the old `previous_transform` filter sat | **REFUTED at the first run** | A ledger over the RAW candidate set exhausts into the scope-gated augments, which rule 2's augment gate then empties, landing on the `"original"` fallback — `original` came back every fifth repetition. The ledger belongs AFTER the augment gate and the tension preference, over what is actually admissible |
| the seat collision is answered by varying the entry's counter-line anchor by its CAUSE (a `trade` and a `panel_end` "could legitimately seat differently") | **REJECTED, not built** | A cause is not audible as an interval and no measurement maps causes to spacings, so the mapping would be an invented recipe. The seat is chosen against a per-piece LEDGER of seats already sounded instead — W2's own law, and a generator rather than a guard (D010) |
| the episodes' material is conditioned on the walked DEVICE | **WEAKENED** | True of panels; vacuous for links, which are most of a development and all carry one device. The condition is the gap's two SEAMS — what it answers and what it delivers — with the device deciding only when neither seam is marked |
| the seat ledger will separate every repeated entry | **REFUTED** | It separated bars 17–18 from bars 3–4 and could NOT separate bars 28–29 from bars 9–10: at bar 28 exactly one of the grid's 36 seats renders cleanly. When the register leaves no freedom there is nothing to choose between, so the residual paste is #0466 / W5's, not the seat's. The refusal now logs itself, naming the bar |
| #0472's "the rate is UNCHANGED: 8 of 12 error-clean, 1 hard abort" under W1+W2 | **SUPERSEDED** | A mid-session reading; the abort moved twice as the layout changed and was gone by `d757106f` (9 of 12, 0 aborts). S2b re-ran the same matrix: 9 of 12, 0 aborts. The finding's substance stands, the rate claim does not |

**Refuted by session S4's settle pass, 2026-09-23 (W4's imitative arm, before code).** Corrections to
`fingerprints_w4_octaves.md`, made against the code on `master` `e530b0c7b`. The spec is corrected in
place, one dated bracket per row; §4 W4's settled design states what is built instead.

| W4 spec claim | Verdict | Correction |
|---|---|---|
| **R1** (§2) `metre_beats` gains a keyword-only `beat_length`; `theory/metre.py` is at 80 | **REFUTED** | It would be a second copy: `theory.metre.beat_length` (`metre.py:40`) is the one beat authority since #0476. `metre_beats` imports it and deletes its own `_COMPOUND_GROUP`. It stays positional — positional callers exist (`rhythm_split.py:125`, `metre_seed_test.py:260-262`, `solo_line_line_test.py`). `metre.py` is 93 statements, grandfathered, untouched |
| **R2** (§6) a "refused denominator" test for `beat_length` | **REFUTED** | Nothing there refuses a metre, so there is nothing to test; dropped. 9/16 is a valid value there, but `check_piece` refuses denominator 16, so the checker never sees it |
| **R3** (§3.1) a new `motion_name` returning `similar` / `contrary` / `oblique` | **REFUTED** | It would duplicate T3's classifier, `analysis/harmony/beat_verticals._motion` (the same rule). The checker module becomes the ONE home and returns all four names including `held`; `_motion` delegates to it and `MOTIONS` moves with it (`analysis` already imports `checker`: no new layer edge) |
| **R4** (§3.1) `check_piece` is "grandfathered, 32" and adds one call | **REFUTED** | 32 was an old module count. The module is 34 and `check_piece` 30 — exactly the function cap, so a new statement is a hard stop. The call is folded into the existing parallels statement (`piece_checker.py:174`): zero growth |
| **R5** (§4.1) `_find_path` is one of "the two live DP loops" that price episodes; `metre` is threaded into it | **REFUTED** | In episodes both `solve_voice` callers are solos (`has_leader` False), so its pairwise block never runs there; in production it runs only for `canon/canon_bass.py:173` (canons closed by ruling) and `gait/gait_dev_span.py:162` (the dances' development bass). Not rewritten, no `metre` threaded; pricing it is deferred to the operator's word [2026-09-29: the development span had had no caller since D3 and was deleted at the N-voice parts core's K11; `canon_bass` is the one production caller] |
| **R6** (§4.1) the in-place rewrite `c += cfg.perfect_on_strong_cost + beat_octave_term(...)` over two onsets' degrees | **REFUTED** | It fails three ways. (a) Left inside `if bs == "strong"`, it fires only on `classify_beat` strong beats: the guard is folded into a conditional expression. (b) Degrees wrap every 7, so an octave leap reads as no motion and the spec's own oblique must-reject is never priced: motion is tested on pitch levels. (c) The pair DP state holds only the previous MERGED onset, so a passing note between the beats — the class-defining case — hides the previous beat: it is read through the DP's backpointers, in a sibling `solver_costs_beat.py` (`solver_costs_pairwise.py`'s headroom is 8) |
| **R7** (§4.1, §6) `solver_cost_equivalence_test.py` is extended to replicate the rewritten expressions | **REFUTED** | It replicates only `_find_path`'s melodic costs — nothing pairwise — so extending it covers nothing. Not extended; `beat_octave_term` gets unit tests on authored backpointer chains and behaviour tests on `solve_episode_pair` |
| **R8** (§4.2) the ranking counts `find_pair_beat_octaves(subject_notes, cs_notes, ...)` | **REFUTED** | The functions receive `SliceVoice` pairs; `subject_notes` / `cs_notes` do not exist. And on the duetto's @10/@12 reps the pair SEATED is the lifted countersubject (`exchange_cs_options` tries it first), not the pair ranked. The count is taken on the pair that will be seated, with the rep's beat phase applied |
| **R9** (§4.4) `TWO_VOICE_HARD_ERROR_KINDS` is "the certify GATE"; an oblique or contrary quarter-note falsifier fixture | **REFUTED as stated** | The certify gate is `PAIR_GATE_HARD_KINDS`. The spec never names `SUBJECT_CLASS_HARD_KINDS`, which gates `episode_exchange._judge` — a SEAT — and must stay untouched: seats price the class, never veto it. Only the oblique fixture is inexpressible (`pin_realised` holds a repeated pitch as a half note, over the default window's 1/4 cap): the contrary one is used |
| **R10** (§5) the per-piece share is `beat_octaves / (beats − open beats − 1)` | **REFUTED** | Not T3's denominator, so not comparable to the ceiling: the share is computed with T3's own `census` / `shares`. And T3 has no sinfonia ceiling — `data/mined/sinfonias/beat_verticals.yaml` measures 0 works (it counts two-actuator movements only) — so the sinfonia reads the inventions' envelope as a proxy declared under §5.1 item 8 |
| **R10** (§7, and §4 W4's Prediction) invention C/1000's strong-beat octave share (Bob's 34 of 64) falls | **REFUTED** | It will not fall materially: the kind prices CONSECUTIVE moving octaves, not a single strong-beat octave. The share is read, not predicted |
| **R10** (§4 W4's Goal; §5.1 item 13) the ruled kind answers "no bass doubling the treble's root on strong beats beyond Bach's own rate", and the homed bare beat-four octave | **NOT ADDRESSED** | The first lies outside the kind; the second probably does too — it is a single octave (P7 measures it). Reported to the operator; the kind is not extended without a ruling |

---

## 10 · Handoff — what this doc is, and the session plan with the two parallel campaigns

**What this doc is.** A campaign charter and a per-item brief: for each item the root with its
file and line, the mechanism, the corpus ground, the prediction's shape, the gate, the doc-drift
list, and (§9) what must not be re-proposed. **It is not a build spec, by design** — the build
specs are the Tier-4 files indexed by `docs/Tier4_Specs/algorithmic_fingerprints_specs.md` (written
2026-09-18, one per item; the index carries the build order, the common contract, the reserved
salts and the session protocol)
(`way_of_working.md`: analysis is the deliverable; code is a transcription of a settled design).
The implementing session for each item writes that item's design section into this doc — the
settled data shapes, the exact call sites, the predictions per matrix cell — *before* code, and
the operator reads it there. New modules are technique-named and inside M008's cap; a tool never
names a genre or a slice (M010: they are arguments read off the roster); a threshold or a
population is data under `data/`, never a python table (the `s/prelude-voices` branch's finding
`the-s0-tools-pre-registered-bands-and-shared-vocabulary-are-still-python`, its #0485 there — cite the
slug; master's #0485 is a mix finding and the integrator renumbers).

**What each session must settle before it writes code.**

| Session | Item | Settle first (into this doc) |
|---|---|---|
| S1 | Step 0 | **DONE** (`b5c6baace`, 2026-09-19). Seven tools under `tools/` (slice as an argument), eight shared modules under `src/analysis/` and `src/theory/`, their outputs committed under `data/mined/<slice>/` with provenance, and items 1–8 and 10 written into §3 with their populations and caveats. The pile / link / stretch definition is the subject-relative one; the entry population is `exact` by the hand-check, with `all` always written beside it. Items 9 and 11 stay with W7 and W5. Every number is PROVISIONAL until the corpus freeze, and §9 records the five claims the measurements refuted. [2026-09-22: re-mined on the 2026-09-21 corpus (#0523); item 9 answered by W7, item 11 measured and CLOSED (§5.1 item 11, §3.9); the freeze is granted and the numbers stay PROVISIONAL only until the last rebuild and the S1 re-run (§5.1 item 10).] |
| S2 | W1 + W2 | **BUILT, on `master` 2026-09-19** (`d757106fb`, S2b `68437bdce`); gate NOT met (§5.1 item 2). Settled first: the fixed-point conditioning of `walk_schedule` and the journey reconciliation (a design, new); the entry-cause law and its data shape; the exhibition ledger's shape on `DeviceSchedule`; the retirement list (the constant, the three clocks, the interleave) and what replaces each in the same commit; predictions per matrix cell derived from Step 0 item 7. |
| S3 | W3 | **IMITATIVE ARM BUILT 2026-09-23 and PARKED on `s/w3-seams`** (§4 W3 Outcome); unparked by §5.1 items 17-18, resumes there. [Was: **NOT BUILT**.] The imitative arm builds now, the prelude arm after S1.0 (§5.1 item 1). Settle first: the grade table per genre from Step 0 item 4; which proto carries the approach in duple metres under B3; the annotation labels; the misattribution fix. |
| S4 | W4 | **IMITATIVE ARM BUILT** 2026-09-23 (`s/w4-octaves`; settled first in §4 W4 "Settled design" and §9's S4 table, R1–R10; status and gate in §4 W4); the prelude arm after S1.0 (§5.1 item 1). [2026-09-25: the prelude arm is `docs/Tier4_Specs/metric_parallels.md` (C1 the checker kind `metric_parallels`, built; C2 the seat's tiered price, analysed and not built).] [Was: **NOT BUILT**.] Settle first: the predicate's signature (beat length per metre class); the bill per call site (10 note-list sites, 9 four-pitch sites left untouched per `fingerprints_w4_octaves.md` §1, the CP-SAT law); the cost term; the kind and tier entries; authored must-reject fixtures. |
| S5 | W7 | **PARTLY BUILT**: option 1 (`6093bbd7f`); the re-sweep runs NOW, after the certifier fix, and Bob ranks the demos (§5.1 items 3–5). Settle first: Step 0 item 9's gate numbers → the criteria decision; the rung declaration per frame; the length draw through `brief_resolver_subject_length`; the blind ranking of demos. |
| S6 | W6 | **§3, §3.3, §3.4 LANDED 2026-09-23** (`5a4b16bb2`, `cdd66453d`, `ac2dca4a3`: a same-key sequence panel steps per bar, its halves follow the model's roots, a same-key link closes on V; `fingerprints_w6_episodes.md` §3.1-§3.4); the link's texture is next. [2026-09-29: it goes with the key plan (§5.1 item 33); §3.6, the sequence unit, was DROPPED 2026-09-28.] [Was: **NOT BUILT** (two sub-parts absorbed, §4 W6).] Settle first, after W7: the source choice by device; the suspension-chain episode carrier's design; the follower-transform reading from Step 0 item 6. |
| — | W5, W8 | #0466's and #0411's own sessions, this doc as their brief. **W5 CLOSED** by #0521's direction ruling (`wontfix`, 2026-09-21), with residue (§4 W5); **W8 PARTLY BUILT**, #0411 open (§4 W8). |

**The two parallel campaigns, and where they touch this one.**

- **N-voice preludes** (`docs/Tier3_Design/prelude_voices.md`; S0's corpus half is on `master` via
  `759db5fcb` (2026-09-21), and S0's N=2 census half, then S1.0, are next — **no branch, worktree
  or session is on it** as of 2026-09-22, and `s/prelude-voices` no longer exists. S1.0 is a
  restatement predicted note-identical for every consumer, against P4 baselines the operator
  approved by ear on 2026-09-17). It rebuilds the prelude family's realizer
  (`realizer/spun_*`), its register seats (`register/skeleton`, `seat_window`, the ladder) and its
  plan data. **Touches W3's prelude arm** (the seam pass re-stamps the prelude's whole-bar proto, and
  any note change at a seam moves the referent S1.0 must hold), **W4** (the metric predicate's seats
  in `spun_*` and `gait_*` are the modules it is restructuring; and a predicate written after it is
  written once for N voice pairs), and **W5** (the same seats). **Rule: W3's and W4's PRELUDE arms
  start only after S1.0 is on `master`; their imitative arms build now (§5.1 item 1). W5 is closed
  (§4 W5).** W1, W2, W6, W7 and W8 do not touch its files.
- **Cello prelude** (`solo_line`; `cello_prelude.md` §8.9's stages, S4a on `master` at `c55fcb10`,
  and the R10 rules layer's own build order, `cello_prelude_rules_layer.md` §7, each name an S5:
  §8.9's is *the checker*, the rules layer's is *restore the pooled surface*). One voice, no
  pairs: no overlap with W1/W2/W4's seats/W6/W7. **Its corpus work is the shared surface**: the
  2026-09-17 `canonical.db` rebuild is the cello-suite split, which is what moved the movement ids
  and staled every mined slice (that branch's finding
  `staged-mined-slices-address-pre-cello-split-movement-ids`, its #0484, names it for the nvoice
  slices too), and #0474 (cello dance sections off the bar grid) may rebuild it again. **Rule: Step 0
  writes its tools now against the current DB, but its numbers are final — and the slices are
  regenerated for good — only once the corpus is declared frozen** (the split's open items resolved
  or the operator ruling the DB stable). [2026-09-22: the freeze was granted 2026-09-21 (#0405) and
  #0474 is `implemented`; the one rebuild still owed is §5.1 item 10.] §8.9's S5 (the checker)
  touches the checker: W4's kind is added after it lands, or in one session with it; of it, only
  #0491's repeat-run law (`004006ba3`) is on `master` (an ungated WIP salvage; its commit reads
  'NOT gated, do not merge'; #0491 open).

**Order, therefore.** Now, in parallel with both campaigns: Step 0's tools and provisional numbers;
W1 + W2 (imitative planner only); W7's sweeps and gate measurement (subject library only); W8 as
#0411's session. After S1.0 lands and the corpus is frozen: Step 0's final numbers, then W3, W4, W5.
W6 last. The external re-assessment of duetto G/1 runs after W4 and again after W7. [2026-09-22,
§5.1: W7's re-sweep running now is consistent with this (item 3) and goes FIRST, after the
certifier fix (items 5, 14); W3's and W4's imitative arms no longer wait for S1.0 (item 1); W5 is
closed; Step 0's final numbers follow the last rebuild (item 10). Neither re-assessment has run.]

**The build specs (2026-09-18).** Sessions are sequential (operator ruling); each item has a Tier-4
spec — `fingerprints_s0_measure.md`, `fingerprints_w1_form.md`, `fingerprints_w2_devices.md`,
`fingerprints_w3_seams.md`, `fingerprints_w4_octaves.md`, `fingerprints_w5_register.md`,
`fingerprints_w6_episodes.md`, `fingerprints_w7_subjects.md`, `fingerprints_w8_weave.md` — indexed
by `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`. W5–W8 open with the claims of THIS doc
their read-only extraction refuted or sharpened (the sweep has no `--frame`; the sinfonia's lead
order is round robin, not seed-varied; the duetto and sinfonia have no register plan at all; the
mined weave grammar has no reader; the two augment YAML entries' `scope` is inert; item 9 is not
measurable from any committed artefact); S0–W4 carry theirs in-line where the claim lives. Every
spec was then checked against the code by a refutation pass (one refuter and one skeptic per spec,
2026-09-18; 135 upheld findings folded in — among them: `interval_quality_cost` is on no live solver
path, the ledger's owner is `imitative.build_spans`, the promoted grammar's `D.imitate` blocks and
the dominant-prep gap needed a rule, the tonic-return reservation was short by a link, the ritornello
rows are exact matches, the dwell reach was never written to data). Those corrections govern over
the text above until a session writes the item's settled section here. The specs' predictions per
cell are the ones step 2 of the session protocol holds the build to.
