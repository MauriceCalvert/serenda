# Bach WTC Preludes — banalyser dossier (`wtc_prelude`)

Analysis of the **48 preludes of the Well-Tempered Clavier** (Books 1 & 2, BWV 846–893),
run through the `analysis/` harness at **`grammar` depth** (`opening.js` + `form.js`).

- **Work-set:** `analysis/worksets/wtc_prelude.yaml` — the operator's query
  `sourceFile LIKE '%1.prelude%' AND '%Well_tempered%'`. `1.Prelude` is the movement
  label, so the set spans **both books** (48 preludes; the paired fugues are excluded by
  a preludes-only regex, indexed by BWV).
- **Sources:** structure + grammar from `gestures/corpus/bach.db` (the corpus DB, ground
  truth per the 2026-07-10 ruling); opening gesture vocabulary from the DB-dumped `.note`
  openings. Metre/key **anchored** by the scholarly kern catalogue
  (`docs/Tier6_Reference/bach_catalogue/bach_meter_kern.csv`).
- **Files here:** `opening_result.json` / `opening_dossier.md` (opening grammar),
  `form_result.json` / `form_dossier.md` (whole-piece form). Both `*_result.json` validate
  against `analysis/contract/schema.py` (`opening` / `form` kinds).

## Data-integrity note (read first)

The corpus `tNote.bar`/`beat` column is **unreliable** — the corpus builder mis-computed
it for 31/48 WTC preludes (confirmed against the raw source MIDI via
`gestures/tools/midi_to_note.py`; e.g. BWV846 claims 145 bars for a ~35-bar piece, BWV874
673 for ~113). See **finding #0155**. The form digest now **derives the bar from the
reliable whole-note `offset` + the header metre** (`analysis/form_windows.py::rebar`), so
all 48 form digests are clean. The kern catalogue independently confirms the derivation:
**44/48 metres match exactly**; the 4 that differ are editorial notation choices between
the MIDI and kern editions (the re-bar follows the MIDI, which is what the DB's note
timings use); **BWV872** is the one prelude with a genuine internal metre change
(4/4 → 3/8), handled as the documented caveat.

**Faithfulness, not value.** The workflows' verify phases checked that the analysis *read
the notes right*, and the metre/key were cross-checked against a scholarly catalogue.
Whether any of this makes good *generated* music is the operator's ear's call, not this
document's (memory `musical-life-and-no-automated-oracle`).

---

## Tier 1 — Vocabulary (mined; the concrete recurring cells)

### Head-gesture classes (how bar 1 announces the piece)
Broken-chord unfurl · axis/bariolage reiteration · neighbour-turn wave · scalar-run
flourish · contrapuntal subject head · cantabile aria incipit · struck-chord homophonic
announcement.

### Dialect boundary (what is safe to reuse vs. what must not be copied)
- **GENERIC** (universal baroque — free to reuse as classes): broken-chord/arpeggio cell;
  neighbour-turn & scale-run decoration; tonic-pedal/static-bass opening; Fortspinnung
  sequence engine; carrier-swap/invertible voice-exchange; walking stepwise harmonic bass;
  parallel-doubled concerted homophony.
- **DIALECT** (evoke as a *class* only, never a signature verbatim): reiterated-axis
  **bariolage** toccata texture; the fixed **arpeggiation-formula** prelude mold (the
  BWV846 idea); the **passus duriusculus** harmonised descending chromatic-fourth ground.
- **NEVER-REPRODUCE** (a mechanical interval-ngram gate should forbid the ordered pitch
  string): a **stated fugal/invention subject**; a **signature ornamented aria/arioso
  tune**.

Full lens set: opening — `head_gesture` (7), `two_voice` (7), `rhythm_figuration` (10),
`harmony_tonal` (7), `plagiarism_boundary` (12); form — `section_grammar` (14),
`development` (11), `cadence_tonal` (12), `reprise` (8). See the `*_result.json` `vocab`
arrays for each class's abstract description + evidence pieces.

---

## Tier 2 — Structure (tool-digested, then classified + adversarially verified)

### Opening-texture archetypes (48 openings)
| Archetype | N | e.g. |
|---|---:|---|
| Carrier-swap perpetual-motion invention / Fortspinnung | 22 | 857, 858, 860, 870 |
| Single-carrier broken-chord moto perpetuo over a pedal | 15 | 846, 847, 848, 850 |
| Cantabile melody + accompaniment (aria / arioso) | 4 | 853, 855, 869, 873 |
| Concerted / chordal homophony (ritornello / galant block) | 4 | 867, 874, 881, 888 |
| Imitative counterpoint (fughetta / octave-imitation) | 3 | 849, 877, 889 |

### Whole-piece form types (48 pieces)
| Form type | N | e.g. |
|---|---:|---|
| Through-composed continuous fortspinnung (moto perpetuo) | 23 | 846, 848, 850, 853 |
| Two-reprise tonal binary (no thematic return) | 15 | 869, 870, 871, 875 |
| Sectional toccata / stylus fantasticus | 4 | 847, 852, 866, 872 |
| Rounded binary (true tonic head-return) | 3 | 874, 876, 880 |
| Ritornello (transposed head-pillars) | 2 | 885, 886 |
| Tempo-contrast bipartite (fast-slow / slow-fast) | 1 | 855 |

**Dominant architecture:** a monothematic perpetual-motion figuration prelude — one
invariant cell spun by harmonic sequence and swapped hand-to-hand, **no thematic return**,
over a single tonal arch (tonic prolongation → sequential excursion → dominant
preparation/pedal → tonic pedal → *one* terminal structural cadence). This is the WTC
prelude's signature split: Book 1's through-composed miniatures vs. Book 2's longer
two-reprise binary movements.

**Verification:** every archetype/form claim was adversarially checked against the raw
note rows / digests. Opening picks: 3/3 **PARTIAL** (confirmed with scope corrections —
see `opening_result.json` `verds`). Form: dominant pattern **PARTIAL**, through-composed
type **PARTIAL**, two-reprise binary **CONFIRMED**. *Gap:* the 4th form-verify agent
(rounded-binary claim) hit the StructuredOutput retry cap and did not return — that one
claim is unverified.

---

## Tier 3 — Grammar (authored, not extracted — scaffold + evidence only)

The corpus can *falsify* a grammar and *supply distributions*; it cannot *generate* the
abstraction (memory `corpus-learning-postmortem`). banalyser supplies the reuse map and
evidence; the **surface verbs remain to be authored, then auditioned by ear.**

Reuse map for the three maximally-distinct picks — each maps to a **different** existing
Serenda composition model, minimal new code:

| Pick (archetype) | composition_model | idiom(s) | new code |
|---|---|---|---|
| Broken-chord moto perpetuo (C major, 4/4; ex 846) | `figuration` | `broken_chord` → arpeggio family; optional pedal-leap carrier-swap | ~15 SLOC |
| Cantabile aria / arioso (E minor, 4/4; ex 855) | `periodic` | chordal block accompaniment; oscillating (Alberti-ish) bass reachable | ~12 SLOC |
| Grave octave-imitation fughetta (C# minor, 6/4; ex 849) | `imitative` | `dialogue` subject/answer on the imitative Form | ~20 SLOC |

Three different models cleanly cover the three picks — no model reused. The scaffold
(program → skeleton) follows from the tonal-path / return / cadence evidence in the
digests; **the verbs are the human/agent authoring step**, not an automatic emit.

---

## Provenance & reproduce
- `python -m analysis.run --workset wtc_prelude --corpus <main>/gestures/corpus`
- `Workflow(analysis/workflows/opening.js, args=runs/wtc_prelude/args.json)` +
  `Workflow(analysis/workflows/form.js, args=…)` — args enriched with catalogue anchors
  via `scratchpad/enrich_args_with_catalogue.py`.
- Related: finding #0155 (corpus bar corruption); memory `analysis-harness-build-state`.
