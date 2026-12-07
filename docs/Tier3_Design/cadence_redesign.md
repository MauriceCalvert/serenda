# Cadence Redesign — Design + Implementation

**Status:** IMPLEMENTED (the from-scratch rebuild landed; see §10). This document is
the design of record. It supersedes the design intent the three cadence specs point at
as `docs/Tier3_Design/cadence_notes.md` — a file that **does not exist** (doc-drift,
§2.3). The researched superset it draws on is `docs/Tier6_Reference/cadences.md`; the
live-engine contracts it replaces are `docs/Tier4_Specs/cadence_planner.md` and
`cadence_renderer.md`.

## 10. Implementation (landed)

The family engine is live. What was built, and the resolutions made where the design
left a fork:

- **Data (A003):** `data/cadences/final_family.yaml` (the soprano-clausula menu keyed
  by landing degree, the octave/tenth voicing draw, the Picardy rate, the genre
  profiles) and `data/cadences/weight.yaml` (weight→gesture + slot→weights; interior
  rows omit full/grand — the mechanical D017 cap). Two new final templates in
  `templates.yaml`: `final_neighbour` (the 1‑7‑1 close, §4.6) and a 3/2 `comma`. The
  old `policy.yaml` stays for now (only `assign_slot` still reads through the policy
  facade); its deletion is the one deferred cleanup.
- **Modules:** `cadence_grammar.py` (load + validate, with the §7.8 loader guards) and
  `cadence_select.py` (the seeded family draw). `plan_cadences`/`build_cadence_spec`
  call the draw; the interface stays frozen (E002). `CadenceSpec` grew
  `weight`/`soprano_close`/`voicing`/`third_quality`.
- **Renderer:** the minor Picardy third (§7.4) — the final soprano ˆ3 raised a
  semitone — plus its GRID warrant (a `picardy_third` proto builds a major tonic for
  the whole resolution bar, so the raised third is spelled and licit; the design missed
  that the grid, not just the renderer, must warrant it).
  **Corrected by #0387 (2026-09-15):** as built this raised the third TWICE on the driver
  path — the grid warrant already spells the third raised, and the renderer's separate
  post-spelling raise (`_apply_picardy`) added a second semitone, ending a fourth above the
  bass. The grid is now the one spelling authority on the grid path; the renderer raises
  only in its pre-grid rule (`_cadential_raise`), and `_assert_drawn_third` asserts the
  drawn third sounded on both paths.
  **Corrected by #0393 (2026-09-15):** the grid's cadence slots were a fixed half-bar
  split (IV | V, then a held V | I) whatever template was stamped -- a second harmonic
  rhythm (L017). In every triple metre `final_neighbour`'s dominant and its soprano
  leading tone enter on beat 2, before the half bar, so the 7 was spelled in the IV slot
  and stayed natural (and the Picardy tenth then leapt a tritone to its raised third);
  every downbeat-landing final carried a planned V under its downbeat tonic. The
  template is now the one authority: each planned harmony starts where its bass arrives
  (`cadence_template.bass_harmonic_rhythm`, `harmonic_grid.md`), and the renderer refuses
  a grid split where the bass does not move. Corpus: every minor triple-metre final in
  `data/mined` sounds the raised leading tone over a dominant that enters on a beat, and
  lands the tonic on the downbeat.
- **Interior lightness (D017):** every interior draws `comma`/`light` only; the binary
  dance's medial is now a one-bar comma, not the two-bar `cadenza_doppia` anvil.
  **Shortening the anvil was not the same as lightening it (#0490, operator ruling 2026-09-19 by
  ear).** The one-bar comma still stamps BOTH voices with the same two long notes, so in a RUNNING
  texture it is a homophonic block — 4 attacks against 18 either side — and the halt is the
  two-voice lockstep, not the template's length. A genre whose surface runs sets
  `carry_interior_cadence` and draws `comma_corrente` instead: the comma's bass clausula note for
  note, with the soprano descending into the arrival in quavers. The dance's medial is untouched —
  a homophonic genre's phrase end SHOULD halt, which is why this is opt-in per genre.

**Resolutions (design forks closed):**
1. §7.3's independent close/voicing draws are inconsistent (a perfect close can't be a
   tenth). VOICING governs (from the 2-voice §4.5 measurement); the approach clausula is
   then drawn among the closes that land on the chosen degree.
2. The imperfect/tenth close is `final_tenth`: soprano 1‑7‑1‑3 over the neighbour's own
   4‑5‑1 bass (#0402). It first reused the `final_neighbour` line + the renderer's IAC ˆ3
   substitution, which turned 1‑7‑1 into 1‑7‑3 and left the leading tone by a LEAP — a
   diminished fourth under a minor third, a form Bach's two-voice writing never uses (0 of
   85 third-arrivals, final and interior); where he sounds a 7 before a third he resolves
   it to 1 first. Not a bespoke 1‑2‑3 soprano: it parallels the bass 4→5 in fifths (D013);
   and not `cadenza_composta`, which throws an unprepared dissonance as a suspension-less
   final. 1‑7‑1‑3 keeps the leading tone over the dominant, every vertical consonant, and
   reaches the tenth obliquely over the held tonic; the IAC substitution is a no-op on it.
3. Ear-gated knobs (§8) keep safe defaults: `picardy_major_pct` 55, half/Phrygian finals
   OFF (every genre stays `authentic`) until a genre opts into an attacca profile.

**Outstanding (carried, not silent):**
- The binary-dance body gains one `unrooted_arrival` where the lighter one-bar medial
  frees a body bar (periodic-model layout, judged by ear); the pre-existing minuet
  hard-fault test was already red on master (periodic is mid-rewrite).
- `data/cadences/policy.yaml` + `cadence_policy*.py` are dead except `assign_slot`;
  deleting them (moving `assign_slot` into `cadence_select`) is a follow-up (A007).
- The soprano×bass free cross-product and the 2‑5‑1 / arpeggiated bass closes (§4.6) are
  the next data extension; the current build pairs each soprano close with the 4‑5‑1 bass.

**Scope.** The FINAL cadence (the close) and the treatment of INTERIOR key
arrivals, for the 2-voice textures this redesign targets (the cadence data below is
the soprano×bass cross-product; continuo is the sanctioned third voice, and higher
`voice_count` genres layer interior voices onto this close). Not in
scope: the harmonic grid's post-v1 suspension-type differentiation, the plagal coda
as a form-length change (carried as an option, §6.2, not built).

**Provenance.** Every empirical claim in §4 is measured from `bach.db`
(1883 Bach-family keyboard pieces) with the method in §4.1, and the classification
was adversarially verified by ten independent readers (§4.7). The corpus reader is
`analysis/io/corpus_reader.py`; the key inference is `common/keysignature.py`; the
canonical key source is `docs/Tier6_Reference/bach_catalogue.yaml`.

---

## 1. Verdict

The current engine collapses every close into a single **class** of cadence — a
root-position authentic close with the soprano on scale-degree 1 over a grounded low
bass — and it stamps **heavy** two-bar ceremonial closes at interior joints in the
genres that expose them. Both are contradicted by the corpus and by law.

The redesign makes the cadence what the corpus shows it to be: **a clausula bundle
whose realisation is graded, and whose final voicing is a small FAMILY, not one
formula.** Three concrete corpus facts drive it, none of which the engine can
currently produce:

1. **A minor final is a Picardy final more often than not.** Of the Bach minor
   finals that sound a third, **55 %** raise it to major (§4.4). The engine raises
   only the leading tone (degree 7), never the third (degree 3), so it renders
   **0 %** Picardy.
2. **A 2-voice final is usually a bare octave, sometimes a tenth.** 60 % of 2-voice
   finals land on the tonic octave (both voices on 1), 30 % on a tenth (soprano on
   3 over the bass), 10 % on a minor tenth (§4.5). The engine has one 2-voice final
   shape.
3. **The soprano close is a menu, not a formula.** The single most common Bach close
   is soprano `1→7→1` (11 %), which the engine does not have; the stepwise descent
   splits major `3→2→1` from minor `♭3→2→1`, and the engine's plain descent is
   major-only (§4.6).

And the interior fix is the law that is already on the books: **D017** — the only
hard close is the final one; interior cadences are light, elided, and inserted only
to mark a modulation. The current "light" is implemented as *tell*-suppression
(no trill/hemiola) while the **gesture** stays a full two-bar `cadenza_doppia`;
the redesign grades the **gesture**, so an interior close is a comma-weight breath
or nothing at all.

---

## 2. Diagnosis — why the current engine produces the complaint (Chaz)

### 2.1 "Every piece finishes with a class PAC"

The final is hard-wired to one function and one voicing, in three places that
reinforce each other:

- **Placement.** `plan_cadences` unconditionally appends a `final`-slot cadence at
  `total_bars` and then asserts the last cadence is a PAC
  (`src/planner/cadence_planner.py:212` and `:228`,
  `assert specs[-1].cadence_type == "PAC" ...`).
- **Type.** `data/cadences/policy.yaml` fixes `by_position.final: {strength: 5,
  types: [PAC]}` — the final slot can draw nothing but PAC.
- **Voicing.** The three final templates (`cadenza_finale`, `cadenza_piana`,
  `cadenza_grande`, `data/cadences/templates.yaml`) all land the soprano on
  degree 1 over a root-position tonic, grounded low by the planner's `is_final`
  branch (`cadence_planner_octaves.py`). They differ only in the *soprano
  approach* (a do-ti-do turn, a `4-3-2-1` descent, a `6-5-4-3-2-1` descent). The
  **function and the goal chord are identical** across all three.

So the "variety" the policy advertises (three cross-seed finals) is variety of
*flourish*, not of *cadence class*. Every piece ends on the same event: a full
authentic stop, soprano 1, bass 1, root position, on the downbeat. Against the
corpus (§4) the engine is missing, at the final: the **Picardy third** (a majority
of thirded minor finals), the **bare-octave 2-voice close** vs the **tenth**, the
**imperfect authentic final** (soprano on 3 or 5, 8 % of real finals), and the
soprano-clausula spread (§4.6). It renders exactly one region of a broad space.

**The minor-third trap in particular.** `cadence_render_pipeline` raises a
degree-7 pitch that resolves to degree 1 (`_cadential_raise`, the leading tone,
`docs/Tier4_Specs/cadence_renderer.md` "Minor mode"), and nothing else. The final
tonic triad's third is degree 3, which in a minor key stays minor. There is no code
path that can raise it. A Picardy final is unreachable by construction, not by
policy — which is why it is a *renderer* change (§7.4), not a data tweak.

### 2.2 "Sometimes heavy interior cadences… not idiomatic… doesn't respect the rules"

This is a **Law D017** violation (`docs/Tier1_Normative/laws.md:36`). D017 says
interior cadences must be *light — barely audible, not breaking the flow* — only
the final closes hard, and continuous genres get **zero** interior cadences.

The engine honours D017 only for genres that set `continuous_flow: true` (most do:
inventions, preludes, fantaisie, gigue, siciliano, arioso, continuo, pedal…, wired
`brief.continuous_flow → plan_cadences(continuous=…)`,
`src/composition_model/base.py:187`). But the **binary dances** deliberately do not
(`data/genres/gavotte.yaml`, `bourree.yaml`: "NO continuous_flow: a dance is
BINARY"), and neither do sectional/periodic forms. For those, `plan_cadences` places
interior cadences at key arrivals within a budget
(`cadence_budget = total_bars // 14`, `cadence_planner_placement.py:16`), and the
policy hands each surviving interior slot a **heavy** realisation:

- `span-end` and `double-bar` slots are **strength 4**
  (`policy.yaml by_position`), and their realisation menu leads with
  `cadenza_doppia` (gated `min_strength: 4`), a full **two-bar** close with a
  `4-3` suspension and a doubled dominant — "the strongest, most ceremonial"
  shape, in the reference's own words (`cadences.md` §5.3).

The "decoration taper" (`policy.yaml tells`: trill and hemiola gated to
`min_strength: 5`) withholds the *ornaments* from interiors, but the **gesture**
underneath is still a two-bar ceremonial stop. D017's "barely audible" was
implemented as *no trill*, not as *no stop*. The light realisations that would
satisfy it — `cadenza_semplice` (§5.1) and `comma` (§5.6) — **exist in
`templates.yaml` but are referenced by no realisation menu** (`cadences.md` §9:
"present but dead"). So a binary dance's double-bar is a two-bar ceremonial cadence
where the law wants an elided breath.

### 2.3 The doc-drift

All three cadence documents point at `docs/Tier3_Design/cadence_notes.md` as the
design of record (`cadences.md:12`, `cadence_planner.md:19`,
`cadence_renderer.md:42`, `policy.yaml:1`, `constants_cadence.py:7`). **That file
does not exist.** The design intent has been living in commit messages and finding
`#0071`. This document is that design of record; §7.9 reconciles the references.

### 2.4 Root cause (one sentence)

The subsystem was built as a **stamp library keyed by a monotone "strength"
scalar**, where strength drives only *ornament* selection; it has no notion of the
final as a *voicing family* and no notion of interior lightness as a *gesture*
choice — so it can neither vary the close nor soften the joint.

---

## 3. What "understanding" produced before this design (way_of_working.md)

- **Corpus fact.** The final-cadence distribution, the Picardy prevalence, the
  2-voice octave/tenth split, and the soprano/bass clausula vocabulary are all
  measured from `bach.db` (§4), not invented. Decent baroque is mined grammar spun
  through an authored form (memory: mined-grammar-is-the-only-way).
- **Prediction.** §6 states, per design choice, what the realised 2-voice notes will
  do and why they are clean: a minor final raises degree 3 to a major third over a
  root-position tonic (a consonance, no voice-leading fault); a 2-voice octave close
  is soprano 1 over bass 1 (a perfect octave); a tenth close is soprano 3 over bass
  1 (a consonant major/minor tenth). None introduces a dissonance or a crossing.
- **Root, not symptom.** §2 traces each complaint to one cause each (the final PAC
  assert + single voicing; the strength-only taper), against what the ear reports
  (the operator's two complaints) — Chaz to Bob.

---

## 4. Corpus evidence — the tail scan

### 4.1 Method (and why the tonic was the hard part)

The unit of study is the **final chord** of each `bach.db` piece and the outer-voice
motion into it, classified relative to the piece's **tonic**. Getting the tonic
right was the crux; three hazards had to be cleared:

- **The DB `InferPitch` column is unreliable.** Only 33 % of pieces end with their
  bass on the `InferPitch` tonic — implausibly low, because baroque pieces almost
  always end root-position tonic. The column is often the relative key or plain
  wrong (piece 1 is labelled D minor but *sounds* F minor).
- **Canonical tonic.** The tonic is resolved, in priority order: (1)
  `docs/Tier6_Reference/bach_catalogue.yaml`, which already maps each BWV to its
  `bach.db` `tPiece.ID`(s) and its catalogue key (used only where every catalogue
  row for that id agrees — keyboard works map one key per id cleanly); (2) the
  filename's own `"in <KEY>[-]"` annotation for the CPE/WF works with no BWV; (3)
  `common.keysignature.infer_key` over the notes, always computed as a cross-check.
  Where the canonical key and `infer_key` agree, the tonic is high-confidence
  (**1351 / 1883 pieces**); the headline numbers below are reported on that subset.
- **The final chord** is the set of notes that *release together* at the piece end
  (co-terminating within a small window), unioned with the notes *still sounding* at
  the end. This isolates the held final harmony and excludes a melodic flourish's
  short tail notes. The `bar` field is **not** used to find the end: some pieces
  carry stray notes at bogus bar numbers (a note at "bar 504" while the music ends
  at bar 148); ordering is by `rawOffset` throughout (per the corpus-reader
  convention).

Classification uses only the **robust** axes — the final bass degree, the final
soprano degree, the mode, and the final third quality. An earlier attempt to
sub-classify by the *penultimate* bass (plagal vs authentic vs prolongation) proved
unreliable and was discarded after verification (§4.7); the corpus does not support
a plagal/deceptive standalone-final category worth building.

### 4.2 The final-cadence distribution (high-confidence subset, n = 1351)

| Final function | Share | Notes |
|---|---|---|
| **Authentic, perfect** (ends on tonic, soprano on 1) | **82.7 %** | the PAC |
| **Authentic, imperfect** (ends on tonic, soprano on 3 or 5) | **8.0 %** | the IAC — a *final* on 3/5, not only interior |
| **Half** (ends on the dominant) | **3.3 %** | chiefly inner movements that lead *attacca*; the Phrygian half-close is the minor-mode subset |
| **Monophonic** (solo line, harmony implied) | **~7 %** (sampled) | solo flute/cello works; bass/soprano collapse — a real category the engine has no concept of |
| Uncertain / tonic-suspect | 4.7 % | residue, mostly relative-key or work-vs-movement tonic errors (§4.7) |
| Deceptive / plagal *as a standalone final* | **≈ 0** | verifier-confirmed: what the raw classifier bucketed as plagal/deceptive were misfiled authentics |

**Reading:** ~91 % of Bach finals are authentic. The interesting variety is *inside*
the authentic close (the soprano degree, the third quality, the voicing, the
approach), not across cadence functions. Half and Phrygian closes are a real but
small minority and belong to *movements that continue*, not to standalone pieces.
**Plagal and deceptive closes are not a standalone-final phenomenon** — the plagal
"amen" is a chorale-phrase and coda tag, not a piece-ender in this corpus.

### 4.3 Soprano degree at the final (authentic finals)

`sop→1` 92.0 %, `sop→3` 6.5 %, `sop→5` 1.6 %. The perfect close dominates, but the
**imperfect final (soprano on 3, occasionally 5) is a real ~8 %** — the engine
cannot produce a final on 3 or 5 (the final slot is PAC-only, and PAC forces
soprano 1).

### 4.4 The Picardy third (minor finals)

Of **508** high-confidence minor-key authentic finals: **34 %** raise the third to
major (Picardy), **28 %** keep it minor, **38 %** sound no third at all (bare octave
/ fifth). **Among the minor finals that sound a third, 55 % are Picardy** — the
majority. The engine renders 0 % (§2.1). This is the single largest gap between the
engine and the corpus.

### 4.5 The 2-voice final (Serenda's texture)

Restricting to pieces the DB marks as 2-track (n = 316 high-confidence), the final
third quality is: **open octave 60 %, major tenth 30 %, minor tenth 10 %.** A 2-voice
Bach final is *usually a bare octave* (both voices converge on 1), sometimes a tenth
(soprano on 3 over the bass on 1). In minor, the tenth is a major (Picardy) tenth far
more often than a minor one. 2-voice pieces close authentic ~90 % of the time (the
`HALF`/`IAC` shares are single digits). This is the design target for the final: an
**octave-or-tenth authentic close**, Picardy-in-minor, not a triadic stamp.

### 4.6 The clausula vocabulary (mined, not invented)

The last distinct scale degrees of the outer voices into the tonic, over 1081
authentic finals. This is the realisation vocabulary the templates must be built
from (D004: melodic approach separate from harmonic formula).

**Soprano (last three degrees), most frequent:**
`1‑7‑1` 10.9 % · `3‑5‑1` 8.2 % · `2‑7‑1` 7.9 % · `3‑2‑1` 7.4 % · `1‑5‑1` 5.1 % ·
`5‑7‑1` 4.9 % · `♭3‑2‑1` 4.4 % (the minor descent) · `7‑5‑1` 3.7 % · `♭3‑5‑1` 3.5 %.

**Bass (last three degrees), most frequent:**
`4‑5‑1` 12.5 % · `3‑5‑1` 11.0 % · `1‑5‑1` 9.2 % · `5‑7‑1` 6.7 % · `♭3‑5‑1` 5.9 % ·
`5‑4‑1` 5.6 % · `2‑5‑1` 4.3 % · arpeggiated `1‑3‑5‑1` 7.4 % (four-degree).

**Reading:** the soprano has three clausula families — the **do‑ti‑do neighbour**
(`1‑7‑1`, `2‑7‑1`, `7‑1‑7‑1`), the **stepwise descent** (`3‑2‑1` major / `♭3‑2‑1`
minor), and **leaps** (`3‑5‑1`, `5‑3‑1`, `1‑5‑1`). The bass is a
**pre-dominant→dominant→tonic** motion (`4‑5‑1`, `2‑5‑1`, arpeggiated `1‑3‑5‑1`) or
the plain `1‑5‑1`. The engine's soprano vocabulary (`4‑2‑7‑1`, `4‑3‑2‑1`,
`6‑5‑4‑3‑2‑1`, a `2‑7‑1` turn) covers the descent and one neighbour but **misses the
most common close of all, `1‑7‑1`**, and its descent is major-only.

### 4.7 Verification (ten independent readers)

125 tails, stratified with the doubtful buckets deliberately over-sampled, were read
by ten independent agents from the raw pitches alone (workflow
`verify-cadence-tails`). Findings that shaped §4.2:

- **The penultimate-bass sub-classification is unreliable.** Readers repeatedly
  refuted `PLAGAL`/`DECEPTIVE`/`TONIC_PROLONG` calls as "authentic PAC" (the reader
  label distribution collapsed to PAC/IAC/HALF, with plagal → 2 and deceptive → 1
  across 115). Hence §4.2 reports authentic-vs-half only, on the robust axes, and
  does not claim a plagal/deceptive final category.
- **Tonic-label errors ~25 %** on this doubt-enriched sample — relative-major/minor
  confusion (a piece read as its relative), and work-vs-movement key (BWV 831 is B
  minor, not the catalogue work-key that mapped; a "Minuet in G" mislabelled D). The
  headline numbers survive this because they rest on the final chord + soprano +
  mode, not on the fragile tonic-relative sub-classification, and were independently
  corroborated; the residual 4.7 % "uncertain" bucket is where these concentrate.
- **Picardy is if anything under-counted** by the automated pass (readers flagged
  Picardy on several finals the classifier scored `open`/`na`, because the raised
  third is often only in the approach). 34 % / 55 % (§4.4) are lower bounds.
- **Monophonic finals are real** (~7 %) and need their own handling; the harmony is
  implied by a single arpeggiating line.

**Confidence.** The load-bearing conclusions — authentic dominance (~91 %), Picardy
as the majority thirded-minor final, the 2-voice octave/tenth split, and the soprano
clausula spread — are robust to the method's known noise and were corroborated by the
readers. The design does not depend on any sub-percentage that verification found
fragile.

---

## 5. What the goal requires that the current approach does not address

(CLAUDE.md "Designing": state the gap before proposing.) A from-scratch cadence
system that satisfies the operator's ear and the corpus must provide five things the
current stamp-library cannot, *and* must do so without regressing what works:

1. **A final that is a family, selected by genre, mode and texture** — Picardy in
   minor, octave-vs-tenth in 2-voice, perfect/imperfect soprano, and half/Phrygian
   for *attacca* genres — not one PAC voicing. *The current approach cannot raise the
   final third and cannot place the soprano anywhere but 1 at the final slot, and
   asserts the final is a PAC.*
2. **Interior lightness as a gesture** — a comma/elision, or nothing, at an interior
   joint; the taper must reach the *shape*, not just the ornaments. *The current
   taper only removes trill/hemiola; the doppia stays.*
3. **A soprano-clausula menu keyed to the mined vocabulary** (`1‑7‑1`, `3‑2‑1`/
   `♭3‑2‑1`, the neighbour and leap families), gradable by close weight. *The current
   menu is four hand-authored shapes missing the commonest close.*
4. **Determinism and data-drivenness preserved** (A005/A003): the family is a
   seeded draw over a data table, replayed identically in the executor. *This the
   current system does well and the redesign keeps.*
5. **Honest 2-voice** (D011, memory: 2-voice standing rule): a cadence is
   *cantizans + bassizans*, two real voices, no implied inner triad. *The current
   renderer is already 2-voice; the redesign keeps two voices and never implies a
   third — the "third" of a final is the soprano landing on 3 (a tenth), not an
   added inner voice.*

What it must **not** break: the invertible-counterpoint suspension constraint at
`Jv = −7` (`suspension_for`, PR‑021), the self-prepared-cadence guard (`#0053`,
`CADENCE_TEMPLATES_SELF_PREPARED`), the no-gap final span
(`bars` = `total_bars`), and the continuous-flow path that already zeroes interiors
for most genres.

---

## 6. The model

### 6.1 Structure: a cadence is a graded clausula bundle (restated for the rebuild)

Keep the three orthogonal axes the reference names (`cadences.md` §0), because they
are the cadence form of D004, but **re-seat "strength" so it grades the gesture, not
just the ornament**:

1. **Function** — what the close does: `authentic` (to the tonic) or `half` (rests
   on the dominant). Deceptive/plagal are *deviations/tags*, not standalone finals
   (§4.2), and are out of the final's function set.
2. **Clausula** — the per-voice motion: the soprano clausula (from the §4.6 menu)
   and the bass clausula (`4‑5‑1` / `2‑5‑1` / `1‑5‑1` / arpeggiated `1‑3‑5‑1`). A
   2-voice cadence *is* the pair; nothing else is implied.
3. **Realisation weight** — a small ordinal {`comma`, `light`, `full`, `grand`}
   that selects the *breadth* of the gesture (bars, suspension, trill, downbeat
   landing), replacing the 1–5 strength scalar's overloaded job. Weight is a
   function of position (final = `full`/`grand`; interior = `comma`/`light`/none)
   and metre.

### 6.2 The FINAL cadence as a family

The final is a **family** spanning the corpus's full final vocabulary — authentic
(perfect / imperfect / Picardy), half, and Phrygian — drawn by a seeded variant over
data, conditioned on **genre**, **mode**, and **texture** (operator ruling
2026‑07‑19: the *full* family is in scope, superseding the earlier standing
final‑PAC-only expectation). Most genres draw an authentic close (§4.2: ~91 % of
finals); a genre that models an *attacca* inner-movement may draw a half or Phrygian
final. The authentic branch is realised as:

- **Soprano close** — drawn from the mined menu (§4.6), gradable:
  - perfect closes (soprano →1): the neighbour `1‑7‑1` / `2‑7‑1` (the commonest, the
    engine's gap) and the descent `3‑2‑1` (major) / `♭3‑2‑1` (minor). *Mode selects
    the descent spelling; this fixes the current major-only descent.*
  - imperfect closes (soprano →3, occasionally →5): a real ~8 % final (§4.3),
    reachable now because the final is a family, not PAC-only.
- **Third quality (minor keys):** the final tonic third is raised to major (Picardy)
  by a seeded draw weighted to the corpus rate — a **majority** of thirded minor
  finals (§4.4). This is a *renderer capability* (§7.4), gated by mode.
- **Texture voicing (2-voice):** the final sonority is an **octave** (soprano 1 over
  bass 1) or a **tenth** (soprano 3 over bass 1), drawn ~60/30 per §4.5; in minor the
  tenth is a major (Picardy) tenth. No inner third is added (D011).
- **Bass close:** the `4‑5‑1` / `2‑5‑1` / `1‑5‑1` / `1‑3‑5‑1` clausulae (§4.6),
  drawn per weight; `full`/`grand` open on the pre-dominant (self-prepared, `#0053`).
- **Landing:** the tonic lands on the resolution-bar downbeat for a full bar
  (kept from the current `is_final` behaviour) so the final outweighs any interior.
- **Plagal tag (option, not built):** a plagal `4→1` coda *after* the authentic
  final is a form-length change (`cadences.md` §4.8/§9), carried as a future genre
  option with its own audition, **not** a drop-in final. Escalation: this document
  §8, per D014.

The **half / Phrygian final** is a **first-class family member** (operator ruling
2026‑07‑19), selected by a genre that models a *movement continuing attacca* (a slow
inner movement) or by explicit genre choice. It matches the corpus minority (§4.2:
half finals are chiefly inner-movement phenomena) and needs **no new machinery** —
the `half_cadence` / `phrygian_cadence` templates already exist; mode gates Phrygian
to minor. It ends open on the dominant, so it carries no third-quality/voicing draw
and no suspension (the existing HC/PHRYGIAN behaviour). Which genres offer a
non-authentic final is a per-genre, ear-gated choice (§8).

### 6.3 Interior cadences under D017

Interior treatment is **law, already decided** (D017); the redesign implements it as
a *gesture* choice, closing the §2.2 gap:

- A **continuous genre** inserts **zero** interior cadences (already wired via
  `continuous_flow`; kept unchanged). [Cross-links, 2026-09-23. A continuous genre's key arrivals
  are confirmed on the harmonic GRID, not by a stamp: the elided seam pivot
  (`interior_cadence_confirmation.md`), whose weight is drawn per seam from the genre's mined
  interior-cadence table since fingerprints W3 (`light` / `approach` / `dwell`,
  `docs/Tier4_Specs/fingerprints_w3_seams.md`). And since #0490 the invention is not continuous: it
  draws one-bar CARRIED interior cadences, whose seams W3 leaves to the cadence
  (`cadence_planner.md`).]
- A genre that models sections/halves (binary dances, sectional forms) may mark a
  **modulation** with an interior cadence, but the realisation weight is **`comma`
  or `light` only** — the `comma` template (soprano `7→1` over a quick bass `5→1`,
  one beat) or an **elided** arrival (the running surface strikes through the would-be
  cadence). **No interior may draw `full`/`grand`** — the ceremonial two-bar doppia
  is removed from every interior menu. This is the falsifiable half of D017 (§7.8):
  an interior cadence whose realisation weight exceeds `light` is a test failure.
- The interior *count* stays capped by the existing budget
  (`CADENCE_BUDGET_BARS_PER`), and "only where idiomatic" remains the named
  review-gate (D017), judged by ear.

### 6.4 Law mapping

- **A003** the family tables (soprano menu, bass menu, weight→gesture, mode/texture
  gates) are data (`data/cadences/`), not code branches.
- **A005** the family is a seeded draw in the planner, replayed in the executor; two
  renders of one seed are byte-identical (the Picardy draw and the octave/tenth draw
  are planner decisions recorded on the spec, not render-time RNG).
- **D004** soprano clausula (approach) is a separate axis from the bass/function
  (formula); a soprano close composes with any legal bass close.
- **D005** the family is computed from position + mode + texture + metre, not a
  predefined per-piece variant.
- **D011** voice-agnostic, honest 2-voice: no soprano/bass branch in the generator
  beyond role; the "third" is a soprano landing, never an added voice.
- **D016** two knobs, not many: `final_family` (which region of the final family a
  genre prefers, e.g. a dance leans `light`+octave, a prelude leans `grand`) and the
  existing `continuous_flow`. No per-weight nudge knobs.
- **D017** interior lightness as gesture (§6.3).
- **L026** notation: sharp internal default, enharmonic engraved; no roman numerals
  (this doc uses scale-degree/clausula language throughout, as the reference itself
  recommends as the generative primitive).

---

## 7. Implementation plan (from scratch)

### 7.1 Data — the clausula grammar

Replace `data/cadences/policy.yaml` + `templates.yaml` with a grammar keyed on the
three axes of §6.1:

- `data/cadences/final_family.yaml` — the final family: soprano-clausula menu (the
  §4.6 shapes as degree/duration lines, per metre), keyed by close kind
  (`perfect_neighbour`, `perfect_descent`, `imperfect_3`, `imperfect_5`), each with a
  `requires_major`/`minor_spelling` gate; the third-quality draw for minor
  (`picardy_weight`); the texture voicing rule (octave vs tenth draw).
- `data/cadences/bass_clausulae.yaml` — the bass menu (`4‑5‑1`, `2‑5‑1`, `1‑5‑1`,
  `1‑3‑5‑1`) per metre, tagged self-prepared where they open on the pre-dominant.
- `data/cadences/weight.yaml` — `weight → gesture` (bars, suspension, trill, landing)
  and the position→weight map (final ⇒ `full`/`grand`; interior ⇒ `comma`/`light`).
  The interior rows **omit** `full`/`grand`, mechanically enforcing §6.3.

All lines stay in `VALID_DURATIONS` (L006) and every YAML is validated on load
(defensive: an interior row offering `full` is a load-time assertion, not a silent
pass).

### 7.2 Modules — build / replace / delete

| Current module | Fate |
|---|---|
| `src/cadence/cadence_policy*.py` (policy, load, model, select) | **Replace** with `cadence_grammar.py` (load + validate the §7.1 data) + `cadence_select.py` (draw the family: function, soprano close, bass close, weight, mode/texture gates). Pure, seeded by the planner (A005). |
| `src/cadence/cadence_renderer.py` + `cadence_render_pipeline.py` + `cadence_voice_geometry.py` + `cadence_template.py` | **Keep the geometry, extend the raise.** The L025-explicit octave→MIDI path stays; add the **degree-3 raise** for the minor Picardy final (§7.4) alongside the existing degree-7 leading-tone raise — in the pre-grid rule only; on the grid path the grid's `picardy_third` slot spells it (#0387). |
| `src/planner/cadence_planner.py` (+ `_octaves`, `_placement`) | **Keep placement** (budget, demotion, overlap, `is_final` grounding). **Replace** the type/tell/realise selection call with the §7.1 family draw. Delete the `assert specs[-1].cadence_type == "PAC"` and replace with `assert final ∈ genre's legal final-family set` (authentic — perfect/imperfect/Picardy — or, for an *attacca* genre, half/Phrygian; §6.2/§7.8). |
| `src/planner/harmonic_planner_cadence.py`, `cadence_planner_octaves.py` | Keep (grounding + grid seam) with the family's octave/tenth voicing feeding `_octaves_for`. |
| `src/driver_cadence_reseat.py` | Audit against the new spec; keep if the reseat contract is unchanged. |
| `common/constants_cadence.py`, `domain_cadence.py` | Update: `CADENCE_STRENGTH_*` (1–5) → the `weight` ordinal; `CadenceSpec` gains `soprano_close`, `third_quality`, `voicing` fields; drop `CADENCE_TEMPLATE_FOR_TYPE` (replaced by the family draw). |

The `CadenceSpec` stays the planner→renderer contract; the renderer still stamps a
fully-specified spec (no new RNG at render time).

### 7.3 Final-family selection algorithm (planner, seeded)

```
final = draw_final(genre, mode, texture, metre, variant):
    function  = draw {authentic | half | phrygian} from genre's final-family weights
                (most genres: authentic only; an attacca genre offers half/phrygian;
                 phrygian gated to minor)   (§6.2, operator ruling: full family in scope)

    if function is half | phrygian:           # ends OPEN on the dominant
        → stamp half_cadence / phrygian_cadence (no third/voicing/suspension draw)

    else authentic:
        close   = draw soprano close from final_family menu, gated by mode
                  (perfect_neighbour | perfect_descent | imperfect_3 | imperfect_5),
                  weighted ~ {perfect 92%, imperfect_3 6.5%, imperfect_5 1.6%}  (§4.3)
        third   = if mode minor: draw {major(Picardy) | minor} by picardy_weight (§4.4)
                  else: major
        voicing = if texture 2-voice: draw {octave | tenth} ~ {60,30(+10 minor tenth)} (§4.5)
                  else: triadic
        bass    = draw bass clausula (§4.6), self-prepared for weight full/grand
        weight  = grand | full   (genre final_family knob biases which)
        → CadenceSpec(function, close, third, voicing, bass, weight, landing=downbeat-full-bar)
```

All draws are seeded (A005) and recorded on the spec; the renderer is a pure function of the
spec. The interiors draw off `cadence_rng`; the FINAL draws off its own stream
(`SEED_CADENCE_FINAL_SALT`, `planner/cadence_final_draw.py`, #0346), so it is the same final
whatever the interiors and the body length.

### 7.4 The minor Picardy final (the one genuinely new renderer capability)

In `cadence_voice_geometry._cadential_raise` (today: raise degree 7 → 1), add a rule:
**at a final authentic cadence in a minor key whose spec carries
`third_quality == major`, raise the tonic third (degree 3) one semitone** in the
voice that sounds it — the soprano when the close is a tenth/`imperfect_3`, or (for a
triadic non-2-voice final) the inner third. Prediction (§3): degree 3 raised over a
root-position tonic is a major third/tenth — a consonance; no voice-leading fault,
no crossing. It is spelled enharmonically as a raised degree (♯) per L026 (engraved),
sharp internally. Falsifier (§7.8): a minor final with `third_quality == major` whose
rendered third is minor is a test failure.

**Where the raise lives (#0387).** One raise per render path (L017). On the driver path
the harmonic grid is the only spelling authority: `harmonic_planner_cadence` gives the
resolution bar `picardy_third` protos, `harmonic_planner_resolve` builds a MAJOR tonic
slot, and `spell_lines` spells the third raised — the renderer adds nothing. Without a
grid (the entry-seam gate's context render, isolated stamps) the rule above lives in
`_cadential_raise`, as designed here. The original build applied a separate post-spelling
raise on BOTH paths, so the driver path sounded the third a semitone too high — a fourth
above the bass, on about 21% of minor template finals (the `final_neighbour` and
`final_ninth` tenths, measured from the pure draw over seeds 1000-1999). A rendered third
that is a fourth is therefore a falsifier too; `_assert_drawn_third` enforces both.

### 7.5 The 2-voice octave/tenth final voicing

`_octaves_for` (the final grounding) already floors the bass low under the soprano
apex. Extend it to honour `spec.voicing`: for `octave`, place the soprano on degree 1
an octave (or two) above the grounded bass 1; for `tenth`, place the soprano on
degree 3 a tenth above the bass 1. No third voice. This is register placement only
(deterministic), not a new render path.

### 7.6 Interior light-close / elision

- Wire the **`comma`** template (already in `templates.yaml`) as the *only* interior
  authentic realisation, at weight `comma`/`light`. Remove `cadenza_doppia`/
  `cadenza_composta` from every interior menu (they remain final-only, weight `full`).
- Add an **elision** option: at an interior modulation mark, the surface's running
  figure strikes the arrival degree on the downbeat and continues (no held tonic, no
  breath) — realised by *not* stamping a cadence and letting the key change inside the
  episode (the existing passing-modulation path, `plan_cadences` demotion), chosen
  when the genre's `final_family`/flow knob prefers elision. This is the corpus-honest
  "barely audible" of D017. [Cross-link, 2026-09-23: the elided arrival's harmonic confirmation
  is the seam pivot on the outgoing bar (`interior_cadence_confirmation.md` §4). Its grade (`light`
  = V/incoming on the last half, `approach` = V of the incoming dominant then V/incoming, `dwell` =
  V/incoming held across the bar) is drawn per seam by fingerprints W3
  (`docs/Tier4_Specs/fingerprints_w3_seams.md`), still with no stamp and no halt.]

### 7.7 Migration

1. Land the new `data/cadences/*.yaml` + `cadence_grammar.py`/`cadence_select.py`
   behind the same `plan_cadences` entry point (interface frozen, E002): `plan_cadences`
   returns `list[CadenceSpec]` exactly as now; only the spec's fields grow.
2. Extend the renderer (`_cadential_raise` degree-3 raise; `_octaves_for` voicing).
3. Flip `plan_cadences` selection from `build_cadence_spec` (policy) to the family
   draw; replace the final assert (§7.2).
4. Delete the dead policy modules and `CADENCE_TEMPLATE_FOR_TYPE` once no importer
   references them (A007, no dead code).
5. Per-genre `final_family` defaults in `data/genres/*.yaml` (a dance leans light +
   octave; a prelude/ritornello leans grand). Absent value ⇒ a safe default so every
   existing genre keeps composing.

### 7.8 Tests — falsifiable checkers (E007/E008)

Every new rule ships with a fixture it must reject (memory: validators must be
falsifiable). Concretely:

- **Interior weight cap (D017 falsifier):** a fixture placing an interior cadence at
  weight `full` must be REJECTED by `validate_cadence_invariants`.
- **Picardy renderer:** a minor final with `third_quality == major` whose rendered
  final third is minor — or a fourth, a doubled raise (#0387) — must FAIL; a fixture
  asserts the third is major on the grid path and the pre-grid path alike.
- **2-voice voicing:** a 2-voice `octave` final that renders a third, or a `tenth`
  final that renders an octave, must FAIL.
- **Final is a genre-legal family member:** a plan whose last cadence is outside the
  genre's declared final-family set must FAIL. A `deceptive` final always fails;
  `half`/`phrygian` fail unless the genre declares an *attacca* final; `phrygian` in
  a major key fails (§6.2).
- **Soprano-close coverage:** the loader must reject a `final_family` with no
  `perfect_neighbour` option (the commonest close, §4.6) — guards against silently
  dropping `1‑7‑1` again.
- **Determinism (A005):** two renders of one seed are byte-identical (kept from the
  existing golden-free determinism check).
- **Regression:** the minuet end-to-end (medial light, final authentic, fault-clean),
  the invention (continuous, one final), and a minor piece (Picardy final) each render
  clean. Run once at the end (memory: test-only-at-the-end), plus the Bob→Chaz
  audition on a minor piece and a binary dance.

### 7.9 Doc reconciliation (doc-drift is a defect)

In the same commit as the code:

- This file becomes the design of record; update the four references that point at
  the non-existent `cadence_notes.md` (`cadences.md:12`, `cadence_planner.md:19`,
  `cadence_renderer.md:42`, `policy.yaml`/`constants_cadence.py` headers) to point
  here.
- Update `cadences.md` §8/§9 (the target grid and gap analysis) to record the new
  reachable set: the final family (Picardy, octave/tenth, imperfect final, the
  neighbour clausula), the interior comma/elision, and the deletion of the
  interior doppia.
- Rewrite `cadence_planner.md` and `cadence_renderer.md` to the new contract (the
  family draw; the degree-3 raise; the voicing field).

---

## 8. Risks, open questions, escalations (D014)

- **Picardy weighting by sub-repertoire.** 55 % (thirded-minor) is a corpus-wide
  average; suites and inner movements differ. The `picardy_weight` is a genre-level
  value tuned by ear (E001 heuristic inside a fixed interface), escalation: a
  per-genre audition, not a fixed constant. *Resolution path: genre YAML +
  operator ear.*
- **Imperfect finals (soprano on 3/5).** In scope (operator ruling 2026‑07‑19).
  Real at ~8 % but perceptually weaker; a standalone piece ending imperfect may sound
  unfinished. Offered as a *low-weight* per-genre draw, audition-tuned. *Resolution
  path: A/B audition per genre; a genre may set its imperfect weight to zero.*
- **Plagal coda.** Deferred as a form-length option (§6.2), not built. *Escalation:
  a future genre-length item with its own audition (this section + `cadences.md`
  §9).* Not a silent "known limitation" — it is a named, referenced deferral (D014).
- **Monophonic finals.** Serenda composes ≥2 voices, so it never *emits* a
  monophonic final; the ~7 % corpus category informs analysis only and needs no
  generator support. Recorded here so the gap is explicit, not silent.
  [Update, 2026-12-07: since 2026-09-18 the `solo_line` Form composes one-voice pieces
  (`voice_count: 1` in `data/genres/cello_prelude.yaml`, `violin_prelude.yaml` and
  `chaconne.yaml`), so Serenda now emits monophonic finals. That Form states its own final
  music and requests no cadence from this engine (`src/composition_model/solo_line.py`); the
  family draw here still serves the ≥2-voice genres.]
- **Half/Phrygian finals** are in scope (operator ruling 2026‑07‑19) as first-class
  family members for genres that model an *attacca* movement-end; covered by the
  existing `half_cadence`/`phrygian_cadence` templates, mode-gated (Phrygian
  minor-only). *Open question:* which genres declare a non-authentic final — a
  per-genre, ear-gated choice; until a genre declares one, its final stays authentic.
  A half/Phrygian final leaves the piece harmonically open, which only reads as
  intentional where the genre signals continuation — the genre declaration is the
  guard against an accidentally-unfinished close.

---

## 11. The RUNNING final is a retrieved Bach gesture (operator ruling 2026-08-21)

The family engine of §7 stamps a hand-written homophonic clausula (`cadenza_finale`,
`cadenza_piana`, `cadenza_grande`) and picks *which* by a salted seed (`cadence_rng`,
`variant % N`) with no reference to the piece. On a **running** invention this failed
twice, both audited by the operator: the close has **little correspondence** to the
music (seed-picked, not piece-determined), and the slow half-note clausula **ruptures
the perpetual-16th texture** — 32 bars of running counterpoint then three bars of
homophonic descent. Corpus: 14/15 two-voice inventions end on a bare octave with the
16ths running to the last bar (median note value unchanged into the penultimate bar).

**The decision.** For a running final the writer draws a **real Bach final** from a
corpus vocabulary, filtered to the ones appropriate for the piece's last bars and
seed-picked among the survivors — seed demoted to a tiebreak over an already-fitting
set. This keeps the engine separate; the **planner** tells it what is acceptable.

- **Vocabulary** — `data/cadences/bach_finals.json`, built once by
  `tools/research/extract_bach_finals.py` from `canonical.db`'s `is_final` cadences (checked in
  so compose never reads the gitignored corpus DB). Each entry is the **outer-voice
  framework** (lowest + highest sounding line) of the movement's last two bars, kept as
  absolute MIDI beside the source tonic, with `mode`, `metre`, `subdivision`,
  `distinctness`, `hi_range`, and the final outer pitch classes. Beside it,
  `data/cadences/bach_finals_rebarred.json` (his ruling (a1), 2026-10-02): every 3/8, 6/8
  and 12/8 close cut again as two bars of each sibling compound metre (`tools/research/extract_bach_finals_rebarred.py`), read by a
  draw only where its walk over the natives admits fewer than two seatable finals (the natives
  cannot vary the close), never displacing a native that does (`data/cadences/_readme.md`).
- **Where those two bars are cut (2026-09-21, #0425/#0525).** ON THE BARLINE, off the
  movement's own bar grid (`analysis.io.canonical_grid`). The cut used to run back from the
  last sounding note's END, a barline only where the music stops on one -- 584 of the 1102
  candidate movements opened off one, so Bach's downbeat sounded off ours at the window's phase. A
  movement whose window no single bar length governs (the metre changes inside it) is refused
  BY NAME, and the `metre` an entry carries is the WINDOW's, not the movement's head
  signature.
- **Appropriateness** (`cadence_retrieval.draw_retrieved_final`): mode == , metre == ,
  the SURFACE kept (`cadence/finals_surface.py`), rooted **and** octave-closed (both outer
  voices land on the tonic), distinct (a real two-line clausula), and soprano-ambit-bounded
  (drops thick-texture reductions whose HI line plunges onto inner voices). **No fallback
  (L030):** an unsatisfiable request throws.
- **The surface (revised 2026-09-17).** Until then the filter admitted a final whose close
  window's MEDIAN note was at most 1.5× the piece's surface. That measured the held arrival,
  not the motion: of the 209 finals closing a 16th body, 135 sat above the ceiling (86 with an
  8th median) -- Bach's ordinary broadened close -- including all nine minor 2/4 finals, so a
  minor 2/4 prelude threw at its final. The filter now asks two corpus questions in
  `common.currency` classes: the source movement's BODY runs in the piece's currency (a chorale's
  8th body or a toccata's 32nds is out; mined as `body_currency`), and the lines the piece will
  STAMP run at least that fast (judged in the walk on the drawn lines: a chorale prelude's 16ths
  can sit in the inner voices a two-voice reduction drops). The arrival may broaden as Bach's do.
- **The authentic frame (operator ruling 2026-09-29, the imitative Form).** A two-voice piece
  stamps the LANDING FRAME, the two voices sounding the top and bottom of the final sonority, and
  the vocabulary's premise is that this pair IS the clausula. It is not where the cadence lived in
  the voices the reduction drops. Duetto D/37 and A/1005 drew BWV 604 (Orgelbuechlein, *Gelobet
  seist du*): the chorale tune's tonic held seven beats over a pedal climbing vi-vii-I, its plagal
  close gone with the alto and tenor, which blind Bob named the piece's worst fault ("no
  root-position V-I ... the tonic bass arrives on beat 2 by B-C#-D"). The organ tonic pedals
  (BWV 531, 535, 536, 541) reduce to one held bass under a soprano scale. Corpus: of Bach's 19
  two-voice inventions and duetti (BWV 772-786, 802-805), 18 step the bass from the dominant root
  to the tonic (BWV 777 arpeggiates the tonic through its last bar), all on a main beat, 14 on the
  downbeat. So a Form whose two-voice close must be that (`CompositionModel.final_frame_authentic`,
  carried as `FinalCadenceRequest.authentic_frame`) walks past a frame whose bass never makes the
  step inside its closing tonic-triad run (`cadence/finals_clausula.states_authentic_bass`) --
  a draw-time skip like LANDING, so the seed->final map stays stable and only a would-be non-cadence
  is redirected. It refuses 30 of the 179 two-line finals; at the imitative request (4/4, 16th) the
  pools fall from 28 to 22 (major) and 7 to 6 (minor), every survivor a root-position V-I read note
  by note. **Scope, ruled:** the invention and the duetto. The preludes (a prelude may close over a
  pedal) and the canons (closed) state `False`; the actuator-voices row never asks, since it keeps
  Bach's inner voices.
  **And the pair sounds the leading tone** (`finals_clausula.states_leading_tone`, 2026-10-06): BWV 1002's
  frame stepped 5-1 under a bare-fifth dominant and closed the Scarborough partite "modal" (blind Bob). All
  19 of Bach's two-voice inventions and duetti sound it in their last two bars. At the imitative request
  (4/4, 16th) all 22 and 6 survivors already sound it, so no invention or duetto in 4/4 moves.
  **And the pair arrives together** (`finals_clausula.arrives_together`, same day): the bass is on the tonic
  when the top's last note strikes. BWV 839's bass rests on Bach's final downbeat, and the frame held its
  dominant over it. Of every authentic frame drawable in any metre and surface, this refuses 839 alone.

  **Measured, and the cost the operator accepted ("land as is", 2026-09-29).** Seeds 1000-1039 on
  the same checkout: 16 of 40 duetti and 12 of 33 inventions move, each only in its last two to
  four bars (the close and, through the free tail's walk into the next statement (#0435), the
  preparation's last bar); errors unchanged, warnings down one or two in eleven pieces. Blind Bob
  (D/37, A/1005, A/1017) calls every new close a sound root-position V-I and names no fault in the
  moved bars of D/37 or A/1017. The walk hands a refused final's seeds to the next one in walk
  order, so BWV 1066 (an overture's close) now closes 12 of 40 of each genre, against 3 before --
  and its two lines move in the dotted overture snap, which `keeps_running` admits because any
  16th counts. Bob named that once (A/1005 bar 48, "appears nowhere else in the piece", medium-low
  confidence that it limps) and passed the same bar once (D/37 bar 46, "a correct clausula"). Not
  built, and recorded so it is not re-derived: refusing a dotted-lockstep frame (1066, 212) for the
  same Form, or re-indexing the walk over the survivors so refused seeds spread.

  **Found 2026-09-29, not built (the duetto D/37 lane's minor-key screen): minor closes carry an E010 ERROR.**
  Duetti and inventions 1000-1019 in D minor, composed on master `0eeb8d980`: 14 of the 35 that compose carry one
  `unwarranted_chromatic` error, every one in the bar before the final at beat 2.75 -- the retrieved final's bass
  passing C#3 through the half-bar the grid plans as iv (PD) (duetto Dm/1007 bar 46: G2 E3 D3 C#3 E3 A2 C#3 F2).
  It is older than the authentic frame: the tree before it (`963bc5c93`) gives the same error on the same bars
  (duetto Dm/1005 and 1007, invention Dm/1005). The root is a scope gap, not the frame: a verbatim retrieved final is
  scoped out of the two planned-CHORD checks (`driver_pipeline`: `retrieved_spans` reach `check_chord_stated` and
  `check_rooted_arrivals`), because the grid under a transplant is the planner's approximation and not the harmony
  sounded -- but not out of `_check_chromatic_warrant`, which reads the same planned slots' raises. In major the
  passing leading tone is diatonic and the gap is silent. The cure is a decision about the E010 gate, so it is left
  to this close's owner: scope the warrant check to the same spans (the transplant's chromaticism is Bach's), or plan
  the close's slots from the retrieved notes.
- **The chromatic warrant of a retrieved gesture (2026-09-29, lane dminor-close).** A screen of D-minor
  duetti and inventions (seeds 1000-1019, the day the authentic frame landed) found 14 of 35 pieces carrying
  an `unwarranted_chromatic` ERROR in the bar before the final, every one the same tone: BWV 945's
  (E minor, the landing frame) bass C#3 at beat 2.75, the leading tone of the V6 Bach sounds on beat 2, which
  the grid's half-bar annotation (`harmonic_planner_cadence._RETRIEVED_HALVES`: iv | V, V | i) files under
  iv. The notes are Bach's, transposed correctly (-2, E minor to D minor); the annotation is not his harmony
  (iv | V6 | i6 | V4-3 | i in his four voices). #0406 named this root and closed with no live seat left;
  the authentic frame redirected D minor's walk onto BWV 945 and re-found it. It is not D minor's alone:
  on master `1f2bd51e9` the same seeds carry it in 14 of the composed duetti and inventions of EVERY minor
  key screened (Dm 14/35, Am 14/35, Em 14/34, Gm 14/35: seeds 1005-1008, 1011, 1013, 1019, all BWV 945 at
  beat 2.75 of the iv half), 56 errors in all, and in none of C major's 38.

  *Measured against Bach* (every drawable final, stamped in its own key against the annotation, through the
  checker's own warrant): the two-voice vocabulary refuses **4 of 178** finals -- BWV 945, 995 (V6/5 on the
  downbeat) and 877 (vii°7) an early dominant's leading tone, BWV 918 a melodic 6th in a descent, BWV 877
  again a leading tone rising to the final tonic -- every refused tone Bach's own. The draw already certifies
  a two-voice final by a KEY CONTRACT in its source key (a tone of the key's own scale forms, or a semitone
  resolution in its line), and that contract admits all four; so the draw and the deployment gate were two
  authorities on the same notes, disagreeing (L017). **Decision:** one statement of the contract
  (`theory.grid_harmony_warrant.key_contract_licit`), read by the draw (`_no_unwarranted_chromatic`,
  byte-identical) and by the checker, which ALSO admits a tone keeping it inside a retrieved span -- L010's
  retrieved-gesture clause (laws.md). Additive (every grid and figural warrant still applies, so nothing is
  newly refused) and falsifiable: 0 of 178 refused, while the same finals stamped in the wrong mode are still
  refused in 104 of 178 (`tools/research/probe_retrieved_chromatic.py`, every composable metre). Checker-only: no note
  moves (the final gate runs after the surface is composed; nothing upstream reads `retrieved_spans`). The
  screen, before and after in one checkout (a `git archive` baseline): 177 pieces, every `.note` and `.mid`
  byte-identical, `unwarranted_chromatic` 56 -> 0, error-clean 116 -> 170; the 7 errors left are
  other kinds, identical on both sides (two `span_boundary` -- duetto Am/Gm 1013's one-bar subject holds its
  last note over the answer's barline; two `literal_repeat` in Am 1014's episodes; three `range` -- duetto
  C/1018, Dm/1009, Gm/1009, the Dm one an exchange panel seated an octave over its planned band).

  *Not built, and why (the annotation half).* The slots over a retrieved final still do not state the
  gesture's harmony, and two things read them wrongly still: the annotated score's numerals over the close,
  and the N-voice closes' Picardy third. Measured with the clause in place, the three- and four-voice
  vocabularies are still refused in **11 of 87** and **8 of 39** finals: 16 of those tones are a PICARDY third
  (the major third at a minor final's resolution, which `finals_clausula.tonic_triad_pcs` admits for the
  actuator-voices draw) that the retrieved resolution slot never declares -- `_retrieved_protos` passes no
  `picardy_third`, where the template path takes it from `third_quality` (#0387) -- and three (BWV 789, 596
  twice) open the gesture on a chromatic whose semitone neighbour is the body's last note. The Picardy cure is
  the resolution slot reading the gesture's own final sonority; it changes only N-voice pieces, whose lane owns
  them, and whether any live N-voice piece draws one is unmeasured. A TRUE annotation (the gesture's harmony per
  beat, read off the stored verticals) is a larger design: the canon's reader
  (`harmony_infer.implied_root`) is diatonic-only and reads BWV 945's V6 as ii°, `resolve_protos` never declares
  a vii°'s leading tone, BWV 918's raised 6th needs the melodic ii, and the body's last slot draws its quality
  against the first cadence slot (Q3's forward veto), so re-timing the annotation can move body notes -- an
  ear-gated change, not a checker one.
- **Prevention.** The walk is a generator the draw and `cadence/final_coverage.final_drawable`
  share; the brief resolver offers a piece only the metres whose final can be drawn for its mode,
  surface and voice count (`brief_resolver.md` Step 3b), and
  `tests/close_coverage_guarantee_test.py` holds every shipped genre, affect and mode to it.
- **Selection** — the planner (`cadence_planner._retrieved_final_spec`, gated by
  `base.plan_spine` on `rhythmic_archetype == running`) attaches the drawn gesture to a
  `CadenceSpec.retrieved`; `weight`/`octaves`/`template` are unused on that path.
- **Render** — `cadence_gesture_render.render_retrieved`: transpose by a pitch-class
  delta and octave-seat the whole gesture as one, Bach's own spacing and internal
  chromaticism preserved; the resolving note of each voice is held to the barline.
  `render_cadence` branches to it when `spec.retrieved` is set, before any template
  machinery; the #0150 reseat skips it (it self-grounds). **The seat is no longer the
  compass floor's**: it aims the frame's gather target (register_authority.md S4.5) and,
  since #0417, is taken inside a window FLOORED at `CadenceSpec.body_floor` — the register
  the body itself held — so the close cannot speak from under a floor the piece never broke.

  That floor is ONE SIDE of a two-sided fact and the other side is unbuilt (#0417, 2026-09-21):
  the gesture moves as one rigid body by whole octaves, so constraining it by the bass alone can
  push the treble out of the body's register. Measured over 36 finals in five live genres, the
  upper voice rises an octave or more into the close in **9 (25%)** against Bach's **2 of 77
  (2.6%)**, worst +25 where his maximum is +19; and in prelude C/1000 the bass floor left exactly
  one legal seat, whose octave lift took the treble seam from +13 to +25.

Non-running genres are untouched: with `running_subdivision=None` the stamped family of
§7 is unchanged. **Open:** whether to extend retrieval past the running archetype, and
whether to bound the seam voice-leading beyond octave-seating (ear-gated, operator). The
CORPUS half of that second question is now answered and is a falsifiable bound, not a taste
call (`probe_close_floor.py --voice upper`, n=77): the upper voice's `over_ceiling` is median
**-5**, **max +4**, above the body's ceiling at all in **1 of 77**, and its seam into the close
is a median **0** with a range of **-10 … +19** and **no octave drop whatever**.

---

## 9. Sources

- **Corpus:** `bach.db` (1883 Bach-family keyboard pieces), read via
  `analysis/io/corpus_reader.py`; canonical keys `docs/Tier6_Reference/bach_catalogue.yaml`
  + `bach_catalogue/bach_catalogue_joined.csv` (Wikipedia BWV catalogue, CC‑BY‑SA);
  key inference `common/keysignature.py` (Krumhansl‑Schmuckler).
- **Verification:** workflow `verify-cadence-tails` (ten independent readers, 125
  stratified tails), transcript under this session's `subagents/workflows/`.
- **Theory:** `docs/Tier6_Reference/cadences.md` (the researched superset: Caplin,
  Gjerdingen, Sanguinetti, Riepel; clausula substrate); the reference's own §sources.
- **Law:** `docs/Tier1_Normative/laws.md` D017 (interior cadences), D004, D005,
  D011, D016, A003, A005, E007/E008, L026.
- **Current engine:** `src/cadence/`, `src/planner/cadence_planner*.py`,
  `data/cadences/policy.yaml` + `templates.yaml`, specs
  `docs/Tier4_Specs/cadence_planner.md` + `cadence_renderer.md`, finding `#0071`.
```
