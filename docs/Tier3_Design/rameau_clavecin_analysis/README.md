# Rameau — Solo Clavecin: banalyser analysis

Work-set **`rameau_clavecin`** (`analysis/worksets/rameau_clavecin.yaml`): the 21
`rameau.db` pieces with `NumInstruments == 1` — the *Pièces de clavecin* and *Nouvelles
suites de pièces de clavecin* dances and character pieces. The four operas/ballets and the
**orchestrated** "Les Sauvages" encoding (9477: Harpsichord + Strings + Bassoon) are
excluded — not solo. Depth run: **grammar** (`opening.js` + `form.js`). Scope is Baroque
(the Form axis, counterpoint rules, cadence templates), generic across Baroque, not all music.

**Faithfulness, not value.** Both workflows' verify phases confirmed the analysis *read the
notes right*; they do **not** certify the result as good music. The operator's ear is the only
quality oracle. Every headline claim came back `PARTIAL` — the *families* hold, but per-piece
key/metre/tempo specifics were corrected (see §Verification in each dossier).

Files:
- `opening_dossier.md` / `opening_result.json` — opening grammar (archetypes, vocabulary, reuse map).
- `form_dossier.md` / `form_result.json` — whole-piece form (taxonomy, section/cadence/reprise grammar).
- `features.json` — the projected feature table (21 pieces).

Both result JSONs validate against `analysis/contract/schema.py` (`OpeningResult` / `FormResult`).

---

## Tier 1 — Vocabulary (mined; genuinely extractable)

Distinctiveness tiers from the plagiarism-boundary lens (`opening_dossier.md` §2):

- **GENERIC** (owned by no one, safe to synthesise as classes): diatonic scalar Fortspinnung,
  broken-triad arpeggiation carrier, neighbour/turn axis oscillation, functional cadence syntax
  (PAC / half-cadence), slow-harmonic pedal under a faster surface, parallel-3rd/6th doubling.
- **DIALECT** (the French clavecin fingerprint — evoke as a *texture class*, never lift a literal
  instance): written-out **agrément saturation**; **échange-de-mains** (carrier-swap) perpetual
  motion; **trois-mains crossing + bariolage** axis brilliance (a Rameau signature illusion);
  the **musette / tambourin** open-fifth drone topic.
- **NEVER-REPRODUCE**: the named-character **head-motif** (Kopfmotiv), a **verbatim rondeau
  refrain / periodic strain**, and the **chromatic-lament literal complex** (passus duriusculus)
  — above all the **enharmonic pivot of *L'Enharmonique* (9478)**.

Gate insight: a melodic n-gram built entirely of generic atoms can still be a fingerprint *by
conjunction* — forbid any ≈6+-interval melodic match to a source opening and any full-phrase
pitch+rhythm match, while leaving short (≤4–5-interval) generic cells free.

## Tier 2 — Structure (tool-digested, agent-classified, adversarially verified)

Seven form families over the 21 pieces (`form_dossier.md`). Every piece runs under a
**near-continuous perpetual-motion surface**; sections are marked by **key, register,
hand-balance and homorhythm — never by metre or tempo**. Split by whether the head makes a
**true tonic return** (9 pieces) or only a written-out repeat (12):

| Form family | Members |
|---|---|
| Moto-perpetuo binary | 9466, 9470, 9474, 9476, 9478, 9479, 9485 |
| Ritornello / French rondeau | 9473, 9480, 9481, 9483, 9486 |
| Da-capo ternary | 9465, 9471, 9475 |
| Sectional toccata | 9467, 9469, 9484 |
| Rounded binary | 9468 |
| Doubles / continuous-variation chain | 9472 |
| Through-composed sweep | 9482 |

The pervasive analytical trap: the digest's `~b1(OPENING)` markers fire on *notated `||: :||`
repeats*, not structural returns. **Law D017 (continuous_flow) is NOT uniformly obeyed** — the
rondeau and sectional-toccata families genuinely cadence internally (refrain seams, dominant
pillars), contradicting the house no-interior-cadence ideal.

## Tier 3 — Grammar (authored, not extracted)

banalyser supplies the **evidence + a reuse map**; the surface verbs are authored, then
auditioned by ear. The opening workflow's reuse map (`opening_dossier.md` §3) routes the three
maximally-distinct opening archetypes onto existing, audited composition models — each a re-keyed
variant of an audited Telemann `fantaisie` genre:

| Pick | Archetype | Key / metre / tempo | composition_model | New code |
|---|---|---|---|---|
| 1 | Carrier-swap perpetuum mobile (tune-less) | Am / cut / 92 | `figuration` (idiom `fortspinnung`) | ~20 SLOC, **pure data** (clone `fortspinnung.yaml`) |
| 2 | RH-led homophonic dance-air (menuet) | G / 3-4 / 127 | `periodic` (idiom `chordal`) | ~70 SLOC — the only pick that may touch render code (default-OFF knobs) |
| 3 | Octave-imitative dialogue (rigaudon) | Em / 4-4 / 116 | `imitative` (idiom `dialogue`) | ~25 SLOC, **pure data** (`invention.yaml` template) |

Full-grammar scaffold assembly (`data/grammars/<name>/`) is a **`full`-depth** step, not run here.

## Caveats (data quality)

- MIDI headers are inference noise: keys/metres are wrong (e.g. the Allemande 9466 reads
  "1/2", F♯ minor; it is a cut-time A-minor allemande). Agents read the tonic from the bass path.
- The flagged 32nd/64th "currency" is almost always the **ornament grid, not the pulse** — true
  running currency is even 8ths/16ths.
- **9465 (Minuet in C)** is a single-track encoding, so its RH/LH split has an empty bass; its
  bass-derived features are void (noted in the work-set descriptor).
- **9483 / 9484** ("Gigue en Rondeau 1" / "Gigue en Rondeau") are likely the two E-minor gigues
  en rondeau, but a same-piece duplication cannot be ruled out from the encodings.
- One FormVerify agent hit the StructuredOutput retry cap — 3 of 4 form verdicts returned (all
  `PARTIAL`). Opening workflow: 32/32 agents clean.
