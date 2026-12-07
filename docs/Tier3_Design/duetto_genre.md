# The `duetto` genre — a 2-voice double-counterpoint display

**Tier 3, Design.** Opened 2026-08-23 (`s/bicinium-design`). Deliverable of the design
session commissioned by `d:\downloads\bicinium_design_prompt.md`. **No engine code is written
here** (non-goal, prompt §Non-goals). This is analysis-first per `workflow/way_of_working.md`:
the design IS the deliverable; one confirming compose comes only after the operator rules and
the engine is built.

**Status (2026-12-07):** built. The genre composes from `data/genres/duetto.yaml`; §8 and §9 record
the build and where it departs from §1-§7, and §0 records the code as it stood before the build.

**Operator rulings 2026-10-02:**
- *"duetto is a counterpoint showcase, with every possible trick"*: the duetto keeps every owed
  device (invertible at the 8th, 10th and 12th, self-stretto, mirror stretto, the pseudo-third voice)
  even where that keeps its key areas long. The key plan's shorter areas apply to inventions only
  (`key_plan.md` S9; the key plan itself was abandoned 2026-10-02 late, after its FX dry-run).
- *"duetto must behave similarly in 3 and 4 voices"*: the showcase dramaturgy is not a two-voice
  property. Its N=3 and N=4 forms (an imitative display genre on a 3- or 4-part formation) owe the
  same exhibition of every certified capability the voice count admits: invertible counterpoint
  among every pair, stretto, and mirror stretto. N-voice stages that build an imitative genre at
  N>=3 (`nvoice_parts_build.md`, T and KB stages) carry this as a requirement, not an option.

---

## Verdict (read first)

A grail subject is certified for **four** two-voice techniques — invertible in double
counterpoint at the **10th** and the **12th**, strettable **against itself**, and strettable
**against its own melodic inversion**. The galant invention deploys exactly **one** of them
(self-stretto); the other three ride onto the composed pair unread, and one
(`inversion_stretto_offsets`) is *dropped before the pair is even built*. The sweat of finding
grails (398k pairs collected, 2,461 grails in the 1-bar frame) does not reach the ear.

The `duetto` is a 2-voice occasion **whose dramaturgy is the ordered EXHIBITION of the grail's
full capability set** (operator ruling 2026-08-23: exhibition, not idiomatic restraint) — the
grail's proper home. It is **additive**: a new occasion over the existing `imitative` Form, with
device knobs OFF by default everywhere else; the galant invention is untouched.

**Four engine devices** make it real (§3): a missing domain field to carry mirror-stretto onto the
pair; a certified 8th/10th/12th exchange *seat* that consumes `inversion_shifts`; a new
inversion-stretto entry treatment; and a **pseudo-third-voice** (parallel-3rd/10th doubling at the
10th-exchange — near-3-voice from two real lines, the operator's request). **One policy** (§4):
because the device *is* the point, a scheduled grail device that cannot be placed **throws** (L030),
and a genre-scoped note-recoverable attestation at the publish gate proves each device *sounds*.

**The one fork** (§2.4): the material grammar mines cleanly from the invention corpus, but the
*dramaturgy* has no large mined Bach twin. **Recommendation: PROCEED with an authored form.** It
is not the departure it looks like — "mined grammar, authored form" is Sérenda's house method
(`planner_authority_rejected.md` §4 *refuses* learning structure from a corpus), and the form is
not un-anchored: the canonical DB holds **seven** genuine 2-voice contrapuntal-display movements
— Bach's four Duetti (BWV 802–805) and the three Art-of-Fugue interval canons (BWV 1080/22–24) —
whose titles *name the very devices* (*alla Decima*, *alla Duodecima*, *per Augmentationem in
Contrario Motu*). The operator has since named **BWV 803 (Duet No. 2 in F)** as the target — so the
form even has a specific corpus twin he is aiming at, and the genre's name is settled to `duetto`
(§6). Escalated to the operator: **scope** (compact ~30 bars vs BWV-803-scale ~100 bars) coupled with
the subject frame, and the exact bar-proportions — all ear-gated (§2.3, §7).

---

## 0 · What the code actually does today (established, not assumed)

> **Note (2026-12-07):** this section is the 2026-08-23 baseline, before the build; its `file:line`
> references are of that date. Current: §8-§9 and the modules they name.

Verified by direct read (`s/bicinium-design`, off `master`). Every claim carries a `file:line`.

### 0.1 The four capabilities, and where each dies

A grail subject's manifest row (`data/counterpoint/subjects/<frame>/subject_prizes.yaml`) carries
all four, e.g. the top 1-bar grail `prize_Am_985_00`:

```yaml
invertible_at: [8, 10, 12]
inversion_shifts:  [{distance: 8, diatonic_shift: 14}, {distance: 10, diatonic_shift: 16}, {distance: 12, diatonic_shift: 11}]
stretto_offsets:          [{offset: '3/8', overlap: 0.62, quality: 0.7}, {offset: '7/16', overlap: 0.56, quality: 1.0}]
inversion_stretto_offsets:[{offset: '5/16', overlap: 0.69, quality: 0.91}, {offset: '7/16', overlap: 0.56, quality: 1.0}]
```

| Capability | Field | Reaches the composed pair? | Consumed on compose? |
|---|---|---|---|
| Self-stretto | `stretto_offsets` | **yes** (`domain_subject.py:111`) | **yes** — the only one |
| Invertible @10th/@12th | `invertible_at` + `inversion_shifts` | **yes** (`domain_subject.py:109-110`) | **no** — read only by certify + demo |
| Mirror-stretto | `inversion_stretto_offsets` | **NO** — not a field on the pair | **no** — dropped before the pair |

- `GeneratedSubjectPair` has exactly three DCP fields; **there is no
  `inversion_stretto_offsets` member** (`common/domain_subject.py:109-111`).
- `pair_from_survivor` reads `invertible_at`, `inversion_shifts`, `stretto_offsets` from the
  manifest row and stamps them, but has **no read** of `inversion_stretto_offsets`
  (`subject_generator/subject_dcp_render.py:82-114`). The row key is silently discarded. Only
  `result_from_survivor` reads it — into a `DcpSubjectResult` for the catalogue/demo path
  (`subject_dcp_render.py:139-154`), never onto a pair.
- `invertible_at`/`inversion_shifts` are read **only** by the certify relabel
  (`subject_dcp_certify.py:55-56`) and the demo writer (`midi/subject_demo.py` `build_demo`); a grep of
  `src/planner`, `src/episode`, `src/composition_model`, `src/exordium` finds **zero** compose
  readers.
- Self-stretto is the one live wire: `certified_stretto_delays(pair)` sorts `pair.stretto_offsets`
  best-first and seeds the delay grid directly (`planner/entry_planner_lines.py:29-39`,
  `entry_planner_build.py:313-332`).

### 0.2 The "inversion" the planner does have is the wrong one

`treatment_for` can emit `"inversion"` (`entry_planner_lines.py:51-100`), but `_inversion_octaves`
(`entry_planner_lines.py:103-156`) computes a **geometric** self-mirror — it reflects
`subject_degrees` about `subject_degrees[0]` (`((2*anchor-d-1)%7)+1`) and mirrors MIDI about the
anchor pitch. It **never** consults `invertible_at`, `inversion_shifts`, or
`inversion_stretto_offsets`. So even the one inversion the engine performs is un-certified
geometry, blind to the profile the sweep proved.

### 0.3 The episode "exchange" is generic and degrades silently

- An exchange episode fires at `ctx.spec.exchange_at is not None` (`episode/render_repetition.py:132`);
  `exchange_at` itself is chosen by **ambitus geometry** — `n_reps//2` gated on
  `voice_exchange_viable`, which only checks register widths (`episode/episode_planner_build.py:202-206`,
  `episode_planner_skeleton.py:28-41`). It never reads the certified interval.
- `_certified_exchange_output` builds candidates with `dovetail_candidates` (no interval lift)
  and seats them with `rank_seated` (subject→leader, CS→follower, each at its own opening
  octave); the only thing making it an "exchange" is a leader-voice swap at `r >= exchange_at`
  (`render_certified_exchange.py:212-224`, `render_repetition_frame.py:86-89`). The interval-lifted
  derivation that *would* consume the cert (`episode_exchange._exchanged` →
  `counterpoint.certify.exchange_shift`) is **dead on compose — called only from tests**
  (`counterpoint/episode_exchange.py:53-65`).
- When no pair seats, `_certified_exchange_output` returns `None` **silently**
  (`render_certified_exchange.py:244`) and `render_repetition._render_repetition` falls through to a plain
  joint solve (`render_repetition_solve._run_transform_loop`; the hybrid of `counterpoint_solver_legal_set.md` S19). No log, no counter, no record. Only a *success* logs.
- The pair's DCP fields never even reach this layer: `EpisodeSpec` and `_EpisodeContext` carry no
  subject-pair/inversion member (`common/domain_plan.py:76-99`, `episode/render_types.py:57`).

### 0.4 There is no device attestation, and a failed device degrades silently

- The piece checker's fault vocabulary is 12 kinds (`common/constants_piece.py:73-90`); **none**
  is a device-presence kind (grep for `stretto_present|inversion_present|exchange_present` → 0).
  The kinds that read the *plan* at all are only `chord_not_stated`/`unrooted_arrival`.
- The one device invariant, `StrettoIffDelay` (`planner/plan_invariants.py:118-123`), runs at
  **plan** time over `EntrySpec`s and only checks `treatment=="stretto" iff delay is not None`.
  It says nothing about the notes; there is no `InversionIff`, `ExchangeIff`, or mirror-stretto
  invariant.
- On failure `_build_entry` **does not throw**: it proposes `[treatment, "statement", "inversion"]`,
  ships the first fault-free render, else logs a `WARNING` and ships the least-faulty spec — with
  its `treatment` field silently **rewritten to the fallback** (`entry_planner_build.py:70-109`).
  `imitative.py`'s trace then records the *degraded* value (`imitative.py:410-413`), so a certified
  stretto downgraded to a plain statement is invisible outside a log line.

### 0.5 The pipeline the schedule attaches to

`composition_model/imitative.py` plans then renders:
`build_spans` (`imitative.py:280-360`) → `entry_planner.plan_entries` (treatments via
`treatment_for`) + `plan_episodes`/`assign_episode_progressions` (the exchange seat) →
`validate_plan_invariants` (plan-time) → `plan_harmonic_grid`. `render_model_body`
(`imitative.py:364-414`) splits **exposition = the first `voice_count` entries**, **development =
the rest**; the exordium renders the exposition, then each development entry renders with
register reseating. Publish gates on **E010** — `checker.audition_gate.assert_audition_clean`
throws inside `publisher.publish.publish_piece` before render (laws.md E010). The `duetto`
device schedule is an overlay on exactly these spans.

---

## 1 · The genre — occasion / form / idiom vector, knobs, additive proof

### 1.1 The vector

Per `axes.md` (identity is the correlated signature across five dimensions, never one axis;
treatments are presets over the counterpoint axes) and `genre_taxonomy.md` (Occasion × Form ×
Idiom; a `genre` is shorthand for one triple + performance defaults). The `duetto` is a new
**occasion** over the existing **imitative Form** — *not* a new Form. It sits beside ricercar /
capriccio / canzona in the imitative-occasion family (`genre_taxonomy.md` §5.3).

**Why not a new Form.** `canon` earned its own Form only because its second voice is *mechanically
derived* by a lock the imitative Form cannot express (`genre_taxonomy.md` §5.3, `canon.yaml`). The
duetto's countersubject is **freely composed** (a real CS, as in the invention), and its devices
(self-stretto, exchange, mirror-stretto) are **entry treatments and episode seats** — exactly what
the imitative Form already schedules (self-stretto *is* an imitative treatment today). The
dramaturgy is therefore a **device schedule overlaid on the imitative spans**, not a rival spine.
This honours A002 (one engine, no per-genre code branch): the new treatments are presets over the
counterpoint axes, gated by knobs.

### 1.2 The genre file (`data/genres/duetto.yaml`)

```yaml
# No `name:` key: the file stem is the genre's identity (the key was retired by #0380).
# (the genre's working name was renamed to duetto; see §6).
# Occasion/Form/Idiom triple (genre_taxonomy.md §3): an imitative occasion whose dramaturgy
# displays a grail subject's certified double-counterpoint capabilities.
occasion:            duetto
form:                imitative          # NOT a new Form: the CS is freely composed (cf. canon)
idiom:               dialogue           # the imitative default

voice_count:         2
metre:               [4, 4]
subject_length_bars: 2                  # OPERATOR-RULED: the 2-bar frame 4-4_2bar_bar_2v (prize_C_65_00 ...)
harmonic_rhythm:     bar
opening_degree:      1
opening_octave:      4
answer_interval:     5                  # OPERATOR-RULED 2026-08-23: tonal answer at the 5th (fugal/learned), not the octave
exordium:            standard_exposition
subject_modulates:   false
scope:               long               # OPERATOR-RULED: duetto-scale ~80-120 bars, matching BWV 803 (§2.3)
codetta:             optional

# Continuous flow (D017): the duetto runs on and only the final closes. axes.md §7 permits an
# interior cadence only when it is subtle (elided, light), never a heavy mid-piece halt, and it
# sanctions no particular arrival, the mirror-stretto climax included. [2026-09-23: this draft
# read "the one sanctioned interior arrival, axes.md §7", a misattribution (charter §9); the
# shipped duetto.yaml is corrected alike.]
continuous_flow:     true
archetype_bias:      [scalar, sequence, triadic, compound]

# Performance defaults
tempo:               100
default_affect:      Freude             # major grails; minor grails default to a graver affect
humanisation_intensity: 0.4
consort:             harpsichord

# --- Subject draw: a grail, or nothing (new intricacy rung, §1.4) --------------
intricacy:           grail              # draws a subject with ALL FOUR capabilities; throws if none

# --- THE DEVICE SCHEDULE (the duetto's identity; OFF by default everywhere else) ---
# OPERATOR-RULED 2026-08-23: EXHIBITION, not idiomatic restraint -- display the FULL
# combination set (all certified exchanges + both strettos + inversion + the pseudo-3rd
# voice), ordered as a build (§2.1-2.2). Not "each device once".
duetto:
  exhaustive:             true          # exhibit every certified combination, not a curated subset
  deploy_exchange:        [8, 10, 12]   # ALL certified exchanges (octave, tenth, twelfth)
  deploy_mirror_stretto:  true          # stage the inversion-stretto (all viable offsets)
  pseudo_third_voice:     true          # swell to near-3-voice (parallel 3rds/10ths) at the 10th-exchange peak; SPARING
  # self-stretto needs no knob: the imitative treatment scheduler already deploys it (§0.1)
```

Every field except the `intricacy` rung and the `duetto:` block already exists and is validated
against a closed set at resolve time (`data/genres/_readme.md:14-110`; genre-specific knob blocks
are precedented by `canon.yaml`'s `canon:` block).

### 1.3 How a knob switches a device ON — the seam

The existing "additive, off by default" mechanism is `merged.get("<knob>", DEFAULT)` in the brief
resolver, where `DEFAULT` keeps every current genre byte-identical (`brief_resolver.py:139` for
`intricacy`; `:225-229` for engrave flags — "*both default off, so a genre naming neither is
byte-identical*"). The `duetto:` block resolves the same way:

- `deploy_exchange` defaults `[]`, `deploy_mirror_stretto` defaults `False` → threaded into
  `ResolvedBrief` (the pattern at `domain_brief.py:314-316`).
- `treatment_for` (`entry_planner_lines.py:51-100`) — the single seam that *proposes* devices —
  gains two branches guarded on `brief.deploy_mirror_stretto and mirror_stretto_viable(pair)` and
  on `brief.deploy_exchange and pair.invertible_at ⊇ {…}`. For any genre that leaves the knobs at
  default, **the guard is false and the branch never fires** — the entry/episode planners behave
  exactly as today.
- The new treatments (`exchange`, `mirror_stretto`) are added to `TREATMENT_VOCABULARY`
  (`domain_plan.py:13-22`) but are only *proposed* under those guards, so no other genre emits
  them.

### 1.4 The `grail` intricacy rung (additive draw filter)

Today `_meets_intricacy` (`subject_source_dcp.py:45-61`) has `tour_de_force` (requires a viable
self-stretto) and `rich` (requires 10th AND 12th). **Neither requires the full grail.** Add a rung
`grail` that requires the library row to satisfy the manifest's own `is_prize`
(`subject_dcp_search.py:89-105`): `invertible_at ⊇ {10,12}` **and** `stretto_offsets` non-empty
**and** `inversion_stretto_offsets` non-empty. `INTRICACY_DEFAULT` stays `ordinary`
(`domain_brief.py:314-316`), so every existing genre draws exactly as before; only
`duetto.yaml` opts in. Without this rung the pool could admit a non-mirror-strettable subject
and the mirror-stretto climax would have nothing to deploy.

### 1.5 Additive proof (the invention is byte-identical)

1. **Draw:** invention leaves `intricacy` unset → `ordinary` → any legal subject, unchanged. Only
   `duetto` sets `grail`.
2. **Domain:** the new pair field `inversion_stretto_offsets` defaults `()` → every non-grail pair
   is byte-identical; `pair_from_survivor` only populates it when the row carries it.
3. **Plan:** the new treatments are proposed only under the duetto guards → invention entries and
   episodes plan identically; `treatment_for`'s existing statement/stretto/inversion logic is
   untouched.
4. **Invariants:** the new spec invariants (§3) are `iff` mirrors that are **vacuously true** when
   the treatment is absent (no `exchange`/`mirror_stretto` entry → nothing to check), exactly like
   `StrettoIffDelay` on a non-stretto entry.
5. **Attestation / no-fallback:** the device *attestation* is genre-scoped (§4) — it fires only
   when `brief` carries a device schedule. The **treatment fallback**, however, is now retired for
   **every** entry (invention included): `device_proposals` always returns exactly the planned
   treatment, so an entry that will not realise clean surfaces its fault for E010 rather than being
   silently rewritten to another treatment (operator ruling 2026-08-24; supersedes §0.4 and the
   "invention fallback preserved" stance below).

The falsifiable form of this proof is a **byte-identity check across the current genres before/after
wiring** (the pattern `genre_taxonomy.md` Phase 0 used) — E008 forbids golden files, so this is a
one-shot equality assertion in the wiring commit, not a retained fixture.

---

## 2 · The authored form — dramaturgy as the display

### 2.1 The principle — exhibition, ordered as a build (operator ruling 2026-08-23)

**This is exhibition, not idiomatic restraint** (operator, 2026-08-23). Supersedes the first draft's
"each device once, never a catalogue": the duetto's whole reason to exist is to *show the grail's
full capability set*, so it deploys **every certified combination** — all three exchanges (octave /
10th / 12th), the inversion, the self-stretto, the mirror-stretto, and the pseudo-third-voice
richening — not a curated few. This is the **Art of Fugue's own method**: a systematic tour where
each section demonstrates one device, the completeness *being* the point.

The one discipline kept is **shape**: the tour is **ordered as a build**, not a flat list. The
carrier is the existing `DramaturgicArc` (`climax_bar`, `tension_curve`, `register_apex`, `axes.md`
§4): each device sits at its point on a rising curve of contrapuntal audacity, so the exhibition is
*complete AND directed* — a demonstration that is also a piece, like a Contrapunctus. The exchange
sections double as the modulating episodes; the strettos crown the approach home; a **rounded return**
(BWV 803's own device, §2.4) recapitulates the opening pair before the close.

### 2.2 The exhibition schedule (over the imitative spans, §0.5)

**AS BUILT since 2026-09-19 (fingerprints W2): the carrier is the LEDGER, not the arc.** The rows
below are the design's build ORDER and stay the authority for it; what changed is how a piece
places them. `planner.exhibition_ledger.build_ledger` enumerates this pair's certified
combinations ONCE per piece, in exactly this order — exchanges (8, 10, 12) → inversion → mirror
strettos → the further self strettos → the best self stretto — and each is placed EXACTLY ONCE, at
a journey STATION rather than at a fraction of the tension curve:

| ledger station | where it lands | rows |
|---|---|---|
| `panel` | the exchange-capable panels the walk cut, in bar order | 2, 3, 4 |
| `first_arrival` | the first non-home key arrival | 5 |
| `far_point_pile` | the far point's ground block, entries one subject apart, at most Bach's interior pile size -- in WAVES with an episode between them where the strettos cannot run back to back without an entry opening a claim late (operator rulings 2026-09-28, `fingerprints_w1_form.md` §4.7c) | 6, 7 |
| `travel` | the far-point strettos past Bach's pile size: a trade, panel-start or panel-end entry in another key, the middle keys first (ruling 2026-09-28, cap and spread) | 7 |
| `peroration` | the recap, at the tonic return | 8 |

The tension-band plateau this replaces (`STRETTO_DEV_TENSION`) gave the tightest device to EVERY
development entry above 0.75 and then another at the peroration, so one combination could sound
three times; `plan_invariants_exhibition` now refuses a plan that repeats one or leaves one owing.
Row 7's super-climax is the stacking rule: a pair whose self- and mirror-offsets coincide has them
abutting in the pile.

The full combination set for a grail, ordered as a build. Bars are for a **2-bar-subject,
duetto-scale** piece (`scope: long`, ~90–110 bars — operator-ruled, §2.3); each statement ≈ its
subject length, each device-section ≈ 4–8 bars with its episode approach.

| # | Section | Device exhibited | Key | Corpus / theory warrant |
|---|---|---|---|---|
| 1 | Exposition | Subject → tonal answer (5th) + CS, plain | home → V | invention exposition; every Duetto opens so |
| 2 | Confirmation | Direct pair, then **exchange at the octave** (gentle first swap) | home | trivial-but-certified `invertible_at[8]` |
| 3 | Episode I → arrival | **Exchange at the 10th** + **pseudo-3rd voice** swell (parallel 3rds/10ths) | → V / v–III | AoF *Canon alla Decima*; Fux double-cpt-at-the-10th |
| 4 | Central development | **Exchange at the 12th** | → vi–ii / VII–iv | AoF *Canon alla Duodecima* |
| 5 | Inversion panel | The **inverted** subject stated as a pair (prime pair turned upside-down) | mid-journey | AoF *Contrapunctus inversus*; Duetti inversion |
| 6 | Climax (`climax_bar`) | **Mirror-stretto** — prime × its inversion, at each viable offset | approaching home | AoF *per Augmentationem in Contrario Motu* |
| 7 | Super-climax (if certified) | **Self-stretto + mirror-stretto** stacked at a shared offset | dominant prep | see below |
| 8 | Rounded return + close | Opening pair recapitulated, tightest **self-stretto** into the PAC | home | BWV 803 return (bars 121–144); close ≈2 bars |

The **build** runs: plain pair → octave swap → tenth swap (+ 3-voice swell) → twelfth swap →
the pair inverted → the subject against its mirror → against its mirror *and* itself → home. Each
step is a strictly greater feat of the *same* material, so completeness reads as intensification.
Where a subject certifies multiple stretto offsets (e.g. `prize_Am_985_00`: two self + two mirror),
the exhibition shows **each** — that is the point of exhibition; a subject with one offset each
(e.g. `prize_C_65_00`) simply has a shorter panel there.

**The super-climax (§7)** is now scheduled, not merely optional: when a subject's self-stretto and
mirror-stretto share an offset at top quality (`prize_Am_985_00` is stretto-perfect at **7/16 for
both**), sections 6–7 stack them; a subject that does not certify a shared offset takes them in
sequence. Either way both are exhibited.

**No idiomatic pruning, but still checker-clean.** "Not necessarily idiomatic" means the *ordering
and density* are display-driven, not that faults are tolerated: E010 still gates every section to
error-clean, and every device's vertical is sweep-certified, so exhibiting all of them cannot ship a
fault (§4). The exhibition is exhaustive in *coverage*, never in *dissonance*.

### 2.3 Proportion

- **Duetto-scale, 2-bar frame — operator-ruled 2026-08-23.** `scope: long`, **~90–110 bars**,
  matching BWV 803's fullness (149) — enough room for the eight-section exhibition (§2.2) plus the
  **rounded return** (opening pair recapitulated register-for-register as BWV 803 does at bars
  121–144). The subject is drawn from the **2-bar frame** `4-4_2bar_bar_2v` (`prize_C_65_00`,
  `prize_C_31_01`, … — the operator's named pool): a 2-bar spun subject fills ~100 bars the way BWV
  803's own long subject does, where a 1-bar subject would need padding. Measured spans for the read:
  inventions 21–62 bars (median ≈ 32); Duetti 39–149; AoF canons 81–179.
  *(Since 2026-08-24, commit dd30f1c2e: `duetto.yaml` sets `subject_length_bars: 1`, so the duetto
  draws its grail from the 1-bar frame; its length is the authored body range of §9.1.)*
- The 2-bar frame carries **16 grail subjects** (`prize_count: 16` in `subject_prizes.yaml`) — a small
  but sufficient library for a display genre; the `grail` intricacy rung draws only from these.
- **Close ≈ 2 bars** (`planner_authority_rejected.md` §1: median 2, 42% one bar, p99 = 10). The
  self-stretto peroration folds into this — the tightening *is* the approach to the PAC.
- **Key journey** reuses the invention's mined per-mode dwell (`invention_journey.yaml`,
  `imitative.imitative_journey.draw_route`): open home, travel to V/vi (major) or v/III/VII (minor),
  return home. The exchange seats ride the journey's arrivals rather than inventing key targets —
  this keeps the tonal plan corpus-mined even though the *device placement* is authored.

### 2.4 The corpus-grounding fork — resolved, escalated where it must be

**The fork (prompt §The one open design fork).** The material grammar mines cleanly; the
*dramaturgy* — when the exchange and mirror-stretto become the spine — has no large mined Bach
template, so the form is **authored**, a step toward "authored form."

**Resolution — three strata, honestly separated:**

1. **Material grammar — fully mined, no change.** Harmony, gait, figuration, cadence come from the
   invention corpus exactly as the invention uses them (`data/mined/inventions/`). The duetto
   introduces *no new surface grammar*.
2. **The devices are idiomatic 2-voice Bach — directly warranted.** The canonical DB holds seven
   genuine two-actuator contrapuntal-display movements whose identity *is* these devices:
   - **Art of Fugue canons** (BWV 1080/21–24, all 2 actuators): *alla Ottava*, ***alla Decima* in
     Contrapunto alla Terza** (= invertible at the 10th → counterpoint at the 3rd), ***alla
     Duodecima* in Contrapunto alla Quinta** (= invertible at the 12th → counterpoint at the 5th),
     and ***per Augmentationem in Contrario Motu*** (= melodic inversion). The titles name the grail
     capabilities. Measured: these canons are consonance-saturated — the dissonant interval classes
     (1, 2, 11) are the *rarest* between the two voices — the signature of strict invertible
     counterpoint.
   - **The four Duetti** (BWV 802–805, genre `duet`, 2 actuators, 39–149 bars): Bach's own *free*
     two-voice contrapuntal-display genre — invertible counterpoint, stretto and inversion in a
     sectional exposition/development/episode form, not a strict canon. **The operator names
     BWV 803 (Duet No. 2, F major, 2/4, 149 bars) as the target** (mid-session, 2026-08-23) — the
     most rigorously invertible of the four. Measured structure (canonical DB, 8-bar register
     windows): a large-scale **rounded return** — the opening material of bars 9–32 recurs
     *register-for-register* at bars 121–144 — around a contrapuntal middle (bars ~33–112) with
     structural low-register arrivals at bars 25, 73, 137. So the Duetto's shape is
     *exposition → invertible development → return*, exactly the arc the duetto compresses.
   So the devices are not exotic imports; they are what Bach's two-voice display music is made of,
   and the operator's own target names the genre.
3. **The dramaturgy — authored, and this is correct.** Learning form/structure/repetition from a
   corpus is a **standing refusal** (`planner_authority_rejected.md` §4: "*~2 years and ~12
   architectures, all failed; the constraint approach is the considered outcome*"). *Every* Sérenda
   genre's form is authored; "mined grammar, authored form" is the method, not an exception. The
   only real novelty is a **thinner corpus twin**: the invention's authored form can be sanity-read
   against 15 movements, the duetto's against ~7 (Duetti + canons). That is a smaller step than
   the prompt fears — the *same* method with less corroboration, not a new kind of move.

**What the authored form still rests on, measurably:** the invention's exposition length and mined
key journey (§2.3); Bach's close length (§2.3); the seven display movements' proportions; and
counterpoint theory on staging invertible counterpoint and stretto (Marpurg, *Abhandlung von der
Fuge*; Fux, *Gradus* — invertible counterpoint at the 10th/12th and stretto as the learned
climax). Nothing about the *proportions or ordering* is fitted to the corpus; they are authored and
ear-gated.

**Recommendation: PROCEED with the authored form.** **Escalate to the operator:** (a) the
**name** (§6); (b) whether the exact bar-proportions in §2.3 are right — that is an ear judgement,
not a measurement, and belongs to the one confirming compose. The fork does not block the engine
design; it only asks the operator to bless "authored form on a thin twin," which §4's refusal
already sanctions in principle.

---

## 3 · The four engine devices, to implementable precision

Each device names its seam, its corpus fact, and the **must-reject fixture** it ships (validators
are falsifiable — CLAUDE.md Testing; every new checker ships fixtures it *must* reject). Devices
A–C are the certified-capability wiring; Device D (§3.3a) is the operator's pseudo-third-voice.

### 3.1 Device A — carry mirror-stretto onto the pair (small; the enabling gap)

**Problem.** `inversion_stretto_offsets` is dropped before the pair (§0.1); the planner can never
read it. It is the *only* one of the four with no domain carrier at all.

**Change.**
- Add to `GeneratedSubjectPair` (`common/domain_subject.py:111`), beside `stretto_offsets`, the
  identical triple shape:
  ```python
  inversion_stretto_offsets: tuple[tuple[Fraction, float, float], ...] = ()  # (offset, overlap, quality)
  ```
  Default `()` → every non-grail pair byte-identical.
- Populate in `pair_from_survivor` (`subject_dcp_render.py:93-114`), **verbatim parallel** to the
  existing `stretto_offsets` block (the compose-path manifest rows carry the full triple — verified
  on `prize_Am_985_00`):
  ```python
  inversion_stretto_offsets = tuple(
      (Fraction(so["offset"]), float(so["overlap"]), float(so["quality"]))
      for so in (row.get("inversion_stretto_offsets") or [])
  )
  # ... pass inversion_stretto_offsets=inversion_stretto_offsets into GeneratedSubjectPair(...)
  ```
- Stamp it on the **live sweep pair** too, so a streamed (non-library) grail does not lose it: in
  `evaluate_pair` the `inv_offsets` are already computed for the `DcpSubjectResult`
  (`subject_dcp_search.py:209`) but not stamped — add them to the `dataclasses.replace` at
  `:229`, mirroring how `stretto_offsets` are stamped at `:238`.

**Corpus fact.** `prize_Am_985_00.inversion_stretto_offsets = [(5/16, .69, .91), (7/16, .56, 1.0)]`
— a mirror-stretto certified viable (quality up to 1.0). The mirror device is the AoF *Contrario
Motu* canon intensified into stretto.

**Must-reject fixture.** `pair_field_carries_inversion_stretto`: build a pair from a manifest row
that carries `inversion_stretto_offsets`; assert `pair.inversion_stretto_offsets` is non-empty. A
build that drops the field (today's behaviour) **fails** the fixture.

### 3.2 Device B — the certified 10th/12th exchange seat (medium; mostly wiring)

**Problem.** `invertible_at`/`inversion_shifts` reach the pair but are read by no composer; the
episode "exchange" is a generic voice-swap chosen by ambitus, and the interval-lifted derivation is
dead on compose (§0.2–0.3).

**Change (two seams).**
- **Plumb the cert to the episode layer.** Thread `invertible_at` + `inversion_shifts` from
  `GeneratedSubjectPair` onto `EpisodeSpec` (`domain_plan.py:76-99`) and `_EpisodeContext`
  (`render_types.py:57`) — today neither carries any pair/inversion field, so the certified distance
  is *structurally unreachable* from `render_certified_exchange`.
- **Choose the distance from the cert, not from ambitus.** In `episode_planner_build.py:202-206`,
  gate/annotate `exchange_at` on `pair.invertible_at` (only stage an exchange episode at a distance
  the pair actually certifies; the `deploy_exchange` knob picks the order 10 then 12).
- **Realise the interval lift.** In `render_certified_exchange.py:212-224`, replace the generic
  `dovetail_candidates` + `rank_seated` (which merely swaps voices at each line's opening octave)
  with the interval-lifted derivative — the machinery already exists: `episode_exchange._exchanged`
  (`counterpoint/episode_exchange.py:53-65`) lifts the CS via `counterpoint.certify.exchange_shift`
  at the certified distance. Feed it `inversion_shifts[distance]` rather than re-deriving. The
  concrete diatonic derivation to reuse is in the demo (`midi/subject_demo.py` `_emit_developments`):
  `base = anchor*7 + (deg0-1) + shift; cs_shifted = ((d-1+shift) % 7) + 1`.

  (`DCP_DISTANCES = (7, 9, 11)` diatonic steps map to interval numbers `{7:8, 9:10, 11:12}` via
  `certify.py:35-36`; `inversion_shifts` is keyed by interval number, so `inversion_shifts[10]` /
  `[12]` are the seats.)

**Corpus fact.** AoF *Canon alla Decima* and *alla Duodecima* — Bach's own two-voice pieces whose
subject sounds against its counterpoint transposed a 10th / a 12th. `prize_Am_985_00.inversion_shifts
= {8:14, 10:16, 12:11}`.

**Must-reject fixtures.**
- `exchange_reads_certified_shift`: seat an exchange at the 10th for a pair whose
  `inversion_shifts[10] = k`; assert the realised CS transposition equals the certified diatonic
  shift `k`. A seat that ignores the cert (today's generic swap) **fails**.
- `exchange_iff_shift` (spec invariant, §3.4): an `EpisodeSpec`/`EntrySpec` scheduling an exchange at
  a distance the pair does **not** certify must raise — the fixture ships an `exchange@10` spec on a
  pair with `invertible_at = [8]` and asserts the raise.

### 3.3 Device C — the inversion-stretto entry treatment (largest; genuinely new)

**Problem.** No treatment overlaps the subject's prime with its melodic inversion at a certified
delay. `_line_for_voice` gives *both* voices the same subject under `stretto` and only falls to
`cs1` under `inversion` (`entry_planner_lines.py:159-172`); there is no "prime × its own inversion"
line pair.

**Change.**
- Add a treatment string `mirror_stretto` to `TREATMENT_VOCABULARY` (`domain_plan.py:13-22`). (The
  vocabulary already reserves `dialogue_invert`, which is distinct — that is a voice-role invert,
  not a stretto against the inversion.)
- Add `certified_inversion_stretto_delays(pair)` beside `certified_stretto_delays`
  (`entry_planner_lines.py:29-39` is the template): read the new `pair.inversion_stretto_offsets`,
  sort best-first by `(-quality, -overlap)`, return the bare offsets.
- Add `mirror_stretto_viable(pair) = bool(pair.inversion_stretto_offsets)` beside `stretto_viable`
  (`:42-48`), and a `treatment_for` branch (`:78-100`) that proposes `mirror_stretto` at the
  climax span when `brief.deploy_mirror_stretto` and viable.
- The line pair: **leader plays the prime**; **follower plays the melodic inversion** (reuse the
  `_inversion_octaves` geometry, `:103-156`, which already builds a diatonic inversion — but now it
  is deployed as the *follower against a prime leader*, at the certified delay, not as a lone
  inverted entry). The delay seeds the render grid exactly as self-stretto does
  (`entry_planner_build.py:313-332`, but reading the inversion-stretto list).

**Corpus fact.** AoF *per Augmentationem in Contrario Motu* — Bach's two-voice canon of a subject
against its own contrary-motion image; the mirror-stretto is its stretto form.
`prize_Am_985_00.inversion_stretto_offsets` certifies delays at 5/16 (q .91) and **7/16 (q 1.0)**.

**Must-reject fixtures.**
- `mirror_stretto_iff_offset` (spec invariant, §3.4): a `mirror_stretto` entry with `delay is None`
  must raise (mirror of `StrettoIffDelay`).
- `mirror_stretto_follower_is_inversion`: render a `mirror_stretto` entry; recover the follower's
  interval sequence and assert it is the diatonic inversion of the leader's. A follower that plays
  the prime (a plain self-stretto) **fails**.

### 3.3a Device D — the pseudo-third voice (operator request 2026-08-23; near-3-voice from the 10th)

**Goal.** At the 10th-exchange peak, swell to a **near-three-voice** texture by doubling one line in
parallel 3rds/10ths — "extra value" from the grail without a third real voice. This is the textbook
application of invertible counterpoint at the tenth (Fux, *Gradus*; Marpurg): *double counterpoint at
the 10th permits the addition of a third part in thirds/tenths*, because the doubling line is the
lower voice transposed, which the 10th-invertibility guarantees consonant.

**It stays within the 2-voice charter.** The doubling is **parallel, not independent** — it is a
*texture on one voice*, the `parallel_10ths` / `parallel_6ths` **pairing** of the predecessor
project's imitative design (`docs/archive/imitative_design.md` §L3i; the corridor-lock at
`parallel_10ths` = leader ± 15–17 semitones, the major/minor 10th ± 1 for passing tones). No third
actuator is added; `voice_count` stays 2. So this needs **no charter exception** and no new Form.
(Corrected 2026-09-15: this paragraph said the pairing was "already modelled on the imitative path"
and that the device "reuses an existing pairing". It is modelled nowhere in this codebase — see the
as-built note on Device D below — and the design it cited was archived as an unbuilt inheritance.)

**Only where a part can sound two notes (2026-10-02).** The doubling is a chord member IN ITS OWN PART, so
it needs a keyboard hand: the episode planner admits it only where both exchanging parts can sound two
notes at once (`episode.episode_pseudo_third.pseudo_third_admitted`, the parts' `max_simultaneous`). On
the single-line consort duetti it wrote unplayable tenths (oboe_violone G/1000 b28-29, recorder_duo b20;
Bob 2026-10-02); there the 10th exchange keeps its two lines.

**No double over a leap (operator ruling 2026-10-06).** The hand that doubles also plays the line, so over a leaping
line it stretches a tenth while it jumps (D/37 bar 35: F#2/A3, E2/G3, C2/E3, all three named by Bob). A double is kept
only where its head -- the real note it doubles -- is reached AND left by at most a step (`PIECE_STEP_MAX_SEMITONES`;
a repeated pitch is no leap; a voice's first or last note has no neighbour on that side): the fourth at-source gate,
`episode.pseudo_third._drop_leapt`, run before the parallel certification. The tenth registration (2026-08-24) is
unchanged. Measured on master: duetto C and Am seeds 1000-1009 keep 6 of their 12 doubles; D/37 keeps none of its 3.

**Change.**
- A `pseudo_third_voice` knob (default `False`; §1.2). When set, the 10th-exchange section
  (`deploy_exchange` includes 10) additionally applies the `parallel_10ths`/`parallel_6ths` pairing
  to the leader for its span — the follower shadows the leader a diatonic 3rd/10th away.
- **Kept sparing** (a *dial*, prompt §2-bonus): a swell over the 10th-exchange section only, then the
  texture recedes to two real lines. Pervasive parallel-3rd doubling *is* a third voice and tips into
  sinfonia (charter-blocked); the schedule confines it to one panel.

**Cleanliness — guaranteed, not hoped.** Parallel *imperfect* consonances (3rds/6ths/10ths) are
legal; only parallel *perfects* (5ths/8ves) are the `parallel_perfect` fault (`constants_piece.py`,
a **warning** since the 2026-08-28 Bach calibration). The one extra theory condition — the *original*
pair must not move in parallel where the third is doubled, else the composite throws parallel
perfects — is **certified at generation**: `episode.pseudo_third` drops any double that forms a
parallel perfect against a real voice (`find_pair_parallels`), and the texture recedes to two lines.
So the 10th-invertibility makes the doubling *likely* clean; the at-source veto makes it *certainly*
clean. *(Corrected 2026-09-15, #0396: this read "an error, enforced by that checker under E010"; a
warning-tier kind no longer gates an audition.)* (The 12th gives a different, non-3rd doubling; the clean
parallel-3rds pseudo-voice is specifically the **10th's** gift, which is why §2.2 places it there.)

**How the checker reads the double (G3d, 2026-10-09; `docs/Tier3_Design/scarlatti_grips/design.md` S1.3, S4.3,
S5.3).** The double is an UNMARKED member of its part's co-onset group (`Note.grip` stays False), so the line rule
(`theory.voice_line`) reads the group's LOWEST note, the doubled line, as before: every line kind (the parallels, the
repeats, the resolutions) sees the duetto's two real voices unchanged. The SONORITY kinds now read the double too
(`checker.piece_checker_sonority`: range, chromatic warrant, struck second, crossing and unison on the hand envelope,
cross relation, exposed second), and the compose gate's per-part reach (`playability.playability_part_reach`) holds
it to the ONE hand that plays it. Measured on the G3D Q1 (B5): the only new lines are `hand_reach` WARNINGS, one per
double, 10 in the five Q1 pieces carrying Device D (DA D/37, SQ Am/1002, Dm/1002, G/1002, G/1004); no other kind moved.

**Reach admission.** A same-hand tenth survives only if the actual attack group fits the declared
hand. Device D reads the same per-part reach as the final checker and omits the proposed double if
the attack exceeds it. The underlying two-voice exchange still sounds. This supersedes the
2026-10-09 exception for one-hand tenths.
- **A WARNING kind vetoed.** `episode.pseudo_third._drop_parallels` DROPS a double that makes a parallel perfect
  against a real voice. `parallel_perfect` is a WARNING kind (D012), and the 2026-10-07 ruling (CLAUDE.md *Out of the
  rut*) makes every warning kind a COST in a generator, never a veto. The drop predates that ruling and is documented
  as designed (above; the capriccio's two-part support `certify` was the same case until its deletion on 2026-10-09,
  `toccata.md` S6c "Head-only vertical checks"). It is not copied into any new producer (the scarlatti grip search prices, it does not veto, G3d S4.4).

**Corpus / theory warrant.** AoF *Canon alla Decima in Contrapunto alla Terza* — the title says it:
invertible at the 10th ⇒ counterpoint at the 3rd, i.e. the parallel-3rd doubling is the canon's own
premise. Measured: the AoF Decima canon is consonance-saturated (dissonance classes rarest, §2.4).

**Must-reject fixture.** `pseudo_third_no_parallel_perfects`: render a 10th-exchange span with
`pseudo_third_voice` on a fixture where doubling the leader in 3rds would create a parallel 5th
between the composite and the real bass; assert the checker reports `parallel_perfect` (a warning since
2026-08-28, #0396: E010 no longer refuses it, the at-source drop does), never a silent ship. Converse `pseudo_third_holds_when_clean` must pass on a span
where the doubling is consonant throughout.

### 3.4 Spec invariants (plan-time, beside `StrettoIffDelay`)

Add to `plan_invariants.py:118-123` and mirror in `validation/formal_plan.als` *(that model was
archived 2026-09-15; the runtime checks are the authority)*:

- `ExchangeIffShift` — an entry/episode with an exchange treatment has a certified
  `inversion_shifts` entry for its distance, and vice versa.
- `MirrorStrettoIffOffset` — `treatment == "mirror_stretto"` iff `delay is not None`.

These are **necessary but not sufficient** (they bind specs, not notes) — §4's attestation is the
notes-level half. They are vacuously true on non-duetto plans (additive proof §1.5.4).

---

## 4 · Attestation & no-fallback policy

Two independent failure modes, two gates. The device *attestation* (§4.2) is **genre-scoped** — it
fires only when the brief carries a device schedule. The **treatment fallback**, by contrast, is
retired for **every** entry (operator ruling 2026-08-24): fallback is a sin, so no entry — invention
or duetto — is ever silently rewritten from its planned treatment to another.

### 4.1 Deploy-or-surface (L030 — no silent device omission, no silent substitution)

The **treatment fallback is retired for every entry** (operator ruling 2026-08-24, superseding the
"silent fallbacks are correct for the invention" stance and §0.3–0.4): `device_proposals` always
returns exactly the planned treatment, so an entry that cannot realise clean keeps its treatment and
**surfaces** its fault for E010 — never a substituted treatment. For the duetto the device **is the
genre contract**; a duetto that quietly became a plain invention is a **failed piece**. The design's
stronger stance for a scheduled grail device is to **throw** on failure rather than surface (below);
that assert is deferred while thin-two-part `chord_not_stated` (#0314) is open, so today both invention
and scheduled device take the same graceful keep-and-surface path.

- **Entry treatments** (`entry_planner_build.py` / `device_proposals`): the fallback chain is
  **removed for every entry**, unconditionally — `device_proposals` returns exactly the planned
  treatment and it is **never** rewritten to `statement` or any other treatment. On failure the entry
  keeps its treatment and surfaces the fault for E010. The stronger form for a scheduled grail device
  — `assert` on failure (the L021 idiom, naming the bar and pointing the fix at subject draw / register
  seat) instead of surfacing — is deferred while #0314 is open.
- **Episode exchange** (`render_repetition.py:142-155`): when `ctx` carries a scheduled exchange,
  a `None` return from `_certified_exchange_output` **throws** rather than falling through to the
  plain joint solve.

This is the same stance as L030 already law (*"certify what you DEPLOY… a rep that certifies at
neither is rejected, never organum-substituted"*, `laws.md` L030) — extended from the solve degrading
to the *device* silently vanishing. Note the distinction: the plain joint solve is a *clean* two-voice
texture (not an L030 organum degrade), so the current fall-through is L030-legal for the invention; it
is the **genre contract**, not L030, that the duetto fall-through breaks. Making it throw is a
genre-scoped strengthening, not a change to L030's own scope.

Because the offsets/shifts come *from the certified library row*, a genuine grail can always seat the
device at *some* register; a throw here means the register seat or the draw is wrong — a real defect,
surfaced loudly, not a quality knob to tweak (way_of_working hard stop).

### 4.2 Note-recoverable attestation (the device must *sound*)

Deploy-or-throw proves the device was *placed*; it does not prove it *survives in the notes* audibly
— the checker vocabulary has no device-presence kind (§0.4). Model the attestation on the **prelude
device-schedule round-trip gate**, which recovers device signatures from a raw `.note` by
register/interval analysis and whose `Verdict.holds` **refuses rather than passes vacuously** — an
unchecked element reads not-green (`analysis/proof/roundtrip_vm.py:66-90, 116-210, 213`). *(That
module was retired 2026-09-15; `checker/device_attest.py` carries the pattern.)*

- Build a `duetto` attestation that recovers, from the rendered `.note`:
  - **self-stretto present** — the subject's head interval-sequence appears in both voices offset by
    the scheduled delay;
  - **exchange present** — at the scheduled bar the voices' vertical relationship is the certified
    10th/12th (the CS sits a certified interval above/below the subject);
  - **mirror-stretto present** — the subject's interval-sequence appears against its diatonic
    inversion at the scheduled delay.
- Wire it into the publish gate the way **E010** wires `assert_audition_clean` into `publish_piece`
  (`laws.md` E010): a duetto whose scheduled device did not survive is **not fit for audition** and
  throws before render.

**Shape — operator-ruled 2026-08-23: a standalone genre-scoped publish gate**, not a new universal
`PIECE_FAULT_KIND`. A device-presence check is meaningful only for genres with a device schedule, so
it does not pollute the universal fault vocabulary every genre's checker runs. It lives beside E010's
`assert_audition_clean` in `publish_piece`, fires only when `brief` carries a `duetto` device
schedule, and — like E010 — throws before render. (The rejected alternative was a `device_not_stated`
kind in `PIECE_ERROR_KINDS` auto-gated by E010: more uniform, but vacuous for every non-device genre.)
Its exhibition duty is heavier here than in the first draft: because the duetto now displays the FULL
combination set (§2.2), the gate recovers **each scheduled** device — every exchange, every stretto
offset, the inversion, and the pseudo-third-voice span — not just one climax.

**Must-reject fixture.** `attestation_rejects_absent_device`: a hand-built 2-voice `.note` that
*schedules* a mirror-stretto but renders only a plain statement in both voices → the attestation
`Verdict.holds` is **False**. And its converse `attestation_holds_on_real_device` must pass on a
genuine rendered mirror-stretto, so the gate is not vacuously strict.

**As built (#0370, 2026-09-15): what the gate owes, and what it does not attest.** The gate attests
the SCHEDULE intersected with the played subject's CERTIFICATION (it reads `ComposeResult.pair`), not
what the plan happened to place. A device that is owed but never placed refuses exactly like one that
was placed and did not sound:

| Device | Owed when | Refuses when |
|---|---|---|
| Mirror stretto | `deploy_mirror_stretto` and the pair certifies `inversion_stretto_offsets` | no `mirror_stretto` entry, or a placed one does not recover |
| Self-stretto | brief `stretto` is `required` (`expected` merged into it, 2026-09-28), and the pair certifies `stretto_offsets` | no `stretto` entry, or a placed one does not recover |
| Voice exchange, per interval | the interval is in `deploy_exchange` ∩ `pair.invertible_at` | no episode carries it, or none of its episodes sounds the interval's signature: the 10th's and 12th's vertical CLASS (the lift), and for the OCTAVE the TRADE -- at some repetition from `exchange_at` the other voice attacks the leader's opening degree at the repetition's onset and leaves it in the skeleton's direction (#0496, 2026-09-22) |

**The octave has no class, and it has no top-voice swap either.** Inverting at the octave lifts
nothing, so a vertical octave is a coincidence (it refused `invention C/1001`, which is right); and
the certified exchange keeps both voices in their own registers and never crosses them, so the voice
on top never changes (a test of that refused every duetto). What moves is the LINE: from `exchange_at`
the renderer hands the skeleton's upper line to the other voice. An exchange repetition realised by the
broken-chord arpeggio instead -- the cascade reaches it when the certified seat declines -- trades
nothing and does not count. Repetition windows come from `theory.statement_span`, widened by one span
per earlier `augment` (a generic augment rep may advance two spans). The duetto schedules none since
2026-09-23: in a two-voice texture a certified carrier takes every non-prep rep in one span, so the
planner withholds augment there (`episode_planner_schedule.admitted_transforms`) and a duetto's
windows are exact; the widening remains for a texture that still schedules one.

Every placed `stretto` / `mirror_stretto` entry is recovered, owed or not. The paragraph above that
has the gate recover "every stretto offset … and the pseudo-third-voice span" overstates it: one
self-stretto entry is owed, not one per certified offset, and **`pseudo_third_voice` and
`implied_polyphony` are not attested**. Neither this design nor `duetto.yaml` gives them a falsifiable
surface criterion. Device D recedes to two lines by design when a double cannot stay clean (§9.2), so
its absence is not a failure. **Operator ruling 2026-09-15 (#0370): both stay unattested, and
`pseudo_third_voice` no longer triggers the gate** — `publish.py` attests a duetto when it schedules an
exchange or the mirror stretto. Measured on duetto in C and G, seeds 1000–1004: 8 compose error-clean and 2 abort in the
episode renderer. Every composing seed places all three certified intervals and one peroration
self-stretto, so the two new placement checks refuse none of them today. The gate refuses 2 of the 8
(C and G seed 1001) for a separate reason: see #0370's analysis.

---

## 5 · Predicted sound — a duetto on `prize_C_65_00` (2-bar frame, duetto-scale)

The prompt named "seed 199"; **that seed is not a grail in the committed library** (a superseded
sweep). The operator ruled the **2-bar frame** (`prize_C_65_00`, `prize_C_31_01`, … — 16 grails), so
I predict on **`prize_C_65_00`**, its #1-ranked grail, at **duetto-scale (~90–110 bars)** — the full
exhibition (§2.2).

**The subject** (C major, 2 bars, 22 notes): degrees `[1,7,5,1 | 2,3,4,5,6,5 | 1,2,3,4,3,2 | 7,6,5,4,3,2]`,
pitch-levels arching `0,-1,4,0 … 7,8,9,10,9,8 … 1` — a turn around the tonic, a scale climbing to a
high plateau (a tenth up), then a long cascading descent. A broad, virtuosic, wide-ranging line — a
*Duetto* subject in the BWV 803 mould, not a terse invention head. CS `[2,3,2,3,4,5,4,5,6]`, a
supple stepwise weave (`cs_dovetail: 3`). Tonal answer at the **5th** (G). `invertible_at [8,10,12]`,
`inversion_shifts {8:21, 10:23, 12:18}`, `stretto_offsets [(13/16, q0.88)]`,
`inversion_stretto_offsets [(1/4, q0.71)]`, `harmonic_skeleton [I, V]`.

**What it will sound like (predicted; ~90–110 bars, the eight-section exhibition):**

1. **Exposition (bars 1–~10).** The wide subject alone in the right hand — the arching climb and long
   cascade — then the **tonal answer at the 5th** (in G) enters above/below while the CS weaves
   against it. A fugal, learned opening (the 5th answer, operator-ruled), two independent
   wide-ranging lines. *The ear learns the pair.*
2. **Confirmation → octave exchange (bars ~11–18).** The pair restated in C, then the voices swap at
   the **octave** — the same music, hands crossed a register. The gentlest exchange, first of three.
3. **Episode I → 10th exchange + the pseudo-3rd voice (bars ~19–34).** The line sequences toward the
   dominant; the CS is lifted a **certified 10th** (shift 23) — and here the leader is **doubled in
   parallel 3rds/10ths** for several bars: the texture *swells to near-three-voice*, as though a
   third hand joined, then thins back to two. The exhibition's richest colour, exactly where the
   10th-invertibility licenses it. *(Fux's "third part in thirds" made audible.)*
4. **Central development → 12th exchange (bars ~35–50).** Further afield (vi/A or ii/D); the pair at
   the **twelfth** (shift 18) — the widest, most opened-out swap, the two lines a twelfth apart.
5. **Inversion panel (bars ~51–62).** The whole subject **inverted** — the arch flipped, cascading
   *up* where it fell, its mirror-image stated as a pair. The ear hears the theme turned upside-down
   in profile before it is turned upside-down against itself.
6. **Climax → mirror-stretto (bars ~63–74).** The prime subject enters and, **a quarter-bar later**
   (its certified 1/4 offset, q0.71), its **melodic inversion** enters against it — the climbing arch
   and the falling arch crossing over a dominant-preparing bass. The dramatic peak: the subject
   against its own reflection, overlapped.
7. **Self-stretto (bars ~75–82).** The subject chases *itself* at its **13/16 offset** (q0.88) — the
   tightest self-imitation. (Because `prize_C_65_00`'s self- and mirror-offsets differ, these are
   taken in *sequence*, not stacked; a subject like `prize_Am_985_00`, stretto-perfect at 7/16 for
   both, would **stack** them here — §2.2 super-climax.)
8. **Rounded return + close (bars ~83–~105).** The **opening pair recapitulated** in C — BWV 803's
   own return (its bars 121–144) — winding through a final tightening into the PAC. Home.

That is the **whole grail displayed**: octave / 10th / 12th exchange, the pseudo-third voice, the
inversion, the mirror-stretto, the self-stretto, and the return — exhaustive by design, ordered as a
build.

**Why it will be clean and musical.** Every vertical a device produces is **sweep-certified** — the
three exchanges are the profile's own `inversion_shifts`, the strettos its own viable offsets, the
pseudo-third-voice doubling the 10th-invertibility's own consequence — so the counterpoint is
consonant *by construction*, not by a per-bar re-solve that could knot (the L030 defect the
certify-on-deploy gate closes). The surface (the spun subject, the dovetailed CS, mined episode
harmony) is the invention's own idiom, which already auditions cleanly. And the exhibition is
*ordered on the `DramaturgicArc`* — each device at its point on a rising curve, with a return — so
completeness reads as a single sustained argument, not eight exercises. This is the Art of Fugue's
bargain: exhaustive display that is also a piece.

**The proxy check (Bob), before the operator's ear.** Predicted Bob reading: two independent
wide-ranging lines throughout; each exchange audible as a register/role swap of the *same* pair; a
momentary third voice at the 10th; the inverted subject recognisable as the arch flipped; the
mirror-stretto as prime-against-inversion; the close a real cadence with a proper return, not a
stamped halt. If Bob cannot recover *any* scheduled device from the score, the attestation gate
(§4.2) has already refused the piece — so a duetto that reaches the operator's ear is one whose grail
*did* sound, in full.

---

## 6 · The name

`duetto` merely means "two-voice piece" — the prompt asks for an identity that comes from the
**form**. **Recommendation: `duetto`** — and the operator's mid-session naming of **BWV 803 as the
target** confirms it: the model *is* a Bach Duetto. It is Bach's own term for exactly this genre — the
four Clavier-Übung III **Duetti** (BWV 802–805) are free two-voice contrapuntal-display pieces, present
in the canonical DB as genre `duet` — so the name has a real corpus twin (the very piece the operator is
aiming at) and carries the identity of a *learned two-voice piece*, not a generic duet. Alternatives:
`duetto` (the working name; generic), `contrapunctus` (the AoF term — strong but fugue-associated).
The taxonomy has no `duetto`/`duet` occasion yet, so the name is free. Barring an operator veto, **the
genre is `duetto`**; the design keeps the filename `duetto_genre.md` only until the rename lands.

---

## 7 · Non-goals honoured, and open questions

**Non-goals (prompt).** No engine code written this session. No third voice — everything here is two
real voices (the devices are all two-line techniques; sinfonia stays charter-blocked,
`genre_taxonomy.md` §5.3). The galant invention is untouched (additive proof §1.5) — **no longer
true since 2026-09-22**: the operator re-opened exchange and mirror stretto for the invention
(#0496 axis 1, reversing 2026-08-16), so `invention.yaml` declares the `duetto:` block with
`deploy_exchange: [8]` and `deploy_mirror_stretto: true` *(since 2026-11-24, commit 3bf51f8ae, its
two-voice setting declares `deploy_exchange: [8, 10, 12]`, and its three- and four-voice settings the
mirror stretto alone)*. The additive proof still holds for every
genre that declares no block. No "2-voice
ricercar corpus" is mined — the form is grounded in the invention corpus's *grammar* plus the seven
existing display movements plus theory, and the dramaturgy is honestly labelled **authored** (§2.4).

**Ruled by the operator 2026-08-23** (folded into the design above):
- **Authored form:** proceed (§2.4). **Name:** `duetto` (§6). **Target:** BWV 803.
- **Exhibition, not idiomatic restraint** — display the full combination set, ordered as a build
  (§2.1–2.2); `deploy_exchange: [8,10,12]`, all strettos, inversion, pseudo-third voice.
- **Scope + frame:** duetto-scale (~90–110 bars) + the 2-bar frame `prize_C_65_00` … (§2.3).
- **Attestation:** a genre-scoped publish gate (§4.2).
- **`answer_interval`: 5** — tonal answer at the 5th (§1.2, §5).
- **Pseudo-third voice:** yes — parallel-3rd/10th doubling at the 10th-exchange, sparing (§3.3a).

**Still open (small, ear-gated, can wait for the compose):**
1. Exact **bar-proportions** of the eight sections (§2.2/§5) — the operator's ear on the first render.
2. **Default affect / tempo** per mode (the YAML defaults in §1.2 are a starting guess).
   **Tempo RESOLVED 2026-09-28 (operator ruling):** `duetto.yaml` pins no `tempo:`; the speed
   descends from the affect's tempo word as the invention's does (Freude/Allegro 93, Klage/Grave
   38). The pinned 100 was sovereign over the affect, so a Klage duetto played at an Allegro's 100.

**Next:** build the four devices (§3) + the two gates (§4) + `duetto.yaml` (§1) + the `grail`
intricacy rung, run the pipeline, gate on the checker (E010) and the attestation, then put the one
confirming compose (§5) to the operator's ear.

---

## 8 · Implementation status (build session 2026-08-23, branch `s/duetto-engine`)

The engine build. What LANDED and was CONFIRMED by compose, and where reality diverged from the
design above (the divergences are the honest record CLAUDE.md doc-drift requires).

**Built + confirmed (compose exhibits them):**
- **Device A** — `GeneratedSubjectPair.inversion_stretto_offsets`, populated in `pair_from_survivor`
  and stamped on the live-sweep pair. Confirmed: the grail draw carries the mirror-stretto offsets.
- **Device C** — the `mirror_stretto` entry treatment. Confirmed sounding (seed 1003 bar 21, delay
  5/8). **Correctness note:** the follower renders the certified `melodic_inversion` (pitch-level
  based), NOT the geometric `_inverted_degrees` the plain `inversion` treatment uses — the two
  DIVERGE for any subject with a leap ≥ a fifth, and only the pitch-level form matches what the
  sweep certified (§3.3's "reuse the `_inversion_octaves` geometry" was wrong on this point).
- **Device B** — the certified 10th/12th exchange. `EpisodeSpec.exchange_interval`; the duetto forces
  the exchange + picks the interval from `deploy_exchange ∩ invertible_at`, cycling across episodes;
  `episode_exchange.seated_at_interval` lifts the CS by the certified shift and drops it to the
  lowest clean octave in the follower compass (the interval CLASS is octave-invariant), with an
  explicit non-crossing guard (`seat_faults` excludes `voice_crossing`); the seat takes priority over
  the finding-0314 arpeggio. **Confirmed: exchange@8, @10 AND @12 all fire** (seed 1003 bars 8, 11,
  12, 15, 19, 20, 24, 27). The design's "replace `rank_seated` with the dead interval-lifted
  derivative" under-specified the SEAT: the abstract-anchor lift seats ~2 octaves too high (range
  faults) and the naive close seating hits `masked_resolution`; the working form is the
  octave-invariant re-seat above.
- **`grail` intricacy rung**, `duetto.yaml`, `data/taxonomy/legality.yaml` (occasion `duetto`), the
  `DeviceSchedule` carrier threaded to the entry and episode planners.
- **Spec invariants** — `StrettoIffDelay` WIDENED (a mirror_stretto entry carries a delay too),
  `MirrorStrettoIffOffset`, `ExchangeIffShift`; once mirrored in `validation/formal_plan.als` *(archived
  2026-09-15 to `docs/archive/`; the runtime checks are the authority)*.
- **§4.2 attestation** — `checker.device_attest`, a publish gate that recovers
  each scheduled device from the notes (the delayed inverted follower; the certified interval class)
  and refuses vacuously. Wired beside E010 in `publish_piece`. Since #0370 it owes the schedule ∩ the
  played subject's certification (a device owed but never placed refuses) and reads the pair from
  `ComposeResult.pair`; the pseudo-third voice and implied polyphony stay unattested (§4.2 as built).
- **Additive proof (§1.5)** — the invention is **byte-identical** (pristine-baseline vs branch
  `.note` diff, seed 1000). Must-reject fixtures: `tests/duetto_devices_test.py` (8, green).

**Divergences from the design, for the operator to rule on:**
- **`scope: extended`, not `long`.** `long` is NOT in the valid set `{short, medium, extended}`;
  `extended` is the longest. It yields **~34 bars**, not the design's ~90–110. The eight-section
  exhibition is therefore COMPRESSED; the exchanges ride the development episodes and the strettos the
  entries (a device schedule over the imitative spans, §1.1 — there is no bespoke 8-section
  sequencer, as §2.2 intends). Reaching ~100 bars needs a longer length band the engine does not
  expose yet — an ear-gated proportion decision (§7 open item 1).
- **§4.1 deploy-or-throw made GRACEFUL, not a throw.** The entry path removes the fallback (the device
  never degrades to a plain statement — the design's core intent) but SHIPS the device even when it
  carries a fault, rather than asserting: while thin-two-part `chord_not_stated` is an open problem
  (#0314) a device entry routinely carries that pre-existing harmony error, and a throw there both
  breaks the D015 diagnostic render and is the wrong gate (E010 + the §4.2 attestation are). The
  episode exchange likewise falls through gracefully. Restore the strict throw once thin-harmony lands.
- **Device D (pseudo-third voice) NOT built.** §3.3a's premise that the `parallel_10ths` pairing is
  "already modelled on the imitative path" is **false** — the only parallel-shadow code lives on the
  figuration engine (a hardcoded 6th) and never meets the imitative path. A genuine pseudo-voice adds
  a doubled line to a two-voice stream, which needs double-stop / third-voice handling in the
  note/scoring/engraver model — a careful integration of its own, deferred for the operator's ear on
  whether the near-3-voice swell is wanted as built.

**Gated by orthogonal open work.** The duetto composes for ~60% of seeds (seed 1008: 2 errors, 1003:
3) and exhibits the full grail device set; the rest FAIL on PRE-EXISTING hard problems the engine
fights genre-wide — two-voice episode development, cross-rep seam crossing, the free-tail solve — and
the composing seeds carry the pre-existing thin-two-part `chord_not_stated`. So an **E010-clean
audition awaits the #0314 thin-harmony / episode-development / crossing workstreams**; the device
engine itself deploys and sounds, additively.

---

## 9 · Follow-up session (2026-08-24, branch `s/duetto-scope`) — scope, Device D, Device E

The three §8 divergences resolved, plus a new device, all operator-ruled and ear-gated.

### 9.1 Scope → compact exhibition (§8 divergence 1 closed)
`GENRE_BARS_RANGE["duetto"] = (44, 50)` in `planner/formal_planner.py` — a body range giving a PIECE
of ~46–54 bars (operator ruling 2026-08-24: ~90 bars was too long; each technique shown ~once reads
better than a padded exhibition). This is the sanctioned AUTHORED length route — the duetto is the one
genre that MUST be authored here (no corpus twin to mine a CDF from, §2.4), respecting the "two routes,
no third state" invariant (S4.2a). Byte-neutral: a new dict key no other genre's lookup reads. **Moved 2026-10-03** (trio_continuo,
same numbers, same draw): the range now lives in `data/genres/duetto.yaml` as `body_bars_range: [44, 50]`, read through
`ResolvedBrief.body_bars_range` -- an authored length is genre data, so a genre carrying the duetto's exhibition states
its own without an M010 entry in code.

### 9.2 Device D — the pseudo-third voice, built as a fauxbourdon (§8 divergence 3 closed)
Built in `episode/pseudo_third.py`: over a 10th-exchange episode's exchanged reps the LOWER-seated
line is doubled a diatonic **TENTH** above, as an equal-duration chord member in its own voice (a
double-stop; `voice_count` stays 2). The tenth — not a bare third — is the certified invertible
interval itself (Fux §8: invertible-at-the-10th makes the tenth-transposition consonant by
construction) AND lifts the double clear of the bass into audible register. Realised as a **fauxbourdon
burst capped to ≤3 beats** (Kirnberger II.6: parallel thirds >3 beats is a fault; the figure is the
"sweetness" fauxbourdon of the Andante figurae catalogue, retired with that reference tree on
2026-08-29), then recedes. Certified clean AT GENERATION
(parallels dropped via `find_pair_parallels`; the piece checker's line kinds read the chord HEAD via a
chord-tolerant `_split_by_voice`, so the real two voices stay byte-identical -- its sonority kinds and the per-part
reach read the double too since G3d, §3.3a). That head reading is one shared primitive,
`theory.voice_line.voice_lines`, which the dissonance-artefact detector reads too: a double-stop carries at
most ONE artefact label, its head's, named by the head's real neighbours (#0378). The humaniser gains a chord-onset
alignment pass (`humanisation/chords.py`) so a double-stop performs as one struck gesture *(since G3d,
2026-10-09, `humanisation.grip_perform` gives each chord member its line note's performance on the compose
path, and `chords.py` serves `tools/humanise_midi.py`'s bare `.mid`)*. **§4.1
deploy-or-throw stays GRACEFUL** (recedes to the plain surface, not a throw) pending #0314 — §8
divergence 2 stands, as ruled.

### 9.3 Device E — implied polyphony / compound melody (NEW, the operator's chosen near-3-voice engine)
The operator chose **implied polyphony** over the literal fauxbourdon as the real near-3-voice answer
(2026-08-24). Grounded: corpus (canonical.db) shows it is Bach's pervasive two-part signature in two
anti-correlated flavors — a running two-band zig-zag (≥5th leaps) and a motivic broken-third — in both
voices, ~15–25% wide-leap density; the treatises reward it highest (D5 compound-melody, reward −25/−30).

**Realisation (a GESTURE, not a scoring term):** the compound two-band carrier is the arpeggio
generator (`episode/render_certified_arpeggio.py`) with a **compound pattern set** (`_COMPOUND_PATTERNS`
in `counterpoint/arpeggiate.py`: a chord-tone line swinging root↔fifth, so one line splits into two
register bands) — reusing the arpeggio's entire certified seating machinery. Because it seats through
that path, the episode figure-solver's anti-compound costs (`zigzag_cost`, `pitch_return_cost`,
`is_smooth`) **never run on it** — nothing gated, inverted, or restructured. That machinery ranks its
seats (`episode_exchange.rank_seated_refusing`, shared with the plain arpeggio and the certified
exchange) fewest W4 beat octaves first, then by the realised objective (2026-09-23,
`fingerprints_w4_octaves.md` §4.2): a seat with octaves on consecutive beats is priced below every
seat without, never refused. Flavor A (wide reach) on
running episodes is Phase 1; flavor B (the subject/CS, offline) is Phase 2, DEFERRED (a DCP-sweep lever,
guarded against a compound-dense ∩ grail-seating library deadlock — carry pervasiveness via a compound
CS, not the subject pick).

**Scheduling — BY DEVICE since 2026-09-19 (fingerprints W1, operator ruling 2026-09-18).** The
odd/even INTERLEAVE this replaces gave the compound texture to odd-index gaps and an exchange to
even ones, and cycled 8/10/12 across them: a rotation on a position in the gap list, which no
listener can account for, and which let one combination sound twice. It was ear-approved on
2026-08-24 and that approval is SUPERSEDED by the 2026-09-18 ruling; what it bought — no episode
both, and the exchange count thinned toward "each roughly once" — is kept by construction.

`episode/episode_planner_build._exchange_and_compound` now asks what the gap IS:

- a voice EXCHANGE (Device B) rides a two-voice MOVING panel — `D.sequence.up`,
  `D.sequence.down`, `D.modulate` — at the interval the EXHIBITION LEDGER assigns to that panel's
  ordinal (`exchange_for_panel`, which returns None past the certified list and never cycles). A
  pedal holds its bass and a solo sounds one voice, so neither can exchange;
- the COMPOUND carrier (Device E) takes a ground LINK of at least `COMPOUND_LINK_MIN_BARS` — the
  relief between two trades, where the two-band texture has room to read as two voices.

No episode is ever both, because a link is never a panel. The walk is CONDITIONED on giving the
exhibition at least as many exchange-capable panels as it owes, so the full certified set still
lands (fingerprints_w2_devices.md S4.1). Gated additively via the `pseudo_third`/`implied_polyphony` flag pattern on
`brief`/`DeviceSchedule`/`EpisodeSpec` — every genre declaring no block byte-identical (invention/prelude/minuet
proven by fresh pristine-baseline diff 2026-08; the INVENTION left that set on 2026-09-22 by
declaring a block of its own, #0496 axis 1 — the mechanism is unchanged, only which genres use it). Confirmed: seed 1003 → 46 bars, **~14–18% wide-leap density in
BOTH voices**, distributed across the movement (the operator's chosen TEMPORAL rotation — one implied
voice at a time). Operator ear-approved the sound 2026-08-24; residual is +2 `chord_not_stated` where
the carrier misses the third at a sparse slot — the orthogonal #0314 family.

**Device D relationship: COMPLEMENT** — the fauxbourdon stays the sparing 10th-exchange sweetener on
the exchange episodes; Device E is the primary near-3-voice engine on the compound episodes (they never
overlap — different episodes).
