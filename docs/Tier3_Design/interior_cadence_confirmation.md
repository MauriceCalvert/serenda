# Interior cadence confirmation — making the tonal journey audible

**Status: LANDED (Steps 1+2) in `3afd3a65` — `s/audible-modulation` is integrated and gone.**
The ear gate was CLOSED without an audition (operator ruling 2026-09-15: skip). **The deferred
GRADING step is BUILT for the imitative genres by fingerprints W3** (2026-09-23, `s/w3-seams`;
`docs/Tier4_Specs/fingerprints_w3_seams.md`; LANDED 2026-09-23 on `s/w3-land` with the operator's two
rulings: an approach's first half declares the incoming chord's raises (L010), and the woven sinfonia
stamps every seam light until W8 §5). It covers the invention, the duetto and the sinfonia;
the prelude family's grading is W3's prelude arm, after S1.0. W3's ear is Bob's, not a skipped
gate: since 2026-09-21 the operator delegates every ear gate to Bob (CLAUDE.md, Pipeline and
Evaluation step 4). The DENSITY step stays unbuilt (§4.4).

**The WOVEN Form breathes too (2026-10-03, lane C).** trio_sonata, trio and fugue (named `organ_trio` and `fugue4`
until 2026-11-23) take the invention's own
interior cadences (`continuous_flow: false`, `carry_interior_cadence: true`: the carried comma, budget
`body_bars // 14`), and the weave PLACES each one (`weave/weave_stamp.py`): it marches into the stamp, seats each
stamp part at the octave nearest its own line, fills the cadence's chord in the parts the stamp leaves free
(`weave/weave_stamp_chord.py`: never the leading tone in two parts at once -- the support takes V's third and leaves
it where the clausula reaches it; the fugue's step 6, `docs/Tier3_Design/cadences/design_stamp_support.md`), and the cadence stage
stamps only the final. Bach: trio sonatas 0.57, organ trios 0.72 interior PACs per 10 bars. The woven
SINFONIA stays continuous (its seams light until W8 §5). Record: commit `965c40c0a` (the lane's design note sat
in the untracked `output/` tree) and, for the support's leading tone, `docs/Tier3_Design/cadences/design_stamp_support.md`.

> **§5's MEASURED VOCABULARY IS SUPERSEDED (2026-09-18).** It was mined from the 2026-08-03 corpus.
> The 2026-09-17 rebuild changed what the `degree-arrival` detector states on the SAME 96 works: 338
> rows became 462, every old row surviving and the 124 additions almost all PAC at strength 5, so
> the type mix went from IAC 50 % / HC 28 % / **PAC 7.4 %** to IAC 36.6 % / **PAC 32.3 %** / HC
> 20.6 %. §5's reading — "PAC is the minority; IAC + HC is the vocabulary" — does not survive that,
> and the mapping §4.4 pins rests on it. **W3 re-derives its grade table from
> `data/mined/<slice>/interior_cadence.yaml`** (the slice-neutral artefact
> `tools/research/mine_interior_cadence.py` writes, raw and cleaned, with the journey station of each
> survivor). The six cello preludes the rebuild put into the prelude slice are **ruled OUT**
> (operator 2026-09-21, #0523): the slice is the 96 works again, re-mined at `924f55268` (raw PAC
> 32.3 %; after the four hygiene passes **PAC 43.4 %, the largest type**). W3's imitative arm is
> built (2026-09-23): each genre grades from its declared slice's cleaned table, by journey station,
> and the invention, duetto and sinfonia declare no prelude table. Only its prelude arm waits for
> the n-voice preludes' S1.0 (`algorithmic_fingerprints.md` §5.1 item 1). Measurement and
> diagnosis: [`algorithmic_fingerprints.md`](algorithmic_fingerprints.md) §3.0 and §3.4.
Grounded in the measured baseline ([`harmonic_journey_spine.md`](harmonic_journey_spine.md) §2.2), the
mined vocabulary (§5), and the render-path map that corrected the mechanism (§3). Builds on the landed
graded-cadence engine ([`cadence_redesign.md`](cadence_redesign.md)); additive to it, not a replacement.

> **Two earlier-draft diagnoses were WRONG and are corrected below** (the render map caught them before
> code — the way-of-working payoff). The lever is **not** `plan_cadences`: it is the elided **seam
> pivot** in the harmonic grid, which was already built for the prelude and merely **off** for the
> invention. `plan_cadences` correctly stays zeroed for continuous genres.

---

## 1 · Verdict

The invention (and duetto) leave **every interior key area unconfirmed**, so the tonal journey is
inaudible — even though the pitch content is present (§2.2: the dominant sounds its F♯, the ii area its
B♭/C♯). The elided, figure-carried confirmation the law wants **already exists** —
`_apply_seam_applied_dominant`, which re-stamps the last outgoing bar as the incoming key's applied
dominant so the *running figure* spins the leading tone into the arrival, no cadence, no halt. It is
**ON for the prelude** (device_schedule) and **OFF for the invention**: the imitative model passes none
of the seam flags, and the pass is device-schedule-shaped anyway. The fix **enables and extends** it for
the imitative model. `plan_cadences` is the wrong lever and stays as it is.

## 2 · Root cause (Chaz), with citations — and the two corrections

- **The elided pivot is off for the invention.** `plan_harmonic_grid` runs the seam passes only under
  their flags (`pivot_seams` etc., all default `False`); the device_schedule model passes
  `pivot_seams=True` (`device_schedule_model.py:295`), the imitative model passes **nothing**
  (`imitative.py`). So the invention's arrivals are **bare key-switches** — the baseline F♯ came only
  from the in-area episode grammar, never from an arrival confirmation.
- **The pivot is device-schedule-shaped.** `_apply_seam_applied_dominant` requires both seam bars to be
  owned by `"figuration"` and asserts the seam bar is a **whole-bar** proto. The imitative model has
  **episode/entry** owners and **half-bar** episode protos, so even enabling `pivot_seams` for it was a
  measured **no-op** (byte-identical, 638 notes). It needed a sibling pass.
- **CORRECTION 1 — `plan_cadences` is NOT the lever.** An earlier draft said "code lags the law:
  `plan_cadences(continuous=True)` zeroes interior cadences." The render map (§3) shows that un-zeroing
  it draws the 1-bar homophonic `comma` stamp, which the episode gap-finder carves the running 16ths out
  for — a **texture rupture**. The law's "elided" ≠ that stamp; it = the seam pivot. `plan_cadences`
  correctly keeps continuous genres' homophonic STAMPS off (the heavy halt D017 forbids). No code-lag
  defect there.
- **CORRECTION 2 — the mechanism already existed.** The same draft called the elided realisation "one
  genuinely new rendering capability." It is not new: the applied-dominant seam pivot is built, Bob-
  cleared, and live for the prelude. The work was to make it fit the imitative model, not to invent it.

## 3 · What the render map settled (CLAUDE.md "Designing")

The map (`src/cadence/*`, `src/episode/episode_planner_gaps.py`, `src/composition_model/imitative.py`)
established the mechanism decisively:

- Cadences are rendered by the **driver**, not the model; the episode gap-finder **reserves** a cadence's
  bars, so a `CadenceSpec` stamp **replaces** the running fabric at those bars. An interior `comma` is a
  1-bar homophonic V–I struck in half notes — the anvil `continuous_flow` exists to avoid. So the
  `plan_cadences` route cannot carry a running-genre confirmation.
- The **seam pivot** inflects the *harmonic grid* instead: the figure that was always going to fill those
  bars spins the applied dominant. Texture-preserving **by construction** — nothing is stamped or
  reserved. This is the law's "elided, tonicised-then-spun-through."

So the confirmation must be a harmonic-grid inflection carried by the figure — exactly what BWV 772 does,
and exactly what the corpus's own cadence detector cannot see (finding #0326).

> **"Exactly what BWV 772 does" is true of the MECHANISM and false of this particular CHORD**
> (measured 2026-09-21, #0439 class 2; `tools/research/probe_pivot_slot.py`). Bach does inflect the grid through
> the running figure. What he does **not** do is voice an interior key seam as a half-bar of the
> **incoming key's applied dominant**: over the nine inventions whose metre has a half-bar, the corpus's
> own `tHarmony` reading makes the last chord of the approach **I of the incoming key in 16/57** seams
> and **V in only 8/57**, the incoming leading tone sounds in **18/57**, and the seam half-bar is
> indistinguishable from any other bar of the same area measured against that chord (0.64 outside vs a
> 0.69 control). Shifting the seam a bar earlier, in case the detector declares a key late, makes it
> worse (0.71, V=6/39). So the applied-dominant **voicing** belongs with the elision mechanism in §5's
> "still authored, not mined" — see there. The design is not retracted by this: it is landed and its ear
> gate was closed by operator ruling 2026-09-15.

## 4 · The design (as implemented)

### 4.1 · A scoped opt-in flag — `confirm_key_seams`

A new `ResolvedBrief.confirm_key_seams` (genre YAML key, default **False** → every other genre
byte-identical). The imitative model passes it as `plan_harmonic_grid(pivot_seams=brief.confirm_key_seams)`.
`invention.yaml` and `duetto.yaml` set it `true`. `continuous_flow` stays `true` (the homophonic interior
STAMP stays off); this turns the **figure-carried** confirmation on — the two are orthogonal.
[2026-09-23: `sinfonia.yaml` sets it too. The invention is no longer continuous: since #0490 it
carries a one-bar interior cadence in the outgoing key before each in-budget arrival, and the seam
pass leaves those seams to the cadence (§4.2). Since W3 a confirming genre must also declare
`cadence_vocabulary:`, the slice whose table grades its seams.]

### 4.2 · A separate imitative seam pass (Step 1)

`_apply_seam_applied_dominant_imitative` (`harmonic_planner_seam.py`), a sibling of the device-schedule
pass. It re-stamps the **last half-bar proto of the outgoing episode bar** with `secondary_target =
incoming` (leaving `local_key` the outgoing key), so `_resolve_chord` builds the incoming key's applied
dominant and files its leading tone as a warranted raise. Owner guard: the approach must be an **episode**
(a cadence owns its own approach; a tonally-stable entry is re-keyed whole-bar, never pivoted). Both
passes run under `pivot_seams`; **each no-ops on the other model's owners** (figuration vs episode), so
the prelude stays byte-identical — verified (0 imitative-seam fires on the prelude; the invention's
enable was a measured no-op until this pass existed).

**Graded since W3 (2026-09-23; `fingerprints_w3_seams.md` §3).** Each seam now carries the GRADE
drawn for it, stamped on the outgoing episode bar's TWO halves by
`harmonic_planner_seam_grade.stamp_episode_seam`:
- `light`: the last half `V/incoming`, the pivot described above;
- `approach`: the first half V of the incoming key's dominant, then `V/incoming`, as in C→G
  `V/II → V/V`;
- `dwell`: `V/incoming` on both halves;
- `deceptive`: stamped `light`, because an imitative arrival is an entry's tonic.

The owner guard is now explicit, and every case is traced:
- a carried cadence on the bar before, or a cadence-owned arrival bar, is the joint, and is traced,
  not stamped;
- an ENTRY on the bar before is refused;
- a half the grade would re-stamp that already carries a functioning dominant is left as is and
  traced.

### 4.3 · Every seam voiced, with the correct `V/x` (Step 2)

`secondary_target` builds the right applied-dominant chord for **any** key, so the fifth-up restriction
was only ever about the numeral *label*. `_applied_dominant_numeral` computes `V/x` from the incoming
key's degree in the outgoing key (V/V, V/v, V of home), and the pass now fires on **all** interior
seams. Measured on the invention (C/1000): C→G bar 11 (V/V, F♯), G→Dm bar 20 (V/v, an A-major C♯),
Dm→C bar 29 (V of home, a G-major B♮) — all three arrivals announced, **0 errors, no cross-relations**,
638→641 notes, rhythm unchanged.
[2026-09-23: the helper is now the public `applied_dominant_numeral` in
`planner/harmonic_planner_seam_grade.py` (W3), and it reads plain `V` when the target is the
outgoing key itself. That happens on an approach into IV/iv. "All interior seams" is now all but
the cadence joints (§4.2); since #0490 those are most of the invention's. This section's
device-schedule half (the prelude pass still voices fifth-up seams only, with a literal `V/V`) is
W3's prelude arm.]

### 4.3a · The annotation labels the interior cadences

`tonal.seam_pivots` reads the grid for each seam pivot (a `V/x` slot, not the final dominant-prep,
immediately before a key change) and the running-marks builder folds it into the `Mod` mark: an arrival
confirmed by a pivot reads **`Mod G (V/V)`**, an unconfirmed one stays `Mod G`. The annotation validator
checks the label against the same derivation (S9). So the auditioned score (both the PDF and the now-
annotated `.mxl`) shows, at each modulation, the elided interior cadence that confirms it — the invention
reads `Mod G (V/V)` · `Mod Dm (V/v)` · `Mod C (V/bVII)` · `PAC (final)`.
[2026-09-23, W3: a graded pivot's label carries its grade and its numeral chain. Examples are
`Mod G (approach V/II->V/V)`, `Mod G (dwell V/V)` and `Mod Am (light V/vi)`. The chain is the
adjacent slots of ONE stamp, deduplicated and joined `->`, in ASCII. A pivot no grade touched,
which today means the prelude's, keeps the bare numeral, `Mod G (V/V)`. The validator compares the
whole text, so a wrong grade word is refused like a wrong numeral. On today's invention the carried
cadences take most seams. For C/1000 the prediction (W3 spec §5 P4) is that only `Mod G` gains a
pivot, `Mod G (approach V/II->V/V)`; the Dm and C arrivals follow their carried cadences.]

### 4.4 · What stays off / deferred

- The **final** remains the only HARD close (D017), including the retrieved-running-final (§11).
- **`plan_cadences` and sectional genres are untouched** — this is purely a harmonic-grid change gated on
  `confirm_key_seams`; the prelude and dances are byte-identical.
- **Grading: BUILT for the imitative genres (W3, 2026-09-23); ear-gated by Bob.** The mine (§5)
  said the dominant earns a stronger confirmation than vi/ii. §5 is SUPERSEDED (status header), and
  on the 2026-09-21 re-mine `vi` and `ii` are PAC-led (`data/mined/preludes/interior_cadence.yaml`
  `type_by_area`). So W3 does not grade by AREA. It grades each seam by the journey STATION of its
  arrival, drawn from the genre's declared slice's `cleaned.by_station`:
  - PAC → `approach`, the two-half `V/V-of-incoming → V/incoming`;
  - IAC and plagal → `light`, the single pivot and the floor;
  - HC and Phrygian → `dwell`;
  - deceptive → `deceptive`, which stamps `light` at an entry-owned arrival.

  The invention and the sinfonia read their own tables, and the duetto reads `inventions` as a
  declared proxy (charter §5.1 item 8). Under the inventions table every middle seam is an
  `approach`. The device-schedule seams still get the single light pivot until W3's prelude arm.
- **Density (ear-gated):** the pivot fires on every journey seam (3 on this invention). The mined median
  is 1/piece (§5's superseded figure; the 2026-09-21 cleaned `median_low` is 2); whether to budget it
  down is the operator's ear. [2026-09-23: on the invention, since #0490, only the budget-demoted
  arrivals keep a pivot, about one per seed. A carried interior cadence confirms each of the others
  in the outgoing key.]

## 5 · Corpus grounding — MINED (2026-08-24), SUPERSEDED (2026-09-18)

**Read the status header first: every share in this section is from the 2026-08-03 corpus and the
2026-09-17 rebuild changed them.** It is kept verbatim as the record of what was measured when the
design was written, and because the SHAPE it argues (an interior confirmation is light and evasive,
not a heavy halt) is what §4.4's grading rests on; the SHARES are not.

`data/mined/preludes/prelude_interior_cadence.yaml` (its tool, `tools/mine_prelude_cadence.py`, has
been replaced by the slice-neutral `tools/research/mine_interior_cadence.py`, so that file is now a frozen
RECORD rather than a regenerable artefact; pure core `src/analysis/harmony/cadence_mine.py`, test
`tests/cadence_mine_test.py`) mines the corpus's stated interior cadences (`tCadence`,
`is_final = 0`) over the then-96-movement staged prelude slice — the SAME population the journey was
mined from. 338 interior cadences, all confidence ≥ 0.55.

**On today's corpus the same command over the same slice gives 462 raw rows and 219 after the four
hygiene passes (median 1 per piece), and the slice itself now holds 102 movements.**
[2026-09-22: the six cello preludes were ruled out (#0523); on the 2026-09-21 re-mine (`924f55268`)
the slice is 96 works again: 462 raw, 219 cleaned, cleaned `median_low` 2 with 18 of 96 at zero.]

**The measured vocabulary — "subtle & idiomatic", quantified:**

- **Type / evasion:** IAC **50%** · HC **28%** · PAC **7.4%** · plagal 5.6% · Phrygian 4.4% ·
  deceptive 4.4%. IAC + HC = **78%**; among authentic closes IAC outnumbers PAC ~7:1. Interior
  confirmation is overwhelmingly *imperfect and half*; PAC is the minority reserved for the strongest
  arrival.
- **Strength:** never strength-5 except the 7.4% PAC — the interior draw is strength 2–4, exactly
  D017's decoration taper.
- **Density:** median **1** interior cadence/piece, mean 3.5, and **43 of 96 preludes carry zero** —
  confirmation is sparse. The budget (`bars//14` ≈ 1–2 for a 30-bar piece) matches; over-confirming is
  un-Bachian.
- **Grading (from `type_by_area`):** the **dominant (V)** earns the occasional PAC (the strongest
  interior close); **vi / III / ii** get IAC only (lighter); the **minor tonic (i)** gets Phrygian
  half-cadences. This is §4.3's "grade by structural weight," measured.
- **Where beyond tonic/dominant** Bach confirms: III, IV, VII, vi, ii, iv, iii — matching the journey
  dwell alphabet.

**The invention uses this as its proxy (operator ruling 2026-08-24).** The premise was that the corpus
could not state the invention's *own* interior cadences: the `degree-arrival` detector under-fired on
ELIDED cadences and recorded ~0 across all 15 two-part inventions (BWV 772: a G-major area at confidence
0.17, **zero** cadence detected) despite their known midpoint dominant cadence. Mining `tCadence` for the
invention would "prove" it never cadences internally — re-deriving that bug (cf. #0231, where a detector
that cannot emit a device erased it from the mined grammar). **#0326 has since fixed the detector** (the
elided arm now records BWV 772's b7 PAC and gives 11/15 inventions an interior cadence), so the premise
no longer holds — but the proxy ruling stands on its own operator-set grounds: the elision *mechanism*
(the next-entry overlap below) is still authored, not mined, and the prelude vocabulary remains the
richer confirmation alphabet. Both are continuous 2-voice figuration, so the prelude vocabulary carries
the invention and the duetto. [2026-09-22: superseded by `algorithmic_fingerprints.md` §5.1 item 8 —
a genre grades from its OWN slice's table where its evidence suffices, otherwise from `inventions` as a
proxy declared in its genre YAML; the prelude vocabulary no longer carries the invention or the duetto.
BUILT 2026-09-23 (W3). "Suffices" means no single work holds more than half of the cleaned rows. The
invention declares `cadence_vocabulary: inventions` and the sinfonia `sinfonias`. The duetto
declares `inventions` as the proxy, because BWV 803 holds 17 of the duetti's 25 rows. The 2026-08-24
ruling above is SUPERSEDED.]

**Still authored, not mined — the elision mechanism.** How the arrival *overlaps* the next entry
(§3, §4.2) is a note-level/timing fact `tCadence` does not carry; it is authored from the idiom + ear.

**Still authored, not mined — the applied-dominant VOICING (measured 2026-09-21, #0439 class 2).** §4.2's
choice to re-stamp the last outgoing half-bar as `V/incoming` is an authored device, not a mined Bach
fact, and the numbers are now on the page rather than assumed: **8/57** interior seams in the measured
inventions end their approach on the incoming key's dominant (settled seams only: **3/29**), the incoming
leading tone sounds in **18/57**, and a seam half-bar sits **0.64** outside that chord against a same-area
control of **0.69** — no difference. Ours, measured with the same instrument on six composed inventions,
sits **0.20** outside its own slot, against an all-slot baseline of 0.30 and a corpus FLOOR of 0.37 (the
share ANY single chord leaves outside a half-bar of Bach's texture). So the device is stated more firmly
than Bach states anything over a half-bar; whether a half-bar of applied dominant is the right device at
all is an EAR question, and no share statistic can answer it. Instrument and full tables:
`tools/research/probe_pivot_slot.py`, `workflow/findings/archive/0439-*.md`.

**Filed and fixed — #0326.** The `degree-arrival` interior-cadence detector under-fired on elided
cadences (systematically ~0 on the two-part inventions), poisoning any interior-cadence count for
continuous imitative genres. Fixed as a Tier-2 interpret change: `interpret_cadence_scan` now unions the
arrest arm with an elided arm (soprano resolves to the local tonic by step while the bass moves 5→1
across a strong beat, no repose required). Did not block this change (the prelude proxy carried it).
[2026-09-23: the mined artefacts' LOWER-BOUND caveat still said the arrest arm found "about zero in
the two-part inventions" after #0326 had fixed that. W3 corrected it in `cadence_mine.py` and
`cadence_mine_report.py`, and re-mined the four `interior_cadence.yaml` tables for that line alone.
The caveat now says the elided arm is PAC-only, so a running texture's type mix leans toward PAC.]

## 6 · Falsifiable tests (E007)

- **Un-zero:** a continuous-genre plan with N budgeted key arrivals produces N interior cadences (was
  0); a continuous plan producing zero interiors where budget + journey admit them is REJECTED.
- **Light cap (existing D017 falsifier):** an interior cadence at weight > `light`, or carrying a
  strength-5 tell, is REJECTED.
- **Elision:** an interior confirmation that inserts a rest or held tonic (breaks the running
  subdivision) is REJECTED for a running genre.
- **Leading tone present (the audibility the baseline lacked):** the confirmed area's dominant sounds
  its raised leading tone in the confirmation bar — a fixture asserts the characteristic accidental is
  present at the seam. [2026-09-23: the fixture is REAL, on the GRID, in `tests/harmonic_planner_test.py`
  (W3). An `approach` C→G warrants `{0}` (C♯) in the V/II half and `{5}` (F♯) in the V/V half, both
  function D. A `light` seam leaves the first half alone and warrants `{5}` in the last. Whether the
  surface then SOUNDS the tone is `spell_lines`' call (#0411), and W3's gate counts it per cell (W3
  spec §5 P7). No note-level fixture asserts it.]
- **Determinism (A005):** two renders of one seed are byte-identical.
- **Regression:** invention / prelude / duetto stay error-clean; the final is unchanged; sectional
  dances are byte-identical.
- **Before/after (the metric):** re-run the §2.2 measurement — the confirmed areas now carry a
  cadential V→I at their seam; audition (Bob) that the modulation lands.

## 7 · Law / doc reconciliation (same commit as code)

- **No new law:** the change *implements* D017 + `axes.md` §7 as written. Delete the superseded
  zero-count comment at `cadence_planner.py:270-273`; replace with the light-elided framing.
- Update `cadence_redesign.md` §6.3 / §7.6: the interior "elision" is a **light-elided cadence**, not a
  non-stamp passing modulation; the continuous path draws `comma`/`light`, it does not zero.
- Cross-link `harmonic_journey_spine.md` §2.2 (the baseline) ↔ this doc (done both ways).

## 8 · Open questions / ear-gated (operator)

> **2026-09-22: the three "PINNED by §5" items below are UNPINNED** — §5 is SUPERSEDED (status
> header). On the 2026-09-21 re-mine (`data/mined/preludes/interior_cadence.yaml`, 96 works) the
> cleaned table is PAC 43.4 % / IAC 29.2 % / HC 17.8 % (IAC + HC 47 %, not 78 %), cleaned density
> `median_low` 2 with 18 of 96 at zero, and `vi`/`ii` are PAC-led. W3 re-derives all three from
> that table; the bullets are kept as the 2026-08-24 record. [2026-09-23: W3 BUILT the grading and
> vocabulary halves for the imitative genres, per journey station, from each genre's declared table
> (§4.4). The density half is not built.]

- **Confirmation density — PINNED by §5, tune by ear.** Corpus median is **1** interior cadence/piece
  (mean 3.5, ~45% zero); the `bars//14` budget matches. Open only: should a genre confirm *only* its
  primary arrival, or every arrival up to budget? (`axes.md` §7 permits an interior cadence when it is
  subtle, "never a heavy mid-piece halt", and sanctions no particular arrival. The "one sanctioned
  interior arrival" once quoted here was a misattribution, charter §9.)
- **Evasion vocabulary — PINNED by §5.** IAC/HC-weighted (78% together), PAC reserved for the dominant
  and the final. No longer an open guess.
- **Grading — PINNED by §5.** V may take an occasional PAC; vi/III/ii take IAC; the minor tonic takes a
  Phrygian half. Confirm the mapping by ear. [2026-09-23: replaced by W3's STATION map (§4.4). It is
  authored, not pinned, and Bob confirms it by ear.]
- **Duetto.** `subject_modulates: false` — confirmations ride the exchange seats; interaction with the
  device schedule to be checked when the invention/prelude path is settled.

---

**Provenance.** Baseline measured this session (invention / C / 1000, `.note` accidental counts).
Vocabulary mined this session (`data/mined/preludes/prelude_interior_cadence.yaml`, 96 preludes / 338
interior cadences) — superseded 2026-09-18 by `data/mined/<slice>/interior_cadence.yaml` on the
2026-09-17 corpus (see the status header). Root-cause citations: `laws.md` D017, `axes.md` §4/§7, `cadence_planner.py:270-285`,
`base.py:201`. Builds on `cadence_redesign.md` (graded cadence engine) and `harmonic_journey_spine.md`
(the key journey whose arrivals this makes audible).
