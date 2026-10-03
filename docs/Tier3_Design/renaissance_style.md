# A Renaissance style beside Bach: a proposal

**Tier 3, Design.** Opened 2026-10-03 (`s/renaissance`), at the operator's question *"sérenda is focussed on
baroque, bach. could we compose renaissance style?"*. **Status: PROPOSAL.** Nothing is built and no engine code is
written here. The rulings in §8 come first, and then the read-only inventory (R0, §7).

---

## 1. Verdict

**Yes, for the instrumental Renaissance. Not for the vocal Renaissance, which is most of the repertoire.**

It is a second **style** beside Bach, not a new genre. A genre is a point in the Form x Texture x Idiom space
(`axes.md`), and every point in that space today assumes the same two foundations:
- **harmony:** major/minor keys with functional chords;
- **time:** Baroque metre with figural rhythm.

A Renaissance style replaces both foundations, and the source of the rules too (the corpus, the laws and the judge).
The machinery above them carries over largely unchanged: the N-voice weave, imitative entry planning, the
counterpoint solver, the consorts and the render.

**The recommended first target** is a four-voice imitative **fantasia** on the English model (Byrd, Gibbons), for
recorder or viol consort, in a church mode, tuned in quarter-comma meantone. Reasons:
- it is instrumental, so the no-text charter allows it;
- it is imitative, so it reuses the engine Sérenda already has;
- it isolates the two genuinely new layers, modal harmony and tactus rhythm.

## 2. Why it fits better than it first appears

- **A point of imitation is an exposition.** Staggered entries of one motif across 4-5 voices is what fugue4 and
  the sinfonias already plan (`nvoice_parts.md`, the woven Forms). The ricercar was historically an instrumental
  motet, and the fantasia is its English heir.
- **The counterpoint is more rule-bound than Bach's.** Renaissance dissonance treatment is strict: passing tones,
  neighbours, prepared suspensions, the cambiata, and little else. Leaps must be recovered, and perfect parallels are
  forbidden outright. This suits the CP-SAT legal set (`counterpoint_solver_legal_set.md`) better than Bach does.
- **The consort already exists.** `recorder_quartet` (soprano, alto, tenor, great bass in C; master `da7b1c6f3`) is
  a Renaissance ensemble, and its register-regulated patches (`8c475a6e4`) serve it unchanged.
- **The temperament machinery exists.** Werckmeister III (`data/tuning/werck3.scl`) is wrong for this repertoire;
  quarter-comma meantone is the period tuning. A new scale and a new certificate use the existing route
  (`data/tuning/certificates/`).

## 3. What the goal requires that the current engine does not address

| Layer | Today (Bach) | Renaissance requirement |
|---|---|---|
| **Pitch collection** | `mode` is `major` or `minor` (`definitions.md` § Modes); keys `ABCDEFG` and `AmBmCmDmEmFmGm` | Eight or twelve church modes (final, ambitus, reciting tone), transposed at most by one flat (cantus mollis); musica ficta as a performance convention, not a key change |
| **Harmony** | Functional Roman numerals (`HarmonicSlot.numeral`), V-I cadences, key journeys (C-G-Am-Em-C) | Intervallic, not functional: the clausula (tenorizans/cantizans pairs, the 7-6-8 suspension cadence, the Phrygian cadence) at mode-defined degrees; sonorities, not chord progressions; no modulation, only cadences on the mode's degrees |
| **Time** | Metre (`time_num`/`time_den`), bar-anchored accents, figural sixteenths, mined figures | The tactus (semibreve or minim pulse), long values, syncopation across the tactus, phrases free of barlines; no figuration, sequences rare |
| **Form** | Imitative Forms: exposition, episodes, stations, interior cadences | Successive points of imitation, each on a new motif, overlapping at cadences; no episodes and no returning subject |
| **Laws** | `laws.md`, calibrated to Bach (`checker_bach_calibration.md`) | A Renaissance law set: stricter dissonance, stricter melody, no unprepared accented dissonance, ambitus per voice per mode |
| **Judge** | Bob (`workflow/bob.md`), Baroque; "Bach precedent overrides Bob" | A Renaissance reader, and a precedent rule over this corpus |
| **Corpus** | `corpus/canonical.db`: 3.49M notes, 1,351 preferred movements | One coherent slice of the corpus below (§4), in its own database |
| **Temperament** | Werckmeister III, A4 = 415 | Quarter-comma meantone (pitch to rule) |

The Bach engine stays untouched. Every row above is a sibling of the Bach layer, chosen by style, never an edit to
the Bach layer.

## 4. The corpus on offer (operator, 2026-10-03)

The operator holds 575 pieces by 71 composers: **624,675 notes**, about 18% of `canonical.db`. Counts are as given;
the files are not yet inventoried (R0). By slice (the slices overlap: Holborne and Brade are both English and dance):

| Slice | Main composers | Pieces | Notes | Share |
|---|---|---|---|---|
| English | Byrd (79 pieces, 134,293 notes), Gibbons, Tallis, Morley, Holborne, Redford, Farnaby, Brade | 172 | 210,326 | 34% |
| Dance | Susato (16 pieces, 107,644 notes), Holborne, Praetorius, Brade, Mainerio, Peuerl | 48 | 137,333 | 22% |
| Roman / Franco-Flemish vocal | Palestrina (40 pieces, 39,221 notes), Lassus, Guerrero, Victoria, Josquin, Morales, Asola, Anerio | 132 | 98,001 | 16% |
| After 1600 (early Baroque) | Monteverdi, Schütz, Schein, Scheidt, Frescobaldi, Castello, Marini, Grandi, Caccini | ~67 | ~58,000 | ~9% |
| Lute / vihuela | R. Dowland, Galilei, Mudarra, Molinaro, Spinacino | 50 | 21,231 | 3% |

**Byrd, Susato and Palestrina are 45% of all the notes.** The English slice is the largest coherent body, and much of
it is instrumental: the consort and keyboard fantasias of Byrd and Gibbons. It is the recommended slice.

### Hazards to measure before any number is trusted
- **Susato:** 16 pieces with 107,644 notes is about 6,700 notes a piece. That suggests whole printed books in one
  file (the *Danserye*), or duplicated tracks.
- **Voice separation:** each part needs its own track or channel. The Bach corpus taught that separating voices after
  the fact is refused work (CLAUDE.md, "no `tVoice`"). The lute and keyboard sources will not separate.
- **Editorial transposition and note-value reduction:** modern editions transpose and halve or quarter the original
  values inconsistently. A piece's mode cannot be read off its signature until each source's edition is known.
- **Vocal or instrumental:** the counts do not say which pieces are which. The charter (§6) depends on it.
- **Mixed eras:** about 9% is seconda pratica or early Baroque. Exclude it, or keep it as its own slice.
- **Names to verify:** "Mateo Ortiz" may be Diego Ortiz, whose *Trattado de glosas* (1553) is viol music.

## 5. Alternatives to the recommended target

- **Dances** (Susato, Holborne, Praetorius) on the recorder quartet. This is the quickest audible Renaissance result.
  But the dances are homophonic and periodic, so they need the **periodic** Form, which is ratified in the genre
  charter and has never been built. That is a bigger engine change than the fantasia, not a smaller one.
- **A textless ricercar in the Roman style** (Palestrina, Victoria). This is the textbook style, but it is learned
  from vocal music: 98k notes, all of it texted. Its rhythm and its cadences are shaped by words the engine will not
  carry.

## 6. The charter

`genre_taxonomy.md` scopes the engine as "the Baroque keyboard engine, within the existing charter (Forces + Text
stay out of scope)". Two things follow:
- **Forces** has since been reopened in practice by the N-voice consorts (recorder_quartet, quadro, organ trio,
  trio sonata). A Renaissance consort fantasia needs no more than those.
- **Text** stays out. That rules out masses, motets and madrigals as targets. It also rules out the **In Nomine**,
  which is built on a borrowed cantus firmus, unless the operator rules otherwise.

Vocal pieces may still be **analysed** for counterpoint (dissonance treatment, cadence formulas) without being
targets. Whether that is admissible is ruling R-2.

## 7. Stages (each one gated, analysis first; only R0 is proposed now)

| Stage | Content | Gate |
|---|---|---|
| **R0: inventory** (read-only) | Per file: format; tracks/channels and voices per file; duplicates; instrumental or vocal; final and signature; edition and note-value scale where known; date | A census that confirms or kills the recommended slice |
| R1: corpus build | A separate database for the chosen slice, on the canonical entity model's chain where it fits. **Never** `canonical.db`: only `src/corpus/tools/canonical/` writes that, and it is Bach | A certifier, as `canonical_certify` |
| R2: analysis | Modes and their cadence degrees; the clausula inventory; tactus-level rhythm; dissonance classes by metric position; imitation distance and interval at each point; ambitus per voice | Measurements recorded, each with a falsifiable reader |
| R3: the style model | Where style sits among the axes (`axes.md`), how modes extend `definitions.md` § Modes, and the vocabulary (`vocabulary.md`) | Operator ruling; Tier 1 edits in one commit |
| R4: laws and judge | A Renaissance law set with must-reject fixtures; a Renaissance reader beside Bob | Each checker rejects its fixtures; the reader reads a few corpus pieces blind |
| R5: meantone | Quarter-comma meantone scale and certificate on recorder_quartet | CERTIFIED |
| R6: first compose | The fantasia: points of imitation on the N-voice weave, the modal harmony layer, tactus rhythm | E010 at zero errors, then the Renaissance reader, then the operator's ear |

## 8. Rulings owed by the operator

- **R-1, priority.** This competes with the N-voice queue (`d:\downloads\nvoice_remaining.md`). Should it run now,
  after that queue, or in parallel as its own lane?
- **R-2, scope.** Instrumental targets only, as recommended? And may vocal pieces be analysed for counterpoint
  without being targets?
- **R-3, slice.** The English fantasia as recommended, the dances, or the Roman ricercar?
- **R-4, the files.** Where are they, and in what format (MIDI, MusicXML, Humdrum)? Their provenance (the editions)
  decides how far R0 can read mode and note values.
- **R-5, structure.** Style as a new axis of the one engine (recommended, so the weave and the render stay shared),
  or a separate engine?
- **R-6, pitch.** Meantone at A4 = 415 as now, or a period pitch for the consort?
