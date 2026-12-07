# BWV 855 Fugue — measured analysis and device inventory

Bach, *Well-Tempered Clavier* Book 1, Prelude and Fugue No. 10 in E minor, second
movement. The only two-voice fugue in the book, and therefore the closest thing in
the repertoire to a worked example of what this project's engine is trying to write.

**Provenance.** All structural claims below are measured off `corpus/canonical.db`,
`BWV 855` ordinal 2 (`2.Fugue`) — 811 notes, 2 streams, 3/4, `duration_doubt = 0`,
`junk_notes = 0`. Address it by CATALOGUE, never by row id: movement ids are assigned by
the build and do not survive it, so a pinned id goes stale silently at the next rebuild
(this document said "movement 500" until 2026-07-31, by which time 500 was no longer the
preferred reading of its set — finding #0226). Reproduce with:

```sql
SELECT n.* FROM vNoteStrict n JOIN vMovement m ON m.ID = n.movement
WHERE m.catalog = 'BWV' AND m.catalog_number = '855' AND m.ordinal = 2
ORDER BY n.rawOffset, n.midiNote;
```

**Harmonic labels are NOT machine-derived.** The chord roots in §5 and §6 are a
hand reading of the on-beat skeleton and the bass line. An automatic triad-template
reduction was attempted and discarded: the subject's chromatic ladder poisons every
pitch-class window (it labelled bar 9 as an augmented triad). Everything else here —
entry keys, transposition levels, episode correspondences, texture statistics — is
measured.

---

## 1. Encoding caveats

Three things a consumer of this movement must know.

- **Bar offset — none any more.** `tNote.bar` runs **1–42 and equals the score bar**;
  every bar number in this document is a score bar, and no adjustment is needed.
  This entry formerly read "the source MIDI carries an empty leading bar, so `tNote.bar`
  runs 2–43, score bar = `bar` − 1". That empty bar belongs to the FILE, which encodes
  the prelude and the fugue together; the entity model numbers bars from the MOVEMENT's
  start (E2), so it is no longer in front of this movement. Measured 2026-07-31: the
  movement's first onset is `rawOffset` 0.0 with no anacrusis and no leading rest, and
  the two octave passages, both episode recurrences and the surface gap each moved by
  exactly one 3/4 bar (0.75 whole notes) — that leading bar and nothing else. The
  independent corroboration still holds: the nine entries land where the published
  analysis numbers them, now with no offset applied.
- **A spurious final note.** `D4` at score bar 42 beat 3 (tick 49152, `Duration` 1/4)
  sounds after the final chord and is harmonically foreign. **Its velocity is 1**;
  every real note in the movement is velocity 64, and the encoding has only two
  distinct velocities. It is a MIDI artifact with no `tNoteJunk` row, so `vNoteStrict`
  serves it as a real note. It is also the only quarter-note in the piece.
- **Orphan tempo tail.** The tempo map runs to tick 60960 — well past the last note at
  49536 — including a 104→15 bpm ritardando over ticks 58440–60600 that governs
  nothing. Harmless for note reads, misleading for any timing consumer.

---

## 2. The material

### Subject — 2 bars, all sixteenths

```
bar 1   E4  G4  B4  E5 │ D♯5 E5  D5  E5 │ C♯5 E5  C5  E5
bar 2   B4  E5  D♯5 E5 │ A♯4 C♯5 G4  F♯4│ G4  A♯4 F♯4 E4
```

Interval profile `[+3, +4, +5, −1, +1, −2, +2, −3, +3, −4, +4]`. Two components:

- **head** — a rising tonic arpeggio to the octave (1̂ 3̂ 5̂ 1̂);
- **ladder** — an oscillation against a held-over tonic with a chromatically
  descending lower neighbour: ♯7̂ · ♮7̂ · ♯6̂ · ♮6̂. This is the subject's identity and
  it survives every transposition literally.

The ladder is why the subject is a **key-declaration device**: it nails one tonic
absolutely and cannot modulate internally. Every consequence in §4–§6 follows from
that.

### Answer — real

Bar 3, bass, Bm. An **exact `T+7` transposition of all 24 notes**. Not tonal, no
mutation at the head, no adjustment of the leap.

The subject's length falls out of this algorithmically: take the longest prefix `P`
such that a later entry is an exact interval transposition of `P`. It yields 24 notes
and stops. (See §9 — this is where a published analysis goes wrong.)

### Countersubject — regular, invertible at the octave

```
bar A   ♪3̂  ♪1̂   𝄾   ♬ 5̂ 6̂ 5̂ 4̂ 3̂ 2̂ 4̂
bar B   ♩3̂        𝄾   ♬ 2̂ 1̂ ♯7̂ 1̂ 2̂ ♯7̂ 1̂
```

In Bm (bar 3): `D4 B4 · rest · F♯5 G5 F♯5 E5 D5 C♯5 E5 │ D5 · rest · C♯5 B4 A♯4 B4 C♯5 A♯4 B4`

Present at every entry. Its `3̂ 1̂` head adapts to the local key at each statement:

| bar | 3 | 11 | 13 | 20 | 22 | 30 | 32 | 39 |
|---|---|---|---|---|---|---|---|---|
| key | Bm | G | D | Am | Em | Dm | Am | Em |
| head | D–B | B–G | F♯–D | *doubled* | G–E | F–D | C–A | *mirrored* |

Two variants: at bar 20 the head is replaced by the subject's arpeggio doubled at two
octaves; at bar 39 by the subject's arpeggio in contrary motion.

**The rest is the countersubject's signature.** It falls on beat 2 in both bars, at
every statement, and the subject always covers it. See §7 — this is the single most
important property of the material for generation purposes.

---

## 3. Entries — nine

| # | bar | voice | key | note |
|---|-----|-------|-----|------|
| 1 | 1 | S | Em | subject alone |
| 2 | 3 | B | Bm | real answer, `T+7` |
| 3 | 11 | S | G | literal `T+3` **except the head third is raised** |
| 4 | 13 | B | D | literal `T−2` **except the head third is raised** |
| 5 | 20 | B | Am | literal `T+5`; head doubled at two octaves by S for 4 sixteenths |
| 6 | 22 | S | Em | literal |
| 7 | 30 | B | Dm | literal `T−2` — the same transposition as bar 13, minor third |
| 8 | 32 | S | Am | literal `T+5` |
| 9 | 39 | S | Em | literal; bass head in contrary motion; second bar recomposed |

Measured identities: bar 3 ≡ bar 30 at `T+3`; bar 22 ≡ bar 32 at `T+5`.

**Only two entries are altered, and identically.** Bars 11 and 13 raise the head's
third; every other statement is a literal transposition, note for note. Raising that
one note is the *entire* transformation vocabulary applied to the subject in 42 bars —
there is no stretto, no augmentation, and no inversion beyond the one head gesture at
bar 39.

Structural regularities:

- Entries come in **fifth-related pairs, two bars apart**: (Em, Bm), (G, D), (Am, Em),
  (Dm, Am), then a single Em. Each pair is a miniature exposition.
- **The voice order flips at the midpoint**: soprano-first for pairs 1–2, bass-first
  for pairs 3–4.
- Bars 13 and 30 are the *same* transposition, major third then minor third — the
  first half's brightest idea returned as the second half's darkest.

---

## 4. Section map — 19 + 19 + 4

| bars | | |
|------|---|---|
| 1–4 | Exposition | subject + real answer |
| 5–10 | **Episode I** (6) | → G |
| 11–14 | Entries | G / D |
| 15–19 | **Episode II** (5) | → Am |
| 20–23 | Entries | Am / Em |
| 24–29 | **Episode III** (6) | → Dm |
| 30–33 | Entries | Dm / Am |
| 34–38 | **Episode IV** (5) | → Em |
| 39–40 | Final entry | Em |
| 41–42 | Coda | B7♭9 → E major |

Bars 1–19 and 20–38 are the same 4 + 6 + 4 + 5 shape. The direction of travel on the
circle of fifths reverses at exactly the bar where the texture collapses (§6).

---

## 5. The two episode designs

Four episodes, **two models**, each used twice.

### Design A — Episodes I (5–10) and III (24–29)

A two-bar model sequenced down a whole step, over dominant-seventh → diminished-seventh
→ resolution. Both voices in sixteenths: one arpeggiates the chord, the other runs the
countersubject figure.

- Ep I: `F♯7→Bm · E7→Am · D7→G`, then a 2-bar cadential tail
- Ep III: `B7→Em · A7→Dm`, then a 2-bar tail steering back

**Measured: Episode III is Episode I at `T+5` with the two voices exchanged.** Bars
24, 25 and 27 are exact voice-swapped transpositions of bars 5, 6 and 8; bar 26
likewise, differing only in the octave of one leap. The final two bars are recomposed —
which is precisely where the two episodes must differ, because they have different
destinations.

### Design B — Episodes II (15–19) and IV (34–38)

**Pure countersubject, dismantled.** One voice plays the CS's `3̂ 1̂ 3̂ 5̂ 1̂ 3̂` arpeggio
in eighths; the other plays the CS's sixteenth run as a full-bar scale. **The roles
swap every single bar** — invertible counterpoint at the octave, four times over.
Harmony is a plain circle of fifths, one link per bar.

- Ep II: `A · D · G · C`, capped by the octave bar on E → **Am**
- Ep IV: `E · A · D · G`, capped by the octave bar on B → **Em**

**Measured: bars 35 and 36 are byte-literal repeats of bars 15 and 16** — same
pitches, same octave, same voice (`S+0 B+0`); bar 37 differs from bar 17 by one note.
Episode IV is *not* a transposition. It enters the same absolute chain one link
earlier (bar 34 = bar 16 at `T+2`) and exits one link earlier, and the entire
redirection from Am to Em is carried by the substituted final bar.

**There are exactly two episode models because there are exactly two viable pairings**
of the available rhythmic surfaces (§7), not because Bach was being economical.

---

## 6. The tonal plan

### The engine

Every episode **turns the key just vacated into a dominant and falls by fifths, one
link per bar.** Four times out of four:

| Episode | bars | chain | starts on | which is |
|---|---|---|---|---|
| I | 5–10 | F♯ B E A D G | F♯ | dominant of Bm |
| II | 15–18 | A D G C | A | dominant of D |
| III | 24–29 | B E A D G C | B | dominant of Em |
| IV | 34–37 | E A D G | E | dominant of Am |

The start is forced, the rate is uniform, and the length is a property of which model
is reused. **The chain's terminus is therefore fully determined** — there is no
stopping decision to make.

### The problem, and the escape

Bach uses only the descending form, so within his own vocabulary climbing back is
impossible. Every arrival on a sharper key must be a **break**:

| Episode | terminus | target | corrective |
|---|---|---|---|
| I | G | G | none needed |
| II | C | Am | octave bar on E |
| III | C | Dm | `A7♭9`, two beats |
| IV | G | Em | octave bar on B |

The two octave passages are the crux. **A bar in bare octaves has no harmony at all** —
that is the point of stripping to one line. It cancels the harmonic momentum outright,
and the scale then spells the target key and lands on its leading tone:

- **bar 19** — `E D C B A G♯`, two octaves apart, ending on the leading tone of Am
- **bar 38** — `B A G F♯ E D♯`, one octave apart, ending on the leading tone of Em

Same move both times: **up a major third from the terminus to the dominant of the
target, in bare octaves.** At bar 19 the doubling bleeds four sixteenths into the
following entry before the countersubject splits off; at bar 38 the bass mirrors
instead.

Episode III's overshoot is not a third strategy — it is the **price of reuse**. From B,
four links reach D and bar 27 is already Dm. Bach ran the full six-bar model anyway,
because that model is Episode I and he wanted the recurrence, and paid two beats to get
back. This is the clearest instance in the piece of thematic economy outranking tonal
efficiency.

### The arithmetic

Counting sharps in the key signature (flats negative):

```
entries    Em 1   Bm 2 │ G 1   D 2 │ Am 0   Em 1 │ Dm -1   Am 0 │ Em 1
pair step      +1      │    +1     │    +1       │     +1       │
episode           -1   │      -2   │       -2    │        +1    │
```

**Every entry pair contributes exactly `+1`** — that is just the answer being a fifth
up, and it never varies. The entries carry none of the tonal argument. The episodes
carry all of it: `−1, −2, −2, +1`. Three falls and one climb; the climb is the
retransition. Sum zero.

The sharpest point is one notch above the tonic, the flattest two below: **the piece
leans flat.** That is why the first half reads as exposition-and-brightening and the
second half as the journey, and why the return needs a wrench rather than a cadence.

---

## 7. What is forced, what is chosen

Given the subject, answer and countersubject:

### Forced by the material

- **Texture during an entry has zero degrees of freedom.** Two voices, and the CS is
  present at every entry — the other voice has nothing else it could be doing.
- **Every entry is exactly 2 bars and leaves you in the key it started in.** The
  subject's ladder locks the tonic, so entries are tonally inert and all movement must
  happen in the episodes.
- **Stretto is closed.** The ladder asserts one key absolutely; a second entry at any
  interval but the octave fights it, and at the octave it is redundant.
- **Diminution is closed.** The subject is already at the fastest value in the piece.
- **The CS gives exactly two rhythmic surfaces** — its eighth-note `3̂ 1̂` head and its
  sixteenth run. With two voices the pairings are (run × run), (run × eighths),
  (eighths × eighths). The third is excluded by the perpetual-motion vow below. The
  other two are Designs A and B.
- **Invertibility makes each entry a binary** — subject above, or subject below.

### The one choice that generates the rest

**Perpetual motion.** Unbroken sixteenths, no cadence until the last bar, no rest
anywhere in the total texture. Measured: **0 empty sixteenth slots** between bar 1 and
the final chord, and **exactly one cadence** in 42 bars.

Made once at bar 1, it cascades:

- kills the (eighths × eighths) episode texture — too thin, reads as a stop
- forbids articulating any arrival with a cadence, so **entries become the only
  punctuation**, which is what makes the key plan load-bearing
- forces every modulation to happen inside a moving surface
- makes the bare-octave bars *necessary* — with no rests and no cadences available,
  collapsing to one line is the only emphasis left in the piece

### Genuinely chosen

Number of entries (9); the key of each pair; mode per entry (the only subject
transformation used); which voice leads; the escape mechanism per episode; where the
point of furthest remove goes (bar 30 of 42); the coda.

### Devices declined

**Inversion and augmentation are available and unused.** The head inverts perfectly
well — bar 39 proves it. An augmented subject in eighths against a sixteenth surface is
a standard texture, entirely feasible at this length. Both are live options for a
different piece from the same material.

---

## 8. Texture statistics

| | |
|---|---|
| durations | 716 × 1/16, 77 × 1/8, 15 × 5/16, 2 × 1/32 (the rolled final chord), 1 × 1/4 (the artifact) |
| continuity | 0 empty sixteenth slots, bar 1 to the final chord |
| cadences | 1 (bar 42) |
| voice crossing | none — 0 simultaneities with the bass above the soprano |
| compass | S `G♯3–C6` (28 st), B `E2–G4` (27 st) |
| climax | `C6`, bar 24 beat 2.5 — **in the countersubject**, not in any entry |
| nadir | `E2`, bars 39 and 42 — reserved for the final entry and the final chord |

Endgame: bar 39 bass head in contrary motion (`E3 B2 G2 E2`); bar 40 the bass takes the
subject's bar-1 ladder at exactly `−12` while the soprano continues in ladder-derived
free counterpoint; bar 41 the treble quotes the subject's **final eight notes at exactly
`−7`** over a B bass; bar 42 a rolled `E2 · G♯3 · B3 · E4` — perfect authentic cadence
with tierce de Picardie.

---

## 9. Against the published analysis

Compared with tonic-chord.com's analysis of the same fugue (2018). The skeleton
agrees completely — all nine entry bars and voices, all four episode spans, the two
octave passages and their structural function, "two equal halves, the second half from
bar 20", four episodes, no stretti, no counter-exposition, real answer.

**Where measurement corrected it:**

- *"Episodes III and IV are inversions of Episodes I and II."* Right for I → III
  (measured: `T+5`, voices exchanged). **Wrong for II → IV** — bars 35 and 36 are
  literal repeats of 15 and 16, same octave, same voice. No inversion, no transposition.
- *Subject ends "on the second quaver of Bar 3."* The answer is a real `T+7` for all 24
  notes and then stops being one: the subject's disputed `D4 B4` maps to `A♯2 F♯3` in
  the answer, where a real transposition requires `A4 F♯5`. Including those two quavers
  breaks their own "real answer" claim. They belong to the countersubject, which plays
  the same `3̂ 1̂` figure at bar 30 with no subject preceding it in that voice.
- *Episode III "Bars 25-30."* It begins at bar 24 — measured as an exact voice-exchanged
  `T+5` of bar 5, which is inside their own Episode I.

**Where it corrected the measurement:** the coda begins at **bar 40**, not 41. Bar 40's
treble is not free counterpoint — positions 7–11 are `G♯4 A4 G4 A4 F♯4`, the subject's
ladder on A with the phase flipped. Their "imitation of the last part of Subject in
Treble" is the better reading, and the exact `−7` quote in bar 41 makes it precise.

---

## 10. Device inventory and engine status

The devices this piece hands a generator, ranked by variety-per-unit-effort, with their
status in the codebase as audited on `s/device-audit` (2026-07), with paths and the
rows marked *Corrected 2026-12-07* brought to the current tree.

| # | device | engine status |
|---|---|---|
| 1 | **Countersubject internal rests / dovetailing** — the CS goes silent on beat 2, covered by the subject; the surface is continuous but the *voices* are not | **BUILT.** `subject_generator/subject_dcp_rhythm_life.py` (operator ruling 2026-07-20; the module was `countersubject_rhythm_life.py` at the audit): `DOVETAIL_WEIGHT = 15` rewards interlock bidirectionally, `RHYTHM_VARIETY_WEIGHT = 10` rewards duration change. Consumed by the DCP search ranking (`subject_generator/subject_dcp_search.py`). Achieves the effect with a **held note** rather than a literal rest — on harpsichord the distinction is near-inaudible, since the string decays either way and what reaches the ear is the attack pattern. Pending its ear gate. |
| 2 | **Role swap inside an episode** — scale against arpeggio, exchanging every bar; 4 bars of variety from 1 bar of invention | **BUILT.** `D.trade` with `swap_period_bars: 2` → `_trade_specs` in `device_schedule/device_schedule_device_isa.py`. |
| 3 | **Bare-octave collapse at a seam** — one bar, both voices in octaves, a scale spelling the target key and landing on its leading tone; the only punctuation available in a piece with no cadences | **ABSENT AND HARD-BLOCKED.** No octave/unison/doubling anywhere in `device_schedule`. `is_parallel_perfect_pair` fires on similar motion into the same perfect class, so one such bar is ~11 `parallel_perfect` faults. Needs a new policy **plus a device-scoped exemption** — the pattern exists (`R.picardy` is phase-scoped; `literal_repeat` exempts a held pedal). Nearest existing device: `D.solo` (one voice tacet). |
| 4 | **Episode recall at a distance** — restate an earlier episode transposed with the voices exchanged; halves invention cost and makes the piece read as designed rather than wandering | **ABSENT.** At the audit it was prevented by design: a shared `_FIFTHS_CYCLE` cursor made "a device revisited in the SAME key still render differently — no literal repeat". *Corrected 2026-12-07:* that cycle and its cursor were removed (harmonic_grammar_campaign.md step 3; `device_schedule_device_isa.py` notes the deletion), and spun spans now take their roots from the authored root-motion grammar in `planner/harmonic_grammar.py`. Note the `literal_repeat` law would *not* block Bach's version: it fires on 3+ **consecutive** identical cells (`checker/piece_checker_repetition.py`), and his reuse is two bars, nineteen bars apart. A reversible design decision, not a rule collision. |
| 5 | **Seam bleed** — the texture change overlaps the structural boundary rather than aligning with it (bar 19's doubling continues four sixteenths into bar 20) | **ABSENT in the VM.** Device spans are `start_bar: int` + `bars: int`. The entry renderer works in `Fraction` and could; the device schedule structurally cannot. |
| 6 | **Mode-shadow of an earlier entry** — restate an earlier transposition late with the third flipped | **ABSENT.** No entry ledger. `D.modulate` steps a fifth and that is the whole key vocabulary. |
| 7 | **Endgame moves** — head in contrary motion; the other voice stealing the subject's tail; a coda quoting the tail transposed | **PARTIAL.** `entry_renderer_treatments.py` has `inversion` (inverts the *whole* subject, not the head as a gesture) and `fragmentation` (head cells sequenced — related to the tail-theft but not it). `R.picardy` covers the raised final third. No coda-quote. |

### The design note

At the audit, three mechanisms kept the engine safe — `no_parallels`, `literal_repeat`,
and the fifths-cursor anti-repeat. They exist to stop a naive generator's failure modes:
droning octaves and copy-paste. **Two of them stood directly in the way of the two most
audible devices in this fugue.** (The fifths cursor has since been removed — row 4.)

They are correct as **floors** and wrong as **ceilings**. The fix is to scope them, not
weaken them, and both patterns already exist in the codebase.

### Architectural note

The devices split across two machines that do not currently meet:

- **`src/entry/`** — subject + countersubject as data, the treatments of
  `TREATMENT_VOCABULARY` (`common/domain_plan.py`: statement / inversion / stretto /
  fragmentation, and since the duetto the `mirror_stretto`), `Fraction` time.
  Fugue-shaped.
- **`src/device_schedule/`** — the `spin` and `pedal` realise policies plus the
  `D.close` cadence, five harmony
  ops, three develop modes, the carrier swap. Integer bar spans. **No notion of a
  subject entry at all.**

Devices 2, 4 and 5 live in the VM; 1, 6 and 7 in the entry renderer; 3 in neither.
Implementing the set touches both, which was the engine-unification work on
`workflow/todo.md` at the audit.

---

## 11. Limits

Everything marked as forced by the material rests on **one fugue**. BWV 855 is the only
two-voice fugue in the book, so there is no comparison case within the genre, and each
material rule in §7 could turn out to be "what this subject happens to allow" rather
than a general constraint.

The nearest test set is the **two-part Inventions** — not fugues, but the same two-voice
constraint with subject-plus-countersubject material, and already in the corpus.
Measuring against them is established practice here: at the audit,
`entry_renderer_treatments.py` justified its stretto no-breath rule with "0/22 bare
downbeats in the two-part inventions". Running §7's rules across the fifteen would separate the general
constraints from this subject's accidents.
