# Plan-fidelity checks for the woven genres (organ_trio, trio_sonata, sinfonia, fugue4): final spec

> Status (2026-12-07). Sections Verdict to 15 are the spec as written on 2026-10-05, BEFORE the build: their "today"
> is that date. Stage F and his rulings were built (S16-S38): the record and vocabulary
> (`src/common/domain_realisation.py`, `src/common/domain_deviation.py`), the checks (`src/checker/woven_*_fidelity.py`,
> `cadence_spec_fidelity.py`, `subject_statement_scan.py`, `src/weave/weave_fidelity_{spelling,register}.py`), the
> plan contract (`src/planner/woven_plan_contract.py`, `woven_plan_fields.py`, `plan_pair_agreement.py`) and the
> final-surface attestation (`src/driver_woven_attest.py`). Each deviation's status is the one in
> `DEVIATION_STATUS` (`src/common/domain_deviation.py`), which the S3 table restates. The FRAGEN pass (S8.5) was
> abandoned (design_fortspinnung.md S8.7, S8.10), so the F-family, C4, L1, L3 and Tier D's "with S8.5" checks were
> never built; the woven episodes are filled by the walking-bass construction (design_fortspinnung.md S8.14). The
> substitute walk, the node budget and the parallel walk of S22, S27, S28 and S33 were replaced by plan_execute phase 2
> (`docs/Tier3_Design/plan_execute.md`): the woven piece takes the first subject that plans and is certified
> (`driver_weave.plannable`), and a weave, a walked episode or an R16 home drift that cannot complete ASSERTS
> (`src/driver_weave.py`, `src/weave/weave_realise.py`). Genre names are those of their day: `fugue4` is now
> `fugue`, the `organ_trio` genre is now `trio` (`organ_trio` stays the formation's name).

## Verdict

Nothing today confirms that a woven piece sounds its plan. The checks cannot come first, for two reasons:

- The weave records only DEPLOYED strettos, so today's silent drops cannot be told apart from lawful differences.
- The obvious identity source, `Note.degree` and `Note.local_key`, is a label minted beside the pitch. It never reaches the .note or the .mid.

The work has four parts, in this order:

1. **A realisation record whose deviations come from a CLOSED vocabulary.** Every member maps to exactly one of:
   - **lawful**, with the ruling cited by date and file;
   - **unlawful**, refused at source;
   - **pending R<n>**.

   There is no free-text reason.
2. **Identity read from PITCH.** Pure fidelity predicates read final `Note`s, the played pair, the plan and the record. The expected values come from sources independent of the producer.
3. **Compose-time calls.**
   - An unrecorded or unlawful difference ASSERTS.
   - A pending one is traced as a BREACH.
   - Its test is a strict xfail that asserts the PLANNED fact, never a passing trace line.
4. **Tests.**
   - Tiers A (unit), B (weave) and C (plan) land now.
   - Tier D (compose) lands with S8.5, as that change's confirming compose.

What the checks prove: every planned fact either sounds, or its difference is a table member whose lawfulness he has ruled.

What lands when:

- **Buildable now:** 53 checks.
- **With the S8.5 build:** 25 checks.
- **End to end:** no confirmation exists until S8.5 composes. Every measured woven compose on this tree refuses after 256 substitutions, at 2.5-7.3 min each. Until then the confidence comes from Tiers A-C only.

## 1. What verifies plan against sound today (woven path)

**Disabled or skipped**

- `checker.entry_attest` returns `[]` for woven pieces (`entry_attest.py:195`). Its reason (#0501, merged attacks) is stale.
- The final gate passes `harmonic_grid=None, check_span_boundary=not woven` (`driver_pipeline.py:307-308`). So `unwarranted_chromatic`, `cross_relation`, `chord_not_stated`, `unrooted_arrival` and `span_boundary` never run on a woven piece. The weave's gates pass no grid either (`weave_gate.py:59`).

**What the record holds**

- The only record is `WovenBody.strettos` (`weave_deployed.py`). `weaver_search_steps.recorded` (lines 50-76) returns every non-stretto coordinate unchanged, so a substituted device, a substituted level or a re-chosen delay leaves nothing behind.
- `sounded_strettos` asserts record → plan, never record → notes.
- `WovenBody.fragen` is a tuple of trace strings, and FRAGEN's `([], "")` empty return leaves no line at all.

**Where identity is lost**

- `to_notes` drops role and prov.
- `Note.degree` and `Note.local_key` are labels. The .note columns are `offset,midi,duration,track,bar,beat,pitch`, and the .mid carries pitch only.

**Unrecorded edits**

- `weave_presence.silenced` cuts or drops every non-`S` note in a rest window, with no record.
- `weave_fragen_pass._cut` shortens every non-`S` note into an episode start (`:29-31`). `Sinv` is not `S`, so it is cut too.

**Wiring and coverage**

- `driver.py:400-402` passes `pair`, not `played`, to `_gate_and_score`.
- Two WARNINGS read the plan on the final notes: `unmarked_handoff` and `part_never_leads`.
- Everything else is unit-level or a log line: the role census, `WovenBody.marches`, `_warn_perforations`.

**No single spelling predicate exists to reuse.** The spelling exceptions live inline:

- `spell_line` pass 1 (the descent rule);
- the `_sounds_natural` cross-voice fixpoint;
- `_revert_augmented_seconds`.

`weave_alteration.sounded` runs them once per drawn BLOCK, so whether a natural is lawful depends on that block's other voices.

## 2. Principles (binding on every check)

1. **One check per planned fact.** A check is a rule over (plan, played pair, final `Note`s, record).
   - The EXPECTED value comes from an independent source: the plan, the played pair (`result.pair`), the grid (`slot_at`), the CadenceSpec read by theory primitives, a hand table, or the idiom yaml.
   - Where the only source is the producer's own function, the check is labelled a SURVIVAL check (C1, C3, H2's re-run). A separate CONTENT check covers the same fact from the spec: C5, H2's slot rule, F5a.
   - The record supplies only (a) the engine's own free choices (seat, axis, orbit) and (b) deviation members.
2. **Identity comes from pitch.** No check accepts a note on its labels alone (E0). Section 5 gives the matcher.
3. **Every difference falls into one of four cases:**
   - **Unrecorded:** a BREACH. The compose asserts.
   - **A lawful member:** traced as `L2w`. The check passes.
   - **A pending member:** traced `L2a Fidelity BREACH <member> pending R<n>: ...`. The compose goes on; the tests that assert the planned fact are `xfail(strict=True, reason="R<n>")`. When the deviation goes, the XPASS is loud and the member is flipped in that commit.
   - **An unlawful member:** the weave or the planner refuses at source (`None`, then subject substitution). If one ever reaches attest, it asserts.
4. **The record must be true of the sound.** Every check verifies the record against the notes, so a lying record fails. Example: `kept 13/13` over a follower that sounds 8 notes.
5. **E008.** Expected values are recomputed inside the same run. There are no stored surfaces, traces or seeds. Admit-fixtures are hand-laid from a pair's degrees and durations by a test-local pitch map, never by the engine.
6. **Final surface.** Checks read the notes after the rest pass, demud, the FRAGEN cut, the cadence stage and `apply_breaths`. The body survives as `WovenRecord.body`, used for joins and for S5.
7. **Gate only (E009).** Tests run targeted, never the full suite.

## 3. The deviation vocabulary and the lawful set (check K2)

`common/domain_deviation.py` (NEW, ~40 statements) holds `class Deviation(StrEnum)` and `DEVIATION_STATUS: dict[Deviation, Status]`. A `Status` is one of:

- `Lawful(citation)`: the citation must name a date and a path.
- `Unlawful(refused_by)`: names the producer function that refuses.
- `Pending(ruling)`: names an R-number in section 11.

Every record row asserts `isinstance(reason, Deviation)` at construction.

| Member | Status | Citation / refusal / ruling |
|---|---|---|
| TONAL_HEAD_REAL | lawful | operator 2026-09-22, `docs/Tier3_Design/weaver_design/weaver_algorithm.md` §2.5.1 (shelved tonal head) |
| PERFORATION (line-level) | lawful | operator 2026-08-31, `src/weave/weave_realise.py` `_warn_perforations` |
| LIFT (non-thematic, < E2, in compass) | lawful | operator 2026-08-31 (B1→B2), `src/weave/weaver.py` `_demud` |
| SILENCE_CUT / SILENCE_DROP of non-full-subject material in a planned presence rest | lawful | the plan's own later fact: `nvoice_parts.md` S4.7 (T1d.2e) |
| RAISE_SUPPRESSED (one note) | lawful | OD-3 "suppress" (v1_3_plan item 4; `grid_harmony_spelling.spell_lines`) |
| CLIP (rest pass) on CS/dwell/march/free | lawful, R21 to confirm | design nvoice_weave_realizer Step 4 (`weave_rest_pass` docstring); sounds in organ_trio seed 3, published on his ear 2026-10-02 (log `cf6761a15`) |
| ENTRY_BREATH (head/tail) on a companion | lawful, R21 | `weaver_key.entry_breaths`, weaver_algorithm.md §7; same publication |
| DISPLACEMENT (dovetail) | lawful, R21 | the `weaver_station` Displacement table; same publication |
| TONAL_ANSWER_FICTA (one note, ±1) | **unlawful** since 2026-10-10 (was lawful, R21) | removed: a level is feasible only clean as written (toccata_implement.md S4gg); nothing produces it |
| PACE (companion/dwell/walk on a paced part) | lawful, R21 | `weave_complex.pace_for` (O.1b); same publication |
| BREATH_SHORT | lawful, R21 | `playability/breath.py` (wind breath unit) |
| DEVICE_SUBSTITUTED | **unlawful** (R1 CONFLICT put to him) | L021; operator 2026-08-24 (`duetto_genre.md` §4.1: the treatment fallback is retired for every entry); operator 2026-10-02 (`duetto_genre.md` top: N=3/4 display genres owe every certified device, "a requirement, not an option"); `weave_fragen_pass` docstring 2026-10-05 "fallbacks are illegal". Contrary records of that date: `weaver_station.py:10` and `data/genres/fugue4.yaml:45` (the genre file is now `data/genres/fugue.yaml`). Ruled R1 and built (S22): refused by `weaver_station.entry_candidates` (no statement substitute at a device station). |
| LEVEL_SUBSTITUTED | **unlawful** (R4 CONFLICT) | L021. Contrary: `weaver_station._SUBSTITUTE_DELTAS` / `_levels`. Refused by `_levels` yielding `want` only. |
| CLIP on S / stamp / FRAGEN (CLIP_THEMATIC) | unlawful | `weave_rest_pass` docstring ("never clipped"); refused by the rest pass's role filter, `weave_rest_pass._division_keys` (S17) |
| FREE_REST (fugue4's free part resting a half bar) | lawful, R21 | fugue4 W-1 2026-10-02, `src/weave/weave_free.py` (S17) |
| FRAGEN_CUT on a full subject or a stamp | unlawful | refused by `_cut` reading `is_full_subject` and `STAMP_ROLE` (the FRAGEN pass never landed: no producer) |
| EPISODE_EMPTY | unlawful | S8.5.9; "fallbacks are illegal" (2026-10-05). Refused by `fragen_pass` asserting on an empty geometry (never landed; a walked episode with no filling asserts in `weave_realise`) |
| DELAY_RECHOSEN | unlawful | his R2, built S25: `weaver_station_stretto.planned_stretto_candidates` |
| HEAD_STRETTO (kept k/N) | unlawful | his R3, built S25: `weaver_station_stretto.planned_stretto_candidates` |
| START_OFFSET_IGNORED | unlawful | his R5, built S26: `entry_planner_spans._append_development_entries` |
| ABOVE_APEX_HOME | lawful | his R6, S11 |
| SUPPORT_REST | pending | R7 |
| THIRDLESS_I | unlawful | his R7, built S18: `weave_stamp.stamp_candidates` |
| LIFT_THEMATIC | unlawful | his R8, built S18: `weaver._demud` |
| BREATH_DELETE (any planned material) | unlawful | his R9, built S19: `breath._breath_at` |
| PLAN_PAIR_RESIDUE(field) | unlawful | his R17 (S19.1): `driver_weave.plannable` (every subject planned on its own) |
| UNREAD_EPISODE_PAIR | pending | R18 |
| STRETTO_PARTS_FIXED | unlawful | his R19, built S25: `weaver_station_stretto.planned_stretto_candidates` |
| FRAGEN_CUT on CS/dwell | pending | R20 |
| INVERSION_UNCERTIFIED | lawful | his R22, S11 |
| HOME_MEDIAN_OUTSIDE (a drawn part's body median outside its home window) | unlawful | his R16, built S27: `weave_realise.realise_notes` (`weave_home_median`) |
| SLOT_RAISE_DROPPED (every raise but a minor dominant's leading tone) | pending | R15 (was R23; S23) |
| LEADING_TONE_DROPPED (a minor D slot's leading tone, S23) | unlawful | his R23; refused at the weave's window gate |
| HALF_BAR_FLOOR, ROOT_PIN_SUPERSEDED (S8.5) | pending | R13, R14 |

**K2** asserts the following:

- `set(Deviation) == set(DEVIATION_STATUS)`.
- Every lawful citation carries a date and an existing path.
- Every pending R-number is in section 11.
- Tier D prints the count of each pending member per genre.

## 4. The realisation record (`common/domain_realisation.py`, NEW, ~60 statements)

- **`Owner`** is one of `EntryOwner(bar)`, `EpisodeOwner(index)`, `StampOwner(bar)`, `FreeOwner(bar)`, `MarchOwner(chunk)`.
  - It is minted where prov is minted today (`weaver_station` `prov=f"e.b{bar}"`, `weave_place`, `weave_stamp`, FRAGEN).
  - It is carried as a new structured field on `Placed`. The prov string stays for the trace only; no check parses it.
- **`BodyNote(voice, onset, pitch, duration, role, owner, line)`.** `WovenRecord.body` is the rest-passed Placed surface in this form. Final-surface checks join `Note`s to it by (voice, onset).
- **`NoteEdit(voice, onset, kind, before, after)`.** `kind` is one of LIFT, CLIP, SILENCE_CUT, SILENCE_DROP, FRAGEN_CUT, BREATH_SHORT, BREATH_DELETE, TONAL_ANSWER_FICTA, DISPLACEMENT.
  - It is written by `_demud` (returns its lifts), `grammar_rest_pass` (returns its clips), `silenced` (returns its cuts and drops) and `_cut`.
  - BREATH edits are DERIVED in `attest_woven` as a pure diff of the pre- and post-`apply_breaths` lists, keyed by (voice, onset). Breaths never move an onset. `apply_breaths` and its 8 test call sites are untouched.
- **`LineRealisation(part, line ∈ {S, CS1, CS2, FREE, DWELL}, orbit, breath, displacement, paced, silenced)`.** One per part per entry.
- **`EntryRealisation(bar, planned_treatment, kind, lead, follower|None, level, want, axis|None, delay|None, kept, lines, deviations)`.**
  - One per PLANNED entry, exposition included. `kind` is what SOUNDED.
  - It is written in `weaver_search_steps.recorded`, which now receives `heard` (the accepted block) and `want` (`level_for_key` at the station) from `_try`. It builds a row only for `exp`, `stmt`, `inv` and `StrettoCoord` coordinates.
  - The deviations are only the measured deltas: kind ≠ planned, level ≠ want, delay ≠ planned, kept < N, the tonal head realised real.
  - It replaces `DeployedStretto`. `sounded_strettos` and the mix read it. `weaver_station` (76 statements) does not grow.
- **`StampRealisation(bar, seat per part, support notes, support rests)`.** One per interior cadence. A support rest is recorded here as (bar, part) with SUPPORT_REST, not as a NoteEdit.
- **`EpisodeRealisation(index, start, end, key, held, sounded, deviations)`.**
  - Now it holds at least this. `held` lists the notes held over the episode start (`Geometry.held`).
  - S8.5 extends it into the full FragenEpisode record: figures, roles, rests, seats, models, connectors, memory decision, cuts.
  - `WovenBody.fragen` goes. The trace line is rendered from the record (L017).
  - `WovenBody.marches` is kept only while the march sounds outside episodes. On the grid path the gap belongs to FRAGEN (F2).
- **`BlockSpelling(keys, pre_raise_pitches, grid window)`.** One per search block and stamp block, for H2.
- **`WovenRecord(entries, stamps, episodes, edits, spellings, body)`** rides `WovenBody` → `realise_notes` → `_weave_body_substituting` → `ComposeResult.woven: WovenRecord | None`.

Trace lines are rendered from the record:

- `L2w Entry bar b: <kind> v<lead>[→v<follower> +<delay>] level <l> kept k/N [<members>]`
- `L2w Line`, `L2w Stamp`, `L2w Episode`, `L2w Edit`
- `L2a Fidelity BREACH <member> pending R<n>: <fact> bar <b> part <p>`

`L2w Stretto` folds into `L2w Entry`.

## 5. Identity and the shared matcher (`checker/subject_statement_scan.py`, NEW, ~55)

**`pitch_matches_label(note, slot, ficta)`** (check E0) holds when:

- `pitch % 12 == (natural_pc(degree, local_key) + delta) % 12`;
- delta ∈ {0, the slot's planned alteration of that natural pc (+1 raise / −1 lower), the recorded TONAL_ANSWER_FICTA delta for that (voice, onset)}.

It runs on every note any check claims.

**`diatonic_position(note, slot, edits)`.**

1. Undo the planned alteration or recorded ficta to get the natural MIDI. It must lie in `local_key`'s scale; otherwise the breach is "pitch off scale".
2. Undo a recorded LIFT (−12).
3. Return the diatonic index.

The step signs, and the intervals themselves, come from these positions, never from raw MIDI. So:

- G G F → G♯ G F (L007 descent) stays a repeat;
- a ficta'd semitone that sounds a unison stays a step;
- C-D-G for C-E-G fails;
- an unrecorded octave drop fails, whatever its contour.

**`statement_at(notes, voice, onset, pair, transform, edits)`** returns kept indices, level, missing, late and short. It works as follows:

- **Owed onsets** are `onset` + the EXCLUSIVE prefix sums of the durations. The first note is at `onset`.
- **Duration.** A note must have the written duration, or the shorter one a NoteEdit names for that (voice, onset). No other shortening is admitted.
- **Prime.** The diatonic interval sequence equals the subject's. The level is `(position − subject position) mod 7`, constant, folded to [−3, 3].
- **Inverted.** The intervals are negated. `(position + subject position) mod 7` is constant. The record's (axis, level) must reproduce that constant, and its level must equal `want` + its recorded delta. For an inversion the level is attested through the record.

E1-E11, E16, R1's exemption and S2-S4's "thematic" all use it.

## 6. The checks (IDs; full rows in `checks`)

Mode codes:

- **A:** assert at compose time.
- **X:** strict xfail on the pending member.
- **Rp:** report only.

| Family | Check (mode) | Lands |
|---|---|---|
| Identity | E0 sounding pitch matches label (A) | now |
| Entries | E1 placed (A), E2 part (A; X R19), E3 onset grid whole (A), E4 key and level (A; LEVEL_SUBSTITUTED unlawful), E5 exposition answer (A), E16 companions and recipe (A; R21 members lawful) | now |
| Devices | E6 deployed (A; DEVICE_SUBSTITUTED unlawful), E7 delay (X R2), E8 follower whole (X R3), E9 paced inversion whole and certified (A; X R22), E10 mirror direction (A), E13 ledger = sound (A) | now |
| Played pair | E11 played pair (A), E12 plan holds for played pair (Rp + X R17), E14 readers read realised (A per reader), E15 dedup drops nothing (A, woven path) | now |
| Cadences | C1 stamp survives at the recorded seat (A), C2 stamp chord by cadence type (A; X R7), C3 final fills close, one stage per cadence (A), C5 cadence spec sounds (A) | now |
| | C4 body→close seam | S8.5 |
| Rests | R1 presence rest silent (A after W5; X until then), R2 every part sounds per window (A), R3 no silent half bar (A), R4 woven-plan field whitelist (A for unknown fields; X per pending field) | now |
| Harmony | H1 station key per block (A), H2 planned raise: re-run plus slot rule (A; X R23), H3 grid conformance (Rp until R15), H4 entry chords stated (A), H5 key-area leading tone (Rp), H6 grid = progression or marked override (A), H7 episode one key, plan half (A) | now |
| Players | P1 entries under apex (A; X R6), P2 compass and veto on body plus seam (A; L2a in the retrieved close), P3 paced material on the pace grid (A), P4 drawn-home median (Rp until R16) | now |
| Stages | S1 rest pass shortens only (A), S2 demud recorded and never thematic (A; X R8), S3 breath never deletes planned material (A; X R9), S4 FRAGEN cut recorded (A; X R20), S5 body survives and nothing is added (A), S6 .note round trip (A), S7 humanisation keeps notes (A), S8 score .mid = notes (A) | now |
| Leads | L2 every part tenured (Rp until R10) | now |
| | L1 owner heard, L3 readers name the sounding leader | S8.5 |
| Plan scalars | Q1 bar_length (A), Q2 adjacent steps, per the planner's lawful set (A), Q3 answer_interval (X R12), Q4 stretto lead on rotation laws (A) | now |
| Vocabulary, coverage | K1 Tier D fact coverage (A), K2 closed vocabulary (A) | now |
| FRAGEN | F1 one record per episode, never empty (A), F5a `sequence_offset` hand table (A) | now |
| | F2-F23 | S8.5 |

**C5, the content check behind C1 and C3** (`checker/cadence_spec_fidelity.py`, ~60). It reads the CadenceSpec through theory primitives, never `cadence_notes`:

| Spec field | What must sound |
|---|---|
| PAC | bass 5→1 of `local_key`; the soprano (top sounding part) ends on 1; the final sonority holds the third of `third_quality`, or of the key's mode when it is None |
| IAC | bass 5→1; the soprano ends on 3 or 5 |
| HC | ends on V with its leading tone |
| DC | bass 5→6; the final sonority is vi (VI in minor) |
| PHRYGIAN | bass ♭6→5 by semitone onto V |
| `suspension` 4-3, 7-6 or 9-8 | a dissonance at that interval above the bass, prepared by the same pitch in that part at its previous attack, resolving down a step |
| the final cadence | its `local_key` == `brief.home_key` |

**H2, the spelling check** (`weave/weave_fidelity_spelling.py`, ~40). It lives in `weave/` because L017 makes it reuse the engine's own function.

- **The re-run (a survival check).** For each recorded `BlockSpelling`, re-run `weave_alteration.sounded` on that block. The final pitch must equal the recomputed one, an octave apart only where a LIFT is recorded.
- **The slot rule (a content check).** A raising slot that attacks the natural letter and never the raised pc is SLOT_RAISE_DROPPED, pending R23. This is OD-3's suppression set against L010's raised 7. (S23: split -- a minor D
  slot's leading tone is LEADING_TONE_DROPPED, unlawful under his R23; every other raise stays SLOT_RAISE_DROPPED,
  pending R15.)
- **Inside FRAGEN** it is strict, with no natural on a line in a raising slot (F4).

**F5a.** It pins `common.episode_transposition.sequence_offset(step, unit)` for steps −3..+3 over units 0..5 against a table hand-computed from the episode-transposition definition. A fold bug therefore fails before F5 ever reads it.

## 7. Where they run

**Plan time: `planner/woven_plan_contract.py`** (NEW, ~40) plus `planner/woven_plan_fields.py` (NEW, ~35, the whitelist). The imitative model calls them when `is_woven`.

- **R4 is a WHITELIST.**
  - Each FormalPlan / EntrySpec / EpisodeSpec / CadenceSpec / brief field on a woven plan is either listed with its named woven reader, or equals its empty, None or default value, or is named pending with its ruling.
  - A field in none of the three asserts.
  - The pending fields, which today's planner populates lawfully, are Tier C strict-xfails, never compose-time asserts:
    - `EntrySpec.register`, and `octaves` (whitelisted: read by `common.imitative_parts.entry_parts` for device_attest);
    - the 13 block-path EpisodeSpec fields;
    - `EpisodeSpec.lead_voice` / `follower_voice` (R18);
    - `EpisodeSpec.device` other than dominant_prep (`D.modulate` contradicts H7);
    - `EntrySpec.carry`, `start_offset`, `overhang` (R5);
    - `rotation_owners` (R10/R18);
    - `arc.climax_bar` (R11);
    - `answer_interval` (R12);
    - brief `opening_octave` and `subject_modulates`;
    - the exordium recipe's per-voice CS events. E16 reads these; the weave does not.
- **Also asserted here:** H6, H7, Q1, Q2 and Q4.
- **Q2** allows a repeat exactly when `draw_episode_steps`' lawful set holds only the previous step. Genres with no `episode_sequences` (sinfonia) are skipped.
- **Q3** is a strict-xfail (R12).
- **E15:** `_dedup_entries` returns `(deduped, dropped)`. The woven path asserts `not dropped`. Non-woven imitative genres keep the warning until a seed-range screen.

**Substitution time: `planner/plan_pair_agreement.py`** (NEW, ~55). It is REPORT-ONLY, on the ACCEPTED substitute only. It re-derives each pair-dependent field with the planner's own function:

| Field | Planner function |
|---|---|
| exposition `local_key` + `key_windows` | `entry_planner_answer.exposition_key` |
| treatments and stretto delays | `entry_planner_treatment.treatment_for` / `certified_stretto_delays` |
| inversion | `counterpoint.inversion_counter` |
| mirror delay | the played pair's `inversion_stretto_offsets` |
| entry-slot fit | `harmonic_planner_lines._entry_bar_proto`, a named private read, as `spun_plans` does |

- Each disagreement traces PLAN_PAIR_RESIDUE (R17). Nothing refuses until R17 is ruled.
- The loop body moves to a helper `_accept(...)`, so `_weave_body_substituting` stays ≤ 30 statements (M008).

**Weave boundary.** `weave_realise.realise_notes`, after the rest pass and its gate, calls `woven_breaches(stage="body", scope=ALL)` on `to_notes(woven)` plus the record. Unrecorded and unlawful breaches assert; pending ones are traced.

**Final surface: `driver_woven_attest.attest_woven`** (NEW, ~40). `driver.py` calls it after `apply_breaths` (+3 statements). It receives the pre-breath list for the S3 diff.

- It runs C3, C5, P2, S2, S3, S5-S8 and E11, plus `woven_breaches(stage="final")`.
- P2 asserts on `[0, body_bars·bl)` plus the seam. Veto hits inside the retrieved close are `L2a` lines.
- `_gate_and_score` receives `played` (fixes `driver.py:400-402`).

**The façade and the modules behind it.** `checker/woven_fidelity.py` (~35) holds `FidelityBreach(fact, bar, part, detail, member: Deviation | None, status ∈ {unrecorded, unlawful, pending})` and `woven_breaches(..., scope)`. The modules are split by technique, each ≤ 80 statements:

| Module | Checks | Statements |
|---|---|---|
| `woven_entry_fidelity` | E1-E5 | ~50 |
| `woven_line_fidelity` | E16 | ~45 |
| `woven_device_fidelity` | E6-E10, E13 | ~60 |
| `woven_cadence_fidelity` | C1-C3; the stamp notes are passed in | ~55 |
| `cadence_spec_fidelity` | C5 | ~60 |
| `woven_rest_fidelity` | R1-R3 | ~50 |
| `woven_harmony_fidelity` | H1, H4, H5; reuses `check_chord_stated` | ~45 |
| `woven_stage_fidelity` | S1-S5 | ~60 |
| `weave/weave_fidelity_spelling` | H2 | ~40 |
| `weave/weave_fidelity_register` | P1, P3; reuses `weave_place.min_apex_excursion` / `home_seat` (L017) | ~45 |

**FRAGEN (S8.5).** `weave/weave_fragen_fidelity_{laps,seats,roles,memory}.py` (~50-70 each) run inside `weave_fragen_pass` after VERIFY, and again from `attest_woven`. (Never built: the FRAGEN pass was abandoned, design_fortspinnung.md S8.7/S8.10; the walking-bass construction verifies its own episodes, `weave_ep_episode`.)

## 8. Producer cures

**No ruling needed** (fix, not file; they land with their checks):

1. **`is_full_subject(role)`** (BUILT 2026-10-05, after S1a stopped S8.5: the one in `common.domain_realisation`, tightened to refuse a cell of the inversion). It is true for `S`, `Sinv*` and the mirror follower. It is read by `pace_for` (`weave_complex` is at 78 statements, so this is an expression change only), `weave_presence.silenced`, `weave_fragen_pass._cut` and the role census. It cures the paced inversion: 7/12 notes on the organ pedal, a fault Bob named, so E011's 2% bar does not apply.
2. **FRAGEN's empty return** asserts (EPISODE_EMPTY is unlawful).
3. **`played`** goes to `_gate_and_score`.
4. **E15** on the woven path.
5. **The records themselves**, with `_demud`, `grammar_rest_pass` and `silenced` returning their edits.

**Under existing rulings, put to him as a CONFLICT before build step 4** (R1, R4). `entry_candidates` stops yielding a statement substitute at a device station, and `_levels` yields `want` only. Both land WITH the S8.5 confirming compose, because only a composing tree can measure what they cost the pool. If he rules for the substitute, the members become lawful with his citation, and `weaver_station.py:10` and `fugue4.yaml:45` stand.

**Moved out of the no-ruling list:**

- The grid on the woven gate goes under R15. Until then H3 is a report on a copy of `check_piece`'s grid kinds and gates nothing. The measured cost is 1 `unwarranted_chromatic` ERROR, and `chord_not_stated` in 17-37% of slots.
- FRAGEN's `next_lead` from the DEPLOYED entry moves into S8.5 (W5 and the roles redesign), with its own prediction, Bob-gated.

## 9. Tests and harness

| Tier | What | Cost | Lands |
|---|---|---|---|
| A unit | Per-check `*_fidelity_test.py` on `tests/woven_surface_fixture.py` (test code, exempt from M008) | ms | now |
| B weave | `weave_itinerary` on `example_a/b`, with hand-built itineraries and a hand grid | 0.05-0.6 s | now |
| C plan | `plan_prefix` per woven genre | 3-7 s per genre and seed | now |
| D compose | `tests/woven_fidelity_compose_test.py`, per woven genre | 25-45 s per compose after S8.5 | with S8.5 |

**Tier A, unit.**

- The fixture is a tiny `dto_builders` plan plus an example pair, laid by a test-local degree→pitch map. It holds a faithful surface and its complete record.
- Each must-reject is ONE mutation (the `canon_invariant_test` pattern). Every check has at least one reject and one admit.
- Each deviation member is pinned both ways: unrecorded → `unrecorded`, recorded pending → `pending R<n>`, recorded lawful → no breach, recorded unlawful → `unlawful`.

**Tier B, weave.**

- `woven_breaches(scope=("entries","devices","stamps","harmony"))` must show no unrecorded breach for statement, inversion, stretto and mirror itineraries. With a grid, `weave_itinerary` leaves the episode gaps empty and runs no rest pass, demud or FRAGEN, so the rest, stage and FRAGEN families are out of scope here.
- Rejects:
  - a paced-foundation inversion (before the fix);
  - a stretto planned at 3/8 and deployed unrecorded;
  - a record naming a part with no subject.
- Pending strict-xfails on deterministic itineraries that force them: R2 (planned delay), R3 (whole follower), R19 (planned lead on a round_robin stretto), R22 (certified axis, where an example exhibits it).
- Unlawful members are asserted as weave REFUSALS, strict-xfail until the step-4 cure.

**Tier C, plan.**

- `SpunPlan` gains `pair`, rather than duplicating `plan_prefix` (A007).
- Parametrised over `genres_on("imitative")`, with `pytest.skip` inside unless `is_woven(pair)`, so collection stays cheap.
- Runs `woven_plan_contract`, the pending-field strict-xfails, `plan_pair_agreement` against a second pool pair, and K1's plan census.

**Tier D, compose. NOT committed until S8.5 composes.** It lands as S8.5's confirming compose; any placeholder is `xfail(run=False)` and never counts as confirmation.

Seeds are chosen by PLAN content (K1):

- `plan_prefix` runs over seeds 1..8, and a greedy cover per genre picks the fewest seeds that plan every fact kind the genre can plan.
- The fact kinds are: presence rest, interior cadence, inversion, stretto, mirror, slid entry, dominant_prep episode, free part.
- What a genre cannot plan is DERIVED from its yaml: `continuous_flow` → no interior cadence; no `deploy_mirror_stretto` → no mirror.
- A kind that is plannable but planned by no seed fails, by name.

Each chosen seed runs `driver.compose({genre, seed}, output_dir=tmp_path, note_writer/mid_writer=Buffer*, humaniser=spy)` and asserts:

1. **It composed.** A refusal fails as `COMPOSE REFUSED: pool exhausted`, distinct from a fidelity breach.
2. **The counts.** `result.woven` exists; record entries = plan entries, episodes = plan episodes, stamps = interior cadences.
3. **No breach.** `woven_breaches(stage="final")` has no unrecorded or unlawful breach.
4. **K2 holds**, and the pending counts are printed.
5. **The trace.** Every `L2 Entry` and `L2 Episode` line has its `L2w` line.
6. **S5 in both directions.**
7. **S6:** the buffer .note parses to `ComposeResult.notes`.
8. **S7:** a spying Humaniser delegates to `REAL_HUMANISER` and records (SourceNote, HumanisedNote) per voice. Pitch order holds, and each onset shift is ≤ the profile maximum (rit bars excepted).
9. **S8:** the parsed score .mid equals the final notes per channel, after removing exactly the keyswitch pitches each voice's mix yaml names (read, not guessed). Each part's program matches the consort, and the tempo is `ComposeResult.tempo`.

One aggregated strict-xfail per pending ruling asserts zero breaches of that member across the whole Tier D set. An XPASS means the deviation is gone from every chosen seed: flip the member, or K1 shows the fact is no longer exercised.

**How Tier D runs:** at the gate only, as 4 processes (`-k <genre>`) on the 16 workers under the machine lock. It never compares against an earlier run.

## 10. Build order

1. **Records, vocabulary, structured `Placed.owner`, trace lines.** No note moves. K2 lands.
2. **The matcher (E0) and the checkers in REPORT mode**, with Tiers A-C. Pending members get their strict-xfails.
3. **The no-ruling cures** (section 8).
4. **R1 and R4 put to him as a conflict.** Then the compose-time calls flip to ASSERT on unrecorded and unlawful breaches, together with the refusal cures, at S8.5's confirming compose.
5. **His rulings R1-R23** move members between pending, lawful and unlawful, and flip their xfails.

F2-F23, C4, L1 and L3 land inside S8.5 (S8.5.12, beside S8.5.13's construction tests).

## 11. Rulings owed

R1 and R4 are CONFLICTS between named records. Until he rules they are classed unlawful under L021 and the 2026-08-24 and 2026-10-02 rulings. Every other R is pending: its member is traced as a BREACH and its test is a strict xfail.

- **R1 (CONFLICT)** A grail device that cannot seat: L021, 2026-08-24 (`duetto_genre.md` §4.1) and 2026-10-02 (`duetto_genre.md` top) refuse the substitute; `weaver_station.py:10` and `fugue4.yaml:45` allow it. (fugue4 C 1 bar 18.)
- **R2** Does the plan's certified stretto delay bind, or the weave's table? (C 1 bar 30: 3/8 planned, 1/4 played.)
- **R3** Whole follower (#0500 overhang), or the breathe_tail head-stretto?
- **R4 (CONFLICT)** A level substitution of ±1..3: L021 against `weaver_station._SUBSTITUTE_DELTAS`.
- **R5** Do `start_offset`, `overhang` and `carry` bind on woven pieces, or are they deleted there?
- **R6** Is `apex_above` a ceiling for fugue4's home-apex parts?
- **R7** May a PAC's I omit its third, and may `chord_support` rest?
- **R8** May demud lift a note of a subject statement or a stamp?
- **R9** May a wind breath delete planned material?
- **R10** A hard per-turn owner and every-part tenure on rotation laws? (Bach leaves a part untenured in 3 of 8.)
- **R11** `arc.climax_bar`: give it a consumer, or delete it?
- **R12** `answer_interval: 8` on woven genres: remove it, or bind it?
- **R13** FRAGEN's half-bar floor against `start_offset`.
- **R14** `root_pin` against W1's third seat.
- **R15** The tier of grid conformance on the woven gate.
- **R16** The drawn-home median tolerance, and `PartHomes` stored on the plan.
- **R17** A substitute whose pair-derived plan facts differ: re-plan, refuse it, or accept the residue?
- **R18** P1: does EpisodeSpec carry FRAGEN's roles (`design_fortspinnung.md`, "his call")? Covers EpisodeSpec.lead_voice/follower_voice and rotation owners.
- **R19** The fixed stretto parts (`weave_stretto.stretto_parts`) against `EntrySpec.lead_voice` on round_robin genres. (fugue4 Dm 3 bar 28: planned v0, sounded v3.)
- **R20** FRAGEN's cut of non-subject planned material (CS, dwell) at an episode start.
- **R21** Confirm the lawful-by-design members: rest-pass CLIP on companions, ENTRY_BREATH, DISPLACEMENT, TONAL_ANSWER_FICTA, PACE, BREATH_SHORT. They sound in renders he approved, but no ruling names them.
- **R22** The inversion's axis and counter-line: the one `inversion_counter` certifies, or any axis the weave finds?
- **R23** OD-3's "suppress" against L010: may a minor D slot sound no leading tone? (organ_trio C 1, the Em V at bar 22+1/2.)

**HIS RULINGS (2026-10-05, late; asked with recommendations after S1a, design_fortspinnung.md S8.7).** Each ruled
member leaves "pending": a "keep / bind / refuse" answer makes its deviation UNLAWFUL (the check asserts once its producer
cure lands), an "allow" answer makes it LAWFUL citing this paragraph.

| R | his answer | what it means for the build |
|---|---|---|
| R1 | REFUSE AND REDRAW | a device station that cannot seat its device refuses the subject (no plain substitute); measure the refusal cost first |
| R2 | THE PLAN'S DELAY | the certified stretto delay binds; the weave plays it or refuses -- BUILT 2026-10-06 (S25) |
| R3 | WHOLE SUBJECT | a stretto follower completes the subject (#0500 overhang); the breathe_tail head-stretto is unlawful -- BUILT 2026-10-06 (S25) |
| R4 | MEASURE, THEN REFUSE | build the refusal of a +-1..3 level substitution, count what it refuses on the screen, report before switching it on |
| R5 | DELETE FOR WOVEN | `start_offset`, `overhang`, `carry` not populated on woven plans; the planner fills them for delayed entries and `EpisodeSpec.start_offset` follows them, so this moves plan facts: its own step, screened -- BUILT 2026-10-06 (S26) |
| R6 | SOFT GUIDE | `apex_above` is a guide for fugue4's home-apex parts: ABOVE_APEX_HOME LAWFUL (BUILT) |
| R7 | KEEP THE THIRD | a PAC's I sounds its third; `chord_support` may not rest through the arrival |
| R8 | NOT ON THE SUBJECT | demud never lifts a subject-statement (or stamp) note; LIFT_THEMATIC unlawful |
| R9 | SHORTEN ONLY | a wind breath shortens, never deletes planned material; BREATH_DELETE unlawful |
| R10 | BACH'S WAY | no hard per-turn owner, no every-part tenure guarantee (Bach leaves a part untenured in 3 of 8) |
| R11 | GIVE IT A JOB | `arc.climax_bar` gets a consumer (the piece's apex placed at it): design work |
| R12 | REMOVE IT -- BUILT 2026-10-06 | removed from the four woven genres; the plan's exposition label becomes tonic-dominant (journey C-C-G.. -> C-G-G..), the development route unchanged, every screen note byte-identical (the weave already answered at the dominant); Q3 gone; `ResolvedBrief.answer_interval` read by the contract |
| R16 | STORE, TOLERANCE | `PartHomes` stored on the plan; a part's median held within a measured tolerance of its home -- BUILT 2026-10-06 (S27); a WALKED body judged outside its episodes, his "b1" 2026-10-08 (S27, last paragraph) |
| R17 | RE-PLAN | a substitute's pair-derived plan facts are recomputed for it (the form stays) |
| R19 | THE PLAN'S PART | the stretto is built on `EntrySpec.lead_voice`, or refused -- BUILT 2026-10-06 (S25) |
| R21 | CONFIRM ALL | rest-pass CLIP on companions, ENTRY_BREATH, DISPLACEMENT, TONAL_ANSWER_FICTA, PACE, BREATH_SHORT (and FREE_REST): LAWFUL, R21 cited (BUILT) |
| R22 | ANY THAT FITS | the inversion may use any axis the weave finds with the plain countersubjects: INVERSION_UNCERTIFIED LAWFUL (BUILT) |
| R23 | MUST RAISE IT | a minor D slot sounds its leading tone; SLOT_RAISE_DROPPED there unlawful |

Not asked (FRAGEN's, until its redesign): R13, R14, R18, R20; R15 (the grid tier on the woven gate) left for a later
question. Also ruled the same evening: FRAGEN's way past S1a's wall is LONGER planned episodes (the planner's organ-trio
episodes as long as Bach's), not a re-measured REACH; the rest pass's ~1% subject clip (CLIP_THEMATIC) is LEFT (E011).

## 12. Doc drift and stale tests owed in the same commits

**Docstrings and comments**

- `entry_attest`: the woven skip reason.
- `weave_deployed`, `driver_weave` (lines 72-76, "degrades to a plain statement"), `weaver_search_steps.recorded`: the record.
- `driver_pipeline`: the grid-off reason.
- `weave_presence`: the full-subject predicate.
- `weave_fragen_trace`: the hard-coded "two beats later".
- `weaver_station.py:10` and `fugue4.yaml:45`, once R1 and R4 are ruled.

**Tests rewritten with the record**

- `tests/driver_weave_test.py` (it asserts the exact `L2w Stretto` strings), `weaver_search_test`, `weave_deployed_test`, `weave_mirror_stretto_test`.
- `tests/breath_test.py` is untouched, because breath edits are diffed.

**Stale tests deleted by S8.5.12, never edited to pass**

- `tests/weave_fragen_test.py:89-95`: a 5-argument `Pools` fixture for a 3-field dataclass.
- `tests/weave_fragen_test.py:107-114`: asserts the foundation rests in C, which current `roles()` contradicts.

**Dead plan fields**

`coverage_validated`, `close_plan`, `march_follows_plan` / `march_spans`, and the pending fields listed under R4 are deleted from the woven plan, or given a reader. That touches the frozen `domain_plan.py`, so the deletion commit lands with the ruling that frees it.

## 13. What the goal requires that this design does not address

- **Taste.** Fidelity proves that the plan SOUNDS, not that it sounds GOOD. Bob and the operator remain the gate.
- **Where a refusal belongs.** For a plan the weave cannot honour (a presence rest inside a stamp part, rotation owners running into the close bars), a breach catches it. Whether the planner or the weave refuses is decided per fact at build time.
- **No end-to-end proof yet.** None exists until S8.5 composes. Tiers A-C are the confidence until then.
- **Statistical facts are only reported.** The tension curve, the climax, home medians (P4) and the key-area leading tone (H5) stay reports. A mined ratio is not the spec (2026-09-19). R10, R11 and R16 decide the rest.
- **Coverage is bounded by the seeds.** K1 proves only that every plannable fact KIND is exercised on the chosen seeds, not every instance on every seed.

## 14. Planned facts silently dropped today

These are listed in `dropped_today`. Each one maps to the check that will catch it.

## 15. Fold record

**completeness critic**

- **FATAL (reasons were free text, so tests passed on recorded drops)** → folded:
  - closed `Deviation` enum asserted at construction;
  - `DEVIATION_STATUS` table (section 3);
  - pending = traced BREACH plus strict-xfail tests on the planned fact (sections 2, 9);
  - K2 fails on an unknown member, and Tier D prints pending counts.
- **MAJOR (R1/R4 asked as open, lawful set uncited)** → the section 3 table with citations. R1/R4 are restated as CONFLICTS naming both sides, classified unlawful until ruled, with refusal cures (section 8).
- **MAJOR (identity from labels)** → E0 `pitch_matches_label` and diatonic positions read from pitch (section 5). The rejects include C-D-G for C-E-G, a G-labelled block sounding F natural, and an unrecorded octave drop.
- **MAJOR (producer functions as "independent" sources)** → C1/C3 are relabelled survival checks; NEW C5 checks content from the CadenceSpec; C2 is per cadence type; H2 gets the slot-level DROP rule plus a fixture on the suppression path; F5a pins `sequence_offset` with a hand table.
- **MAJOR (countersubjects and the recipe unchecked)** → `LineRealisation` and NEW E16, including the recipe's per-voice assignment and free-part rests.
- **MAJOR (lawful differences admitted by guessed bands)** → NoteEdit kinds CLIP, SILENCE_CUT, SILENCE_DROP, TONAL_ANSWER_FICTA; `StampRealisation` with the recorded seat; `held` on EpisodeRealisation. The matcher admits a shortening only where an edit names it.
- **MAJOR (no per-note identity)** → structured `Placed.owner`, `WovenRecord.body` as `BodyNote`s, the (voice, onset) join, and "a final note with no source is a breach" (S5).
- **MAJOR (pending items with no ruling)** → R17-R20 added, each with a strict-xfail member.
- **MAJOR (populated fields without a reader)** → R4 becomes a whitelist with a named reader per field. The pending fields are enumerated, including `device='D.modulate'` and a non-zero `carry`.
- **MAJOR (Tier D vacuous on unplanned facts)** → seeds chosen by plan content and the K1 coverage assertion.
- **MINORs folded:**
  - R2 per window;
  - H5 per slot through H2 (report);
  - S5 reverse inclusion;
  - S8 score .mid;
  - Tier D as `xfail(run=False)` at most, superseded by the build critic's MAJOR;
  - E9 certified axis and counter-line (R22);
  - E14 as per-reader checks with the Dm 3 bar-28 fixture.

**build critic**

- **MAJOR (no spell_lines predicate exists)** → `BlockSpelling` records and the `weave_alteration.sounded` re-run (L017). The strict form applies only inside FRAGEN.
- **MAJOR (contour on raw MIDI; off-by-one onsets)** → contour from diatonic positions, exclusive prefix sums, and admit-fixtures for a raised repeated note and a ficta'd semitone.
- **MAJOR (plan contract would assert on lawful planner output)** → R4 pending fields and Q3 are Tier C strict-xfails, not asserts. Q2 is rewritten against `draw_episode_steps`' lawful set, with genres lacking `episode_sequences` skipped. `octaves` is whitelisted with its device_attest reader.
- **MAJOR (Tier D red, expensive, tied to refusals)** → not committed until S8.5. A refusal fails as a distinct COMPOSE REFUSED. The design states plainly that there is no end-to-end confirmation now.
- **MAJOR (plan_pair_agreement underspecified, over budget)** → R17 added; report-only on the accepted substitute; field → planner function table; the `_accept` helper keeps the function ≤ 30 statements.
- **MAJOR (two "no-ruling" fixes need rulings)** → the grid on the woven gate moves under R15 (H3 report); `next_lead` from the deployed entry moves into S8.5. The no-ruling list is trimmed.
- **MINORs folded:**
  - `recorded` receives `heard` and `want`, with rows only for exp, stmt, inv and stretto coordinates, and measured deltas only;
  - Tier B fact scope;
  - corrected counts (53 now, 25 with S8.5);
  - P1/P3 in a `weave/` module;
  - E14 per reader;
  - S7 via a spying Humaniser;
  - P2 on body plus seam;
  - breath edits by diff, `apply_breaths` untouched;
  - `pair` added to `SpunPlan`, with a skip inside the test;
  - H5 report-only;
  - the inversion level attested via the record;
  - E15 on the woven path only;
  - support rests on `StampRealisation`, perforations line-level, the four tests added to the rewrite list;
  - P3 exempts stamps and the close.

## 16. Stage F (report mode) -- registered prediction (2026-10-05, before its confirming compose)

The record is built on master's march tree (the FRAGEN pass is not on it: F1, S4 and every FRAGEN record wait for
S1b). Screen: organ_trio C 1/2/5/6, fugue4 C 1, trio_sonata C 2, sinfonia C 1, the same seeds, against
`output/fragen/screen/before` (master `7cbd0a091` recomposes it byte-identical, 7 of 7).

- **Notes:** 7 of 7 `.note` byte-identical. The record rides beside the notes; the attestation reads, never writes.
- **Trace:** every line of the before-trace unchanged and in order; the only added lines start `L2a Fidelity BREACH`.
  `L2w Stretto` keeps its text (read from the entry row, which replaces `DeployedStretto` as the record).
- **`_gate_and_score` handed the PLAYED pair:** no trace or score moves -- on the woven path `pair` feeds only
  `attest_entries`, which skips woven pieces.
- **Breaches expected, by spec S14 item** (each must appear; every other breach is explained or is a check defect):
  item 0/3 fugue4 C 1 bar 9 (planned inversion sounded a statement at level +1: DEVICE_SUBSTITUTED and
  LEVEL_SUBSTITUTED, unlawful) and bar 18 (mirror_stretto sounded a statement, unlawful) -- E6, E4, E13 where the entry
  carries its ledger combination; item 1/2 fugue4 C 1 bar 30 (delay 1/4 against the planned 3/8, DELAY_RECHOSEN
  pending R2; follower kept 8/9, HEAD_STRETTO pending R3); item 5 the paced inversion on the organ PEDAL (organ_trio
  C 1 and C 2, bar 8, part 2: UNRECORDED, E9/E3) and none on a manual (C 5, C 6); item 10 PLAN_PAIR_RESIDUE pending
  R17 wherever the played substitute differs from draw 0 in a pair-derived field (every screen piece plays a
  substitute); item 12 SLOT_RAISE_DROPPED pending R23 (organ_trio C 1, the Em V at bar 22 + 1/2) and H3/H5 reports;
  item 13 LIFT_THEMATIC pending R8 only where a lift lands in a subject (fugue4 C 1 has 2 lifts); item 14 BREATH_DELETE
  pending R9 only on the wind consorts (trio_sonata C 2, sinfonia C 1); item 23 the R4 pending fields on every plan.
- **Not expected on this screen:** item 4 STRETTO_PARTS_FIXED (fugue4 C 1's bar-30 stretto is planned on part 3 and
  led by part 3); items 7, 8, 9, 17, 18, 22 (FRAGEN, not on this tree).
- **Hard stops:** any `.note` byte moving; any changed or reordered non-`L2a` trace line; a compose over 3 minutes.

## 17. Stage F (report mode) -- build record (2026-10-05)

**Gate: PASSED.** The screen (`output/fragen/screen/f`) against `screen/before`: 7 of 7 `.note` byte-identical; every
trace equal to its before-trace once its `L2a Fidelity` lines are removed (`L2w Stretto` unchanged, now read off the
entry rows). Tests: Tier A (15 files), Tier B (`woven_fidelity_weave_test`, the real weave on Example A), Tier C
(`woven_plan_contract_test`, `plan_pair_agreement_test`, `sequence_offset_table_test`), the producer record
(`weave_record_test`), E14 (`readers_read_realised_test`) and K2 (`domain_deviation_test`).

**The S16 prediction, line by line.** Notes 7/7: as predicted. Trace: as predicted. `_gate_and_score` on the played
pair: nothing moved, as predicted. Expected breaches, all present: fugue4 C 1 bar 9 (DEVICE_SUBSTITUTED and
LEVEL_SUBSTITUTED, unlawful) and bar 18 (DEVICE_SUBSTITUTED), E13 on both; bar 30 DELAY_RECHOSEN (R2) and HEAD_STRETTO
(R3); the paced inversion on the organ pedal, organ_trio C 1 and C 2 bar 8 part 2 (UNRECORDED, E3/E6/E9/E13), none on a
manual (C 5, C 6); PLAN_PAIR_RESIDUE (R17) where the substitute's pair-derived fields differ (fugue4 C 1 x6, organ_trio
C 1 and C 6, sinfonia C 1 x1; none on organ_trio C 2, C 5, trio_sonata C 2); SLOT_RAISE_DROPPED (R23) on six pieces
(organ_trio C 1 bar 22 + 1/2 among them); LIFT_THEMATIC (R8) only where a lift lands in a subject (fugue4 C 1, sinfonia
C 1); the R4 pending fields on every plan. Not expected and absent: STRETTO_PARTS_FIXED; every FRAGEN item.
BREATH_DELETE: none -- the two wind consorts' breath pass edited no note on these seeds.

**Unpredicted lines, and their fate.**
- **CLIP_THEMATIC, every piece (2-8 notes):** a REAL producer gap the S14 list missed. `weave_rest_pass._division_keys`
  exempts only stamp notes, so the rest pass clips subject notes; S3's "refused by the rest pass's role filter" names a
  filter that does not exist. The cure (the filter reads `is_full_subject`) moves notes: it lands with S8's cures.
- **C5 bar 39 on two finals ("penultimate bass pc 0"):** a CHECK defect, fixed. The arrival rule took the bass's last
  attack, so a tonic re-struck an octave lower (G2 C3 C2) read as the cadence C3 to C2. The arrival is now the first
  attack of the bass's final pitch-class run, and the resolution everything sounding from it to the cadence's end
  (`cadence_reading`); re-measured on organ_trio C 2 and trio_sonata C 2: gone.
- **trio_sonata C 2 bar 19 (C2, C5: no third):** REAL. The support sounds the leading tone, then rests through the
  resolution (E3 and E4 only). Now RECORDED by the stamp row (`StampRealisation.deviations`, THIRDLESS_I) and read by
  C2 and C5: pending R7.
- **organ_trio C 6 bars 2 and 4 (E5 "misapplied", H4 chord not stated):** one fact, mis-classed: a real substitute
  under a plan built on a tonal subject -- the key windows are the plan's residue. E5 now classes it PLAN_PAIR_RESIDUE
  (R17) and H4 exempts every tonal head window (each key window off the entry's own key), not only the first;
  re-measured: bar 2 gone. Bar 4 stays, REAL: the trade entry's bar is planned one I of C and sounds a dominant (B D F A
  E, no C) -- the grid's fit was built on the draw-0 subject (S14 item 10), unrecorded.
- **sinfonia C 1 bar 16, P1:** REAL (S14 item 21): a statement seated 5 above its planned apex, nothing recorded.
- **Q3 on every plan:** a known pending ruling with no member: now a REPORT naming R12 (a BREACH since 2026-12-15, when
  the octave answer was bound: below, after "R12 BUILT").
- **R2 on fugue4's free part (found on the development reads, before the screen):** the free part's lawful rest
  (`weave_free`) had no member. FREE_REST added to the vocabulary, LAWFUL (fugue4 W-1 2026-10-02,
  `src/weave/weave_free.py`; R21 owed to confirm it), recorded per entry by the producer, read by R2.

**Built beyond S4's record.** INVERSION_UNCERTIFIED recorded on every woven inversion (seated against the plain
countersubjects, never `inversion_counter`'s line: R22). `WovenBody.strettos` is READ from the entry rows
(`DeployedStretto` kept as the mix's view; one source). The muddy floor hoisted to `common.constants.MUDDY_FLOOR_MIDI`
and the role vocabulary (`SUBJECT_ROLE`, `STAMP_ROLE`, `is_full_subject`) to `common.domain_realisation`; one
restatement of `breathe_tail` (`woven_line_read.breathed_tail`); `episode_sequence_draw.lawful_episode_steps` hoisted
(byte-identical) so Q2 reads the draw's own lawful set. The annotation's entry labels name the sounding lead (E14). A
REPORT status: the report-only measures (H3, H5, P4, Q3, the member-less R4 pending fields) trace as
`L2a Fidelity REPORT`, R4 one line per field.

**Choices where the spec left room.** E12 runs in the final-surface attestation on the played pair (report-only, as S7
asks), not from a helper split out of `_weave_body_substituting`. K1's plannable kinds read the DRAWS as well as the
yaml: a stretto (and the slide it makes) or a mirror is plannable only where some seed's drawn subject certifies one.
Measured: organ_trio, trio_sonata and sinfonia draw no stretto-certifying subject on seeds 1..8 (the frame holds 71 of
347), so Tier D cannot exercise E7/E8 on them with those seeds (Tier D's seed selection is S8.5's).

**Corrections to this spec.** Row [3]'s admit "a recorded CLIP tail" contradicts S3 (a clip on a subject is unlawful);
S3 governs. S12: `march_follows_plan` is read (`weave_complex`, `weave_march_plan`), not dead; `CadenceSpec.slot` and
`strength` are dead on the woven path and missing from S12's list; `EpisodeSpec.root_pin` is populated with no woven
reader (filed under R14).

**Scheduled, not open** (each in its named step): Tier D with S6-S8 (with S8.5's confirming compose); F1 and S4 (with
the FRAGEN pass, S1b -- which S1a stopped on 2026-10-05, design_fortspinnung.md S8.7: F1, S4 and Tier D wait
for the FRAGEN redesign); E15's producer half (`_dedup_entries` returning what it drops; step 4); the S8 cures that move
notes (the paced inversion, the rest pass's subject clip, FRAGEN's empty return) and the flip from report to assert.

## 18. Building his rulings (2026-10-05, late; after S11's table)

Screens: the 7 pieces of S16, one compose per change, each against the previous screen (`output/fragen/screen/role`,
`r8`, `r7`).

- **BUILT, no note moves:** R6 (ABOVE_APEX_HOME lawful), R21 (the six members, and FREE_REST, cite his confirmation),
  R22 (INVERSION_UNCERTIFIED lawful). Traces only: a recorded lawful member is no longer a breach line.
- **BUILT, R8:** `weaver._demud` never lifts a full-subject or stamp note (`is_full_subject`, `STAMP_ROLE`);
  LIFT_THEMATIC unlawful. Predicted and found: fugue4 C 1 bar 4 and sinfonia C 1 bars 3 and 19 sound their subject's
  D2 as written (4 notes), every other note of the screen byte-identical. His ruling is the gate (E011's bar does not
  apply to a fault he named); no Bob read spent on four bass notes.
- **BUILT, R7 (on Bach precedent):** a stamp seating whose resolution sounds no third of the tonic is never offered
  (`weave_stamp.stamp_candidates` reading `weave_stamp_chord.thirdless_arrival`, the record's own reading);
  THIRDLESS_I unlawful. Predicted and found: trio_sonata C 2 alone moves, bars 16-19 (5.7%), the bar-19 resolution
  gaining its third; the other six byte-identical. Bob (blind, new beside old): the old window's faults gone (the
  bar-18 C4 unresolved over B2, flute 2's C4-D#4 augmented second, the cello's wriggle) and ONE new: flute 2's leading
  tone D#5 drops to G4, the third, at the bar-19 cadence. That is Bach's, shown from `corpus/canonical.db` (interior
  PACs of the trio-sonata population): the leading tone falls to the third with the third sounding -- BWV 1079 Allegro
  bar 45, Andante bar 7, Allegro (4) bars 7 and 23, B4 to E-flat4 into C minor (the same -8 as ours); BWV 1039 four
  times in D major (C#5 to F#4). Released under the universal Bach-over-Bob ruling (2026-10-02). (The same read: Bach
  leaves an interior PAC's I thirdless in 25 of 74 organ-trio, 3 of 16 sinfonia and 4 of 39 trio-sonata cadences --
  his R7 rules the taste, the corpus does not.) An earlier pass of this step had reverted it before the precedent was
  read; the re-applied tree recomposes trio_sonata C 2 byte-identical to the screen.
- **QUESTION BACK TO HIM, R9:** the breath pass DELETES a note only in a run with no note of a quaver or longer to
  breathe on (all sixteenths); the alternatives are halving a sixteenth (Bob's "stumble", refused 2026-10-02) or no
  breath (the instrument's breath unit broken). No screen piece deletes; which of the three does he want there?
- **DESIGN STEPS, not patches:** R23 (a minor D slot sounds its leading tone) lives in `spell_lines`, the engine-wide
  raise every genre uses; R2 / R3 / R19 are one stretto step (R19's planned pair needs its own certification -- the
  stretto table certifies foundation-leads, first-part-follows; R3's whole follower runs into the next block, which
  the search's monophony refuses today; R2 alone turns a re-chosen delay into R1's substitution); R11 and R16 are
  planner design; R17 re-plans per substitute.
- **MEASURED, NOT SWITCHED ON (his "measure, then refuse"):** on the 7-piece screen R4 (LEVEL_SUBSTITUTED) touches 4
  pieces (organ_trio C 2 bar 8 -- since the paced-inversion cure seats its bar-8 inversion at -2 --, C 5, C 6,
  trio_sonata C 2 twice) and R1 (DEVICE_SUBSTITUTED) 2 (fugue4 C 1 bars 9 and 18, trio_sonata C 2 bar 8): switched on
  together, 5 of 7 pieces would refuse their current subject and substitute. His word before switching on.
- **HELD, R12:** asked on a wrong premise (S11's table).
- **OWN STEP, R5:** removing the three fields from woven plans moves `EpisodeSpec.start_offset` and so plan facts.

**HIS SECOND ROUND (2026-10-05, night; asked after S18).**
- **R9 -- BREATHE EARLIER:** in a run of sixteenths with no note to breathe on, the breath is taken on the last longer
  note BEFORE the run starts, so the run plays complete; never a deleted note, never a halved sixteenth (Bob's
  "stumble"). BREATH_DELETE unlawful; the producer cure owed in `playability/breath.py`.
- **R1 ON, R4 NOT YET:** refuse a planned device replaced by a plain statement (DEVICE_SUBSTITUTED, 2 of the 7 screen
  pieces redraw); keep the small level shifts (LEVEL_SUBSTITUTED) for now, recorded.
- **R12 REMOVE, THEN AUDITION:** re-asked with the facts (the planner reads `answer_interval`); remove it from the
  woven genres so plan and sound agree (the answer at the dominant), screen, Bob, renders for his ear.
- **R15 REPORT NOW, REFUSE LATER:** the woven gate keeps REPORTING harmony contradictions; R23 (a minor V sounding no
  leading tone) becomes a refusal as its own step after measuring how often it bites.
- **PRIORITY:** the longer organ-trio episodes first (design S8.8), then the FRAGEN engine on them.

**R1 TRIED AND REVERTED (2026-10-06).** Built as ruled: `weaver_station.entry_candidates` yields a device station's
device or nothing (no plain statement as its substitute), the weave refusing and the driver redrawing the subject.
Screen: fugue4 C 1 redrew and composed (650 notes, 0 errors); organ_trio C 2 and trio_sonata C 2 fell into a REDRAW
STORM -- 82 and 53 substitute subjects refused, each within its first bars (masked resolutions), stopped past the
three-minute rule. Root: a substitute subject inherits the plan drawn for the first one, devices included ("form
reused, material advanced"), so the pool rarely holds a subject that seats THAT plan's devices. R1 therefore needs his
R17 ("re-plan" a substitute's pair-derived facts) first: a substitute must bring its own device plan. Reverted to
HEAD; DEVICE_SUBSTITUTED stays unlawful-by-ruling, its cure owed after R17.

**R9 BACK TO HIM.** His answer ("breathe on the last longer note before the run") cannot break the run that triggers
the deletion: a run starts right after a rest or a breath, so shortening a note before it lengthens an earlier rest
and leaves the run as long. In an all-sixteenth run longer than the breath limit the only choices are deleting a note,
halving a sixteenth (Bob's "stumble") or not breathing; the question as asked offered a choice that does not exist.

**R12 BUILT (2026-10-06).** `answer_interval: 8` removed from organ_trio, trio_sonata, sinfonia and fugue4. Measured,
correcting both earlier statements ("the weave ignores it", then "it redraws every woven route"): the plan's journey
changes only its exposition label (organ_trio C 1: C-C-G-Am-Em-C -> C-G-G-Am-Em-C), the development route is the same,
and all seven screen pieces are byte-identical -- plan and sound now agree (the weave already answered at the
dominant), Q3 never fires (its strict xfail is now a plain test). Nothing moved, so there is nothing new to audition.

**R12 FOR THE INVENTION: BIND IT (2026-12-15).** The invention, outside R12's four genres, still named
`answer_interval: 8` and still answered at the dominant: the library pair carried the answer its sweep derived, and
the interval reached only the plan's labels. A listener faulted the result (publish 025 bar 2, B natural in F before
any B flat); his ruling, offered the octave or the dominant: "octave, bind it". The subject source now plays every
pair answering at the brief's interval (`counterpoint.answer_interval.answered_at`, read through
`subject_source_answer` by the source, the answer-clean gate and the consort seat gate): at the octave the answer is
the subject itself in the home key. Q3 is no longer pending: an octave exposition planned out of the home key is a
breach (UNRECORDED), and the Tier-C sweep no longer exempts it. 025 recomposed: bar 2 states the subject in F in the
bass, the countersubject above it sounds B flat, 0 errors.

## 19. His third round (2026-10-06)

**HIS THIRD ROUND (2026-10-06, asked with explanations).**
- **R9 -- NO BREATH THERE:** in a run of sixteenths too long for one breath, with no longer note to shorten, the wind
  part does not breathe: every planned note is kept, never a deleted note, never a halved sixteenth. BREATH_DELETE
  unlawful.
- **R17 -- FINISH AND MEASURE, then FIX THE REJECTIONS FIRST:** the re-plan per substitute was built and measured in
  the nvoice-parts worktree (not committed): correct -- six screen pieces compose, five byte-identical, organ_trio C 6
  moves, no plan residue -- but organ_trio C 2 and C 5 take ~3.3 minutes, over the three-minute rule, because the
  organ-trio weave refuses ~79 of every 80 pool subjects on its own gate (masked resolutions, exposed seconds) and each
  refused subject now costs a plan. His call: a design session on that rejection rate before R17 lands; R1 waits on R17.
- **FRAGEN -- PARKED:** the bass-seat wall stands (design_fortspinnung.md S8.10); no FRAGEN work until he has a new
  idea for the episodes.

**R9 BUILT (2026-10-06).** `breath._breath_at` returns no breath for a run with no note of a quaver or longer; the
breath waits for the next note of the run that can carry it, and no note is ever deleted. BREATH_DELETE UNLAWFUL. No
screen piece had the case: sinfonia C 1 and trio_sonata C 2 (the wind consorts) recompose byte-identical.

**Plan speed (2026-10-06).** `cadence_template.load_cadence_template` memoised: a plan parsed the same file 14 times,
~40% of its time; a plan 2.1 s -> 1.2 s, organ_trio C 6 116 -> 80 s and trio_sonata C 2 140 -> 106 s per compose,
`.note` byte-identical.

### 19.1 R17 -- design, prediction and measurement (2026-10-06)

**R17 DESIGN (as built).** compose's four planning stages (formal plan, register plan, spun lines, plan-time episodes)
are one function, `driver._planned(pair, tracer)`. compose plans the drawn pair with it, traced live; the woven loop
(`driver_weave._weave_body_substituting`) plans every substitute with it and stamps that plan's interior cadences, so
each subject is woven against its own plan and the plan that comes back -- spans, final cadence, attestation -- is the
one that played. A substitute's plan is traced into a `tracer_recording.RecordingTracer` and replayed, after one
`L2w Re-plan` line, only for the subject that plays. A material that already refused is neither planned nor woven
again (one row is one pair: one plan, one refusal). PLAN_PAIR_RESIDUE becomes UNLAWFUL (refused by the loop itself).
What it does not address: the cost of a long walk (one plan per substitute, 1-3 s each), measured below.

**Registered prediction (before the confirming compose).** Screen: the 7 pieces of S16 against `output/fragen/screen/r12`,
plus invention C 1 as a non-woven control against master.
- **Control:** invention C 1 `.note` and `.trace` byte-identical (the drawn plan traces live, as before).
- **Today's walks** (draw offsets played): fugue4 C 1 5, sinfonia C 1 2, organ_trio C 1 11 / C 2 82 / C 5 79 /
  C 6 31, trio_sonata C 2 30 -- every piece plays a subject chosen by how well it fits ANOTHER subject's plan.
- **Notes:** a piece moves wherever (a) an earlier subject admits its own plan, or (b) the played subject's own plan
  differs from the drawn one. The four pieces with E12 residue today (fugue4 C 1 x6, organ_trio C 1, C 6, sinfonia
  C 1) must move. The three with none (organ_trio C 2, C 5, trio_sonata C 2) are byte-identical unless (a) shortens
  their walk -- which I expect in most long walkers, but the walk is not monotone (the subject that fitted the drawn
  plan can refuse its own), so the walks are the measurement.
- **E12:** zero PLAN_PAIR_RESIDUE lines on every piece.
- **Trace:** a substituted piece adds one `L2w Re-plan` line and the played plan's lines after the last `L1 Subject`.
- **Hard stops:** a compose over three minutes; the control moving; an error-count above zero on a woven piece; a
  fault class none of the r12 pieces shows.

**R17 MEASURED (2026-10-06): CORRECT, TOO SLOW ON THE LONG WALKS -- STOPPED UNDER THE THREE-MINUTE RULE.**
- **First compose, a surprise:** the PLANNER refuses some substitutes by raising (organ_trio C 2 / C 5: an entry-seat
  refusal, `entry_planner_veto.chosen`; fugue4 C 1: the development draw) -- the old loop never planned a substitute,
  so it never met this. Design amended: a substitute the planner refuses is refused like one the weave refuses
  (`driver_weave_attempt._own_plan`, split out of `driver_weave` at S33; an L001-justified catch of the engine's assert idiom only; any other error propagates);
  the drawn pair's planner refusal still ends the piece.
- **Second compose:** invention C 1 (control) byte-identical. sinfonia C 1, fugue4 C 1, organ_trio C 1 and
  trio_sonata C 2 play the SAME subject as before, notes byte-identical; organ_trio C 6 plays the same subject and
  moves 138 `.note` lines (its own plan differs where the weave reads it). E12 PLAN_PAIR_RESIDUE: zero on all six.
  The prediction's "the walks shorten" was WRONG: no piece played an earlier subject. The fugue4 C 1 / organ_trio C 1 /
  sinfonia C 1 residues named fields the weave does not read.
- **The cost:** organ_trio C 2 and C 5 were killed at 180 s (draw ~50 / ~58 of the 82 / 79 they need). The walk's
  refusals are the WEAVE's own gate (organ_trio C 2: masked_resolution / exposed_second_over_sustain in 37 of ~50),
  the same before R17: this weave admits about one pool subject in 80. R17 adds a plan per refused subject (2.1 s).
- **Cured in reach, nothing moved:** `cadence_template.load_cadence_template` memoised (a plan parsed the same file
  14 times, ~40% of its time): a plan 2.1 s -> 1.2 s; organ_trio C 6 116 -> 80 s, trio_sonata C 2 140 -> 106 s,
  `.note` byte-identical. Re-timed, organ_trio C 2 / C 5 reach draw 75 / 69 at 180 s: about 3.3 minutes each, still
  over the rule.
- **Open, his call:** (a) walk the substitutes on the 16 workers for a stand-alone compose (his standing ruling on
  independent attempts; Q1 items, already inside the lock holder's pool, stay serial at ~200 s against Q1's 300 s);
  (b) a design session on why the organ-trio weave refuses ~98% of the pool; (c) both.

## 20. The three-part weave's rejection rate (2026-10-06, his "fix the rejections")

**Measured.** organ_trio C 2 / C 5 / C 6 / C 1 refuse 66 / 61 / 27 / 9 subjects at the weave's gate in bars 2-3 (the
exposition's second entry) and only ~10 later; every one of those is `masked_resolution`, most with
`exposed_second_over_sustain`. The weave's block gate is the two-voice pair gate, strict everywhere -- the fugue4 root
of 2026-10-03 (`docs/Tier3_Design/rows/design_n4_admission.md`), whose cure (`weave_gate.relaxed_kinds`) was scoped to the
four-voice (home-apex) weave. Bach, this same gate over his three-part sinfonias (canonical.db, 14 movements, 8,700
notes): masked_resolution 1.92, unprepared_dissonance 1.46, exposed_second_over_sustain 0.61 per 100 notes, 22 masked
resolutions in bars 1-4 -- every sinfonia refused many times over. (The organ trios BWV 525-530 read as five
actuators in canonical.db, parallel perfects 45 per 100 notes: doubling actuators, not a three-part reading; not used.)

**Design.** Every weave's block and final gates admit the piece standard's cadence-scoped kinds off its interior
cadences (`relaxed_kinds()`, no home-apex switch); inside one they stay hard; the whole-surface edits stay strict on
what they add (`standing_faults`). The two-voice generation gates are untouched (they pass no relaxation). One
critique round skipped: the design is fugue4 step 5's, approved and measured, with its scope widened on a measured
Bach precedent.

**Registered prediction** (R17 in the tree; screen against `output/fragen/screen/r17` + `r9`):
- fugue4 C 1 byte-identical (it already relaxed); invention C 1 (control) byte-identical.
- The three-part pieces' walks collapse: most play an EARLIER subject than today, so most move wholesale.
- Every compose under three minutes, organ_trio C 2 / C 5 included.
- Error count 0 everywhere (the checker silences masked / unprepared off a cadence and warns the exposed 2nd).
- The admitted kinds per 100 notes stay under Bach's sinfonia rates (1.92 / 1.46 / 0.61).
- Hard stops: an error; a fault class the r17 pieces never show; a compose over three minutes.

**Built and screened (2026-10-06, not committed).** The prediction held on every number: fugue4 C 1 and invention C 1
byte-identical; every three-part piece plays an earlier subject (draw offsets 11 / 82 / 79 / 31 / 2 / 30 -> 3 / 2 / 8
/ 7 / 1 / 2 for organ_trio C 1 / C 2 / C 5 / C 6, sinfonia C 1, trio_sonata C 2), so each moves wholesale; every
compose 52-68 s (organ_trio C 2 / C 5 included, R17 in the tree); 0 errors; admitted per 100 notes masked 0.50-1.23,
unprepared 0-0.25, exposed 2nd 0-0.46, all under Bach's sinfonia rates.

**Bob (blind, one reader per piece, each new piece beside its old): all four NOT FIT, before and after.**
- Shared (inherited, the form's): the abrupt key change at bars 19-20 (no pivot), the last third replaying bars 4-6,
  the treadmill at bars 36-37, the restruck clipped ending, unisons between players, the pedal never leading after 8.
- Gone with the change: organ_trio C 2's rocking-second noodling in every part and the manuals jammed in bar 3;
  trio_sonata C 2's bent countersubject in the cello (bars 8, 24).
- NEW: organ_trio C 2 -- bass leading tones abandoned (D#2 up a diminished 7th to C3, bars 13-14; F#3 down an
  augmented 2nd to Eb3, 23-24; Eb3-A2 tritone, 20 and 24), a raw unprepared clash on the bar-16 downbeat, manual 2's
  register leaps; trio_sonata C 2 -- a diminished-third clash (bar 4), a struck false relation (bar 32), the subject
  tail bent to D#-C four times (bars 4, 29, 32, 35).
- **Hard stop: the first follow-on fault.** Several new faults are the very kinds the relaxation admits (an abandoned
  resolution, an unprepared clash). Bach's aggregate rate is not a demonstration of each named instance; the release
  question is his. Also: the short walks put subject_C_1029_05 in three of the six pieces (organ_trio C 1, C 2,
  trio_sonata C 2) and subject_C_1055_24 in two.

**RELEASED (2026-10-06, his word: "release and commit").** Read against the gate itself: the faults the relaxed gate
admits in the two new pieces (organ_trio C 2 bars 2, 14, 37; trio_sonata C 2 bars 2, 13, 24, 33 -- all between the
upper parts) are ones Bob did NOT name. The new faults he named (the bass leading tones of bars 13-14 and 23-24, the
bar-16 clash, the bar-32 false relation, the bent subject tail) are not admitted kinds -- they pass the strict gate
too -- and each has a sibling class in the old pieces (the abandoned F# into the G-minor cadence and the grinding
unprepared harmony of organ_trio C 2; the B-against-Bb clash and the bent countersubject of trio_sonata C 2):
inherited by class. R17 and the every-weave gate land together; R1 (DEVICE_SUBSTITUTED refused) is next on R17.
Next, his "spread them": neighbouring seeds' walks start far apart in the pool on the woven genres only (S21).

## 21. Spread the woven seeds (2026-10-06, his "spread them", woven genres only)

**Measured.** Once the walks shrank to 1-8 subjects, neighbouring seeds converged: `subject_source_dcp_select._select_row`
starts a seed's walk at pool index `seed`, so seeds 1 and 2 start one row apart and walk forward into the same first
admissible subject (organ_trio C 1 and C 2 and trio_sonata C 2 all play subject_C_1029_05; C 5 and C 6 both play
subject_C_1055_24).

**Design.** A draw from the THREE-LINE frame (`min(thematic_voices, WEAVE_LINE_COUNT) == WEAVE_LINE_COUNT`: exactly the
woven draws) starts its walk at `seed * round(n * 0.618...) mod n` -- the golden-ratio stride, which spaces consecutive
seeds as far apart in the pool as any fixed stride can; the walk past a refusal is unchanged (`+ draw_offset + k`).
Every two-line draw keeps `seed` (inventions, duettos, every other genre: byte-identical).

**Registered prediction** (screen against `output/fragen/screen/g3`): invention C 1 byte-identical; every woven piece
(fugue4 C 1 included) draws a different first subject and moves wholesale; no two of organ_trio C 1 / C 2 / C 5 / C 6
share a subject; every compose under three minutes, 0 errors. No new fault class: the change picks a subject, it
writes no note. Hard stops: the control moving; an error; a compose over three minutes.

**First compose, a surprise.** fugue4 C 1 refused in 10 s: its new first subject (prize_C_1549_289) is one fugue4's
development draw cannot place ("64 draws ... met none of the six conditions", the planner wall
`docs/Tier3_Design/rows/design_n4_admission.md` S2 records). R17 refused a SUBSTITUTE the planner refuses, but the DRAWN subject's
planner refusal still ended the piece -- an asymmetry the spread exposed. **Amended:** a woven piece's drawn subject is
substitute 0 (`driver_weave.first_plannable`): compose plans the first subject the planner can plan, its plan traced
as before (recorded, replayed in order), and the weave walks on from that offset. Every other piece plans its drawn
pair, refusal ending the piece as always. **Prediction for the amended tree:** fugue4 C 1 composes; the other seven
`.note` byte-identical to the first s21 compose (their first subjects plan).
*Since 2026-10-09 the ROUTE is a condition too* (`driver_route`, `data/mined/_readme.md`, the 2026-10-09 re-mine): when
no subject plans a DRAWN three-key development route (`driver_weave.plannable` returns None), compose restarts with
the one-shorter route pinned (`development_keys: 2`, recorded in the `.brief`); a pinned or two-key route no subject
plans is refused as before (`form_refusal`). `first_plannable` keeps the plain refusal for the census tools.

**Built and screened (2026-10-06).** The amended tree met the prediction: fugue4 C 1 composes (prize_C_1553_303), the
other seven `.note` byte-identical to the first s21 compose, invention C 1 byte-identical to master. Subjects:
organ_trio C 1 / C 2 / C 5 / C 6 play prize_C_1503_218 / prize_C_1547_96 / subject_C_1075_58 / prize_C_1506_280 --
four different (C 6 lands on the subject he chose for the organ trio, 2026-10-05); sinfonia C 1 shares C 1's (one
seed, two genres); trio_sonata C 2 subject_C_1071_82. Every compose 12-94 s, 0 errors.
- **The planner walk is bounded (`_PLAN_WALK_CAP` = 8).** Measured over fugue4 and organ_trio seeds 1-24: a plannable
  seed's first plannable subject lies at draw offset 0 or 1 (39 of 39); an unplannable one (fugue4 12, 13, 20-22;
  organ_trio and trio_sonata 12, 20) plans no subject within 40 -- its key journey holds no development (organ_trio
  12: key areas 4-4-4-3-4-3 bars for every subject). Unbounded, such a seed walked 256 plans (~5 min) to the refusal
  it used to reach in 2 s; bounded it refuses in 12 s, and no measured seed changes outcome (fugue4 C 1 recomposed
  byte-identical).
- **Tier C follows compose:** `tests/woven_real_plans.woven_plan` plans the first plannable subject
  (`first_plannable`), its substitute the next plannable one; `common.testing.spun_plans.drawn_prefix` is compose's
  prefix up to the plan. K1 no longer requires a woven plan to plan a slid entry: his R5 deletes start_offset /
  overhang / carry for woven plans, and no seed 1-24 of the three-part genres plans one under the spread.
- **No Bob read:** the change picks which subject plays and writes no note; the pieces' fault classes are the engine's,
  read at S20.

## 22. R1 on R17 -- a device station yields its device or nothing (2026-10-06, night)

**Re-measured on today's subjects (`output/fragen/screen/s21b`).** DEVICE_SUBSTITUTED is recorded in 5 of the 7 woven
screen pieces, not S18's 2: organ_trio C 1 (bar 8), C 2 (bar 8), C 6 (bar 8), sinfonia C 1 (bar 7), trio_sonata C 2
(bar 8) -- every one the PLANNED INVERSION after the exposition, sounded as a plain statement. fugue4 C 1 and
organ_trio C 5 seat every planned device. LEVEL_SUBSTITUTED (R4, "not yet") stays in 5 pieces, untouched.

**Design (as S18's revert left it, re-read against today's `driver_weave`).** `weaver_station.entry_candidates` at a
device station (stretto / inversion / mirror stretto) yields the device's candidates and returns: no plain statement
as its substitute. The search then backtracks into the blocks before the station; if no prefix seats the device the
weave refuses (`None`) and `_weave_body_substituting` draws the next subject, which plans its own devices (R17). A
station whose device has no candidate at all is `Unplaceable` (refused at once); one whose every candidate faults
against every prefix spends the search's node budget (20,000) before refusing -- the cost this step measures.
`first_plannable`, the `first` offset and `_PLAN_WALK_CAP` are unchanged: R1 acts inside the weave, after the plan.

**Registered prediction (before the confirming compose; screen `r1b` against `s21b`).**
- invention C 1 (control), fugue4 C 1 and organ_trio C 5 BYTE-IDENTICAL: the first successful depth-first path is
  unchanged where the accepted path seats every device (only dead-end subtrees are removed).
- organ_trio C 1 / C 2 / C 6, sinfonia C 1, trio_sonata C 2 move: each either keeps its subject with an earlier block
  re-chosen so the inversion seats (notes move from that block on), or -- I expect most, since an inverted subject
  against the PLAIN countersubjects faults inside its own block whatever precedes it -- refuses the subject and plays a
  later draw (moves wholesale).
- 0 errors; no DEVICE_SUBSTITUTED line in any trace; every planned inversion in a moved piece sounds as an inversion.
- The cost: each subject refused at its inversion burns up to the full node budget. If that exceeds the three-minute
  rule on a piece, it is the measurement his "measure the refusal cost first" asked for, reported, not tuned.
- Hard stops: the control or fugue4 C 1 / organ_trio C 5 moving; an error; a compose over three minutes; a fault
  class the s21b pieces never show (Bob).

**First compose (`r1b`), measured.** invention C 1, fugue4 C 1, organ_trio C 5 byte-identical (as predicted). The
five inversion pieces redrew, as predicted for most -- none kept its subject: sinfonia C 1 walks 0 -> 5
(subject_C_1360_224), organ_trio C 1 0 -> 4 (subject_C_1226_223), organ_trio C 6 20 -> 40 (subject_C_1467_320),
trio_sonata C 2 1 -> 18 (subject_C_1221_119), each 0 errors, no DEVICE_SUBSTITUTED line, every compose 32-148 s. The
cost is SMALL, against my prediction: a subject refused at its inversion is refused at once -- organ_trio C 2's
walk logged 22 `Unplaceable` refusals ("the bar-8 inversion entry ... has no candidate ... under any earlier choice")
against 2 exhausted searches; the inverted subject cannot SEAT in its lead part's band, so the station's
novelty-blind stream is empty and the search never spends its node budget.

**A surprise, a full stop: organ_trio C 2 RAISED** at draw 24 (subject_C_1234_129), `weave_realise`'s final veto
assert: "a vetoed pair of players fuses or collides after the rest pass: ((35, 0, 2),)". Not R1's: R1 only chose the
subject. Diagnosed (subject pinned, the final surface dumped): an ACCENTED-OCTAVES chain (`weave_veto.accent_octaves`)
between the treble and the pedal on the half-bar accents of bars 36-37 -- D5/D2, D5/D3, G5/G2. The search left the
pedal's D2 HELD in pitch across the first two accents (the pair did not move: no chain); `weaver._demud` then lifted
the second D2 (38 < the muddy floor, 40) to D3, the pair moved, and the third moving octave completed the chain.
ROOT: the demud keeps a lift that adds no GATE fault but never reads the woven VETO, while the rest pass reads both
(its own fix for organ_trio G seed 1 bar 14); the rest pass then refuses every clip (the standing hit), and the
final assert blamed the rest pass. A defect in reach: fixed, not filed.

**The cure (built):** `_demud` keeps a lift only when it adds no gate fault AND leaves the surface veto-clean -- the
rest pass's rule; the final assert's message names both post-search edits. Must-reject fixture
`weave_demud_test.check_refuses_a_lift_that_makes_accented_octaves` (the same shape: a held D2 under D5 D5 G5 accents;
the lift refused under the veto, made without it).

**Prediction for the cure (screen `r1c` against `r1b`).** Every piece that composed in `r1b` byte-identical: a kept
lift that adds a veto hit leaves a hit standing on the final surface, so any such piece would have raised.
organ_trio C 2 composes on subject_C_1234_129 (draw 24), its bar-36 pedal D2 sounding as written, 0 errors. No other
genre moves: the veto is empty on every formation with no shared home (`weave_veto`), and the demud runs only on the
weave.

**Built and screened (`r1c`), the prediction met.** Every piece that composed in `r1b` is byte-identical; organ_trio
C 2 composes on subject_C_1234_129 (draw 24, 670 notes, 0 errors, 160 s), its bar-36 pedal D2 sounding as written.
No DEVICE_SUBSTITUTED line on any of the eight. Walks (draw offset played, `s21b` -> `r1c`): sinfonia C 1 0 -> 5,
organ_trio C 1 0 -> 4, C 2 0 -> 24, C 6 20 -> 40, trio_sonata C 2 1 -> 18; fugue4 C 1 4 and organ_trio C 5 14
unchanged. Every compose 16-170 s.

**Bob (blind, one reader per piece, each new piece beside its `s21b` piece under one prompt): organ_trio C 2 and
trio_sonata C 2 -- NOT FIT, before and after.**
- Inherited (both versions name the class): the bars 19-20 key jolt with no pivot; the last third replaying the
  opening (subject at its bar-1 pitch again and again); parts parked on each other's notes (the manuals' knots, the
  flutes' rubs); the clipped ending (tonic on beat 3, restruck for one crotchet); the stamped cell at bars 36-37;
  register seams (a run dropped two octaves); the hammering pedal; lines circling in place; an unexplained dissonance.
- The change's own gesture, heard: organ_trio C 2's pedal inversion at bar 8 -- "the one genuinely good idea in the
  file"; trio_sonata C 2's flute 2 "inverted in bar 8", read as a real entry.
- One class neither old read names: a 6/4 CHAIN, the bass a fourth below a middle part on successive half bars
  (organ_trio C 2 bars 5-6 and 11-12, trio_sonata C 2 bars 30-31). Measured mechanically (lowest sounding part a
  fourth below another at >= 3 consecutive half-bar points, the pair moving): `s21b` 1 chain over the seven woven
  pieces (organ_trio C 2 bar 36, the bars Bob called "a competent falling sequence"), `r1c` 3 (organ_trio C 2 bars 5,
  11; trio_sonata C 2 bar 5). The episode engine writes it on both trees: inherited by class, carried to step 6 (the
  form faults) with the rest.
**RELEASED** under the inherited-fault rule (runbook S5): no fault class the change introduced. R1 is ON:
DEVICE_SUBSTITUTED is refused at its producer; LEVEL_SUBSTITUTED (R4) stays as it is.

## 23. R23 -- a minor D slot sounds its leading tone (2026-10-06, night; R1 on master `b24a3f0c7`)

**Measured (R15's "report now": how often it bites, screen `r1c`).** SLOT_RAISE_DROPPED in 6 slots of 4 of the 7
woven pieces, every one a dominant's leading tone attacked only natural: fugue4 C 1 bar 24+1/2 (Em V, D x2),
organ_trio C 1 bars 20 and 22+1/2 (Em V, D x4 and x2, the bass's D3 on the bar-20 downbeat among them), organ_trio C 2
bars 13+1/2 (G V/vi, D x2) and 24 (Gm V, F x5), trio_sonata C 2 bar 13+1/2 (G V/vi, one D on the slot's last
sixteenth). The other three woven pieces: none.

**Root (read off the six slots).** The woven material is the complex transposed to its station; it sounds its OWN
harmony, and the speller retrofits the plan's raise onto it. organ_trio C 2 bar 24 arpeggiates D-F-A (a minor v) in
a slot the plan calls Gm V, its upper line E-flat -> F: raising F makes that an augmented second (L007 reverts it),
the natural then suppresses every other F# of the slot (OD-3, one mode per slot), and the dominant sounds no leading
tone. Three standing rules meet there -- L007 (never an augmented second), OD-3 (no false relation in a slot) and R23
-- and for THIS material all three cannot hold. Bach, read for the falling case (`tools/research/probe_minor_dominant_descent.py`,
canonical.db, 11,507 minor key areas): over a bass on the 5th degree resolving to the tonic, a line falling from the 7th
degree to the 6th writes raised 7 -> raised 6 167 times, natural 7 -> flat 6 185, the augmented second 12; a natural
7th falling at a dominant bass sounds beside a raised 7th within the beat in 214 of 2,085. So Bach drops the 7th to
natural in a falling line freely -- the SLOT still sounds its leading tone (91.7% of his minor key areas, L010) -- and
neither a speller override of L007 nor of OD-3 is his practice.

**Design: a refusal at the weave's window gate (his R15: "R23 becomes a refusal as its own step"), not a speller
patch.** The search already admits a block only if it ADDS no fault to its window (`weaver_search._added_faults`);
its sounded spelling (`as_heard`, the raises the slots warrant) is what is gated. One more family joins the gate: a
grid slot whose chord's leading tone is a RAISED natural and whose target is MINOR (`V` in a minor key, a secondary
dominant of a minor degree -- `V/vi`, `V/v`, `V/iii`; never `V/V` in major) in which the window ATTACKS the natural
and never the raised pc (`weave/weave_leading_tone.py`, one definition the H2 check reads too, L017). The search then
takes another seat, level or march, or backtracks; a subject none of whose assemblies sounds its dominants' leading
tones refuses and the driver draws the next (R17/R1). Nothing is repaired and no note is invented: every note still
comes from a certified candidate. `spell_lines` is untouched (no engine-wide change; every non-woven genre unmoved).
- Vocabulary: a new member LEADING_TONE_DROPPED (that case, UNLAWFUL, cured at the weave gate, his R23).
  SLOT_RAISE_DROPPED keeps every OTHER dropped raise (a forward-approach raise over vi, a raise over i, a chromatic
  root) and stays PENDING, now under R15 (the grid-conformance tier): R23 rules only the dominant.
- What it does not address: the material/grid disagreement itself (H3, R15 "report now"), of which this is one
  symptom; and a slot that sounds NEITHER form of its 7th (the chord without its third) -- R23 was asked of the
  suppression case.
- Known cost: "added" is judged on the window, so a block that attacks a natural in a slot a LATER block would have
  completed with the raise is refused early (a missed assembly, never an admitted fault). Rare where blocks meet at
  half bars; the walks measure it.

**Registered prediction (screen `r23` against `r1c`).**
- invention C 1 (control) byte-identical; sinfonia C 1, organ_trio C 5, organ_trio C 6 byte-identical (no dropped
  leading tone on their accepted path; only dead ends are pruned).
- fugue4 C 1, organ_trio C 1, organ_trio C 2, trio_sonata C 2 move -- from the block holding the dropped slot, or
  earlier where the search backtracks -- or redraw their subject. Each sounds the leading tone in every minor D slot:
  zero LEADING_TONE_DROPPED lines; SLOT_RAISE_DROPPED lines only for non-dominant raises (none today).
- 0 errors; every compose under three minutes. No interior-cadence stamp is refused for it (the cadence stage writes
  its V with the leading tone).
- Hard stops: the control or one of the three unmoved pieces moving; an error; a compose over three minutes; a walk
  that explodes (the refusal storming); a fault class the r1c pieces never show (Bob). Provenance: his ruling names
  the fault, so E011's 2% bar does not apply.

**Built and screened (`r23`), the prediction met.** invention C 1, sinfonia C 1, organ_trio C 5 byte-identical;
organ_trio C 6 byte-identical (`r23c6`: killed at 180 s beside seven other composes, 168 s alone -- the gate's added
read costs 3-5% on every piece, and R1's walk of 40 left C 6 at 170 s). fugue4 C 1, organ_trio C 1, C 2 and
trio_sonata C 2 keep their subjects and move only round the dropped slots (36 / 82 / 42 / 12 `.note` lines: bars
20-25, 18-25, 12-13 + 24-27, 12-13); 0 errors; no LEADING_TONE_DROPPED and no SLOT_RAISE_DROPPED on any piece.

**Bob (blind; fugue4 C 1 and organ_trio C 1, each beside its `r1c` piece): NOT FIT before and after, every fault in
the moved bars inherited by class** -- the unresolved dominant, bassless downbeat and fusing upper pair at bars
19-21 (fugue4, both); a leading tone that leaps away (fugue4 new bar 24 beat 3, the R23 slot now sounding its D#,
which the reader hedges as "defensible"; old bars 25-26); leading tones abandoned and a part snapping two octaves
(organ_trio new bars 18-23, old bars 18-19 and 23-24); the turn figure noodling in both manuals; unisons; a doubled
leading tone (organ_trio new bar 22, and bar 15, which R23 did not move). **RELEASED.**

## 24. The stretto step (R2, R3, R19) -- measured first (2026-10-06, night)

**The screen is too thin:** of the eight screen pieces only fugue4 C 1 plans a stretto (the three-part genres' seeds
draw subjects whose plans hold none). **Census: fugue4 C seeds 1-24** (R23 tree, `output/fragen/stretto_census/f4_C`,
16 workers): 19 compose (12, 13, 20-22 are the unplannable seeds of S21), 43 planned strettos (23 mirror, 20 plain).
- **R3, HEAD_STRETTO: 43 of 43.** Every follower is cut to a head (`weave_line.breathe_tail`, kept 7-9 of 10 notes).
- **R2, DELAY_RECHOSEN: 19 of the 20 plain strettos** (none of the mirrors: `mirror_candidates` already plays the
  plan's certified delay). The planner certifies plain delays of 1/8, 3/16, 3/8 and 1/2 (the subject library's
  `stretto_offsets`); the weave's own table probes only `weave_stretto._DELTAS` = 1/4, 1/2, 3/4, so 1/8, 3/16 and 3/8
  can never sound today.
- **R19, STRETTO_PARTS_FIXED: 26 of 43.** The weave leads every stretto from part 3 (the foundation) and answers in
  part 0 (`stretto_parts`); the plan's lead is any part (fugue4's lead strategy fixes no stretto lead -- only the
  rotation genres' plain strettos are planned on the foundation, `entry_planner_sequence.woven_strettos`).

**What this says about the design.** The three rulings are one rebuild of the stretto station, not three patches:
(a) a stretto on ANY planned lead needs a follower the plan names and a geometry the weave can certify (today's
table certifies one pair, foundation-leads / first-part-follows, with the dwell BETWEEN them -- a lead on an inner
part has no part between it and an outer follower); (b) the plan's delay replaces the table's walk (as the mirror's
station already does); (c) a whole follower overhangs its bar by the delay, and the end-anchored march after it
(`_next_chunk`) then leaves a general pause of up to a half bar in every other part -- the very gap `breathe_tail`
was written to avoid -- unless the next block may enter its free parts at the bar while the follower's part enters
after its last note. Under R1 a stretto that cannot be built as planned refuses the subject, so on fugue4 -- where
every seed plans two to four strettos and every one deviates today -- the cost of a wrong design is every fugue4 seed
refusing. Design owed before code: S25.

## 25. The stretto step -- design (R2 + R3 + R19, one rebuild of the stretto station; written before code)

**The goal.** A planned stretto sounds as planned -- the plan's lead part (R19), the plan's certified delay (R2), the
follower's WHOLE subject (R3) -- or the station has no candidate and the subject is refused (R1). Nothing else of the
weave changes.

**What already exists and is kept.** The subject library certifies each stretto delay as INVERTIBLE-consonant (the
two subject lines consonant either way up: `entry_planner_treatment.certified_stretto_delays`), so a stretto on any
pair of parts is certified at the line level; the weave certifies the surface (seat, supports, gate) at deployment, as
the mirror station already does for its delay. The supports' register law already reads any side of a weaving pair
(`weave_dwell.dwell_lane(side=...)`, `support_side`: ABOVE, BELOW or BETWEEN), as the marches use it. The level ladder
(`_levels`, R4 "not yet") is unchanged.

**The design, four parts.**
1. **Parts (R19).** The lead is `entry.lead_voice`. The follower is the weave's choice, the plan naming none: every
   other part in a fixed order, the part FARTHEST from the lead in the vertical order first (two subjects as far apart
   as the texture allows -- Bob's collisions are subjects parked on each other), a tie to the lower part (the bass
   answering carries the harmony). Every remaining part supports on its own side of the pair (`support_side`), one
   held tone in its `dwell_lane(side=...)` lane: a three-part stretto `dwell_note`, a four-part one `dwell_pair` (both
   take lanes). `stretto_parts` (foundation leads, first part follows) goes; the coordinate still records
   `(lead, follower)` and `sounded_strettos` writes them onto the plan's entry as today.
2. **Delay (R2).** `entry.delay`, the plan's certified delay, for a plain stretto exactly as for a mirror one. The
   weave's own table (`stretto_entries`, `_DELTAS` 1/4, 1/2, 3/4) no longer chooses; the gate decides the planned
   delay at each level. `stretto_entries` and `_DELTAS` are deleted if nothing else reads them (the Unplaceable
   assert that cross-checks the table goes with them).
3. **The whole follower (R3).** `stretto_notes` drops no tail: the follower states every note of the subject (the
   mirror's answer every note of the inversion), ending `delay` after the lead.
4. **The bar after it.** Today `_assemble`'s gap fill starts the march at `_end(prefix)` (the latest note-off) and
   end-anchors it, so a follower ending `delay` past the bar leaves EVERY other part silent until the next half-bar
   chunk -- a general pause of up to a half bar, the gap `breathe_tail` was written to avoid. New, scoped to this case
   only: when the single part sounding past all the others ends a note OWNED by a planned stretto entry
   (`weave_record.owned`), the gap fill reads the others' end (the bar) as its cursor, and the march's notes in the
   follower's part that would start before the follower ends are not placed (that part enters the march late -- an
   entry breath at its head; the gate decides the rest). Every other gap fill is unchanged (`_end(prefix)`), so no
   stretto-free piece can move. A fixed station (an entry, a stamp) right after a stretto still refuses an overlapping
   part (`overlaps`, monophony): the search backtracks, and a subject whose every stretto collides refuses (R1).

**What it does not address.** A planned FOLLOWER (the plan names only the lead); whether the inner-part leads Bach
writes are the ones the rotation law picks (a planner question); the march's late entry in one part is a new texture
nobody has heard, so it goes to Bob.

**Registered prediction (fugue4 C seeds 1-24 against the S24 census, and the screen against `r23`).**
- No DELAY_RECHOSEN, HEAD_STRETTO or STRETTO_PARTS_FIXED line on any composed piece; their three strict xfails
  (`woven_fidelity_weave_test`) pass, so they become plain tests, and the three members become UNLAWFUL.
- Every piece without a planned stretto byte-identical: invention C 1, sinfonia C 1, organ_trio C 1 / C 2 / C 5 / C 6,
  trio_sonata C 2 (none plans one).
- fugue4: every composing seed moves from its first stretto bar on (bars 14-25), or refuses its subject and redraws.
  Expected: the mirrors (already at their planned delay) mostly seat; the plain strettos at 1/8 and 3/16 delays are
  the risk -- a delay that close is a canon at the sixteenth, which the gate may refuse on every level, and then the
  seed walks. If more than a third of the 19 composing seeds stop composing, that is the wall, recorded and abandoned.
- 0 errors; every compose under three minutes.
- Hard stops: a stretto-free piece moving; an error; a compose over three minutes; a fault class the census pieces
  never show (Bob, one moved fugue4 piece beside its census piece).

**The critique (one round, a build critic with the code; folded).** No FATAL; four MAJORs, each folded:
- **A support BELOW both subjects is the bass, and the dwell law treats it as an inner part.** `dwell_candidates`
  bars the head's pitch class (`bass_pc = min(harmony) % 12`, the "doubled root" reason assumes the support sits above
  the bass), so a foundation support under an inner lead could never stand on the root. Fold: a BELOW support is read
  as the lowest voice -- the head's pitch class admitted (it is the bass's root), fourths never against it (the rule
  `_consonant` already applies to the lowest pitch). BETWEEN and ABOVE keep today's law.
- **E8 and the rest check still expect a breathed follower** (`woven_device_fidelity_stretto._e8`: `n -
  breathed_tail(delay)`; `woven_rest_fidelity` does not owe the follower's tail). Fold: both read the whole subject;
  HEAD_STRETTO, DELAY_RECHOSEN and STRETTO_PARTS_FIXED become UNLAWFUL with their producer the stretto station.
- **Dropping march notes after the fact breaks the march's dwell law** (a copy without its support, or a weaving
  line lost) and would be logged as SILENCE_DROP. Fold: the march is told which part is BUSY until when (the
  follower), and in the copies that overlap the follower's tail that part takes no march role -- its sounding subject
  tail is that copy's held support, as `runners` already exclude a part from support (`weaver_episode` orders). The
  march's other parts start at the bar; the busy part's march notes begin with the first copy after its tail.
- **A whole follower that overlaps the next FIXED station is found only by exhausting the node budget** (the
  station yields candidates, so `Unplaceable` never fires; #0376's slow refusal). Fold: the station is given the
  next fixed onset (the next entry or interior stamp) and yields no stretto whose follower would still sound there;
  the novelty-blind probe gets the same horizon, so a stretto with no room is `Unplaceable` at once (refused, redraw).
- MINOR, folded: a second stretto with the same lead, delay and level hits the novelty skip with no repeat backstop
  (`weaver_station.py:150`) -- the stretto stream gets the statements' novel-then-repeat order. MINOR, carried: lanes
  are bounded by the two head pitches, so a rising subject may cross a support above it (the gate has no crossing
  check; Bob reads it).
- Readers of what changes: `stretto_entries` / `stretto_parts` / the between-pair dwell assert are read by six test
  files and by `weave_plan.compose_example_a`, the ear-approved Example A demonstration (weave_realizer_test,
  tools/weave_compose.py). Additive: `stretto_notes` keeps its breathed-tail form for Example A; the plan-driven
  station asks for the whole follower and the planned parts.
- The prediction, corrected: with fugue4's lead strategy the plain strettos' leads already vary, and the mirrors
  change parts AND gain the whole follower, so "the mirrors mostly seat" is not assumed -- every stretto is at risk.
  In a three-part weave an inner lead ties; the bass follows and the treble supports above (the bass silent for the
  first `delay` of the entry). Stretto-free pieces stay byte-identical: every change is gated on a planned stretto.

**Built and composed once (not committed).** Screen `r25` against `r23`: the seven stretto-free pieces
byte-identical (organ_trio C 6 against `r23c6`); fugue4 C 1 keeps its subject (draw 4), its bar-18 mirror led by part
0 as planned (follower part 3, 1/8) and its bar-30 stretto at the planned 1/2 (part 3 then part 0), whole followers,
0 errors, no DELAY_RECHOSEN / HEAD_STRETTO / STRETTO_PARTS_FIXED line. Census `f4_C_s25` against S24: **16 of the 19
composing seeds compose, every one of their 39 planned strettos sounding exactly as planned, 0 errors**; 10 keep
their subject, 6 redraw (seeds 8, 10, 11, 15, 19, 24).

**HARD STOP: seeds 3, 5 and 9 refuse their whole pool, each in about five minutes (over the three-minute rule).**
Diagnosis (seed 3 composed alone, 4 min 50 s, 34 distinct subjects refused -- 8 at "the bar-15 mirror_stretto entry
has no candidate", 11 at the bar-9 inversion, 9 by the planner): the PILE. The planner places a statement on the very
next bar after the mirror stretto (seed 3: mirror bar 15 led by part 3, statement bar 16 led by part 0; seeds 5 and
9: mirror bar 17, statement bar 18, the same leads), the form #0500's `overhang` / `start_offset` were built for: the
next entry starts LATE in the follower's part. His R5 deletes those fields from woven plans, and the station's
next-onset check (the critique's MAJOR 5, folded as "no stretto whose follower still sounds at the next fixed onset")
then leaves a whole follower no room at all in a pile -- every follower overhangs bar 16 -- so the station is
`Unplaceable` for every subject of these seeds' form. The check is too strict, not R3: only the part that LEADS the
next entry (or a stamp, or the body's end) must be free at its onset.

**The amendment (not built; the second compose on this change is a hard stop, so it waits for his word).** (1) A
stretto may overhang the next ENTRY in its follower's part when that part is not the entry's planned lead; it must
still end by an interior stamp, by the body's end, and by the next entry wherever the follower IS that entry's lead.
(2) That next entry then seats the follower's part late: the statement stream already offers each companion a
dovetail displacement (`_seat_candidates`, the Displacement table: 1/4, 1/2, 3/4), and the monophony check refuses
every seating that would run into the tail, so the search takes the first displaced seating that clears it -- the
weave's own realisation of the late entry #0500 planned, with no plan field (R5). (3) The follower order is
unchanged; a follower that is the next entry's lead is simply refused there by (1). Prediction for the amended tree:
the amendment only ADDS candidates (followers that overhang a following entry), so a piece moves only where a stretto
is followed by an entry inside its overhang and an earlier follower in the order is now admitted there -- the screen
(one stretto piece, no pile) byte-identical, each census seed byte-identical unless its trace shows such a pile;
seeds 3, 5, 9 compose (their S24 subject or a near draw), each under three minutes; no stretto deviation anywhere;
the displaced companion is a new texture (Bob).

**The amendment, built and composed (his word "build the amendment", 2026-10-06).** `StrettoRoom`
(`weaver_station_stretto`): every part ends by the HARD horizon (the next interior stamp, the body's end, or the next
entry when it is itself a stretto); a next STATEMENT or INVERSION is a SOFT horizon, which every part but the
follower must clear, and the follower may overhang only when it is not that entry's lead and a certified dovetail of
at least the overhang (`weave_displace.displacements`) can start its part late. The search builds it per station
(`weaver_search_steps.stretto_room`). Screen `r25b`: all eight byte-identical to `r25` (as predicted: no pile there).
Census `f4_C_s25b`: **all 19 plannable seeds compose, all 41 planned strettos as planned, 0 errors, the batch in
2 min 16 s**; 13 seeds byte-identical to `f4_C_s25`, 3 moved (8 and 24 back on their S24 subjects, 15 another
draw), seeds 3, 5, 9 compose again (draw 12 / 4 / 6 -- the prediction's "near draw" was wrong for seed 3). The pile
sounds as designed: seed 3's bar-15 mirror is led by part 3 and answered by part 1 (part 0, the farthest, leads bar
16 and is refused there), and bar 16's statement starts part 1 late, after the tail.

**Bob (blind; fugue4 C 1 beside its `r23` piece, seed 3 beside its S24 piece): NOT FIT before and after, every class
inherited.** fugue4 C 1 moved only bars 18-21 and 28-32: the old bar-18 collision (the bass subject through held
B3/G3) is gone; the bar-30 stretto's held-support collision narrows from two held notes to one (E3); the bar-20
tangle and an unclear cadence bass are the old piece's too; bar 8 (named new) did not move. Seed 3: collisions, the
stamped filler figure, floorless cadences, the plunging top line, a crowded register at bar 16 (the pile, where the
late entry now sits; the late entry itself is not faulted) -- each class in the old read. One note for his ear, not
a released fault: the bar-28 stretto now sounds his R2 delay of 1/8, an octave canon a quaver apart, which the reader
hedges (low-medium) may read "as a stammered doubling" rather than two entries. **RELEASED.**

## 26. R5 -- `start_offset`, `overhang`, `carry` not populated on woven plans (2026-10-06, night; his "DELETE FOR WOVEN")

**Where they come from.** One grant: `entry_planner_build.entry_handoff` gives a DELAYED entry (a stretto, a mirror
stretto) an `overhang` and `carry` wherever `may_overhang` holds -- `entry_planner_spans`' development walk
(`slide_chain_admissible`) and its peroration entry. That overhang SLIDES the next development entry
(`EntrySpec.start_offset`, via the walk's `slides`) or the following episode (`EpisodeSpec.start_offset`,
`episode_planner_build._entry_overhang_into`). On the woven path the weave reads none of the entry fields (they are
R5's pending fields in `woven_plan_fields`), but `weave_march_plan.march_windows` reads `EpisodeSpec.start_offset`:
an episode's window opens that late, and only a march chunk wholly inside it takes the plan's copy levels.

**Design.** On a woven plan neither gate grants an overhang (`woven` reaches `_append_development_entries` and
`_append_peroration_entry`), so `overhang` and `carry` stay zero, no entry is slid, and no episode opens late. The
pile's bar layout (`pile_waves`) is untouched: R5 deletes the fields, not the form. The three entry fields leave
`PENDING_FIELDS` (now empty on every woven plan, the contract's case (b)); START_OFFSET_IGNORED becomes UNLAWFUL, its
producer the planner's gate. Every non-woven plan is unchanged (the gate reads `woven`).

**Registered prediction (screen `r26` against `r25b`; the fugue4 census against `f4_C_s25b`).**
- Every piece with no planned stretto byte-identical (no delayed entry, so nothing was ever granted): invention C 1,
  sinfonia C 1, organ_trio C 1 / C 2 / C 5 / C 6, trio_sonata C 2; non-woven genres untouched by construction.
- A stretto piece moves only in the march chunks of an episode that FOLLOWS a stretto: its window now opens at the
  bar line, where the stretto step's gap fill already starts the march, so a first chunk that took the parity
  backstop may now take the plan's levels. AND (found reading `entry_planner_build` before the build) the planner
  judges each delayed candidate -- its delay, register and lead drop -- by rendering it with the BLOCK renderer, which
  with no overhang granted breathes the follower at the bar; so a woven stretto's planned DELAY may change where a
  shorter delay's breathed render passes the planner's gate first. The weave reads that delay (R2), so such a stretto
  moves wholesale. Expect a minority of fugue4 seeds to move, at their strettos and the episodes after them.
- 0 errors; no START_OFFSET_IGNORED line; every compose under three minutes; the contract test (`woven_plan_contract`)
  passes with the three fields gone from PENDING_FIELDS.
- Hard stops: a stretto-free piece moving; a note moving outside an episode that follows a stretto; an error.

**Built and composed once.** The registry: the three fields LEFT `PENDING_FIELDS` (the contract's own protocol: its
strict xfail XPASSed once they were no longer populated), so a populated one on a woven plan is an unrecorded
whitelist breach (`woven_plan_contract_test.check_r4_refuses_a_non_zero_offset_unrecorded_r5`); START_OFFSET_IGNORED
unlawful. Screen `r26` against `r25b`: the seven stretto-free pieces byte-identical; fugue4 C 1 moves bars 30-32
only: the episode after the bar-30 stretto now takes the plan's copy levels (its bar-32 chord_not_stated report
gone), and one breath of the rest pass moves inside bar 30's subject run (G3 -> F3 keeps the clip), the rest pass
dividing a cell that runs from the stretto into the episode -- a whole-surface pass my "outside an episode" stop had
not counted. Census `f4_C_r5b` (single-worker processes, 16 at a time, BLAS threads capped -- the machine lock held
by another session's 9-hour sweep, run on his word): all 19 plannable seeds compose, 0 errors, no stretto or R5
deviation, every subject and every exhibition (treatments and delays) unchanged -- the planner's judge chose the same
delays.

**Prediction miss: ALL 19 seeds moved (29-189 `.note` lines), not "a minority".** The mechanism is the predicted
one -- moves at and after the strettos, plus upstream blocks the search backtracked through (seed 16 bars 9 and 13) --
but every fugue4 seed plans two to four delayed entries, each of which used to open the episode after it late, so
every seed had a window to move. I estimated the prevalence without counting it. No code changed in response.

**Bob (blind; fugue4 C seeds 4 and 2, each beside its `f4_C_s25b` piece): NOT FIT before and after, every class
inherited.** Seed 4 (moved bars 18-39): collisions, register cliffs, the static form, repeated notes, the weak cadence
at bars 24-25 and the bar-40 parallels are the old read's too (the bars 9-15 churn did not move); one new instance in
the moved bars -- the top two players fused into one line doubled at the octave at bars 38-39, round the peroration
stretto -- whose class (octave doubling into the close) the old seed 2 shows at bars 37-38 and the old seed 4 as
unison fusion at bars 13-15. Seed 2 (moved bars 15-25, 36-37): the key cut at 19-20, collisions, doubled leading
tones leaping away, unresolved dissonance, the clipped ending, the leaderless episodes and the bar-35 stretto heard
"as a stammer" are all the old read's; the old consecutive octaves into the cadence (bars 37-38) are not named in the
new. **RELEASED.** For his ear, as at S25: a stretto at his R2's short delay (1/8, an octave canon a quaver apart)
reads to Bob as an echo or a stammer (seed 2 bar 35, seed 3 bar 28) -- the delay is the plan's, certified by the
library.

## 27. R16 -- `PartHomes` stored on the plan; a part's median held within a measured tolerance (2026-10-06, night)

**STORE (built first, a refactor).** `FormalPlan.part_homes`, drawn once in `formal_planner._finalize_plan` (the one
place a plan is born) on the brief's seed, empty on a scoring with no formation. The six stages that re-drew it from
the seed (`driver_weave`, `driver_woven_attest`, `driver_pipeline.cadence_notes`, `driver_spans`, the accompaniment in
`driver`, `spun_line_planned`) read `plan.part_homes`. Prediction: every `.note` and `.trace` byte-identical (the
draw is deterministic on the seed; nothing reads it differently).

**Measured before the tolerance** (`output/fragen/home_census`: organ_trio and trio_sonata C 1-24, master `923de68b6`,
39 plannable pieces, 117 drawn parts; the census's own definition of a home, the TIME-WEIGHTED median, against the
drawn centre): organ_trio parts sit 0 to 4 semitones BELOW their centres (typically 2); trio_sonata treble 1 sits
0 to +5 above, the bass 0 to +5 above, treble 2 0 to -7 BELOW (the two equal trebles pulled apart by the vertical
order). 113 of 117 lie inside the home window (centre +- half_width 5); the four outside are all treble 2 (trio_sonata
C 8, 14, 17, 19: -6, -6, -7, -6). P4 today measures a PLAIN note-count median, which hides those four (it reads
them -1 to -5): the check and the definition it reports against disagree. Bach supplies no tolerance directly -- his
home IS his median (`tools/research/promote_part_homes.py`) -- so the tolerance is the home WINDOW itself, the authored "fourth
each side" set from Bach's spread (D018 audit list), which the census shows the engine already meets in 113 of 117.

**TOLERANCE design.** (1) One definition (L017): `common.time_weighted.weighted_quantile`, the census's own
time-weighted quantile (`tools/research/nvoice_parts_homes._quantile` now imports it). (2) `weave/weave_home_median.py`: each
drawn part's time-weighted body median against its home window, no slack (`HOME_TOLERANCE` goes). (3) HELD: the
woven body refuses (`weave_realise.realise_notes` returns None, the honest refuse) when a drawn part's median leaves
its window, and the driver draws the next subject (R17 plans it) -- a whole-surface fact, so the refusal is the
body's, not a block's. (4) P4 reads the same function and becomes a check: a part outside its window is the new
member HOME_MEDIAN_OUTSIDE, UNLAWFUL, its producer `weave_realise.realise_notes` (his R16).

**Registered prediction (`home_census_r16` against `home_census`; the screen against `r26`).**
- Every organ_trio seed byte-identical (max deviation 4, inside); every trio_sonata seed whose treble 2 sits inside
  byte-identical; the screen's eight pieces byte-identical (their parts all inside).
- trio_sonata C 8, 14, 17 and 19 refuse their subject and compose a later one (moved wholesale), each under three
  minutes. Seeds at the window's edge (C 1, 3, 9 at +5 on the census's measure) may also redraw if the exact body
  span puts them past it -- the census read stopped two bars short of the close, the check reads the body.
- 0 errors; no HOME_MEDIAN_OUTSIDE line; no P4 report left.
- Hard stops: an organ_trio piece moving; a compose over three minutes; a walk that exhausts a seed's pool.

**Built and composed once (`home_census_r16` against `home_census`; organ_trio and trio_sonata C 1-24, run without
the machine lock on his word).** Every organ_trio seed that composed in both is byte-identical (20 of 20), so STORE
moved nothing; every trio_sonata seed byte-identical except C 8 and C 17, which redrew (subject_C_1029_05 ->
subject_C_1055_24, subject_C_1433_196 -> prize_C_1523_216), as predicted -- the edge seeds C 1, 3, 9 stayed. No P4 or
HOME_MEDIAN_OUTSIDE line on any piece. No Bob read: the change chooses which subject plays and writes no note (the
S21 precedent).

**HARD STOP, a pre-existing defect it exposes: the three-minute rule.** trio_sonata C 14 and C 19 (the other two
predicted redraws) refuse their subject once each (R16) and then walk into subjects whose weave neither assembles
nor proves itself `Unplaceable`: the search spends its 20,000-node budget, about 86 ms a node (half an hour), before
refusing. The same happens with NO R16 refusal on organ_trio C 11, C 15 and trio_sonata C 6, 15, 23, which never
finished in the baseline census either (their logs: a dozen fast `Unplaceable` refusals, then one subject grinding).
R16 is correct as built; the walk's cost is the node budget's, and it is the next step (S28): his standing rulings are
the three-minute rule and "independent search attempts run on the 16 workers".

**A WALKED body is judged outside its episodes** (his "b1", 2026-10-08; `docs/Tier3_Design/toccata/toccata_implement.md`
D1). With the walking-bass episodes lit (`episode_idiom`), the toccata's fugue Gm/1005 refused all 15 subjects the walk
reached, each on R16: part 2's whole-body median 62-63 against its window 51-61. Measured on the same subject and
homes, march against walk, the walk lifts the inner parts' whole-body medians by 3-7 semitones, while outside the
episodes every part sits within 4 of its centre. Built: `weave_home_median.body_outliers`, the one entry the R16
refusal (`weave_realise`) and P4 (`weave_fidelity_register`) both call, leaves out the notes attacking inside a planned
episode (`weave_walk_frame.episode_window`) where the plan's episodes walk. A marched body is judged whole, as before
(`tests/weave_home_median_test.py`, including the walked body whose entries leave home, still refused).

## 28. The weave's node budget, measured (2026-10-06, night; the three-minute rule)

> Superseded by plan_execute phase 2 (`docs/Tier3_Design/plan_execute.md`): the weave is an executor that keeps no
> budget and never backtracks (`src/weave/weaver_search.py` docstring); `_NODE_CAP` and `SearchBudget` are gone.

**Measured** (`output/fragen/nodes`, a scratch `sitecustomize` counting `SearchBudget.spent` per `weave_itinerary`
call, no source change; organ_trio C 1-16, trio_sonata C 1-16, fugue4 C 1-10, each killed past 7 minutes): 473 weaves.
The 37 SUCCESSFUL assemblies spend a median of 47 nodes; the largest are 911 (trio_sonata C 8), 379, then 109 and
below. Every refusal that returns spends at most 246. The five pieces killed past seven minutes (organ_trio C 11, 15;
trio_sonata C 6, 14, 15) each sat in ONE weave that neither assembled nor proved itself `Unplaceable` and was spending
the whole budget: 20,000 nodes at 0.17 s a node (median, 16 composes at once) is about an hour. The budget is 22
times the largest success measured and only ever bites as that grind -- the three-minute rule's breach since R1 and
R16 lengthened the walks onto such subjects.

**Design.** `_NODE_CAP` 20,000 -> 1,000: just above the largest successful search measured (911), so every measured
success assembles as before, and a subject that cannot assemble is refused after about 1,000 nodes (1-3 minutes)
rather than about an hour. Deterministic (a node count, never a clock: A005). Not a generation knob: it decides only
when the honest refuse is declared, and no measured assembly lies between 911 and 20,000 nodes. Considered and left:
walking the substitutes on the 16 workers (his standing ruling for independent attempts) -- a deterministic first-fit
must still wait for every earlier offset, so it cannot cut a grind, only run the fast refusals side by side; it is the
step after this one if the walks stay long.

**Registered prediction (the screen against `r26` + `home_census_r16`; the five killed seeds).** Every piece that
composed byte-identical (its accepted search spent at most 911 nodes, its refused ones at most 246). organ_trio C 11,
15 and trio_sonata C 6, 14, 15 (and C 19) compose, each on a subject at or after the one that ground, each well under
the old hour; whether under three minutes depends on how many grinders a seed meets (each now ~1-3 minutes under
load), and is the measurement. 0 errors. Hard stops: a piece that composed before moving; an error.

## 29. R11 -- `arc.climax_bar` gets a consumer: the piece's apex placed at it (2026-10-06, night; his "GIVE IT A JOB")

**Measured** (`tools`-free: `scratchpad/climax.py`, the arc planner's own curve argmax per piece against the top
part's highest note in the body; 60 woven pieces of the censuses above): the planned climax sits at about 75% of the
body, and the top part's highest note is FIRST reached before half the climax bar in 27 of 60 -- in most of those at
the exposition's first statements (bars 1-7) -- and often never topped (Bob, every read since S20: "the top line's
peak comes in bar 6 and is never topped", "apex in the wrong place"). Bach's own apex position varies (the
inventions' register frame: `apex_frac` 0.03-0.9, often about 0.27); the placement is his ruling's taste, R11.

**Root.** The weave seats every apex-seated entry "with the line's top as high as fits under the apex"
(`weave_place.seat_to_apex`, the apex a CONSTANT per part, `planned_apex`), so every statement climbs to the same
ceiling from bar 1 and the climax cannot stand out. The plan already holds the arc the block path seats by: each
`EntrySpec.register` is `arc_planner.register_target` at the entry's bar (`entry_planner_registers`) -- mid-register
at bar 1, the apex +- 3 at `climax_bar`, falling to the close -- and the weave never reads it (S7's pending
"the weave seats by part homes, never the entry's register").

**Design.** At each entry station (exposition step and development entry) the weave reads the station complex with
each part's apex lowered to its planned register top: `min(planned_apex, EntrySpec.register[part][1])` for every part
the entry's register names -- so an entry seats as high as fits under the ARC's ceiling at its bar, and the dwell lanes
of its supports read the same ceiling. Marches keep the constant apex (their cells seat by band, their supports under
it). Home-apex parts (fugue4, `apex_above`) seat at their drawn home and do not read the apex: unchanged. This gives
`DramaturgicArc.climax_bar` its consumer (through `register_target`) and `EntrySpec.register` its woven reader; both
leave `PENDING_FIELDS`.

**Registered prediction (the screen against `r28`; the trio/organ census against S28's).**
- invention C 1 byte-identical (not woven); fugue4 C 1 byte-identical (home-apex parts) -- if any fugue4 part seats
  to the apex it moves, and that is a surprise to read.
- organ_trio, trio_sonata and sinfonia pieces move wholesale (every entry before the climax may seat an octave lower
  where its old top sat above the arc's ceiling), or refuse their subject where the lowered seats meet the gate.
- The top part's highest note moves toward the climax: the count of pieces whose top-part peak is first reached
  before half the climax bar falls well below 27 of 60.
- 0 errors; every compose under three minutes (S28's budget).
- Hard stops: fugue4 or invention moving; an error; a fault class the old pieces never show (Bob, one organ trio and
  one trio sonata beside their old pieces).

**Built and composed once (`output/fragen/nodes_s28`: organ_trio and trio_sonata C 1-24, fugue4 C 1-10, the node
counter on).** The prediction held: all 47 pieces that composed before are byte-identical; the seven that never
finished (organ_trio C 11, 15; trio_sonata C 6, 14, 15, 19, 23) compose; 7 weaves reached the new budget (the
grinders, now refused) and the largest success, trio_sonata C 8's 911 nodes, still assembles. 0 errors.

**Still over three minutes on the longest walks.** Under 16 composes at once the seven new pieces take 234-434 s;
alone (the other session's 16-worker sweep still loading the machine) trio_sonata C 19 takes 388 s and C 15 304 s.
What is left is the walk's LENGTH, not a grind: 35-70 substitutes, each refused fast (an `Unplaceable` proof or a
gate exhaustion) at about 5-8 s for its plan and weave. The cure is his standing ruling for independent attempts --
walk the substitutes on the workers, the first assembling offset in order winning, as the serial walk does -- an
engineering step of its own (a pool inside compose's own worker, a memory budget beside the machine lock), on the
outstanding list for the next clean state.

**Built, composed once, FAILED, REVERTED (2026-10-06, night).** The entry-arc design (`weave_arc.arc_station`: an
entry's apex lowered to its `EntrySpec.register` top) moved every non-home-apex piece wholesale (25 of 25 finished
census pieces), and did NOT move the peaks: the top part's peak was first reached before half the climax bar in 11 of
25 (44%, against 27 of 60, 45%, before) -- organ_trio C 22 still at bar 6, C 4 and C 10 at bar 7. A surprise: a full
stop, the census stopped, the change reverted (nothing committed).

**Diagnosis (why the prediction was wrong).** The early peaks are not entries. They fall in the first EPISODE (bars
5-10): a march's cells seat nearest the part's centre within its band (`weave_march.cell_seat`) and each copy then
climbs by the plan's sequence step (`EpisodeSpec.sequence_step`, `weave_march_plan.planned_levels`), so an episode
that sequences UPWARD early walks the top part to its band's top within a few copies. R11's consumer must therefore
shape the episodes' DIRECTION and reach as well as the entries' seats -- a planner question (which episodes climb, how
far, against the arc) the planner answers today without reading the arc at all (the sequence step is drawn per
episode, `episode_planner_build`). That is a second design against a mismatch of two plan facts (the arc and the
episodes' sequence steps), not a seat tweak; under the hard stops it is not attempted in this session. Recorded for
his reading: R11 needs the episode planner to read the arc (climbing episodes toward the climax, falling after), with
the entry seats following -- design work of its own.

## 30. The form faults Bob hears in every woven piece -- diagnosed against the corpus (step 6, 2026-10-06, night)

Each fault of S20's list read against Bach before any design (`data/mined` first, `canonical.db` second; the
scripts in the session scratchpad, numbers here):
- **The clipped ending** (tonic on beat 3, half a bar, the top still turning) is Bach's own: the woven final is a
  RETRIEVED Bach final (`cadence_final_draw.draw_retrieved_final`), and of his 166 4/4 finals in
  `data/cadences/bach_finals.json` the closing bass arrives on beat 3 for half a bar in 51 (on the downbeat in 76),
  the top voice still moving after it in 26. Ours: beat 3 in 27 of 54, the downbeat in 22. Bach precedent: discounted.
- **The last third replaying the opening**: 6.5% of our last-third part-bars (>= 4 attacks) repeat an earlier bar of
  the same part note for note, none a whole bar; Bach's sinfonias and fugues 4.5% (his sinfonias 4.2%). Same order:
  his practice, discounted.
- **The pedal never leading after bar 8**: the organ trios' pedal leads 22 of 160 post-exposition entries, 2.9% of
  body bars, Bach's 4.5% (the formation's census): the same order; single pieces vary. Not a defect.
- **The key change at bars 19-20 with no pivot (E minor -> G minor)**: NOT Bach's. The development route draws a SET
  of key areas from the inventions' alphabet and orders it by DWELL rank (`imitative_journey.draw_route`), so an area
  can follow one Bach never leaves for it. Bach's key-area transitions (`tKeyArea`, run-collapsed, 67 major-key
  sinfonias / fugues / trios, 1,138 transitions): iii -> v 0, V -> IV 0, VI -> I 0, V -> VI 1, ii -> iii 1; our census
  journeys take them in 3, 7, 3, 3 and 2 of 54 pieces. (Bach visits the minor dominant in 3 of 50 major movements,
  entered from ii or vi, never from iii.)

**S30 design (the key jolt).** `tools/research/mine_journey_transitions.py` mines Bach's transitions over the woven genres'
kin (preferred sinfonias, fugues and trios of 3-4 actuators: 54 movements) into
`data/mined/woven/journey_transitions.yaml`; for a THREE-LINE frame (the woven genres, as S21 scopes) `draw_route`
keeps a drawn set's dwell order where Bach's transitions attest its chain end to end (exposition's last area ->
development -> tonic), reorders it to the best-attested order where not, and drops a set no order of which is
attested (`imitative_journey_order.attested_order`). Every two-line genre passes no table: byte-identical.
Distribution over seeds 1-200 (the draw alone): minor routes unchanged (every one attested); major 34 -> 16 distinct
routes, the common ones kept (I-V-V-vi-I, I-V-V-ii-I, I-V-V-iii-I, I-V-V-vi-IV-I ...), the dropped ones the V -> IV
routes (16 seeds) and the rest with an unattested step.

**Registered prediction (the census against `nodes_s28`).** invention C 1 byte-identical; every woven seed whose
journey is unchanged byte-identical, every one whose journey changes moved wholesale -- the pick renormalises over the
admitted routes, so seeds with an attested route may move too (the census measures how many); no census journey
contains iii -> v, V -> IV, VI -> I, V -> VI or ii -> iii; 0 errors. Hard stops: the invention moving; an error; a
woven route with an unattested step; a journey draw that throws (no admitted route).

**S30 results (census `output/fragen/census_s30` against `nodes_s28`, same library both sides).** As predicted:
invention C 1 byte-identical; 34 woven pieces identical, 20 moved (each with a changed journey); 0 NEW errors (organ_trio
and trio_sonata C 12 and C 20 refuse their seed on both sides -- the planner holds no development in their key areas,
`first_plannable`'s honest refusal since `9482e3915` -- and invention C 3 its planner wall); no census
journey takes an unattested step -- the major routes are I-V-vi-I 12, I-V-ii-I 11, I-V-vi-ii-I 11, I-V-vi-iii-I 10,
I-V-iii-I 5, I-V-ii-IV-I 3, I-V-vi-IV-I 2, none through v. (Invention seed 3's refusal is the planner wall it had
before S30; the invention passes no table.)

**Bob (blind, three reads; trio_sonata C 2 before (TO) and after (TN), organ_trio C 2 after (ON); both C 2 journeys
C-G-G-Em-Gm-C -> C-G-G-Am-Em-C).** All three NOT FIT. Attributed:
- **Cured:** TO's fault 2, "bar 19 lands squarely in E minor, bar 20 opens with a bare G4/Eb5 ... E minor moves to
  G minor by chromatic shift", is named in neither new read: the jolt is gone with the iii -> v step.
- **Inherited (both versions name the class):** the flutes / manuals colliding on unisons and seconds (TO 1, TN 2,
  ON 7); the last third replaying bars 3-4 (TO 3, TN 3, ON 1); episodes circling a two-bar loop (TO 4, TN 4, ON 6);
  the octave doubling of the top line (TO 5, TN 1/7); the return entered with no dominant (TO 2's 28-29 "G minor
  cadence, then C major with no preparation", TN's 28-29 E minor -> C); the clipped ending (TO 7, TN 5, ON 4 --
  Bach's, S30 above); the flute's C4 (TO 9, TN 8).
- **New in name, of an inherited class:** ON's "E minor promised twice and dropped" (bars 23-27, a dominant of iii
  turned to G) and TN's minor-ninth rubs over the bass on beat 4: the substitute walk's surface, the same classes as
  TO 6's unresolved leading notes; neither is a journey effect (the route is Bach-attested: vi -> iii 8, iii -> I 7).
Released on the cure: the named jolt is gone, nothing new is of a new class.

**Remaining form faults (not built here):** the replayed last third -- 6.5% vs Bach's 4.5% by the per-part-bar count,
but Bob hears whole three-bar loops (ON bars 32-36); the count above does not see a loop of SHIFTED parts, so it is
re-measured as a whole-texture loop before any design. The return with no dominant prep. Both wait for the
countersubject re-sweep's promotion (his gate in `_prompts/continue_plan_fidelity.md`): every screen reads the frames.

## 31. The replayed last third -- re-measured; its cause the inventions-sized return; the cure refuted by the walk (2026-10-06, night)

**Re-measured (S30 asked for it; the same matcher on both corpora, scripts in the session scratchpad).**
- **Whole-texture loops are NOT the fault.** Runs of >= 2 consecutive last-third bars whose part-agnostic attack set
  (beat, MIDI) equals the same run at one earlier lag: ours 0.9% of last-third bars (3 of 54 pieces); Bach's
  sinfonias / fugues / trios 6-9% of movements outside the da-capo menuets. Bob's "bars 32-34 are bars 4-6" is a
  ONE-bar head-and-combination return, not a loop.
- **The subject's head at its OPENING PITCH is.** A 6-attack head (IOIs and MIDIs exact) restated in the last third:
  ours 1.75 per piece, 57% of the last third's statements, 32 of 51 pieces with >= 2; Bach 0.54 per piece, 24%, 3 of
  50 with 2, none with 3.
- **Because the last third is TONIC-BOUND.** The same head in the tonic at any octave: ours 96% of last-third
  statements (2.76 per piece, 33 of 54 with >= 3); Bach 60% (1.19, 10 of 80).
- **Because the return comes early.** Where the final tonic key area begins (tKeyArea runs; ours the plan's
  `station=return` arrival): Bach median 0.92 of the movement (p25 0.84); ours median 0.71 (p90 0.76). Pooled final
  tonic share by bars: Bach's 3-part fugues 0.074, 4-part 0.102, sinfonias 0.142.

**Root cause.** The journey is placed by the station shares of the slice the genre's `device_grammar:` names
(`journey_shape_for(slice_name=device_grammar)`), and every woven genre names `inventions` (the grammar it walks), so
it returns to the tonic where the TWO-part inventions do: return share 0.209 of the body (the sinfonias' slice,
mined by the same tool under the same population ruling: 0.151). The return station then holds three tonic entries
(organ_trio C 2: bars 29, 32, 35 -- parts 1, 0, 0), each seated at its part's home, so the exposition's pitches return.

**S31 design.** The placement gets its own genre key, `journey_stations:` (the slice whose `entry_spacing.yaml`
station shares place the journey), required with a `device_grammar:` (refused at resolve, L021 -- never inherited
from the grammar). The woven genres (sinfonia, organ_trio, trio_sonata, fugue4) name `sinfonias`, their three-part
kin; invention and duetto `inventions`; trio_continuo, parked, `inventions`. Not taken: the `organ_trios` slice (its
exposition station is 0.019 -- a one-bar opening area, the detector's resolution by its own caveat) and a new
pooled woven-kin mine (the sinfonias' slice is the measured three-part population the seam table already reads).
What it does not address: WHICH parts state the return's entries (two of three in one part) and at which octave --
the seat is the part's home; the return's entry count is the walk's. Those are measured again after this lands.

**Registered prediction (screen: the S30 census seeds against a fresh same-library baseline).** invention, duetto,
trio_continuo byte-identical; every woven piece moves (the arrivals move; the route guard measures the new shape, so
some journeys change too); the plan's return arrival from a median 0.71 of the piece to about 0.77; last-third tonic
head statements per piece from 2.76 to <= 2.3, at the opening pitch from 1.75 to <= 1.4; 0 errors; no walk past three
minutes that was under it. Hard stops: a two-line genre moving; an error; the tonic statements not falling.
**S31 result: REFUTED at the targeted tests -- a structural wall; reverted, no compose run.** With the sinfonias'
shares every woven genre's seed 1 refuses all eight subjects (`brief_resolver_episode_test`, organ_trio,
trio_sonata, fugue4): "64 draws of the inventions walk over the development's key areas of [4, 4, 4, 6, 3, 3] bars
met none of the six conditions". The placement and the grammar are COUPLED: the inventions' device walk seats its
return-station blocks (the trade, the modulating panel, the peroration -- organ_trio C 2 bars 29-35) in a return
area the inventions' 0.209 sizes, and a 0.151 return (3 bars here) cannot hold them. Naming the two by one key was
not an accident to undo. Abandoned after the one attempt (way_of_working, Hard stops).

**What the cure needs (design, not built).** The tonic-bound last third is real (above) and the return's length is
its cause, but the return's length is the inventions WALK's: a woven return as Bach's (the final tonic area
0.07-0.14 of the bars, the last third still visiting other keys) needs the walk to place its last panels in the
final development area rather than the tonic -- a woven device grammar (the three-part kin's, promoted as the
inventions' was) or a return station whose blocks the walk may place before the tonic arrival. Either is a design
session. The measurement scripts (`loops.py`, `home_pitch.py`, `return_at.py`, `return_pool.py`) are the session
scratchpad's; the numbers above are the record.

## 32. The return entered with no dominant -- Bach's own, discounted (2026-10-06, night)

Bob (TO bars 28-29, TN bars 28-29): the tonic return arrives straight off a cadence in the departing key, "no
dominant before it". Ours: 50 of 54 census pieces enter the return station off a comma cadence in the departing key
on the bar before (`comma_cantizans` 21, `comma_puntata` 17, `comma_corrente` 16; the trace's return seam line).
Bach (`return_prep.py`, scratchpad; the woven kin's 92 final tonic key-area runs, tKeyArea, with tHarmony over the
bar before): the home dominant (V or V7) sounds in the bar before in 35 (38%); 57 (62%) arrive with none. Bach
writes it in most of his returns: discounted by precedent (way_of_working item 4, universal since 2026-10-02). The
caveat: tKeyArea opens the tonic area where the tonic is established, so a dominant read as the departing area's own
chord counts as "none" here -- the 62% is an upper bound on the unprepared share, not a rule to plan to.

## 33. The baseline on the re-swept library, and the substitute walk on the machine's workers (2026-10-07)

> Superseded by plan_execute phase 2 (`docs/Tier3_Design/plan_execute.md`): the substitute walk is deleted -- the
> woven piece takes the first subject that plans and is certified (`driver_weave.plannable`) and weaves it once
> (`src/driver_weave.py` docstring); `driver_weave_walk`, `first_woven` and `compose.py --walk-workers` are gone.

**Baseline (`output/fragen/base_cs`, master `6ced6e124`: his countersubject re-sweep promoted; 62 single-worker
composes, 16 at a time, under the machine lock).** 57 composed; the 5 refusals are the pre-existing ones (organ_trio
and trio_sonata C 12 and C 20, invention C 3). The draw offset that PLAYS is distributed as on the old library
(median 8.5 both; max 77 vs 62; >= 20 in 10 pieces vs 14): the library did not lengthen the walk. Compose time under
16-way load: median 78 s, p90 188 s, 9 over 180 s; trio_sonata C 18 ALONE 346 s -- it walks 77 refused substitutes,
each drawn, re-planned (R17) and woven in turn. The three-minute rule is breached by the walk itself, not by load.

**S33 design (his standing ruling 2026-10-05: independent search attempts run on the machine's workers from the
start).** Each substitute at draw offset k is independent: its draw, its own plan and its weave are a function of
(brief, k) alone (A005). The walk becomes a PROCESS-PARALLEL first-fit with the serial walk's exact answer:
- `driver_weave.attempt` (module level, so a worker can run it): draw the subject at k into a recording tracer, plan
  it into another (`_own_plan`), weave it; skip plan and weave when its material is one the walk already knows
  refused (the serial loop's #0376 skip). Returns the two recordings, the pair, its material, the plan and the weave.
- `driver_weave_walk.first_woven` (any `Executor`): keeps `workers` offsets in flight in offset order, never
  submits past an offset already known to weave, and RESOLVES in offset order exactly as the serial loop decides --
  a material that already refused is skipped, the first that weaves wins, every other refuses. A worker's exception
  is raised only when the resolution reaches its offset (the serial loop never ran an offset past its winner). The
  draw recordings of every resolved offset, then the winner's `L2w Re-plan` line and plan recording, are replayed in
  order: the trace is the serial walk's, line for line.
- The pool size: `MACHINE_WORKERS` (16, his hardwired count, `common.constants_machine`) shared out over the
  compose's seed workers (`compose.py --walk-workers`, 0 = 16 // seed workers); 1 runs the same resolution in
  process with no pool (every programmatic caller's default, the tests'). The drawn subject (offset `first`) is
  still woven in process first: a piece that plays it (6 of 54) never starts a pool.
What it does not address: a single substitute that grinds (the node budget, S28, bounds it) and the planner's own
seed walk (`first_plannable`, capped at 8 and seconds long).

**Registered prediction.** Every census piece byte-identical, `.note` and `.trace`, walk_workers 16 against the
serial baseline (`base_cs`); trio_sonata C 18 alone from 346 s to under 90 s; every piece alone under three minutes.
Hard stops: one byte moving; a worker failure the serial walk does not have.

**S33 results (as predicted).** The serial path, refactored (`--walk-workers 1`, the census `output/fragen/serial_s33`):
114 of 114 files (`.note` and `.trace`, 57 pieces) byte-identical to `base_cs`, the same five refusals. The parallel
path, the ten longest walks composed one at a time on 16 walk workers (`par_s33`): 20 of 20 files byte-identical; time
alone 53-106 s (trio_sonata C 18 346 s -> 80 s). Every piece now composes alone inside three minutes. Built: one
attempt and its helpers split to `driver_weave_attempt` and the pool sizes to `tools/compose_workers` (M008); the
publish path walks on all 16. The scheduler terminates its workers the moment the answer is known (Python 3.14's
`terminate_workers`), so an attempt past the winner is never waited for.

## 34. The weave's sub-gates at the block gate's own standard (2026-10-07; his "out of the rut" rulings, survey S3 item 1)

**Measured first (a scratch probe on organ_trio C 18, which walks 37 substitutes; no source change).** The woven
refusals are not where survey S3 item 1 guessed. The baseline's refusals are dominated by `Unplaceable` proofs (organ
trio 199, trio sonata 371, fugue4 36 over the census): a FIXED station whose candidate stream is EMPTY before any gate,
mostly the bar-4 trade statement and the bar-8 inversion. A statement station is empty when `_levels` is: its level
fails `weave_entry.level_feasible`, the TABLE check that the home-order statement at that level is clean. In C 18 358
of 1,064 level checks failed; of the 213 distinct unclean levels, 197 (92%) failed ONLY on `masked_resolution`,
`exposed_second_over_sustain` or `unprepared_dissonance` -- the kinds the weave's own block gate ADMITS off an interior
cadence (`weave_gate.relaxed_kinds`, S20) and the checker rates silent or a warning there; 16 involved a parallel
perfect; seating never failed. The table judges a level by a standard STRICTER than the gate that will place it. Every
certified table in the weave does (`weaver_tables` orbit, `weave_displace`, `weave_episode` x2, `weave_stretto`
stretto table, `weave_entry` level and answer repair), and so do the in-situ tones the survey named
(`weave_dwell._lawful`, `weave_free._held`, `weave_stamp_chord._first_clean`), which also judge the WHOLE block
absolutely: a fault the block's moving parts already hold refuses every candidate tone.

**S34 design (one mechanism).** `weave_gate` states the block standard once and every sub-gate reads it:
- `table_clean(notes, metre, compass)`: an ABSTRACT table (onset 0, no place in the piece) is clean at the block
  standard OFF a cadence -- the relaxed kinds admitted; the placed block is then judged by the block gate with the
  plan's real cadence spans, which refuse those kinds inside a cadence as before.
- `adds_fault(before, after, metre, compass, cadences)`: an in-situ tone is judged by the faults it ADDS to its
  block at the block standard under the plan's cadence spans -- carried on the complex (`WeaveComplex.cadences`, set
  by the weaver from the stamps, as `rests` and `apex` are).
Untouched: the canon gates (canons are dropped), the prototype `weave_plan`, `weave_realise`'s final gate (the FRAGEN
walk session is splitting it; the woven veto, S3 item 3, follows it), and the demud and rest-pass edits (already judged
by what they ADD). `parallel_perfect` stays hard here: it is S3 item 2, a ranking change of its own.

**Registered prediction (the census against `base_cs`, same library).** invention byte-identical; every woven piece
may move (the tables reorder candidates and the answer repair may change; the level table now admits ~92% more of its
failed levels). Unplaceable proofs fall by at least half per genre; refused substitutes per piece fall (fugue4 median
3, organ trio 7, trio sonata 12.5); the relaxed kinds rise per 100 notes but stay inside Bach's (sinfonias 1.92 masked
/ 1.46 unprepared / 0.61 exposed per 100 notes through this gate); 0 errors (the compose's own verdict); the four
seeds whose FORM the planner refuses still refuse. Bob grades a few seeds (BLOCKER / FLAW / TASTE): no new BLOCKER
class. Hard stops: an invention moving; a compose error; a BLOCKER class absent from the baseline's reads.

**S34 result: REFUTED on magnitude (census `output/fragen/s34` against `base_cs`; not committed).** The walk collapsed as
predicted -- refused substitutes per piece median 3 / 7 / 12.5 -> 0 / 0 / 0 (fugue4 / organ trio / trio sonata),
Unplaceable proofs 36 / 199 / 371 -> 3 / 1 / 5, the drawn subject plays in 40 of 54 pieces, the census 537 s -> 263 s;
invention identical; the same five refusals. But the relaxed kinds did NOT stay inside Bach's: per 100 notes
(`check_piece_cli`, all pairs) masked_resolution 0.95 / 0.96 / 0.88 -> 5.50 / 4.44 / 3.65 (Bach's sinfonias 1.92),
exposed_second_over_sustain 0.17 / 0.11 / 0.17 -> 1.34 / 1.41 / 1.10 (Bach 0.61); unprepared_dissonance 0.40 / 0.91 /
0.71 (Bach 1.46). The strict tables were the PREFERENCE that steered the search to clean material; made free, the
relaxed kinds are written wholesale. Ruling (b) says a warning is a COST the search RANKS -- not a veto, and not free.
And one compose error appeared (trio_sonata C 10 bar 16, 2 x unprepared_dissonance in a cadence window): NOT the
weave's -- the woven surface is clean there (probed); the BREATH pass (`playability.breath`) took the flute's breath on
the C6 seventh of the bar-16 cadence (an eighth, the run's longest carrier), clipping it to a sixteenth, so its
step-down resolution to B5 is no longer contiguous and the checker reads it unprepared. The breath exempts only
RETRIEVED cadences (`driver._retrieved_cadence_spans`); the woven interior cadences are template-stamped, as is every
non-final cadence of the shared cadence stage. Pre-existing; S34 made the subject reachable.

**Next, in order.** S35: the breath pass never edits inside a span the checker holds to the cadence standard (every
planned cadence window, retrieved or template), on its own. S34b: the sub-gates RANK -- each table and each in-situ
tone offers its strict-clean candidates first and its relaxed-only ones after (the cost ranked, never a veto), so
material the strict tables chose is still chosen first and the relaxed is the backstop that keeps a station
placeable.

## 35. The breath never edits inside a cadence window (2026-10-07; surfaced by S34)

**Cause (S34 result above).** `playability.breath` takes a wind part's breath on the run's longest carrier and exempts
only RETRIEVED cadence gestures (`driver._retrieved_cadence_spans`). Inside a planned cadence's window -- where the
checker holds the cadence-scoped kinds to ERROR -- a breath on a dissonance that resolves by step (an appoggiatura, a
seventh) leaves a rest between it and its resolution; the checker's justification needs the two contiguous
(`piece_checker_dissonance._justified_index`), so it reads the dissonance unprepared: an error the weave never wrote.

**S35 design.** `driver._breath_exempt_spans` (now defined in `src/driver_breath_admit.py`, imported by `driver`): the retrieved gestures AND every span the checker holds to the cadence
standard (a plan span named `PIECE_CADENCE_SPAN_PREFIX`, template or retrieved). The breath then waits for the next
carrier outside the cadence (his R9: never a deleted note, never a halved sixteenth). Only breathing consorts are read
(trio sonata, sinfonia, the parked trio_continuo, a dropped canon).

**Registered prediction (census `output/fragen/s35`: trio sonata 1-24 against `base_cs`, organ trio 1-4 as controls,
sinfonia 1-8 for errors).** organ trio byte-identical; a trio sonata moves only where a breath fell inside a cadence
window, by that breath's place alone (the same pitches, durations changed at most at two notes per moved breath); 0
compose errors everywhere. Hard stops: a pitch moving; a control moving; an error.

**S35 results (as predicted).** organ trio 1-4 identical; 21 of 24 trio sonatas identical; trio_sonata C 6, C 13 and
C 24 moved by one breath each (the clipped note restored, the next carrier clipped: two durations, no attack and no
pitch moved); sinfonia 1-8 compose clean; 0 compose errors; the pre-existing C 12 / C 20 seed refusals. An
error-prevention fix (E010), not an improvement screened by E011: on the S34 surface it is the difference between
an error and none. No Bob read: a breath moved by a note is no judgement for the ear.

## 34b. The weave's sub-gates RANK at the block standard (2026-10-07; ruling (b), after S34's overshoot)

**Design.** S34's mechanism, with the relaxed kinds a COST instead of free. `weave_gate.table_tier` gives an abstract
table entry a tier -- 0 strict-clean, 1 clean only with the relaxed kinds admitted (the block standard off a
cadence), None refused -- and every table lists tier 0 before tier 1 (orbit, dovetail, both march-model tables,
stretto delays, transposition levels); the answer repair searches none / one-note at the strict standard before either
at the block standard, so every level the strict table certified keeps the repair it had. `added_tier` does the same
for an in-situ tone by the faults it ADDS to its block under the plan's cadences (`WeaveComplex.cadences`, from the
stamps): `_lawful` yields its strict-clean dwells first and the costlier after; `weave_free._held` and
`weave_stamp_chord._first_clean` return the first strict-clean tone, else the first costlier one. Material the strict
gates chose is still chosen first; the relaxed kinds are the backstop that keeps a station placeable.

**Registered prediction (the census against `base_cs`).** The walk stays short: Unplaceable proofs and refused
substitutes well under the baseline's (proofs at most a quarter: <= 9 / 50 / 93 for fugue4 / organ trio / trio
sonata). The relaxed kinds fall back from S34's: masked resolution per 100 notes under Bach's 1.92 in every genre,
exposed 2nd over a sustain at most twice the baseline's (0.17 / 0.11 / 0.17). Invention byte-identical; 0 compose
errors; the four FORM refusals and invention C 3 as before. Then Bob grades a few seeds (BLOCKER / FLAW / TASTE).
Hard stops: an error; the masked rate over Bach's; a BLOCKER class absent from the baseline's reads.

**S34b result: REFUTED by Bob; abandoned after the second attempt (way_of_working, Hard stops); code reverted.**
Census (`output/fragen/s34b`): the walk stays collapsed (refused substitutes median 0, Unplaceable proofs 3 / 1 / 5,
the drawn subject plays in 40 of 54), 0 compose errors, invention identical -- but ranking barely moved the relaxed
kinds (masked 4.81 / 4.24 / 3.26 per 100 notes against S34's 5.50 / 4.44 / 3.65; exposed 2nd over a sustain 1.12 /
1.26 / 1.03 against the baseline's 0.17 / 0.11 / 0.17). Ranking cannot steer where the material itself carries them:
R4 holds a station to its one planned level, and a subject whose complex holds a masked resolution or exposed second
at that level has no cleaner alternative there -- before S34 it was REFUSED and the walk drew the next subject.

Bob, blind and graded, on the three riskiest (fugue4 C 6, organ trio C 16, trio sonata C 16 -- the last two one weave
on two consorts): BLOCKERs 1 / 1 / 2. Two are NEW classes and S34's own: the flutes grinding in unprepared seconds
struck together for three bars (trio sonata bars 17-19: the exposed seconds the relaxed sub-gates now admit), and an
outer-voice augmented fifth held two beats and never resolved (fugue4 bar 23: an unprepared dissonance). The third,
a two-beat silence in every part (bar 28 of seed 16), is INHERITED -- see S36.

**What it established.** The weave's strict sub-gates are not a starvation to soften: they are the SELECTOR that
keeps these BLOCKERs out, by refusing the subject that would write them. On the re-swept library the walk they cause
is short (fugue4 median 3 refusals, baseline) and S33 runs it on the machine's workers, so the survey's S3 item 1 is
answered: keep them strict. (The block and final gates keep S20's relaxation off a cadence, which Bob has not
named.) The survey's premise -- fugue4 weaving 2-3 of ~37 subjects -- is not this library's: in `base_cs` fugue4
plays its drawn subject or one of the next three.

## 36. A march never leaves every part silent (2026-10-07; Bob's BLOCKER "the whole texture stops dead")

**Measured.** Bob graded a two-beat silence in every part a BLOCKER (seed 16, bar 28: "as if someone had cut the
tape"); the S30 reads named the same class ("a halt, not a breath", organ trio C 2 bar 9). Whole-texture silences of
at least a crotchet inside the body (scratch `holes.py`): `base_cs` 11 in 6 of 54 pieces (3/8 or 7/16 long), `s34b`
11 in 10 -- an INHERITED, recurring cause, ruling (c)'s to fix. Probed (organ trio C 16): the silence is in the
search's assembled body. The bar-27 entry's pedal ends a sixteenth past the barline (27 1/16, the others at 27);
`weaver_search_steps._next_chunk` END-ANCHORS the march on the half-bar grid from the latest note-off, so the gap's
sub-half-bar remainder (7/16) falls at its START, after the previous block, in every part at once. S25's `overhang`
already starts the march where the others end when ONE part sounds past them -- but only for a planned stretto's
whole follower.

**S36 design.** `overhang` takes every single late part: the march starts where the others end, and the late part is
BUSY (``march_candidates``: it holds nothing in the copies it still sounds over, its own note the copy's held voice).
The texture thins by one part instead of halting (his ruling 2026-09-19: joints THIN, not halt). Two parts ending
together, or one part alone, as before. A part ending exactly on the grid point is never busy, so only the marches
that left a start remainder move.

**Registered prediction (census against `s34b`'s baseline-equivalent, i.e. `base_cs` + S35).** Whole-texture
silences >= a crotchet from 11 (6 pieces) to <= 3; pieces move only where a march followed a single late part; 0
compose errors; refusals as before (the busy part must be a march support, so a few walks may lengthen, none past
three minutes alone); invention identical. Bob reads seed 16 again (the BLOCKER bar). Hard stops: an error; a new
BLOCKER class; silences not falling.

**S36 results (as predicted, better).** Census `output/fragen/s36` (strict sub-gates, S35 and S36 on master's base):
whole-texture silences >= a crotchet 11 in 6 pieces -> 0 in 0; 8 pieces moved (organ trio C 5, C 21; trio sonata C 1,
C 6, C 9, C 13, C 22, C 24 -- the three S35 breath pieces among them); the walk unchanged (played offset median 8.5,
the same refusals); 0 compose errors. Bob, blind and graded, on the two pieces that held holes in the baseline:
organ trio C 5 BLOCKERs 0 (FLAWs 7: circling episodes, the countersubject's beat-2 clash, collisions -- inherited
classes; "all three parts rest together" only after the cadences at bars 21 and 29, which he credits); trio sonata
C 13 BLOCKERs 1, conditional and inherited (the subject's C4 if the flute is a one-keyed traverso, named in S30's
reads too), FLAWs 8 of inherited classes. No hole named. Released.

## 37. Every weave ranks its entry candidates fewest struck unisons first (2026-10-07; a FLAW in every read)

**Measured.** Bob names the upper parts landing on each other's notes in every woven read this week (S30's TO, TN,
ON; S34b's F, O, T; S36's P, Q) -- a FLAW, but one recurring across seeds, ruling (c)'s to fix as a cause. Struck
unisons (`weave_free.struck_unisons`: a note attacked on a pitch another part is sounding), census `s36` against
canonical.db (scratch `unisons.py`, one definition both sides): ours median 1.36% of notes (fugue4), 1.42% (organ
trio), 1.45% (trio sonata); Bach's three-actuator fugues 0.40%, sinfonias 0.61% (four-voice WTC p50 1.5%, W-9).
The W-9 ranking (`fewest_unisons_first`: the exposition's and each statement's candidates, fewest struck unisons
first) is applied only to a complex with home-apex parts -- the four-voice fugue, which sits at its kin's rate.

**S37 design.** The ranking for every weave: a cost the search ranks (ruling (b)), never a veto. No other change.

**Registered prediction (census against `s36`).** fugue4 and invention byte-identical (fugue4 already ranks); organ
trio and trio sonata pieces move where a statement or the exposition had a lower-unison candidate later in the
order; their struck-unison median falls (to <= 1.1%); 0 compose errors; the walk not longer (median played offset
8.5, no piece alone past three minutes). Bob on two moved pieces: no new BLOCKER class, fewer collisions named.
Hard stops: an error; fugue4 moving; unisons not falling.

**S37 results.** Census `output/fragen/s37` against `s36`: fugue4 and invention identical; 22 organ trios and trio
sonatas moved; struck unisons median 1.42% -> 1.20% (organ trio) and 1.45% -> 1.24% (trio sonata) -- the direction
predicted, short of the <= 1.1% registered (the ranking reaches the exposition and the statements; marches and stretto
supports are not ranked); struck seconds not raised (4.21% -> 4.16%, 4.38% -> 4.30%); 0 compose errors; the walk not
longer (median played offset 8); organ_trio C 11 died of a MemoryError in the census (the machine shared) and
composes clean alone. Bob, blind and graded: organ trio C 5 BLOCKERs 0 (the manuals landing on each other named in
one passage, bar 5, where its S36 read named nine bars); trio sonata C 3 BLOCKERs 2 -- the flutes rubbing a
semitone apart in one octave (bars 8, 10) and knotted in unisons and seconds (bars 15-18), every one of those bars
carrying the same unisons and seconds in its `s36` version: INHERITED, not S37's. Released.

**Open, ruling (c)'s next cause:** the two equal upper parts colliding -- a FLAW in most reads, a BLOCKER where it
lasts (trio sonata C 3 bars 15-18; S34b's T bars 17-19 under softened gates). Struck seconds sit at 4.2-4.7% of notes
in every woven genre; the knots fall in march episodes and statements with both upper parts in one register. It
argues AGAINST softening the woven fusion / collision veto (survey S3 item 3) and for ranking marches too.

## 38. One collision cost ranks the statements and the marches (2026-10-07; Bob's BLOCKER: the equal parts knotted)

**Measured.** Bob's two BLOCKERs on trio sonata C 3 (S37: flutes a semitone apart, bars 8 and 10; knotted in unisons
and seconds, bars 15-18) are inherited, and the class recurs (S34b's T, and as a FLAW in most reads). Probed: bars
15-18 are PARITY-march chunks (`ep@14`, `ep@16`), bar 10 a planned march -- S37's ranking never reaches a march.
Struck seconds (a note attacked within a tone of a pitch another part is sounding; scratch `seconds_bach.py`):
ours median 4.69% / 4.16% / 4.30% of notes (fugue4 / organ trio / trio sonata, `s37`), Bach's three-part fugues
2.38%, sinfonias 3.33%; our p90 6.2-8.1%. The veto's docstring (T1d.2d) refused the HUDDLE as a veto -- it refused
whole subjects -- and named the cure the material's selection; ruling (b) gives the mechanism it lacked: rank.

**S38 design.** `weave_free.collision_cost(block)` = (struck unisons, struck seconds), compared lexicographically (W-9's
unisons first, seconds the tie-break). It orders the exposition's and each statement's candidates
(`fewest_collisions_first`, S37's ranking, renamed) and the march stream: `weaver_episode.march_candidates` ranks each
window of `_RANK_WINDOW` (6) candidates of the stream as built (`_march_stream`: the plan's models, novel before
repeated, a seeded rotation for variety), so the preference order holds between windows and the look-ahead is bounded.
No veto anywhere. Not a seat or band knob: the candidates are the search's own, only their order changes.

**Registered prediction (census against `s37`).** invention identical; every woven genre moves (fugue4 too: its
statements gain the tie-break and its marches rank); struck seconds median down in every woven genre, to <= 3.6%;
struck unisons not up; 0 compose errors; the census no slower than +30% (s37: 555 s) and no piece alone past three
minutes. Bob re-reads trio sonata C 3 and one other moved piece: no new BLOCKER class, the knot of bars 15-18 gone.
Hard stops: an error; seconds not falling; a new BLOCKER class.

**S38 results.** Census `output/fragen/s38` against `s37`: invention identical, every woven piece moved; struck seconds
median 4.69 / 4.16 / 4.30% -> 2.05 / 2.63 / 2.36% (fugue4 / organ trio / trio sonata; Bach 2.38 / 3.33%); struck
unisons 1.36 / 1.20 / 1.24% -> 0.82 / 0.93 / 0.82% (Bach 0.40 / 0.61%); no whole-texture silence; 0 compose errors;
played offset median 9. Census time 555 s -> 751 s (+35%, over the +30% registered: the windows build six march
candidates where the first used to pass); alone, fugue4 C 1 48 s and trio sonata C 18 82 s (80 s under S33) --
inside three minutes. fugue4 C 1 died of a MemoryError in the census (the second in two runs at 16 composes on a
shared machine) and composes clean alone. Bob, blind and graded: trio sonata C 3 BLOCKERs 2 -> 1 -- the knot of bars
15-18 down to a FLAW ("brief collisions"), the one left the inherited bar-8 semitone of its inversion entry (named in
the S37 read too); fugue4 C 6 BLOCKERs 0 (its main FLAW the countersubject's head a step from the subject's first note
at every entry -- the material's, the countersubject library's). Released.

**His ear, 2026-10-07: "plan_fidelity_s36 are all great for me."** All three delivered pieces approved --
organ_trio C 5 and trio_sonata C 13 (S36's census), fugue4 C 6 (S38's) -- each with 0 checker errors and no BLOCKER
in Bob's graded read, the FLAWs Bob named included. They are the woven genres' taste baseline from here
(`d:\downloads\serenda\plan_fidelity_s36\`, README there): a FLAW of theirs is no target on its own.

**His ruling, 2026-10-07: "wontfix all 4, hairsplitting."** The four items left open after S38 are closed, none to
be re-proposed: the tonic-bound last third (S31's woven return design -- no finding filed); R2's short-delay
strettos read as a stammer (no listen owed); the countersubject's head a step from the subject's first note at each
entry (the library's); the episodes circling (the FRAGEN walk's). The plan-fidelity work on the woven genres is
complete at S38 and his approved baseline.
