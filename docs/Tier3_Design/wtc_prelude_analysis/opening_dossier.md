# Dossier — `wtc_prelude` Opening Analysis

Structured analysis of the 48 WTC prelude openings (nums 846–893). This dossier reports the archetype taxonomy, the three maximally-distinct generation picks, the provenance-tiered vocabulary, the engine reuse map, and the verification verdicts that temper the picks.

---

## 1. Archetypes and the three picks

Sorting all 48 openings by texture, cross-checked against the mechanical digest, yields **five defensible manners**. The bulk is running figuration, which splits cleanly on carrier behaviour; three small, sharply distinct minorities fall out.

| # | Archetype | Members | Exemplars | Distinguishing axis |
|---|-----------|---------|-----------|---------------------|
| A1 | Single-carrier broken-chord moto perpetuo over a pedal | 846,847,848,850,851,854,856,861,865,866,872,884,885,887,892 | 846, 866 | Motor stays in one hand over a static/pedal bass; no tune, no swap |
| A2 | Carrier-swap perpetual-motion invention / Fortspinnung | 852,857,858–864,868,870,871,875,876,878–880,882,883,886,890,891,893 | 871, 880 | Running line migrates voice-to-voice, often invertible |
| A3 | Imitative counterpoint (fughetta / octave-imitation) | 849, 877, 889 | 849, 877 | Subject stated then answered at a fixed lag |
| A4 | Cantabile melody + accompaniment (aria / arioso) | 853, 855, 869, 873 | 855, 853 | Sung tune is the substance; lowest run-fractions in the set |
| A5 | Concerted / chordal homophony (ritornello / galant) | 867, 874, 881, 888 | 874, 881 | Harmony as struck/doubled vertical block |

**The three maximally-distinct picks** were taken as A1, A4, A3 — spanning running-figuration / melody+accompaniment / imitative-counterpoint, differing in mode, metre and affect. Every key/metre/tempo is lifted from an actual member, avoiding the 0/29/30/31/39 rendering-artefact tempos.

| Pick | Archetype | Key | Mode | Metre | Tempo | Model | Anchored to |
|------|-----------|-----|------|-------|-------|-------|-------------|
| 1 | A1 broken-chord moto perpetuo | **C** | major | **4/4** | **75** | figuration | 846 (tempo 75) |
| 2 | A4 cantabile aria / arioso | **Em** | minor | **4/4** | **116** | periodic | 855 (tempo 116) |
| 3 | A3 grave octave-imitation fughetta | **C#m** | minor | **6/4** | **74** | imitative | 849 (tempo 74) |

- **Pick 1** — no tune, no imitation: one fixed arpeggiation cell spins over a near-static tonic pedal (846: "zero melody… a chord progression made audible"). Harmony-as-motion.
- **Pick 2** — a lyrical ornamented soprano in long decorated values over subordinate accompaniment; the four lowest running proportions in the corpus (855 run 0.109, 853 0.07, 869 0.031, 873 0.008).
- **Pick 3** — the only manner built on a subject answered in strict octave imitation at a one-bar lag (849: verified −12-semitone transpositions), grave 6/4 sarabande tread, run only 0.117.

> **Caveat carried from §4:** the picks' metadata is exemplar-honest but not exemplar-uniform. The verification pass (below) shows Pick 1's "static pedal / C major" and Pick 3's "6/4" hold for the lead exemplar only — the secondary exemplars diverge. Treat the pick rows as **lead-exemplar specs**, not group invariants.

---

## 2. Vocabulary by lens — provenance tiers

Read through the plagiarism-boundary lens, the shared lexicon splits into three tiers. The rule for a mechanical gate: **never forbid Tier 1** (banning it bans the idiom); **evoke Tier 2 abstractly** but never inherit a model's whole-texture coupling; **never reproduce Tier 3** (the ordered interval string *is* the work).

### Tier 1 — GENERIC (safe to encode as first-class verbs)
- **Broken-chord / arpeggio figuration cell** — 846,847,850,851,856,866,872,884,890,892. A triad-outline; whitelist short n-grams (n≤5).
- **Neighbour-turn & scale-run decoration** — 850,854,857,864,868,879,882,891. Style primitives.
- **Tonic-pedal / static-bass opening** — 846,847,861,865,868,884,885,887. A held/repeated pitch carries zero interval signature.
- **Fortspinnung sequence engine** — 857,859,864,870,878,880,890. Syntax, not a theme.
- **Carrier-swap / invertible voice-exchange** — 852,857,862,868,871,875,879,886,893. Describes *where* a line goes, not which notes.
- **Walking / stepwise harmonic bass** — 859,869,879,882,890. The most dialect-neutral state.
- **Parallel-doubled / concerted homophony** — 867,874,881,888.

### Tier 2 — DIALECT (abstract class only; strip register+contour+progression coupling)
- **Reiterated-axis bariolage toccata texture** — 848,861,884,887,892. The whole-bar single-axis bariolage reads as Bach's voice (884 axis-period 0.463, the set max).
- **Fixed arpeggiation-formula prelude mold** — 846,872,887. Abstracting the mold is safe; coupling it to a *specific* chord sequence is the fingerprint (the 846 hazard).
- **Harmonised descending chromatic-fourth ground (passus duriusculus)** — 877,889. The tetrachord topos is shared property; the whole-piece chromatic-invention realisation is dialect.

### Tier 3 — NEVER-REPRODUCE (the copyrightable identity)
- **Stated fugal / invention subject** — 849,877,889. Flag any generated voice whose n-gram (≥~6, or ~4 if the contour is distinctive/wide-leap) matches it.
- **Signature ornamented aria/arioso tune** — 853,855,869,873. The melody line is the work; the aria-over-accompaniment *texture* around it is Tier-1 generic.

### Gate-design note (load-bearing)
Operate on ordered melodic semitone-deltas with a TF-IDF rarity weight: whitelist any n-gram decomposable into generic cells up to n≈5; flag ordered strings ≥~6 matching a corpus voice, dropping to ~4 when the contour is rare (chromatic saturation, wide-leap heads). **Critically, the 846-type fingerprint — one fixed mold on one specific progression — is invisible to melodic n-grams; it needs a per-bar harmonic + registral-contour reduction hash.**

---

## 3. Reuse map — model + minimal new code per pick

All source paths sit in the worktree. Three **different** composition_models cover the three picks; no model is reused across picks. 4/4 is the only fully-tuned metre across all three engines; cadence templates cover 3/4, 4/4 and 6/4. Every pick must bind an `ensemble:` (harpsichord, or harpsichord4 for an inner-fill body) — the publisher requires it for the Werckmeister-III / A=415 render. Picks 1 & 3 set `continuous_flow: true` (law D017); Pick 2 can use the periodic circle-of-fifths continuous spine for a through-composed aria.

### Pick 1 — A1 → `figuration` model · ~15 SLOC · **LOW risk**
- **Reused verbatim:** `FigurationModel`, `_figuration_spans` + `plan_figuration_progression`, the `render_arpeggio_span` family (the historical WTC-846 arpeggio), `plan_harmonic_grid` + `validate_figuration_invariants`, `plan_spine` with `continuous_flow=True`. `data/genres/prelude.yaml` is a near-exact template.
- **Minimal new code:** a genre YAML only (occasion prelude / form figuration / idiom broken_chord). **No legality edit, no Python** for the default path.
- **Falls short:** the arpeggio family renders a **voice-led** bass, not a held tonic pedal. `idiom: pedal` is a hard named error (in `VALID_IDIOMS` but not `IDIOM_FIGURE_FAMILY`). To get a genuine pedal, add one small gated bass option reusing `figuration._skeleton.tonic_pedal_midi` — the single permissible idiom-render change; otherwise ship the voice-led-bass prelude at ~0 code.
- **Real risk is distinctiveness:** the "over a pedal" trait is exactly the part not reused, so without the pedal option this reads as the default prelude.

### Pick 2 — A4 → `periodic` model · ~12 SLOC · **LOW-MEDIUM risk**
- **Reused verbatim:** `PeriodicModel` (the only charter melody-over-bass model), `render_gait` (+ bass/rhythm) as the cantabile surface, optionally `render_melody_core` (env-gated, currently OFF), the binary I→V‖V→I spine or the circle-of-fifths continuous spine. `data/genres/aria.yaml` is a near-exact template; occasion `aria` is already legal.
- **Minimal new code:** effectively **zero** — reuse `aria.yaml` with `--home-key Em --tempo 116`. No legality edit, no Python.
- **Falls short:** `render_gait` is built for a metric *dance* gait, not long-note cantabile; the sustained-ornamented top voice and heavy agrement are a **humanisation-pass** concern (fantasia-1-16-grid ruling), not grid notes. A true Alberti/oscillating subordinate bass is not a distinct built family.
- The melody **is** the substance and is ear-gated — the default render may sound busier than a true long-value aria; `melody_core` is a knob choice, not new model code.

### Pick 3 — A3 → `imitative` model · ~20 SLOC happy path · **HIGH risk**
- **Reused verbatim:** `ImitativeModel` (subject → exposition → development), `subject_generator`, `standard_exposition`, `render_entry`, `plan_episodes`, `entry_planner`. `data/cadences/templates.yaml` already carries 6/4 buckets. `data/genres/fughetta.yaml` is a near-exact template; `fughetta`/`ricercar` are already legal under imitative.
- **The collision:** the archetype's two **defining** traits are exactly the engine's documented dead-ends. (a) **Octave answer** (`answer_interval 8`) — `fantaisie_canon.yaml` records that the octave answer "jams the two voices together and reads as clashy in 2 parts" and retreated to a fifth. (b) **Strict one-bar-lag octave canon** — a parked spin failure (imitative canon under-enters/spins; open #0150 leap ceiling). And **6/4:** the subject generator is metre-parametrised (won't crash) but the curated kopfmotiv/head-rhythm vocabulary is 4/4-tuned, so a grave 6/4 subject may read untuned.
- **Faithful delivery** (true octave answer + slow 6/4 grave tread) needs real work: authoring 6/4 kopfmotiv rhythm templates plus resolving the 2-voice octave clash (≈80–150 SLOC + audition), or a 3-voice texture. **Shippable compromise** = `answer_interval 5` in 4/4, which dilutes the archetype.
- **Recommendation: flag to the operator before building.** Do not attempt a strict octave canon without model-level episode development.

---

## 4. Verification verdicts

All three picks' archetype definitions verify **PARTIAL** — the broad family holds, but per-exemplar reads refute the metadata and several "defining" mechanics that were over-fit to the lead exemplar.

### Pick 1 (A1) — PARTIAL
- **846 fits best:** single track; bar 1 C4/E4 held half-notes under broken 16ths (G4-C5-E5 ×2); lowest-note-per-bar C,C,B,C,C,C,B,B — a **near-static oscillating tonic/leading-tone**, not a literal pedal. C major, 4/4, tempo 75. One harmony/bar.
- **847 refutes** key/mode + single-carrier + pedal: **two** tracks in simultaneous constant 16ths; the bass is itself an arpeggiating 16th line (C3-G3-F3-G3-D#3…), so texture is two-hand figuration. Pitch content (C, Eb, F, G, Ab) = **C minor**. Tempo **121**, not 75.
- **866 refutes** key + pedal + fixed-cell: **Bb major**, tempo **39**; a *moving* 8th-note bass (Bb3-A3-Bb3-F3…) plus interpolated stepwise **scale/toccata runs**, not a single fixed cell.
- **Correction:** drop "single-carrier over a static tonic pedal" and the fixed `home_key=C / major / tempo 75` as universals — they describe 846 alone. The genuinely shared core is the model_hint: **deterministic figuration engine, non-imitative, one harmony per bar, no melodic line.**

### Pick 2 (A4) — PARTIAL
- **855 & 853 fit the core** "lyrical minor melody leads." 855 (4/4, tempo 116, minor): ornamented arioso soprano over a **continuous 16th running bass** — not the claimed "chordal half-note pulse." 853 truly fits melody-over-chordal-pulse but is **3/2, tempo 69, D#m** — not 4/4/116.
- **869 is a different texture:** Bm, tempo 54; a continuous walking 8th-note bass under **two co-equal, motivically-shared upper voices** — a trio-sonata texture, blurring the intended opposition to a "contrapuntal web."
- **Correction:** `Em / 4/4 / 116` is **855-only**; the sole reliably shared attribute across the three is **mode = minor**. "Chordal half-note pulse" is true only of 853. Recommend dropping 869 (or relabelling it as trio) and restating the shared descriptor as "minor-mode, melody-led, non-Fortspinnung."

### Pick 3 (A3) — PARTIAL
- **Strict octave imitation at a one-bar lag is CONFIRMED in the raw rows of both** exemplars. 849: bar-1 upper G#4-F#4-E4-D#4-E4-C#4 (all 8ths) answered bar 2 an exact octave down, over a sustained whole-note bass — grave 6/4, C#m, descending stepwise subject. 877: bar-1 upper running 16ths answered bar 2 an exact octave down — but **4/4, D#m**, the subject is running-16th figuration and the lower voice is an **active co-equal imitator**, i.e. a two-part perpetuum-mobile invention.
- **Correction:** the real invariant is **strict octave imitation at a one-bar lag, minor mode.** Everything else (grave 6/4 tread, descending stepwise subject, slow-harmonic sustained bass) is over-fit to **849**. Metre is **not** uniform (849 = 6/4, 877 = 4/4); key is not uniform (C#m vs D#m). The "distinct from the bright perpetuum mobile" rationale is **internally undermined** because exemplar 877 essentially *is* a running-16th invention — the boundary with the A1/A2 figuration picks is porous for that exemplar.

---

### Bottom line
Picks **1 and 2 are near-zero-code YAML picks at low risk**; deliver them on the lead-exemplar spec (846; 855), and for maximal distinctiveness add the small gated tonic-pedal bass option to Pick 1. **Pick 3 needs an operator decision before any build** — a faithful strict-octave 6/4 fughetta collides head-on with documented dead-ends, while the shippable `answer_interval 5` / 4/4 compromise dilutes the very trait that makes the archetype distinct. Acceptance is the ear only (Bob critical isolation-assessment); the composer-character ruler is the exempt floor. No exemplar is quoted — all three generators are progression-grid / mined-subject driven — but 846/855/849 are pieces the grammar was analysed from, so the repetition/literal-loop gate and the per-bar harmonic-hash check for the 846 mold remain the hazards to watch.