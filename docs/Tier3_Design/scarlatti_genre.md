# The `scarlatti` genre — a keyboard sonata in two repeated halves

Status: STUDY DONE (first and second pass, 2026-10-08); the build is BLOCKED on ruling R7 (§5). Programme:
`docs/Tier3_Design/dcml/dcml_programme.md` S8. The operator's words (2026-10-08): *"the idea is to create a sonata
genre using scarlatti data"*, *"let's call the genre scarlatti"*.

The genre is named for its corpus, not for a composer's pieces: R10 holds as everywhere -- study -> rules -> compose,
and composing never reads a named sonata. M009/M010: no source module is named `scarlatti`; what is built is named for
what it does (a binary form, a modulation plan, a keyboard texture).

## 1. The corpus

`corpus/scarlatti.db` (dcml_programme.md S7): the canonical schema, 69 sonatas from K 1-100 with every chord, local
key, cadence and phrase boundary labelled by hand (DCML, standard 2.3.0, reviewed), two staves each (one actuator per
hand). Tier 2 is TRANSCRIBED from the experts (`method = 'dcml'`); the given facts are `tScoreMeasure` (the repeat map),
`tScoreChord`, `tScoreMark` (cadences, phrases).

**What it is not:** K 1-100 are EARLY sonatas -- K 1-30 the *Essercizi* (1738) -- and the late paired sonatas
(K 300-555) are absent. A rule mined here is a rule of the early style; a property this study reads weakly (the rhyme,
§2.3) may be a property of the sample, and is said so where it matters.

## 2. The study (read from `scarlatti.db`, 2026-10-08)

### 2.1 Size and metre

Median 70 bars (quartiles 46 / 70 / 114; range 22-247). Metres: 3/8 23, 4/4 17, 2/4 10, 3/4 9, 12/8 5, 2/2 4, 6/8 1
-- the quick triple metres dominate.

### 2.2 Form: two repeated halves, a real modulation between them

68 of 69 are two repeat-marked halves (the repeat map, `tScoreMeasure.next`). The first half is 40-54% of the
length (deciles; median 47%): the halves are near-equal, B slightly the longer.

Where the first half closes, by the experts' local key and the degree of its last chord:

| home | A closes | n |
|---|---|---|
| major (32) | in V, on its tonic | 31 |
| | in I, on V (a half close) | 1 |
| minor (36) | in v, on its tonic | 13 |
| | in ♭III, on its tonic | 10 |
| | in i, on V (a half close) | 9 |
| | in i, on its tonic | 3 |
| | in i, on VII | 1 |

The first half closes with a PAC in 19 of 32 major and 16 of 36 minor sonatas within its last two bars (the rest end
on a cadence earlier, or on a labelled arrival without a cadence mark). The §2.4 programme note -- minor "in i (13)",
to be checked -- is settled: 9 of the 13 are half closes on V of i, a medial pause, not a return home.

### 2.3 The rhyme between the halves' endings

Scarlatti is known for closing the second half with the first half's closing material in the tonic. Measured end-
aligned (each of A's last 16 bars, its pitch classes transposed by the home-tonic interval, a semitone of slack for
the mode change, against the bar the same distance from B's end, ≥ 60% of onsets shared, the very last bar free):
strong -- 8 or more of the 16 bars -- in 9 sonatas (K 5, 10, 17, 21, 27, 34, 48, 96, 97); partial in 40; absent in
19; median 2 bars. End-alignment misses a rhyme displaced by a cadential extension, so this is a LOWER bound; and the
sample is early. The rule to build is the strong form as an OPTION, not a law of the genre.

### 2.4 Cadences and phrases

809 cadence labels, median 10 per sonata: PAC 358, HC 250, IAC 149, deceptive 31, evaded 21. The half close is
frequent -- a phrase-level gesture, not only a medial one. Phrases (`tScoreMark`, `{` to `}`; 993): commonest 4, 3
and 2 bars (184 / 183 / 171), then 5 (101), 7, 6, 8; deciles 2 to 9 bars. Short, unequal, additive -- not the
4+4 period.

### 2.5 Harmony and the two hands

Harmonic rhythm: 1.6 / 2.2 / 3.4 chord labels per bar (quartiles). Right hand plays 1.27 / 1.53 / 2.14 times the left
hand's notes; the hands sit 11-18 semitones apart on average. Hand crossing (a left-hand onset above the right hand's
sounding notes) is rare in this sample -- under 5% of left-hand notes in 56 of 69, and over 5% in 13. Repeated notes in
the right hand: 1-5% of its onsets. Melody over a thinner accompaniment, not two-part counterpoint.

## 3. What the engine has, and the gaps

- **Binary form with a real modulation.** The only binary Form is `periodic`, used by the shelved dances (minuet,
  bourrée, sarabande, hornpipe). Its medial key is a 2-bar gesture and always the dominant; it has no relative-major
  path, which 10 of 36 minor sonatas take, and no half-close-in-the-tonic first half (9 of 36).
- **Repeats.** A004 forbids a rendered repeat that the score does not engrave, and reprises are inert "pending
  repeat-barline engraving". The genre's form IS its two repeats.
- **Keyboard texture.** Melody over accompaniment in two hands. The surface algebra (`src/surface/`,
  `docs/Tier3_Design/surface_algebra.md`) is built and dormant behind `periodic.py`'s opt-in, and `workflow/todo.md`
  ties its revival to unshelving the dance family -- the same machinery this genre needs.

## 4. The design, staged (each stage ear-gated; nothing built before R7)

1. **G1 -- the form plan.** A `binary` key plan from §2.2's table: major -> V; minor -> v, ♭III or a half close on V
   of i, each drawn at its measured weight; the first half 40-54% of the length; B's journey returns to the tonic, with
   the rhyme (§2.3) an option the plan may take. A generalisation of `periodic`'s medial key, not a second form.
2. **G2 -- phrase grammar.** Phrases drawn from §2.4's distribution, HC and PAC as phrase ends at their measured
   rates; no 4+4 template.
3. **G3 -- the keyboard texture**, on the surface algebra (the todo.md trigger: it revives with the first genre
   that needs it): a right-hand line over a left-hand accompaniment at §2.5's density ratio.
4. **G4 -- repeats engraved and rendered**, if and as R7 rules.

## 5. Rulings

- **R7 (owed by the operator; dcml_programme.md §7):** lift A004 for a genre whose form is repeated halves, with
  repeat barlines engraved -- or keep A004 and write the halves out once (no repeat heard). Without it the genre is a
  binary sonata that never repeats, which is not what the corpus is.
- Following the corpus unless vetoed: the minor-mode first half takes ♭III and the half close as well as v (§2.2);
  the rhyme is an option, not a law (§2.3).
