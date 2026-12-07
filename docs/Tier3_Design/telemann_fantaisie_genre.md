# Genre `fantaisie` — three distinct Telemann keyboard fantaisies (design)

*Opened 2026-07-10. Parent analysis:
[telemann_fantaisie_grammar.md](telemann_fantaisie_grammar.md) (verified; source analysis dossier retired in the canonical.db rebuild (#0269)). Taxonomy parents:
[genre_taxonomy.md](genre_taxonomy.md),
`composition_model_registry.md` (pruned at `6d27e2b8`; the live registry is
[src/composition_model/_readme.md](../../src/composition_model/_readme.md)).*

> **CULLED (status noted 2026-09-15).** No fantaisie genre ships: the four `fantaisie_*` presets
> (`fantaisie_canon`, `fantaisie_cantabile`, `fantaisie_dacapo`, `fantaisie_moto`) were deleted in the
> M010 roster cull (`ca21c0b0`, 2026-08-06), and the `fantaisie` occasion left `legality.yaml` on
> 2026-09-15 (#0375; its former row is quoted in that file's header). The `figuration` Form and the
> `scalar` and `bariolage` idioms this design builds on are retired too
> (`src/common/constants_taxonomy.py`). Kept as design history.

**Verdict first: the three distinct fantaisies are three archetypes from the TWV 33
opening taxonomy, each realised on a DIFFERENT existing composition_model — so they
are audibly unmistakable AND the code is almost entirely reuse.** No new Form, no new
render family in the baseline: three genre YAMLs plus one new `fantaisie` occasion row
in the legality matrix. The three archetypes chosen are the ones **maximally
orthogonal** to each other (grammar §2): the running-figuration family contributes ONE
representative (single-carrier) because its siblings — carrier-swap and pedal-point —
would narrow, not widen, the three-way contrast.

| genre | archetype (grammar §2) | model | idiom | home | metre | tempo | exemplars |
|---|---|---|---|---|---|---|---|
| **`fantaisie_moto`** | B — single-carrier RH toccata | `figuration` | `bariolage` | F major | 4/4 | 108 | 5, 35, 12 |
| **`fantaisie_cantabile`** | E — ornamented galant cantabile | `periodic` | `chordal` | C minor | 4/4 | 98 | 13 |
| **`fantaisie_canon`** | D — contrapuntal / canonic onset | `imitative` | `dialogue` | D minor | 4/4 | 88 | 26 |

**All three set `continuous_flow: true` (law D017 — the fantaisie is a continuous
genre): zero interior cadences, the piece modulating through passing modulations and
closing only with the final PAC.** (The periodic cantabile keeps its single idiomatic
binary-medial cadence — D017's "where idiomatic" — as the periodic model owns its own
spine; the moto and canon route through the shared `plan_spine`/`plan_cadences` path,
which the knob switches to final-only.) The canon's metre moved 3/4 → 4/4 (the
imitative subject generator has kopfmotiv rhythm templates only for 4/4; §3 risk).

An ear-only judge cannot confuse them: a right-hand étude that spins nonstop over a
self-effacing bass; a slow aria that *sings* a tune over a chordal pulse; and an
invention where the two hands chase a subject in canon. All keys, modes and tempi are
lifted from actual members (adversarially corrected — see below); all three keys sit
**close to C** (F/C/D), the least-tempered region of the C-centred Werckmeister III /
A415 audition ([[audition-listening-condition]]).

## 1. What the goal requires that this design does not address

(CLAUDE.md, Designing.)

- ~~The three genres model the OPENING / A-section only~~ — **now addressed by a fourth
  genre, `fantaisie_dacapo`** (the whole-piece form, grammar §9). The first three
  (`moto`/`cantabile`/`canon`) each realise a single authentic *section*; `fantaisie_
  dacapo` realises the **da-capo ternary (ABA′)** whole-piece form — the dominant TWV 33
  architecture (grammar §9.1): a bariolage toccata **A**, a contrasting middle **B**, the
  bariolage texture **returning home for A′**, one final cadence. Built on the `sectional`
  model + a new **`da_capo`** genre knob: the sectional model hand-builds a
  home→excursion→home key journey at ~0.4/0.6 (`_DACAPO_A_FRACTION`), so two toccata
  frames (~40% each) flank a shorter middle (~20%) and the running family recurs in
  section 3 (a recomposed reprise). `continuous_flow` keeps it to one final cadence;
  sections are cut by **texture-cliffs** (bariolage→chordal→bariolage), not cadences
  (grammar §9). **Caveat**: the authentic Telemann middle usually *accelerates* (32nd→64th
  display); the engine's currency is fixed at 1/8, so B contrasts by **texture** (a chordal
  block in the dominant) not literal speed — the fast-slow-fast group's chordal-middle
  variant, itself authentic (5/25 pieces). A true medial-seam cadence + an accelerating
  middle remain the next refinements.
- **The galant cantabile's defining accompaniment** — a *repeated-quarter-note block-
  chord* pulse under the tune (grammar §4, evidence No.13) — is not emitted by any
  existing render family: `periodic`'s bass is a strong-beat *light* line, not restruck
  chords. The baseline uses that light bass (a valid melody+accompaniment); the block-
  chord pulse is a scoped ~50-SLOC enhancement deferred to a finding (§6), to be built
  only if the audition asks for it — per the audition-gated discipline
  ([[dont-merge-ear-gated-texture-changes]]).
- **The carrier-swap relay and migrating-axis bariolage** (Telemann's strongest dialect
  fingerprints, grammar §4/§8) are NOT among the three picks: they are the running-
  figuration siblings deliberately dropped to keep the trio orthogonal, and neither is
  emitted by an existing family. They are the natural v2 (a `bariolage`/`dialogue`
  figure family) once the three-model baseline is auditioned.

## 2. Adversarial corrections folded in (grammar annex verds)

- **`fantaisie_moto`** — the single-carrier group is **not key-homogeneous** (No.35/12
  = Eb, No.3 = B major) and its metre is **majority 4/4** (only No.3 is 2/4). "Nonstop
  32nds" was overstated: the true surface is **continuous single-carrier running
  figuration on a 16th grid with occasional 32nd flourishes, and the RH itself
  breathes** (it carries quarters). Chosen home **F major / 4/4** from member No.5 (a
  4/4 single-carrier moto), a bright key close to C. The engine's fixed
  `FIGURATION_FIGURE_NOTE_VALUE = 1/8` means the moto is the continuous figure taken at
  tempo, not a 1/32 lift ([[fantasia-1-16-grid-ruling]]).
- **`fantaisie_cantabile`** — **CONFIRMED** verbatim: C minor (the header's "E minor" is
  the noisy inference — the offset-0 triad is C–Eb–G), 4/4, tempo 98, a descending
  ♭3–2–1–7 tune over repeated-quarter chords, ornament rationed to a measured trill.
- **`fantaisie_canon`** — the canon is carried by **No.26** (a strict two-octave canon
  at lag one bar, D minor, verified note-for-note: RH `D5 E5 F5 C#5 D5` answered two
  octaves down by the LH one bar later). Exemplar No.4 was a weak/mixed fit (12/8, E
  minor, only a 3-note fragment) and is **dropped**. Home **D minor** (No.26); metre
  **4/4** (the imitative subject generator has kopfmotiv rhythm templates only for 4/4).

## 2b. As-built deltas (2026-07-10, from operator audition)

The plan in §3–§7 below is the original design; the audition changed three things:

1. **The moto is not `scalar` — it is a new `bariolage` idiom/family.** The operator
   found the pure-`scalar` moto "a bit boring, just repeated scales": `scalar` cycles
   ONE fixed contour every bar, and it must stay a pure stepwise run (an
   `idiom_fingerprint` checker requires ≥0.55 diatonic steps — shared with `fantasia`).
   So the varied surface lives in a **new figure family `figuration_bariolage.py`** on a
   **new idiom `bariolage`** (VALID_IDIOMS + IDIOM_FIGURE_FAMILY + VALID_FIGURE_FAMILIES
   + legality). It rotates a 6-figure repertoire per bar (passaggi arches, a broken-triad
   spin, a low turning run, and two BARIOLAGE figures — a reiterated chord-tone axis
   against the moving line, the "2.5 voices" the operator asked for). Consonant + parallel-
   clean by construction (two import-time asserts: strong beats are chord tones; no figure
   ends on a root/5th, so bar-lines never sound a parallel perfect). This closes deferred
   finding §6.2.
2. **All three set `continuous_flow: true` (law D017).** The operator ruled interior
   cadences un-idiomatic for the fantaisie; the new genre knob (ResolvedBrief →
   base.plan_spine → plan_cadences `continuous=`) skips every interior candidate, leaving
   one final PAC. Moto and canon route through the shared spine and go fully continuous;
   the periodic cantabile keeps its one idiomatic binary-medial (D017 "where idiomatic").
3. **The melody-core cantabile** audition is `SERENDA_PERIODIC_MELODY_CORE=1` at
   **F minor, tempo 138** (operator: Cm/98 then Cm/126 were "too slow"; F minor by
   request). The genre still declares Cm/98 for the default gait surface.
4. **The canon uses a tonal (dominant) answer (`answer_interval: 5`, was 8) and a short
   length (`GENRE_BARS_RANGE["fantaisie_canon"] = (18, 22)`, ~19 bars, was the imitative
   30–40 default), at tempo 100** (round 2). *(Both code facts died 2026-08-06: the
   `fantaisie_canon` genre was culled in the 50-to-7 roster cut, and its `GENRE_BARS_RANGE`
   entry was deleted under M010 — #0285. The audition record stands as history; what it
   cites is no longer live.)* The octave answer (8, No.26's strict canon)
   jammed the two voices together — clashy in 2 parts (operator: "too many dissonances,
   bars 14–16"); the 30–40-bar default left 7–9-bar episodes that sequenced one cell into
   a rut ("bars 17–20 stuck in a rut"). Dominant spacing + ~20 bars cut it to **1 warning**
   with 1–5-bar episodes. The canon is thus a fughetta-spaced contrapuntal fantaisie, not
   a literal octave canon — the engine never realised strict canon anyway.

## 3. The vector layer (data, A003)

A new **occasion `fantaisie`** (French, group `free` — a rhetorical function like
prelude/toccata, no new occasion group), legal on the three Forms its archetypes need,
so the three presets share one title. It is **separate from the existing English
`fantasia` occasion** (sectional-only), which is left untouched — zero regression.

`data/taxonomy/legality.yaml`, `occasions:` gains:
```yaml
fantaisie: {group: free, default_form: figuration,
            legal_forms: [figuration, periodic, imitative], preset: fantaisie_moto}
```
Every `(form, idiom)` pair the presets use is **already legal**: `figuration`+`scalar`,
`periodic`+`chordal`, `imitative`+`dialogue` — no `forms:` edit. Three genre presets in
`data/genres/`:

- **`fantaisie_moto.yaml`** — `occasion: fantaisie, form: figuration, idiom: scalar`,
  F major, `metre [4,4]`, `tempo 108`, `scope: medium`, `development_journey_major: [V,
  vi, ii]` (the figuration/sectional tonic-framed tour), harpsichord profile,
  `humanisation_intensity 0.4`, `default_affect: Freude`.
- **`fantaisie_cantabile.yaml`** — `occasion: fantaisie, form: periodic, idiom:
  chordal`, C minor, `metre [4,4]`, `tempo 98`, `scope: medium`, harpsichord,
  `humanisation_intensity 0.5`, `default_affect: Sehnsucht`. Periodic carries no
  subject/journey knobs (its `plan_spine` builds the tonal motion itself).
- **`fantaisie_canon.yaml`** — `occasion: fantaisie, form: imitative, idiom: dialogue`,
  D minor, `metre [3,4]`, `tempo 88`, the full imitative knob set (modelled on
  `invention.yaml`): `subject_length_bars 2`, `inversion_distances [7]`, `stretto
  expected`, `opening_degree 1`, `codetta optional`, `answer_interval 8` (the octave
  answer = No.26's double-octave canon), `exordium standard_exposition`, `anacrusis
  1/8`, `archetype_bias [scalar, sequence, triadic]`, `development_journey_minor [III,
  v, iv]`, harpsichord, `humanisation_intensity 0.4`, `default_affect: Traurigkeit`.

**Metre risk (both surviving picks want authentic 2/4):** `data/cadences/templates.yaml`
ships only 3/4, 4/4, 3/8, 6/8, 6/4, 3/2 — **no 2/4 bucket** (a 2/4 preset throws at
cadence lookup). The baseline stays inside shipped metres (moto 4/4, canon 3/4) to add
**zero new data**; authoring a 2/4 bucket (≈15 lines, mirroring 4/4 halved as 3/8
mirrors 3/4) is a documented option if the ear wants the authentic duple canon.

## 4. Reuse mapping (the minimal delta)

| pick | reused verbatim | new |
|---|---|---|
| `fantaisie_moto` | `FigurationModel` whole; `_render_scalar_span` (upper-voice passaggi over a held subordinate bass — the exact single-carrier texture); default `plan_spine` (`allocate_key_bars` + `plan_cadences`); `plan_harmonic_grid`; `validate_figuration_invariants` | 1 genre YAML |
| `fantaisie_cantabile` | `PeriodicModel` whole (the only model whose charter surface is a phrased melody over a light bass); `render_gait` (default) — a real tune over accompaniment; `plan_spine` binary I→V‖V→I | 1 genre YAML |
| `fantaisie_canon` | `ImitativeModel` whole (subject stated → answered through the exordium exposition → developed across entries/episodes = "subject-and-answer that dissolves into episode and returns"); `subject_source`, `exordium`, `entry_planner`, `episode_planner`; `answer_interval 8` = octave canon | 1 genre YAML |

**Total baseline new code: 0 lines of model/render code; 3 genre YAMLs + 1 legality
occasion row.** `sectional` was avoided (emits no melody, absent from `slots_by_model`);
`ritornello` was ruled out for the canon (its `journey_labels` asserts major mode; the
pick is D minor) — which conveniently keeps the three picks on three different models.
All three chosen models ARE in `slots_by_model`, so cadence planning is wired. *(That table
was retired 2026-09-15, #0375: it had no production reader, so it never gated cadence planning.)*

**Audition render knobs (env, not genre — [[fugue-tempo-and-uniform-makeup-render]]):**
the cantabile is rendered three ways for the operator to choose — default gait, head-
seeded `SERENDA_PERIODIC_MELODY_CORE=1` (a more goal-directed singing line), and
`SERENDA_PERIODIC_CIRCLE_OF_FIFTHS=1` (a continuous modulating aria, no binary repeat,
matching the no-interior-cadences flow). These are per-invocation flags; they do not
belong in the genre file.

## 5. Plagiarism gate

Per grammar §8: the three models generate deterministically from progression grids / a
generated subject pair, never from stored corpus note streams, so **there is no literal-
copy path**; the exemplar ids are archetype steer (key, mode, metre, tempo, head
vocabulary) only. The mechanical interval-ngram gate (grammar §8) is the falsifiable
backstop if ever a corpus-seeded head is introduced; it is not needed for the baseline
generators. The repetition / literal-loop warning gate is most relevant to
`fantaisie_moto` (a single continuous figure over a circle of fifths can loop) — rely on
the arc + per-bar rhythm budget for variety.

## 6. Deferred (findings)

1. **Block-chord galant accompaniment** for `fantaisie_cantabile` — a ~50-SLOC periodic
   render mode that keeps the melody voice and swaps the bass for `figuration_chordal`'s
   per-beat root+third strike (the repeated-chord pulse the archetype's identity rests
   on). Build only if the audition finds the light-bass baseline too dance-like.
2. **`bariolage` / carrier-swap figure family** — a `figuration` render family emitting
   the reiterated inner-axis and the hand-to-hand relay (grammar §4/§5), unlocking the
   two dropped running-figuration archetypes (A carrier-swap, C pedal-drone) as further
   distinct fantaisies. The set's strongest dialect fingerprint; the natural v2.
3. **2/4 cadence-template bucket** — unlocks the authentic duple metre of Nos 3 and 26.

## 7. Fixed grammar vs seed-varied (the D016 knobs)

**Fixed** (violating breaks the genre): the model↔archetype binding (figuration=single-
carrier, periodic=cantabile, imitative=canon); harpsichord profile; opening = figuration
/ tune / canon-subject per pick; the open-flow, final-cadence-only shape (no interior
PACs, honouring [[no-interior-cadences-ruling]]); 16th-grid currency (speed via tempo,
not a 1/32 lift); home keys close to C.

**Seed-varied**: home key (CLI `--home-key`); the figuration/imitative development route
(seed-drawn subset of the journey); the subject pair (canon); the gait tune + harmonic
progression cycle (cantabile); cell instance contours within each class; total bars in
the genre band.
