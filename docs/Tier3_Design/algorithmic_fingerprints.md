# Algorithmic fingerprints — the campaign

**Status: PLAN v2, 2026-09-18. Nothing built.** Seeded by the external 25/30 assessment of
`publish/001_Duetto_G_Major_Harpsichord` (its `assessment.md`), read against that piece's `.trace`,
`.note` and `.brief`, the live designs (`planner_authority.md` + `_rejected`, `bicinium_genre.md`,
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
| F3 | Arrivals are not experienced; one cadence per piece | 2 Tonal | one applied-dominant slot per seam, grading unbuilt (two sibling passes) | prelude, toccata_prelude, invention, duetto, sinfonia | prelude family, invention, duetto (sinfonia: #0411) | duetto (assessor); invention Dm/1000 `chord_not_stated` at 9, 18, 24, 27 (#0467); the prelude's "nothing lands" (Bob, #0404) |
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
interleave on 2026-08-24** (`bicinium_genre.md` §9.3). Its `lawcheck: L028` markers are self-authored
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
admits one (duetto bar 43). The duetto design's ordered build (`bicinium_genre.md` §2.2) was never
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
carrier's candidate ranking puts the band there is Step 0 item 11.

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

## 3 · Corpus facts in hand, and what Step 0 measures

**Caveat that governs everything below: the mined invention slice is stale.**
`data/mined/inventions/run.json` is stamped against the 2026-08-03 corpus; `canonical.db` was rebuilt
2026-09-17 and the movement ids moved (mined 1348 now denotes BWV 578, 1352 BWV 582, 1359 BWV 588;
BWV 772 is now id 1385), the tier2 listings cap at 12 entries, and even a stable id disagrees with
today's `tTheme` (id 13: 7 listed entries, 6 today). Nothing below is quoted from that slice as a
population; Step 0 regenerates it first and keys every measurement by `catalog_number`.

**In hand, with the population stated:**

- **Inter-entry gaps in the inventions are not one period, and they are not two modes either.**
  Over the 10 inventions with fewer than 25 detected entries (`tTheme`, `head-restatement`, exact
  0.85 and contour 0.5 rows; n = 127 gaps in bars by each movement's metre) the histogram is
  0–0.5: 15 · 0.5–1: 27 · 1–2: 26 · 2–3: 31 · 3–5: 17 · 5–8: 6 · ≥8: 5 — a plateau from 0.5 to 3
  bars with a right tail. Per piece: BWV 775 (3/8) 2.0, 23.0, 2.3, 15.7, 2.0; BWV 777 (3/8) 4.0,
  20.0, 18.0, 4.0; BWV 783 (12/8) 2.0, 2.0, 1.0, 5.0, 3.5, 1.0, 2.5; BWV 785 (4/4) 1.0, 2.9, 6.1,
  1.0, 2.9, 5.7, 7.3, then 1.0 ×4; BWV 782 (4/4) 4.8, 1.6, 2.0, 0.9, 0.3, 8.3, 2.5, 1.0; **BWV 773
  runs ~2 bars for 8 of 12 gaps** (2.0, 2.3, 2.0, 2.1, 0.3, 3.4, 2.3, 2.0, 2.1, 0.3, 3.4, 2.0). The
  other five (776, 778, 779, 780, 784) carry 32–125 contour rows each — head restatements inside
  running figuration, not entries. **So the D018 argument is "no fixed period shared by every
  seed", not "Bach never runs a period."**
- **Bach's sequence panels run 3–5 bars, with a 3-bar detector floor.** `grammars/inventions.yaml`
  `span_bars`: `D.sequence.down` 3 (21 runs, 3–5), `D.sequence.up` 3 (12 runs, 3–4), `D.modulate` 2
  (2–4), `D.pedal` 4, `D.solo` 1 (1–2); `D.trade` is the **ground** (median 20 bars, the residual,
  detected across ~95 % of each movement) and `D.imitate` a per-bar point. `detect_seq.SEQ_MIN_BARS
  = 3`, so a 2-bar sequence is undetectable; ~2.2 sequence panels per invention. What the grammar
  states is: one ground block with about two panels cut into it.
- **The Duetti** (today's `tTheme` = `head-restatement`, exact 0.85 / contour 0.5; `tCadence` =
  `degree-arrival`, 0.55–0.9, arrest and elided arms indistinguishable; `authored-heuristic` is the
  classification method, not these tables'). BWV 802 (Em, 3/4, 73 bars): 19 entry rows (17 subject
  at 0.85), **piles** at 18–21 and 46–49 (four entries one bar apart), residual spans between
  detected entries 0.6–10.6 bars, one cadence (final). BWV 803 (F, 2/4, 149 bars, the operator's
  target): 46 entry rows, **41 at contour confidence**, in four blocks (39–49, 54–66, 83–95, 98–108)
  each repeating the identical gap string 0.5 / 2.0 / 0.5 / 2.0 / 0.5 / 1.25 / 0.5 / 2.0 / 0.5 in
  both voices — a sequential, invertible passage read as entries; between blocks 5.3, 12, 21, 6.4,
  10.5 and 2.9 bars; 36 `degree-arrival` rows (14 PAC incl. a duplicated final, 11 IAC, 9 HC,
  2 deceptive), consecutive PACs 1–2 bars apart at 18→20 and 130→132, 12 of 35 within a bar of a
  detected entry — **a detector hypothesis, not "36 cadences"**. BWV 804 (G, 12/8, 39 bars): 38
  entry rows, 37 contour; 4 cadences (PAC G b3, HC Em b11, PAC Bm b20, final). BWV 805 (Am, 2/2,
  108 bars): 29 rows (27 contour); the gap pattern 8 / 0.5 / 10.6 / 4 / 0.9 / 2.1 / 2 recurs exactly
  (sectional); episode rows 2.6–9.4 bars; 11 cadences (9 IAC at 0.75, PAC G b65, final).
  **Shape, as a hypothesis for Step 0: entry piles at the peaks, long modulating episodes between,
  and stated interior arrivals in three of four.** The duetti's subject lengths are not in the corpus
  (`tTheme` heads read 0.4–2 bars); "four bars and more" is musicological until measured.
- **Preludes** (`prelude_interior_cadence.yaml`, 96 movements, 338 interior rows, the file's own
  header: a **lower bound**, 43 of 96 at zero, 26 % of rows from BWV 846/846a duplicated at every
  half-bar): IAC 50 %, HC 28 %, PAC 7.4 %, deceptive 4.4 %; median 1 per piece. The PAC is not
  dominant-specific (V: 8 of 71; I: 8 of 109). After #0326's elided arm the inventions carry 0–3
  interior rows each (17 over 15).
- **Bach's parallel rate under the note-to-note rule**: 16 `parallel_perfect` over the 14 barrable
  inventions (`checker_bach_calibration.md`). No beat-level rate exists yet.
- **Subject length**: `subject_length.yaml` bars {1: 4, 2: 2}, from the 6 of 15 inventions whose
  second voice enters after a solo opening.

**Step 0 — one measuring session, before any code. Every number keyed by `catalog_number`, in
bars by the movement's own metre, per piece (D018 wants the spread), exact and contour rows
reported apart, same-offset two-voice rows excluded, half-bar head restatements inside a sequence
excluded.**

1. **Regenerate `data/mined/inventions`** (and its `decorated/`, `tier2/`) on the 2026-09-17
   `canonical.db`; **mine the duetti slice** (`tools\analyse.cmd --genre duet --name duetti`, main
   checkout only — the DBs live there; four preferred movements); re-mine `sinfonias` as a full slice
   if the sinfonia is to name its own grammar. Promotion of any new grammar to
   `data/grammars/device_schedule/` is a separate act that needs the operator's ruling before a genre
   names it.
2. **Entry population and spacing**, inventions + duetti (+ sinfonias): define the population first
   (exact rows; contour rows only where a hand-check confirms them — BWV 779's 125 rows and BWV 803's
   blocks are the test cases), then the gap list per piece, and **define pile and stretch
   numerically before measuring** (proposed: pile = gap ≤ subject length; stretch = gap ≥ 2 ×
   subject length). Then **where the piles sit**: at which key-journey station (far point? tonic
   return?) and at which panel seam. No pile detector exists (`D.imitate` is a per-bar point); this
   item defines one.
3. **Strong-beat octaves in Bach**, from the regenerated `decorated/` files (inventions, preludes,
   duetti): share of beats where the two voices sound a perfect octave/unison, share of consecutive
   beats forming octave→octave with a passing note between, contrary octaves — with the beat unit
   per metre class (`theory.metre_beats`: the eighth in 3/8, the quarter in 4/4 and 3/4, the dotted
   quarter in 9/8 and 12/8) and **a per-piece distribution, not one mean**. W4's ceiling.
4. **Interior cadence vocabulary by station**, inventions + duetti, after cadence hygiene:
   deduplicate `tCadence` (187 duplicate movement/bar/type rows in the corpus; BWV 803's final stored
   twice; BWV 846 at every half-bar), exclude rows within a bar of a detected entry or inside a
   detected sequence, impose a minimum spacing, and separate the arrest and elided arms if the
   detector can be made to say which fired. W3's table.
5. **Sub-3-bar sequences**: measure 2-bar sequence panels directly (the detector floor hides them)
   before any claim about Bach's shortest episode.
6. **Episode material and follower transforms** in the duetti and inventions: head vs tail vs
   countersubject vs free; the rate of held-note / suspension textures; whether the follower's rhythm
   transform mirrors the leader's (the code keeps it mirrored "deliberately, operator ruling
   2026-09-15", `episode_planner_build._plan_one_episode`). W6's alphabet.
7. **How many panels a walk yields** on the promoted inventions grammar (member paths: one ground +
   1–4 panels), so W1's prediction is derived, not asserted.
8. **The duetti's subject lengths** (voice-B entry after voice-A, as `subject_length.yaml` measures;
   BWV 802 opens solo), before W7 leans on "four bars".
9. **The 2-bar frames' stretto failure**: of the complex 2-bar survivors, how many pass the self-stretto
   gate alone, the answer-stretto gate alone, and both — the double gate's cost, per frame (R6).
10. **Per-genre affect curves in use** and the band each puts above `STRETTO_DEV_TENSION` (R2), for
    the record only: W2 stops reading the curve for devices.
11. **The F♯1 cause** in duetto G/1 bars 5/17/41: which of `_compute_register`, `_assign_octaves` or
    the carrier ranking seats the bass band at the compass floor. Added to #0466 with the answer.

Every number goes into this doc with population and confidence (`planner_authority.md`'s
discipline). Nothing here learns a structure (rejected §4): rates and spans informing an authored
form.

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
**ground** block. **Inside the ground, entries are placed by causes, never by a drawn gap**: each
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
correction).

**Docs (same commit).** `planner_authority.md` §9; `planner_authority_specs.md` §16.2 (the D018
audit: the constant retired) and its L028 inventory; `planner_authority_measurements.md` §3's
entries for the period; `docs/Tier4_Specs/entry_planner.md` (the grid period, `INVERSION_DEV_PERIOD`);
`bicinium_genre.md` §2.2 and §9.3 (the interleave replaced); `episode_planner_skeleton.py` and
`episode_planner_build.py` docstrings; #0033; `todo.md`'s L028 item closed.

**Ruling.** (1) The imitative development takes the walk with fixed points; each genre's slice. (2)
The Device E odd/even interleave, ear-approved 2026-08-24, is replaced by the device-driven choice.

### W2 — The peak is a build: the full certified set, each combination once, in order  *(F2)*

**Goal.** "Why *here*?" answered: for every imitative genre, every certified device × certified
offset is exhibited once along a rising build, the tightest as the far-point pile, then a release,
then the return — the standing 2026-08-23 ruling ("every certified combination … each offset") kept,
and the same combination never repeated.

**Mechanism.** An **exhibition ledger** on the plan (the `DeviceSchedule` carrier the duetto threads;
the invention and sinfonia get the same carrier with their own certified sets): the combinations in
build order (`bicinium_genre.md` §2.2 rows 5–8 for the duetto; prime → inversion → stretto pile →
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

**Docs.** `bicinium_genre.md` §2.1/§2.2 (the "each offset once" reading recorded), §8/§9;
`entry_planner_treatment` docstring; `axes.md` §4 (the arc realised as a build — the #0207 lineage).

**Ruling.** Record only: the full certified set, each combination once (consistent with 2026-08-23
and 2026-08-24). No overturn asked.

### W3 — Arrivals that land  *(F3)*

**Goal.** The listener experiences each key arrival, and a long continuous piece gets interior
punctuation — within D017 (light, elided, no strength-5 tells, no stamp).

**Mechanism.**
- **(a) Build the pinned grading** (`interior_cadence_confirmation.md` §5, unbuilt since its ear gate
  was skipped 2026-09-15) for every genre with `pivot_seams` — prelude family, invention, duetto,
  sinfonia (in the plan; W8 for its sound): the dominant arrival earns a two-slot approach (`V/V →
  V`) or an IAC-class confirmation; the far point's approach a half cadence (strength 2, the figure
  spinning through); a non-final seam may draw a deceptive resolution at the mined rate. For the
  prelude family the graded re-stamp acts on the **whole-bar** proto before the B3 clock splits it;
  the plan says which half carries the approach in duple metres. Drawn per genre from its slice's
  cleaned cadence table (Step 0 item 4); the prelude keeps its own table as the type-mix shape. Still
  a harmonic-grid inflection — no stamp, `plan_cadences` stays zeroed.
- **(b) Withdrawn.** The v1 rule "an arrival entry plants the root in the bass" contradicts the
  2026-08-07 ruling (`piece_checker_harmony`: hard at structural points only, an interior inversion
  legal, the root planted by the *confirming* cadence — 2 of 26 modulations plant it at the first
  sonority) and the planning order (the grid is planned after entries). The arrival is rooted by
  (a)'s confirmation; the `chord_not_stated` warnings at arrival bars are #0467's tie-break, its own
  finding.
- **(c) Later, ear-gated:** `draw_chord_quality: true` for the imitative genres once #0404 regrains
  the table. Not before #0404.

**Corpus ground.** §3: the duetti's cadence rows as a hypothesis, the prelude table's type mix, the
inventions' 0–3 interior rows after #0326; Step 0 item 4.

**Prediction.** Duetto G/1: the seam into D carries a two-slot preparation; the Bm approach a half
cadence; the annotation reads `Mod D (V/V→V)` (or the IAC label). Prelude C/1000: its seams graded,
notes changing only there. Invention Dm/1000: the four arrival bars unchanged by (a) unless the seam
grade moves them (they are #0467's).

**Gate.** §6 matrix; Bob asked only "where does the music arrive somewhere?"; Chaz checks the grid
slots against the drawn grade; then **the operator's ear**, as §8 of that doc requires.

**Docs.** `interior_cadence_confirmation.md` status header and §4.4/§8 (grading built, ear gate
re-opened); **fix the in-repo misattribution** "the one sanctioned interior arrival, `axes.md` §7"
in `bicinium_genre.md` and `interior_cadence_confirmation.md` (§7 says only "subtle, never a heavy
halt"); `cadence_redesign.md` §6.3/§7.6 and `harmonic_journey_spine.md` §2.2 cross-links; genre YAML
comments.

**Ruling.** None: the grading is pinned; the ear decides. (If a PAC-class interior confirmation at
the dominant is wanted — the mined 7 % — that is his call at the audition.)

### W4 — Beat-level octaves get one predicate, a tier, and their own wiring  *(F4)*

**Goal.** No octave→octave on consecutive beats with a passing note between, no contrary octaves,
no bass doubling the treble's root on strong beats beyond Bach's own rate — in every genre.

**Mechanism.** ONE new predicate beside `is_parallel_perfect_pair` — the **metric arm**: two
verticals a beat apart (the metre's beat, `theory.metre_beats`, per metre class) both a perfect
octave/unison class, similar or contrary motion, intervening notes allowed. The note-to-note D013
rule is untouched. **The wiring bill, stated:** `find_pair_parallels` gains the beat length and its
10 callers pass it; the 10 four-pitch callers (the episode renderer's seams and the joint solve's
boundary among them — the very seats R4 blames) get a beat-aware sibling or their own gate; the
counterpoint solver gets a CP-SAT law beside `add_parallel_perfect`; the weaver's gate is W8's. **At
the seats the class is PRICED, not hard**: `solver_costs_pairwise.perfect_on_strong_cost` is extended
to the consecutive-beat class and ranked above a hidden octave; a hard veto at zero would contradict
the ceiling and, under L030, refuse seeds Bach would have written. The checker reports a new kind
(`beat_octaves`) at **warning** tier; adding a kind changes the ruled tier list (#0396: "the checker
tiers win"; `constants_piece.py`: "promote only on an operator ruling"), so it is a ruling, and
`checker_bach_calibration.md` §5 — which proposed an ERROR above Bach's per-movement ceiling — is
reconciled or superseded in the same commit. Must-reject fixtures are **authored** bars (E008), not
extracts of composed output.

**What the goal needs that this does not address.** The woven sinfonia's own gate (W8).

**Corpus ground.** Step 0 item 3 (per-piece ceiling by metre class; none exists yet);
`checker_bach_calibration.md`'s method.

**Prediction.** Duetto G/1 bars 23, 26, 28, 32 re-seat with a third or sixth on the second beat;
invention C/1000's strong-beat octave share falls inside Bach's per-piece distribution; the matrix's
error-clean count does not fall (priced, not vetoed); a rep with no clean candidate is refused only
where a hard kind already refuses it.

**Gate.** §6 matrix: the new warning count per piece against the ceiling distribution; Bob on the
episode bars. No A/B (a correction with corpus ground).

**Docs.** `laws.md` D012 / D013 / E010 (the kind, the tier); `constants_piece.py` `PIECE_WARNING_KINDS`;
`checker_bach_calibration.md` §5; #0396's resolution note; `piece_checker_parallels.py`.

**Ruling.** The new kind's tier (warning) and that the seats price it rather than veto it.

### W5 — Register continuity across spans  *(F5; the register-authority drain, own sessions)*

**Goal.** The hands keep a plan across entry/episode seams; no span seats its register alone.

**Mechanism.** The register authority's plan-side ledger (`register_authority.md` §4.2) hands each
span its target; `_assign_octaves` (the general seat), the entry `octaves`, the carriers'
`rank_seated`, and the duetto's `seated_at_interval` choose the clean octave **nearest the ledger's
target** — from the plan, never from realised predecessor notes (the refused realized-feedback route,
rejected §8). #0466 holds the design question (Bach's inter-hand spacing across seams: measure
first), #0481 the compass hold, #0407/#0417 the close. Duetto G/1 goes onto #0466 as a repro with
Step 0 item 11's answer.

**Ruling.** None here; #0466 is queued and that campaign doc governs.

### W6 — The episode alphabet, and one episode that breathes  *(F7; after W7)*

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

**Docs.** `episode/_readme.md`; `bicinium_genre.md` §9; #0381 (its scope is `RootPin`, say so).

**Ruling.** Whether the suspension-chain episode is wanted (ear).

### W7 — The subject frame  *(F6; ruling first)*

**Goal.** A subject with a fingerprint for every imitative genre: the length drawn from the genre's
corpus twin (the invention draws 1 or 2 at Bach's 4:2; the duetto and sinfonia are fixed at 1), and a
2-bar row that certifies the devices the genre exhibits.

**The fact (R6).** Every 2-bar frame holds 0 prizes because the composed product rarely strettos
under the double gate (self AND answer stretto at ≤ half the span: 3, 3 and 2 survivors); the
certifier's offset grid is not the cause. The joint product that did stretto was retired by the
operator's blind ranking (2026-09-15) and is not re-proposed.

**Options, for the ruling:**
1. **Deeper complex sweeps of the 2-bar frames and a measured look at the double gate** (Step 0
   item 9: how many survivors pass each gate alone). If the answer-stretto gate is what starves the
   2-bar frames, relaxing it is a certifier-criteria ruling, made on the numbers.
2. **A genre-declared rung per frame** — `duetto.yaml` names the rung it draws at 2 bars (`rich`,
   `tour_de_force` or `grail`), throwing at source when the frame has none (L021); the exhibition
   then shows what the row certifies (the attestation already owes schedule ∩ certification, #0370).
   A declaration, never a runtime step-down.
3. **Stay at 1 bar.**
Recommendation: 1 then 2, and every imitative genre draws its subject length from its slice through
`brief_resolver_subject_length` (L029 registry field), as the invention does.

**Gate.** Subjects are ear-chosen: the operator's blind ranking of prize demos
(`sg_engaging_subjects_solution.md`).

**Docs.** `bicinium_genre.md` §2.3 is already stale (it says the 2-bar frame carries 16 grails and
the duetto draws `prize_C_65_00`); `subjects/_readme.md`; `counterpoint_solver_legal_set.md` (the live
subject authority); `duetto.yaml`.

**Ruling.** Which option; the rung per frame.

### W8 — The weave sounds the plan  *(the sinfonia's arm; #0411)*

W1–W3 reach the sinfonia's plan; #0411 records that the weave transports the triple diatonically and
the planned journey never sounds, and the weaver gates only at hard kinds, so W3's pivots and W4's
class do not reach its sound. This is #0411's own campaign (READY, high, in the queue): the woven
body must realise the planned grid and seams, and its gate must read the new kind. Not designed
here; named so the matrix's sinfonia cells are honest.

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
6. **W3(c)** — chord-quality draw for the imitative genres after #0404 (ear; later).
W2 asks for no ruling (the full certified set once each is consistent with 2026-08-23/24 and is
recorded). W3 asks for none (the grading is pinned; the ear decides). The 2026-09-18 direction is
logged so it can be cited.

Granted as recommended: W1 both parts (the walk with fixed points; the Device E interleave replaced
by the device-driven choice); W4 warning tier, priced at the seats; W6 yes, last, after the ear has
heard W1/W2; W7 option 1 then option 2 as the standing rule, with every imitative genre drawing its
subject length from its slice; Step 0 grammars promoted only after the operator has seen the
mine's numbers; W3(c) after #0404, by ear.

---

## 6 · Gates, the genre matrix, and the re-assessment

- **Every item**: analysis in this doc first, prediction on paper, one confirming compose per matrix
  cell, then the five-seed distribution test. A surprise is a full stop; a second recompose on one
  change is a full stop (`way_of_working.md`).
- **The matrix** (the shape #0481's 200-piece sweep used): invention 1-bar and 2-bar, duetto,
  sinfonia, prelude, toccata_prelude; keys C, G, Am, Dm; seeds 1000–1004. Reported per item:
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
- **No interior stamp.** `plan_cadences` stays zeroed; every confirmation is a grid inflection the
  running figure carries (D017).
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
  results. `bicinium_genre.md` stays the duetto's genre design; `interior_cadence_confirmation.md`
  takes W3; `register_authority.md` takes W5; #0411 takes W8.
- Sessions: Step 0 (1–2, main checkout for the mines) → W1 + W2 (1–2, one worktree, they share the
  walk) → W3 (1) → W4 (1, may run beside W3) → W7 (the sweep any time; the draw rule after the ruling)
  → W6 (1–2). W5 is #0466's own drain; W8 is #0411's. Each session ends at a clean state — tests
  green, pipeline read, outstanding list empty — then asks to commit.
- Findings kept current in the session that touches them (`way_of_working.md`): #0466 (duetto repro
  + Step 0 item 11), #0467 (W3's pointer), #0381 (its scope is `RootPin`), #0411 (W8), #0481 / #0407 /
  #0417 (W5), #0346's anchor note (superseded by "read fresh"). New findings only for work that
  deserves its own session.

---

## 9 · The adversarial pass, 2026-09-18 — refuted and corrected, so it is not re-proposed

| v1 claim | Verdict | Correction in v2 |
|---|---|---|
| A metric arm on `find_pair_parallels` reaches every seat "with no new wiring" | REFUTED | 10 + 10 call sites, no metre parameter, a CP-SAT re-encoding, a separate weave gate — the bill is in W4; the class is priced at seats, not hard |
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
| "Fix the certifier's offset grid" (W7 option 1) | REFUTED | the grid scales with the subject; the zero is the composed product under the double gate |
| Skeleton sources are two; the tail is new | REFUTED | four zones exist; the tail is unviable on 1-bar subjects, so W6 follows W7 |
| `spun_suspension` is "built and unwired" (#0381) | REFUTED | it is a live prelude carrier; #0381 is `RootPin`; an episode carrier is new work |
| "The one sanctioned interior arrival, `axes.md` §7" | REFUTED | an in-repo misattribution; fixed under W3 |
| "Dances ruled too simplistic to judge" as a standing ruling | REFUTED | a remark about a one-note A/B; the exclusion is the plan's own scoping |
| "No A/B for corrective changes" as a repo ruling | WEAKENED | memory-recorded (2026-09-16), scoped to corrections; form and texture items owe the ear before merge |
| "V earns the occasional PAC" (preludes) | WEAKENED | I earns the same 8; dropped |
| Sinfonia "reached" by F3/F4/F7 | WEAKENED | in the plan, not in sound; W8 named |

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
| S1 | Step 0 | the measurement tools under `tools/` (genre and slice as arguments), their outputs committed under `data/mined/<slice>/` with provenance, the eleven numbers into §3 with population and confidence; the pile/stretch definition; the entry population definition. Stops: a detector artefact is recorded, never tuned; a number outside its stated band is re-measured or re-read. |
| S2 | W1 + W2 | the fixed-point conditioning of `walk_schedule` and the journey reconciliation (a design, new); the entry-cause law and its data shape; the exhibition ledger's shape on `DeviceSchedule`; the retirement list (the constant, the three clocks, the interleave) and what replaces each in the same commit; predictions per matrix cell derived from Step 0 item 7. |
| S3 | W3 | the grade table per genre from Step 0 item 4; which proto carries the approach in duple metres under B3; the annotation labels; the misattribution fix. |
| S4 | W4 | the predicate's signature (beat length per metre class); the bill per call site (10 note-list sites, 10 four-pitch sites, the CP-SAT law); the cost term; the kind and tier entries; authored must-reject fixtures. |
| S5 | W7 | Step 0 item 9's gate numbers → the criteria decision; the rung declaration per frame; the length draw through `brief_resolver_subject_length`; the blind ranking of demos. |
| S6 | W6 | after W7: the source choice by device; the suspension-chain episode carrier's design; the follower-transform reading from Step 0 item 6. |
| — | W5, W8 | #0466's and #0411's own sessions, this doc as their brief. |

**The two parallel campaigns, and where they touch this one.**

- **N-voice preludes** (`s/prelude-voices`, `docs/Tier3_Design/prelude_voices.md`; S0's N=2 census in
  progress, then S1.0, a restatement predicted note-identical for every consumer, against P4
  baselines the operator approved by ear on 2026-09-17). It rebuilds the prelude family's realizer
  (`realizer/spun_*`), its register seats (`register/skeleton`, `seat_window`, the ladder) and its
  plan data. **Touches W3's prelude arm** (the seam pass re-stamps the prelude's whole-bar proto, and
  any note change at a seam moves the referent S1.0 must hold), **W4** (the metric predicate's seats
  in `spun_*` and `gait_*` are the modules it is restructuring; and a predicate written after it is
  written once for N voice pairs), and **W5** (the same seats). **Rule: W3's prelude arm, W4 and W5
  start only after S1.0 is on `master`.** W1, W2, W6, W7 and W8 do not touch its files.
- **Cello prelude** (`solo_line`; S4a on `master` at `c55fcb10`; S4b block/apex, S4c sevenths,
  S3c, S5 and S6 owed). One voice, no pairs: no overlap with W1/W2/W4's seats/W6/W7. **Its corpus
  work is the shared surface**: the 2026-09-17 `canonical.db` rebuild is the cello-suite split, which
  is what moved the movement ids and staled every mined slice (that branch's finding
  `staged-mined-slices-address-pre-cello-split-movement-ids`, its #0484, names it for the nvoice
  slices too), and #0474 (cello dance sections off the bar grid) may rebuild it again. **Rule: Step 0
  writes its tools now against the current DB, but its numbers are final — and the slices are
  regenerated for good — only once the corpus is declared frozen** (the split's open items resolved
  or the operator ruling the DB stable). S5 touches the checker: W4's kind is added after S5 lands, or
  in one session with it.

**Order, therefore.** Now, in parallel with both campaigns: Step 0's tools and provisional numbers;
W1 + W2 (imitative planner only); W7's sweeps and gate measurement (subject library only); W8 as
#0411's session. After S1.0 lands and the corpus is frozen: Step 0's final numbers, then W3, W4, W5.
W6 last. The external re-assessment of duetto G/1 runs after W4 and again after W7.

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
