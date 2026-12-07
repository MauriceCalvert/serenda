# Design A — hand chords as MARKED SIBLING NOTES (scarlatti G3d)

*Record (2026-12-07):* one of three competing G3d proposals; the built design is `../design.md` (Design C as base).
Names proposed here only (`Note.rider`, `.chords`, `hand_chord_plan`, ...) were never built. Its citation keys point
at session scratch that was not kept; the studies are kept beside this file: `W1-NN` (`output/chords_study/wf1/NN_agentK.txt`)
is `W1-NN_agentK.md` (K = NN - 1), `W2-01` / `W2-02` are `W2-01_release.md` / `W2-02_release_verify.md`, `W3` is
`W3-01_layer_UNVERIFIED.md`; `design_scratch/*.py` and `_prompts/` were not kept. The capriccio's sequence stacks it
counts as a producer were deleted on 2026-10-09, and the genre is `essercizio` since 2026-10-11.

Designer A of three. Angle: extend the existing path. A chord stays what four live producers already
make: co-onset, same-voice, equal-duration sibling `Note`s. One defaulted bool on `Note` says which
sibling is NOT the line, so the line is never inferred from register. The shared chord path is fixed
once, for every producer.

Read-only work. Nothing under `src/ tests/ data/ docs/ workflow/` was edited. Two measurement scripts
were written to `output/chords_study/design_scratch/` (`m008_touch.py`, `g3c_eligible.py`) and run
read-only.

Citation keys. `W1-NN` is `output/chords_study/wf1/NN_agentK.txt` (01 checker, 02 LH study, 03
writers, 04 scarlatti path, 05 domain, 06 .note readers, 07 RH study, 08 hands/playability, 09 G3c vs
corpus, 10-13 verifiers, 14 critic). `W2-01` and `W2-02` are the release study and its verifier.
`W3` is the layer study, which is UNVERIFIED. `M-1` is `design_scratch/g3c_eligible.py` and `M-2` is
`design_scratch/m008_touch.py`, both run by me. Every `file:line` below was re-read in this worktree
(branch `s/scarlatti-chords` at `9630dcaee`).

---

## 0. Verdict

- **Representation.** A hand chord is N `Note`s sharing (voice, onset, duration). Exactly one of
  them is the LINE NOTE. Every other one carries `Note.rider = True`. The term "rider" is defined in
  section 3.
- **The line rule.** `theory/voice_line._chord_head` (`voice_line.py:23-35`) returns the one
  unmarked member and asserts there is exactly one. Today it returns the lowest. Every line reader
  already goes through that function: the checker, the artefact detector, and the cadence finals.
  So the line becomes explicit for all of them in one place.
- **The pitches are already Notes.** The writers (.note, .mid, MusicXML, LilyPond), `final_sonority`,
  `chord_not_stated`, `unrooted_arrival`, `pitch_field`, the part kinds, `range_guard` and hand reach
  all see riders today without change. A chord cannot be "hidden from the checker and Bob" by
  construction. That is the failure the operator refused for MIDI-only chords.
- **The round trip.** The .note format is unchanged: a rider is one more row. A `<stem>.chords`
  sidecar is written only when some hand chord's line note is not its lowest member. In G3d that
  means the scarlatti right hand, plus the capriccio arioso if Q1 below is approved. It names the
  line rows. `check_piece_cli` decodes it, so the re-read is lossless for everything `check_piece`
  reads.
- **The music.** Two pieces decide it:
  - a WHERE plan, mined (`hand_chords.yaml`) and drawn per piece on its own seeded streams, carried
    on `FigurePlan`;
  - a WHICH-PITCHES surface step, a sixth surface family `chords: lockstep_riders`, run after
    `beat_bass` and before `spell_and_emit`. It is a costed exhaustive search per run of chords:
    hard only on ERROR kinds and playability, costs read from the checker's own predicates.
- **The lines do not move.** The RH line and the LH bass are computed exactly as in G3c, and neither
  reads a rider. So G3d is additive: the G3c `.note` rows plus rider rows. The one predicted
  exception is a rare spelling suppression (section 13).

**Biggest weakness.** A rider is a full `Note`. Any reader that walks a voice's notes without
`voice_lines` will read a rider as the next melodic note. It misreads silently; it does not crash.
Section 9 lists every such reader I found. Missing one is the dominant risk of this design, where
the `Note.chord`-field design's dominant risk is the opposite: chord tones silently vanishing.

---

## 1. What the inputs establish, and what I found that they missed

The handoff's facts (`_prompts/continue_scarlatti_chords.md` items 1-8) hold on re-reading. Six
corrections and additions:

1. **A FOURTH live producer.** The capriccio's sequence section emits stacks as co-onset same-voice
   notes:
   - `common/domain_sequence.py:9` says "a two-note attack is two notes at one onset";
   - `Stack` is defined at `domain_sequence.py:18`;
   - `realizer/realize_sequence.py:28-31` emits them.

   W1-01 classed `sequence_plan` as "N voices". It is not.
2. **`close_pac` does not exist in `src/`.** `grep -rn close_pac src data` returns nothing. The
   sentence "close_pac and the held/pedal textures" in `notation_output.md:676` is stale: doc drift.
   The live producers are:

   | Producer | Code | Genre |
   |---|---|---|
   | Device D | `episode/pseudo_third.py:181` | duetto |
   | struck support | `realizer/realize_support.py:94-97` | capriccio |
   | arioso struck arrivals | `planner/arioso_struck.py:42-61`, `realizer/realize_chordal.py:29-33` | capriccio |
   | sequence stacks | `realizer/realize_sequence.py:28-31` | capriccio |

3. **Device D's double rides in the LOWER voice, a TENTH above the lower line.** See
   `pseudo_third.py:46-55`, `DIATONIC_TENTH_STEPS = 9`. The duetto is on the harpsichord
   (`data/genres/duetto.yaml:79`). A per-hand reach reading will therefore see a one-hand tenth of
   15-16 semitones, over any span 10 or 12. Today nothing judges it, because keyboard_2 has
   `hand_span: null` (`keyboard_2.yaml:15`).
4. **The raw harpsichord hand span has exactly one composing reader.** It is
   `composition_model/sectional_chordal.py:67-71`, `bass_window`, the capriccio's struck-support
   bass window. Every other span reader replaces it with a formation `hand_span` (`body_reach`,
   `playability_body_reach.py:44-61`). So writing the ruled 12 into `harpsichord.yaml:33,46` moves
   the capriccio (Q2).
5. **The publish bundle is an allow-list.** `publisher/publish.py:52-55` lists `.note .formation ...`.
   A `.chords` sidecar must join that list, or a published bundle loses its line rows. Two more
   consumers must carry the sidecar:
   - `assembly/section_join.join_notes`;
   - `tools/capriccio_fugue.py:122`, which re-checks joined capriccio works through
     `check_piece_cli`. It needs this only if the arioso change (Q1) is approved.
6. **`check_piece_cli` has never matched the compose gate in full.** It runs with no harmonic grid
   and no spans, `PAIR_DEFAULT`, and default ranges (`tools/check_piece_cli.py:72-73`). "Parity" can
   therefore only mean: the same `check_piece` arguments give the same faults on the in-memory notes
   and on the re-read notes. Section 5.6 defines it that way.

Two measurements of my own (M-1, the four G3c pieces in `output/g3c_base/`):
- RH onsets on the 8th grid whose line value is at least an 8th: 328 of 1123 (29.2%), in 150 of 258
  bars. Per piece: C/1 79 of 208, G/2 74 of 334, Am/2 74 of 334, Dm/4 101 of 247.
- LH eligible onsets: 498 of 675 (73.8%).
- LH pitch quartiles per piece 46-50 / 52-55 / 57-60; 19-34% of bass notes at or below MIDI 48.
- RH line minus LH top: p5 5-7, median 16-19 semitones.

---

## 2. Representation (one authority, L017) and the line convention

### 2.1 The data shape

`common/domain_note.py:20-44` grows one trailing defaulted field:

```python
    # A RIDER is struck WITH its part's line note: same voice, same onset, same duration (lockstep, G3d).
    # It is never a step of the line; the line note of a hand chord is its one member with rider=False
    # (theory.voice_line). Minted only by the emission tail's rider channel or a producer that mints its
    # own Notes; never inferred from register. vocabulary.md S5 "hand chord".
    rider: bool = False
```

- **Byte-safety.** W1-05 measured it: equality, `replace()` and pickle are unchanged with a trailing
  defaulted field, and an old pickle loads with the default. Hash values change, but the only Note
  hashing (`piece_checker_beat_octaves.py:177-179`) is set and dict membership, and its output is
  sorted by `t2`. No writer names the field, so the .note, .mid, sidecar and trace bytes are
  unchanged.
- **Size.** `domain_note.py` is 30/80 statements (M-2). This adds 1.
- **Ornaments.** `__post_init__` gains `assert not (self.rider and self.ornament)`: a rider carries
  no sign. A sign on the line note of a hand chord is refused at `realise_ornaments` (section 9.6).

### 2.2 The line rule (`theory/voice_line.py`)

`_chord_head(group, voice)` (`voice_line.py:23-35`) becomes:
- the members with `rider=False` must number exactly one, and that one is returned;
- every member's duration must equal the line note's (G3d is lockstep; this keeps the D008 refusal);
- a lone rider, two unmarked members, or zero unmarked members is refused, with a message naming
  the producer to fix.

A one-note group is returned unchanged, so a chordless voice reads byte-identically. `_line`'s
monophonic assert (`voice_line.py:49-53`) reads line notes only, as today.

New accessor beside it, one grouping and one authority:

```python
def voice_riders(*, notes: list[Note]) -> dict[int, dict[int, tuple[Note, ...]]]:
    """voice -> the line note's onset tick -> its riders, in pitch order (empty for a chordless voice)."""
```

Every SONORITY reader in section 5 reads `line note + voice_riders[v][onset]` through this accessor
and never regroups notes itself. Size: module 21 → about 30 of 80; `_chord_head` 4 → about 9 of 30
(M-2).

### 2.3 Why one bool and not a `Note.chord` field

- **One representation of a sounding pitch: a `Note`.**
  - A `Note.chord: tuple[(pitch, degree), ...]` field (designs B and C presumably) is a second
    representation of the same fact. W1-03 risk 1, W1-05 risk "TWO REPRESENTATIONS", W1-14
    question 1.
  - Under it, the four live producers must migrate, or every sonority reader must expand two
    shapes.
  - The .note round trip produces siblings again in any case (W1-06 item 2). So the field design
    needs an expansion seam at every reader of sound: `driver_outputs._score_render_events`, the
    humanise sidecar, `score_source`, `range_guard`, `part_slices._top_line`,
    `piece_checker_final`, the surface contracts (W1-05 summary item 4). A forgotten expansion
    drops the chord from Bob's .note, which is the refused failure.
- **The line is the only thing the existing form cannot say.** The bool says exactly that and
  nothing more.
- **It does not preclude the next stage.** A held tone with its own release (R2, W2-01 section 3)
  is a rider whose duration differs from its line note's. A layer with its own rhythm (M2, W3) is a
  marked note with no co-onset line note.
  - Both are Notes already: a Note has its own onset and duration.
  - The next stage relaxes two asserts in `_chord_head` (equal duration; must co-onset a line note)
    and teaches `chord_group` and LilyPond a second voice.
  - A tuple field of pitches would have to grow durations, then onsets, and would become a second
    Note.

### 2.4 Why not a rule derived from the formation function

The tempting rule: `function: line` reads the top member, `function: foundation` the bottom
(`keyboard_2.yaml:10-13`). It fails three of the four live producers' own intent, and it fails
Scarlatti:
- **Arioso.** The arioso's rider is an octave BELOW the foundation's planned bass
  (`arioso_struck.py:39-61`; its docstring, lines 12-13, says it "moves no line"). A bottom rule reads the
  double as the bass line, which is today's misreading.
- **Sequence stacks.** These sit in a lead part (`sequence_plan.py:3-6`, "the lead, the inner parts
  ..."). A top rule would change today's reading of every capriccio sequence stack.
- **Scarlatti's own right hand.** The top is only modestly the line:
  - top 61.6% per-sonata median of one-sided step connections (W1-07 section a);
  - the bottom is nearer the neighbours 57.2% (W1-10 flaw 2; W1-12 flaw 1);
  - the RH top is an expert non-member in 25% of struck chords (W1-08);
  - the release study's C gestures put the moving line BELOW a held top (W2-01 section 1, 19.3% of
    3/8 upper simultaneities).

  The next stage needs a line that is not the top, and a register rule would forbid it.

Only the producer knows which of its notes is the line, so the producer says so.

### 2.5 What each existing producer declares

| producer | rider(s) | line note | reading vs today |
|---|---|---|---|
| Device D `pseudo_third.py:181` | the tenth-above double, minted directly as `Note(..., rider=True)` | the lower line (lowest) | unchanged |
| struck support `realize_support.py:94-97` | the strike's members above `strike.bass` | the bass (lowest) | unchanged |
| sequence stacks `realize_sequence.py:28-31` | every stack member but the producer's declared line; the mined `Stack` has no line identity, so it declares the stack's LOWEST, exactly the reading certified since S6q.2 | lowest | unchanged |
| arioso struck `realize_chordal.py:29-33` | the octave-below double from `struck_arrivals` | **the planned bass, the UPPER of the two** (its own docstring) | **changed** at each struck arrival (Q1) |
| scarlatti G3d (new) | RH: tones below the line; LH: tones above the bass | RH: the TOP; LH: the bass (lowest) | new |

If the operator declines Q1, the arioso declares the lower octave as its line. That reproduces
today's reading byte for byte, as an explicit declaration recorded in `toccata_implement.md` S4f
item 5.

### 2.6 How riders reach a Note: the emission rider channel

RawNote stays a 4-tuple: 72 files unpack it (W1-05). `emission/emit.py` gains:

```python
@dataclass(frozen=True)
class Emission:
    """A span realizer's pre-spelling output: the voices' lines and, per voice, the riders struck WITH a line
    note at that note's onset and duration (same tuple shape, natural MIDI + degree)."""
    raw: RawVoices
    riders: RawVoices = field(default_factory=dict)

def spell_and_emit(raw: RawVoices, harmonic_grid: HarmonicGrid, riders: RawVoices | None = None) -> list[Note]:
```

- **Asserts.** Each rider's (onset, duration) equals exactly one line entry of its voice. A rider's
  natural MIDI is never its line note's (W1-08: 0 of 6150 unisons inside struck chords).
- **Minting.** Riders come out as `Note(..., rider=True)` with the rider tuple's own degree.
- **Byte-identity.** `riders=None` or `{}` is the identity path, byte-identical.
- **Size.** `emit.py` was added 2026-06-24, so the module is grandfathered. `spell_and_emit` is 11
  statements → about 17.
- **Sectional realizers.** `composition_model/sectional.py:42-43,130-133` dispatches four
  realizers. All four return `Emission`: `realize_sweep` returns `riders={}`; support, chordal and
  sequence move their members out of `raw[voice]` into `riders[voice]`.

---

## 3. Naming (vocabulary.md wins)

`chord tone` and `chord member` already mean members of the SLOT's chord: 133 and 32 files in
`src/`, e.g. `assert_accompaniment_chord_tones`, `chord_tone_degrees`, vocabulary.md:264's "Opening
member" (W1-14). They may not be reused. `rider` occurs nowhere in `src/` (grep; the one hit is the
substring of "Frideric" in a YAML).

New entries in `docs/Tier1_Normative/vocabulary.md` §5, after **Part** (line 171):

- **Hand chord** — one part's simultaneous gesture: its LINE NOTE struck together with one or more
  RIDERS, all released together (G3d: lockstep). *"A chord is one harmonic gesture, not N voices"*
  (operator 2026-10-09). A hand chord is never a voice, never a line, never two parts. It is NOT
  the slot's chord (the harmony; a "chord tone" is a member of that). It is NOT the engraver's
  notational chord either: `output.chord_group` groups any same-(onset, voice) notes and anchors the
  stem on the lowest, a notation fact (notation_output.md S3.10) that does not say which note is
  the line.
- **Rider** — a note a part strikes WITH its line note: same voice, same onset, same duration. It
  has its own pitch and degree and belongs to the part, but it is never a step of the part's line.
  Line readers skip it; sonority readers include it. `Note.rider`.
- **Line note** — the one non-rider note of a hand chord: what every line reader reads.
  `theory.voice_line` calls it the group's "head". In the scarlatti genre "head" also means the
  subject's Kopfmotiv, so documents say "line note".

Docstrings that say "double-stop" for the composed chord are restated in these terms:
`voice_line.py:3-7`, `piece_checker_timeline.py:28-37`, `humanisation/chords.py:3-6`,
`pseudo_third.py:5-10`, `realize_support.py:10-12`. "Double-stop" stays the CORPUS and bowed term
(`analysis/*`, `corpus_check.py`).

---

## 4. Degree and spelling

### 4.1 A degree per rider, minted from the chord member's LETTER

Facts:
- About 5-11% of chord tones are outside the local key or not derivable from semitones:
  - W1-02: 5.1% LH not derivable from the semitone distance;
  - W1-07: 7.5% of RH dyad bottoms outside the local key, 73% of them under applied labels;
  - W1-09: 8.8% RH and 7.1% LH line-to-tone intervals that are tritones or augmented/diminished.
- `spell_voice` takes the letter from (degree, local_key) (`output/spelling.py`) and asserts
  degree 1..7.
- `degree_in_key` maps a raised chromatic to the degree below (`realize_degree.py:17-20`), and so
  does `chord_tone_degrees` (`surface/arioso_voicing.py:26-42`).

So both helpers mis-letter a LOWERED member. bII in C (Db, F, Ab) comes out C#, F, G#. I traced
this through `arioso_voicing.py:35-41`: Db is found as C raised, Ab as G raised.

New pure module `theory/chord_member_degrees.py`, about 30 statements:

```python
def member_letters(*, slot: HarmonicSlot, local_key: str) -> dict[int, int]:
    """Each slot chord pc -> its LETTER as a 1-based degree of *local_key*: the root's letter read off the
    NUMERAL (definitions.md S Roman Numerals: a flat prefix bII/bIII/bVI/bVII names the degree lowered;
    an applied X/Y counts X in Y's scale; '#IV', which constants_form.py:151 admits, the degree raised),
    then each member stacked by letter from the root's interval: 3-4 st +2, 6-8 +4, 9-11 +6, 1-2 +1, 5 +3.
    Every chord pc must map; an unmapped pc is refused (a numeral the grammar does not admit)."""

def rider_tuple(*, letter: int, pc: int, below: int, local_key: str, slot: HarmonicSlot) -> tuple[int, int]:
    """(natural MIDI for the raise engine, degree) of the rider of pitch class *pc* on *letter*. A natural member
    is its own letter. A RAISED member is its letter's natural, which the engine raises (pc - 1 in
    raised_natural_pcs, asserted). A LOWERED member (Db on letter D) is the natural a semitone below (C), which
    the engine raises to Db, carrying the LOWERED letter's degree: S4.1-1's 'a chromatic note carries its
    TARGET's degree', so spell_voice folds alter -1, a flat (spelling.py: 'a lowered one -1 automatically')."""
```

- **Why bII spells flat.** A Db rider is (natural 60, degree 2). The engine raises 60 to 61 because
  `alterations_from_chord` puts (61 − 1) % 12 = 0 in `raised_natural_pcs` (`grid_harmony_spelling.py:55-57`
  documents that construction). `spell_voice` letters it D with alter −1, giving Db. It respells
  sharp only if the next onset rises a semitone, which is the S4.1 rule.
- **Applied chords, the 5-7% that matter most.** V/V in C gives D (letter 2), F# (letter 4,
  natural F raised), A (letter 6). Applied labels hold 73% of out-of-key RH bottoms (W1-07), and
  this handles them without guessing.
- **Non-member passing riders** (a parallel 3rd or 6th under a passing line note, 16.8% of gesture
  dyads, W1-07 section c) take the diatonic letter (line letter − 2 or − 5) at its natural pitch.
- **Key.** A rider is minted in the SAME key as its line note, `frame.local_keys[i]`, and is stamped
  with the same `local_key` (`surface_render.py:115`). W1-02: all chord tones share the bottom's
  local key, 0 exceptions. The dominant-prep re-key mismatch between `frame.local_keys[i]` and
  `spec.from_key` (W1-04 risk 7) is the line's existing condition. A rider inherits it exactly; it
  is not made worse and is not addressed here.
- **Not addressed.** A LINE note on a lowered chord (a melody Db over bII) still letters sharp
  through melody_fill's positions. That is pre-existing, outside riders, and G2's harmony to decide.

### 4.2 Riders spelled in the same `spell_lines` call, never as line neighbours

- **The defect today.** `spell_line`'s passes read `midis[i+1]` (`grid_harmony_spelling.py:88-113`),
  as do `_revert_augmented_seconds` (241-261) and `_leads` (145-149). A co-onset member appended to
  a voice's list (`realize_support.py:97`, `realize_chordal.py:32-33`) is therefore spelled as the
  line's neighbour, and it bends the line's own raises. W1-04 gives an A-minor example:
  - a G# member followed by the line's F reverts the member to G over E major;
  - a line F→G# separated by a member loses its melodic-minor raise.

  The toccata survives only because its support members are never raised naturals (W1-04, W1-14).
- **The cure.** Riders join the coordinated call: they take part in the cross-voice suppression and
  never in neighbour logic.
- **Size.** `grid_harmony_spelling.py` is NEW (2026-07-05) at **79/80** statements (M-2; W1-14
  agrees). So the call moves.

New module `theory/grid_harmony_coordinate.py`. `spell_lines` (17 statements) and `_sounds_natural`
(2) move there verbatim; `grid_harmony_spelling.py` drops to about 60/80. It is extended:

```python
def spell_lines(lines, grid, riders: list[list[tuple[int, Fraction, int]]] | None = None
                ) -> list[list[int]] | tuple[list[list[int]], list[list[int]]]:
```

The return type above is illustrative. The real signature keeps `spell_lines(lines, grid)` and adds
`spell_lines_and_riders(lines, riders, grid)`. Both share one private fixpoint; with no riders it is
the old code path, byte-identical. Each rider is (natural MIDI, onset, index of its line note).

The rider raise rule, the one new piece of L025:
1. **The OCTAVE rule.** A rider whose natural pitch class equals its line note's natural pitch class
   (an octave doubling) takes the line note's CURRENT raise. It is re-read on every fixpoint pass,
   so a suppressed line raise drops its octave with it.
   - Today the arioso's octave of a raised bass is spelled as a separate neighbour, and the pair
     could come out G#3 and G2 (W1-14 asks for a repro).
   - Section 11 makes this a must-reject fixture, and S0a's census measures whether any capriccio
     .note shows such a split.
2. **Otherwise** a rider is raised iff `nat % 12 in slot.raised_natural_pcs and (nat + 1) % 12 in slot.chord_pcs`:
   the harmony asks.
   - The difference from `spell_line`'s pass 1 is deliberate. Pass 1 also raises where the raised
     form is not a chord pc: the W3 forward raise of `harmonic_planner_resolve._forward_raises`, V/II
     in C declaring F# (`grid_harmony_spelling.py:58-64`).
   - A rider is a chord member (or a diatonic parallel), so raising it out of its own chord is
     always wrong.
3. **Suppression.** In the fixpoint (`grid_harmony_spelling.py:316-330`, moved), a rider's raise is
   suppressed by a natural of the same pitch class sounding in the slot window: any line or any
   rider, any voice, not itself. A rider's natural form suppresses other raises, exactly as a line's
   does: OD-3, one mode per slot.
4. **Never a neighbour.** A rider never enters `spell_line` or `_revert_augmented_seconds`.

**What G3d does not address.** A cross relation INSIDE one hand: a rider G# while its own line
sounds G natural in the same slot. Rule 3 already suppresses it during spelling. Whether a
within-hand relation is a FAULT was never measured on scarlatti.db (W1-14 question 6), so the
checker gains no within-hand kind.

---

## 5. Checker

### 5.1 Two readings, one accessor

- **LINES**: `by_voice = _split_by_voice(notes)` (`piece_checker.py:192`), unchanged in code, now
  explicit in meaning.
- **SONORITY**: `riders = voice_riders(notes=notes)`, computed once in `check_piece`. That is 1 new
  statement: `check_piece` goes 28 → 29. The module was added 2026-06-10 and is grandfathered, but
  the comments in it (`piece_checker.py:211-212,278,293`) treat 30 as the cap. Every rider-aware
  kind receives `riders` as an argument and reads `line + riders` through it. With no riders,
  every reading is the old one.

### 5.2 Kinds that read LINES only, and why

| kind | where | why it stays on lines |
|---|---|---|
| `parallel_perfect` (D013), `beat_octaves` (W4), `metric_parallels` | `piece_checker.py:213-215` | D013 is defined "between voices" (laws.md:33), and a rider is not a voice. Scarlatti keeps outer lines clean (line-to-line 0.4% of chordal pairs) and writes chord-tone parallels freely: cross-hand 4.5% (79% octave doublings), in-hand 5.4% (W1-08 h; W1-12 claim 7 verified). Reading riders would multiply warnings about 7× on his routine writing (W1-01 risk 4: 218 of 2528 vs 31). |
| `literal_repeat`, `bar_shape_repeat` | `piece_checker.py:200-209` | A literal melodic loop is a loop whatever its riders do; riders can neither cause one nor rescue one. Riders change only with the plan, so a restated bar restates its slots at most (section 7.3). |
| the treatment and leap tests of R015, `masked_resolution`, `exposed_second`, `struck_second` | own modules | A rider has no conduct of its own. Its approach and departure are its line note's gesture (W1-01). |

### 5.3 Kinds that read the SONORITY, and the rule each applies to riders

ERROR kinds. A generator is HARD on these.

| kind | module | rider rule | today |
|---|---|---|---|
| `range` | `piece_checker_geometry.py` `_check_ranges` (10 statements) | every rider inside `PairScope.range_of(voice)` | riders unchecked; only `range_guard` at render |
| `unwarranted_chromatic` | `piece_checker_chromatic.py` `_check_chromatic_warrant` (16) | `pitch_is_licit(rider, slot, into_slot=_ascent_slot(line, i))`. The ascent direction is the LINE note's: the gesture moves as one, and a parallel 3rd or 10th rises with its line. Harmonic warrant only; a rider has no stepwise neighbour, so there is no figural warrant. | unchecked |
| `unresolved_struck_second` | `piece_checker_struck_second.py` `_pair_faults` (14), `_steps_on` (5) | across VOICES only: a literal 2nd struck together between any sounding member of voice A (line or rider) and any of voice B. A rider "steps on" when its voice's next attack (line or rider) holds a pitch within 2 semitones: the chord moving as voices, as `support_plan` pairs members "low to low" (W1-01). | unchecked |
| `final_sonority` | `piece_checker_final.py:56` `_final_pitches` | none needed: it already reads every pitch (raw notes) | already sees riders |

An INTRA-hand 2nd (an acciaccatura) is not this kind. Scarlatti writes one in 6.0% of LH chords and
1.4% of RH chords (W1-01 risk 3). The G3d rider candidate set (section 8) contains no 2nd, and no
intra-hand rule is added without a ruling (W1-14 question 8).

The cadence-scoped kinds are ERRORs inside an authentic cadence span:
- `unprepared_dissonance` (R015): a pair involving a rider is licit if (a) it is consonant once
  every sounding rider, the same hand's included, joins `other_pitches` for the 6/3 relaxation
  (`piece_checker_consonance.chord_context_consonant`); or (b) the other member is a line note its
  `_justified_index` clears; or (c) both pitch classes are in the slot's `chord_pcs`. (c) needs
  `harmonic_grid` passed to R015; `check_piece` holds it. These are W1-01's rules.
- `masked_resolution`: the other voices' riders join `sounding` as maskers and dissonance
  candidates. The same hand's riders end with the gesture and are excluded.
- `exposed_second_over_sustain`: riders join on both sides. An attacking rider is resolved if its
  hand's next attack holds a pitch within a step.

For scarlatti these three are exercised by NO piece. Riders live only in figuration spans, and the
cadence stamps sound soprano plus bass alone (`cadence_render_pipeline.py:289,302-306`, W1-04). They
are included so the capriccio and duetto riders that fall in a cadence window stop being invisible
to an ERROR gate, which they are today. Whether that surfaces faults is S4a's census.

WARNING kinds. A generator pays one cost unit for each.

| kind | rider rule |
|---|---|
| `voice_crossing` (L004) | the hand ENVELOPE: the upper part's lowest sounding pitch (line + riders) below the lower part's highest. This needs a helper beside `_persistent_relation_faults`, which is at 26/30 (M-2). |
| `voice_unison` | the two sonorities share a pitch: one key in two hands. The generator treats it as playability, HARD (section 6). |
| `exposed_second` | pair every sonority member across hands; a rider's leap isolation is its line note's |
| `cross_relation` | riders count as raised and as natural candidates ACROSS voices; no within-hand reading (4.2) |
| `chord_not_stated` | a rider's pitch class counts as heard. `_monophonic` (`piece_checker_harmony.py:72`) exempts only a slot where one voice sounds AND it carries no riders. |
| `unrooted_arrival`, `monotone_pitch_field` | none: they read raw notes already. An LH rider BELOW the line (the arioso) is acoustically the lowest pitch, and these read the lowest SOUNDING pitch, which is right. |
| `hand_reach` | the per-PART reading of section 6, added to `hand_reach_faults` (`piece_checker_hand_reach.py:21-28`) |

### 5.4 Pricing a rider-made parallel or doubling (fault_cost)

"Veto-or-cost is read from the checker's own severity" (`fault_cost.py:1-3`; way_of_working "Out of
the rut" 2). The checker reports parallels between LINES only (5.2), so a rider-made parallel is not
a checker fault. Under the 2026-10-07 ruling a generator prices only what the checker reports or
what a listener named. No listener has named a rider parallel:
- Bob's G3 FLAW "downbeat octaves and twelfths between the hands" (`scarlatti_genre.md:300`) was
  between the LINES;
- Scarlatti writes rider parallels at 4.5% and 5.4% (W1-08 h).

**G3d therefore does not price rider parallels or doublings.** That includes the doubled leading
tone: 6.6% of leading-tone onsets are doubled across hands, in V and vii° (W1-08 h).

The seam is designed in. The rider search's cost function takes any raw-predicate fault and reads
`fault_cost.is_hard_kind(f.kind)`: `parallel_perfect` → False → one cost unit. So a listener-named
rider parallel becomes a cost by passing `find_pair_parallels(rider_line, other_line)`, with no
second authority.

**What this does not address.** If Bob names audible octave doublings in the LH octave runs, the
first G3d answer is that cost. The prediction (section 13) expects them at about Scarlatti's rate.

### 5.5 Severities and new kinds

No new kind. Each rider reading extends an existing kind, so `constants_piece.py`'s partition
assert (`constants_piece.py:161-193`) is untouched. The per-part hand reading files under the
existing `hand_reach` (WARNING).

### 5.6 The .note re-read parity

`tools/check_piece_cli.load_note_csv` (`check_piece_cli.py:33-49`) builds one Note per row with
`rider=False`. It then calls the shared decoder `output/chords_sidecar.read_riders(note_path, notes)`:

> For each co-onset same-track group of two or more rows, the line row is the one the `.chords`
> sidecar names, or the LOWEST row if the sidecar names none in that group. Every other row gets
> `rider=True`. A sidecar row not inside such a group is refused, as is a group with two named rows.

**The parity definition.** For a piece P, let `N` be P's in-memory notes and `R` be
`load_note_csv(write(N))`. Then `[(n.pitch, n.onset, n.duration, n.voice, n.rider)]` of N and of R
are equal as multisets, and `check_piece(N, A) == check_piece(R, A)` for any argument set A.
`degree` differs (the CLI fills 1), but no checker kind reads it (L025, finding 0179, W1-01). The
test lives in `tests/check_piece_cli_test.py` (section 11).

The pre-audition loop gate (`tools/research/repetition_load.load_note`) keeps its documented "chords intact"
reading (`checker/repetition.py` `find_loops`). That divergence from the in-process line gate exists
today for every chorded genre; it is not widened and not addressed (W1-06).

---

## 6. Playability

Rulings and data:
- **Span.** Operator ruling 2026-10-09: 12. It becomes `harpsichord.yaml:33,46` `span: 12`, with
  the header comment (lines 4-11) restated: the general span IS R8's 12 now. The capriccio's
  `bass_window` reads it (section 1 item 4; Q2).
- **Max simultaneous.** Stays 3 (`harpsichord.yaml:30,43`). It covers 94% of LH and 98% of RH chord
  sizes (W1-01). G3d plans at most line + 2 riders (LH) and line + 1 (RH).
- **keyboard_2.** `hand_span: null` stays (`keyboard_2.yaml:15`). Its meaning is "several parts per
  hand", and `formation_rules.py:93-95` admits a `hand_span` only for 3+ parts. The per-hand check
  reads the PART's own actuator instead (W1-01 consumers, `keyboard_2.yaml` row).

New module `playability/playability_part_reach.py`, about 25 statements:

```python
def part_reaches(scoring: Scoring) -> tuple[PartReach, ...]:
    """Every part that rides ONE hand of a body no hand_span governs: its voice and that hand's reach (the
    instrument's actuator span and max_simultaneous; the body's WHOLE compass, as `_whole_compass` rules a hand's
    declared range a planning split, playability_hand_reach.py:57-64)."""

def part_reach_faults(*, notes: list[Note], parts: tuple[PartReach, ...]) -> tuple[tuple[Ticks, int, tuple[int, ...]], ...]:
    """(onset, voice, pitches) wherever a part's own sounding pitches (line + riders) cannot be held by its hand
    (`ActuatorReach.can_hold`: count, span), plus every onset one key is asked of two parts of the body."""
```

| constraint | generator (rider step) | checker |
|---|---|---|
| per-hand reach: line + riders ≤ 3, spread ≤ 12 | HARD (`can_hold`). Playability is hard whatever the checker tier (`fault_cost.py:12-14`). | `hand_reach` WARNING via `part_reach_faults` added to `hand_reach_faults` |
| rider inside its OWN hand's declared range | HARD. This is L003 born-in-compass: `range_guard.assert_in_range` (`surface_render.py:106`) already refuses a rider outside the hand's Instrument range, the actuator block (`driver_capability.py:103-124`). | `range` ERROR (union compass) |
| no key shared by the two hands (held notes included) | HARD (physical: one key) | `voice_unison` WARNING plus the one-key reading |
| gap between hands | measured likelihood tiebreak only. Gap p5 3, median 12 in 3/8 (W1-08 c); LH chord top 9 semitones under the RH lowest (W1-02 e). Not a checker kind, so not a cost unit. | — |
| crossing at a chord onset | one cost unit (`voice_crossing` is a WARNING; L004 "a COST, never a veto"). 3/8 corpus: 2 of 1886 (W1-08 c). | `voice_crossing` (envelope) |

`Instrument.monophonic` is hard-coded `True` at `driver_capability.py:113`, and nothing reads it
(grep: only `dto_builders.py:81`; `playability.md` lists it as inert). It becomes
`monophonic=int(block["max_simultaneous"]) == 1`, which is truthful and byte-identical because it
has no reader. `part_instrument` stays at 8/30 statements.

What playability does not address:
- RH tenths (15-16 semitones), 3.6% of 3/8 struck RH chords. 98 of the 112 wide cases occur only
  with the LH silent, i.e. two hands on one staff (W1-08 b). G3c's LH never rests, so G3d excludes
  them.
- Total two-hand span (p95 34, W1-08 b): G3c's lines already sit inside it.

---

## 7. The plan (the music): WHERE riders go

### 7.1 Where the decision lives, and why

- **WHERE and HOW MANY: the planner.** A005: RNG only in the planner. The decision is drawn once per
  piece in `planner/hand_chord_plan.py` on two NEW salts, `_UPPER_SALT = 929` and
  `_LOWER_SALT = 937`. The figure plan's 911 and 919 stay untouched (`figure_plan.py:31-32`;
  `constants_form.py:118-134`'s one-stream-per-axis rule), so roles, cells, shifts and lower cells
  are bit-identical.
  - **Carried on** `FigurePlan.hand_chords: HandChordPlan | None = None`
    (`common/domain_figure_plan.py:21-29`). Only scarlatti builds a FigurePlan.
  - **Drawn in** `figure_plan_for_piece` (`figure_plan.py:97-100`, 2 statements → 4) when the
    slice holds `hand_chords.yaml`. `PeriodicModel.build_spans` traces it as an `L1 Hand chords`
    line (`periodic.py:371`; module grandfathered).
- **Pre-grid is enough.** The plan is drawn before `plan_harmonic_grid` (`periodic.py:371` vs 397).
  Nothing in it needs harmony:
  - riders live only in figuration spans, so "cadence arrivals thinner" and "final arrival one note
    per hand" hold by construction — the stamps sound soprano + bass (W1-04);
  - eligibility is a property of the drawn cells;
  - the class of an LH passage is drawn, and the register decides its realisation at the surface.
- **WHICH PITCHES: the surface step** (section 8).

### 7.2 What is mined (R10: study → rules → compose; composing never reads a named sonata)

`tools/research/mine_keyboard_texture._staff_bars` (`mine_keyboard_texture.py:35-51`) keeps only the line:
`max` midi for the upper staff, `min` for the lower. It is the line reader of the figure plan and
stays byte-identical, so `figure_plan.yaml` does not move. Chord facts come from a NEW pure analysis
`analysis/hand_chord_texture.py` and a NEW miner `tools/mine_hand_chords.py`. They read
`corpus/scarlatti.db` (`mode=ro`) per staff and per onset group, with every pitch and every
`release_tick`, and write `data/mined/scarlatti_binary/hand_chords.yaml`.

Definitions, each the draw's own:
- **Line note.** The top row of an upper-staff onset group, the bottom row of a lower-staff one.
  This is the `_staff_bars` convention, so the figure table and the chord table describe the same
  line (W1-07 implication 2).
- **Lockstep chord.** Two or more DISTINCT pitches with `release > onset` and one shared
  `release_tick`. That excludes the 215 zero-gate same-pitch duplicates (W1-10 to W1-13; W2-01).
  Tolerance is 0 ticks (W2-01: identical counts at 0 and 90 ticks).
- **Hand-safe filter.** Upper-staff facts are taken only where the lower staff SOUNDS at the onset.
  Where it is silent the staff is often two hands: RH lockstep share 39% there vs 87% (W2-01
  section 4), span over an octave 22% vs 1%, and the K21 and K7 passages (W1-11 flaw 1). G3c's LH
  never rests.
- **Eligible onset.** On the 8th grid of the metre AND the line note's inter-onset value at least
  an 8th.
  - RH: chords sit on the 8th grid 92.8%, the chord rate on 16th IOIs is 7.6% vs 32.9% on 8ths,
    and lockstep chords are almost never off the 8th (W1-07 b; W2-01 section 5).
  - LH: 95.7% of chords are on the 8th grid, and the six-16ths cell carries 1 "chord" in 1722
    onsets, which is itself a layering artefact (W1-02 b; W1-10 claim 3).
- **Eligible bar.** A bar with at least one eligible onset in that hand. **Chord bar.** An eligible
  bar with at least one lockstep chord on an eligible onset.

The table, per metre and per hand (upper | lower):

| key | content | source / prior measurement |
|---|---|---|
| `rows` | one anonymous row per sonata with at least `min_bars` eligible bars, holding the counts `(stay_n, stay_hits, enter_n, enter_hits)` for P(chord bar \| previous eligible bar chorded) and P(chord bar \| previous eligible bar plain), plus (lower only) `(two_n, two_hits)` for two riders vs one and `(octave_n, octave_hits)` for the octave class. Sorted by counts, no K numbers. | per-sonata spread (W1-07 g; W1-02 g); pooled persistence 73.5% vs 11.7% RH, 82% vs 4% LH onsets (W1-07 e; W1-02 f), whose clustering is genuine against a within-movement null (W1-11 claim 8) |
| `subsets` | per eligible-onset SIGNATURE of a cell (the positions of its eligible onsets): the counts of each non-empty chorded subset among chord bars | three 8th dyads = 19.3% of RH chord bars (W1-07 d); `C . C . C .` 8.0% of LH bars; the downbeat of an LH chord bar is a chord 92% (W1-02 b) |
| `restated_slots` | among restated bars (`analysis.keyboard_texture.classify` on the line) after a chord bar: same chorded slots vs other | 135 of 179 = 75.4% (W1-07 e) |
| `upper_interval_by_role` | counts of the interval below the line (3rd, 6th, 8ve, 5th), by line role (R, 3, 5, 7, non-member). Role from `tScoreChord` root_pc + chord_type. | R: 6th 60.2%, 8ve 24.8%; 3: 3rd 62.5%, 6th 21.2%; 5: 3rd 69.4%; 7: 3rd 82%; non-member: 3rd 58.6%, 6th 33.3% (W1-07 c, n=1038) |
| `lower_class_register` | per LH class (3rd/6th, octave, 5th, triad): counts of the bass in register bands | octave bottoms 45 [41, 48], 3rd/6th 60 [56, 64], 3+ notes 58 [52, 62] (W1-02 e; W1-10 claim 9) |
| `run_kept` | consecutive chords in a run keeping the interval class | RH 61.9% (W1-08) or 69.8% re-measured (W1-13 claim 8); LH class kept 83.4% (W1-02 f) |

**R10.** The draw takes ONE anonymous row per hand. The RH row and the LH row are drawn
INDEPENDENTLY, on two streams, so no piece reproduces any one sonata's joint profile. A row is a
measured statistic, not a sonata's notes. The anonymity lives in the table's format (no K numbers),
and `tests/hand_chord_texture_test.py` asserts that format.

The miner must cover every cell the figure plan can draw. `hand_chord_plan_load` asserts that every
cell of `figure_plan.yaml` for the metre, in both hands, has a `subsets` entry. The only-empty entry
means "never chorded", which a six-16ths cell is. This is the no-fallback rule: an unmeasured cell
is refused at load, never defaulted.

### 7.3 The draw

`planner/hand_chord_plan.py`, `draw_hand_chord_plan(*, table, plan: FigurePlan, seed) -> HandChordPlan`,
about 45 statements. Per hand, on its own `random.Random(seed + salt)`:

1. `row = rng.choice(table.rows[hand])`. The piece's chord habit is one measured sonata's: its own
   persistence and entry rate, hence its own density. This reproduces the per-sonata spread with no
   derived formula. The spread is wide: RH chord-bar share median 25.3% [7.5, 42.0]; LH 18.8%
   [8.9, 35.5]; 5 of 22 sonatas under 2% RH chords (W1-07 g; W1-02 b).
2. Walk the piece's ELIGIBLE bars in order; ineligible bars are skipped. The first bar is chorded
   with P(enter); each later one with P(stay) or P(enter) given the state before.
3. In a chord bar, pick the chorded subset by `subsets[signature]`. A RESTATE bar after a chord bar
   instead keeps the previous bar's indices with P(`restated_slots`). A restated bar's cell equals
   the bar before's (`domain_figure_plan.py:47-48`), so the indices map 1:1.
4. LH only, at a passage start (a chord bar after a plain one): draw two riders vs one with the
   row's `two` share, and the octave class with the row's `octave` share. Both are kept through the
   passage: class kept 83% (W1-02 f). Octaves are a few sonatas' habit — the top 5 hold 82% in 3/8
   (W1-02 d) — which the per-piece row reproduces.

```python
@dataclass(frozen=True)
class HandChordPlan:                                   # common/domain_hand_chord.py, ~22 statements
    upper: tuple[tuple[int, ...], ...]   # per piece-bar: indices into FigurePlan.cells[bar] whose line note takes ONE rider
    lower: tuple[tuple[int, ...], ...]   # per piece-bar: indices into FigurePlan.lower_cells[bar] whose bass takes riders
    lower_size: tuple[int, ...]          # per piece-bar: riders on each chorded bass onset (1 or 2; 0 where none)
    lower_octave: tuple[bool, ...]       # per piece-bar: the passage draws the octave class
```

`FigurePlan.__post_init__` (13 → about 15 statements) asserts alignment, and that every index points
at an ELIGIBLE onset of its cell. So the plan cannot schedule a rider on a 16th: a must-reject
fixture.

**What the plan does not address:**
- **Both hands at once.** It is rare (1.2% of 3/8 onsets; 33 of 66 sonatas never do it) and sits on
  downbeats (×3.2) (W1-08 d). The two streams are independent, so the joint rate is their product,
  about 1-3% of onsets. The downbeat enrichment is not modelled.
- **RH triads and 4-note chords** (8% of RH chords).
- **The LH-silent textures**: 47% of RH chords pooled sound with the LH silent, concentrated in a few
  sonatas (W1-09; W1-12 claim 4).

---

## 8. The surface step: WHICH pitches, and `beat_bass`

### 8.1 The sixth family

- `common/domain_surface.py:19-25` `SurfaceRecipe` gains `chords: str`. Only `scarlatti.yaml:28-33`
  declares `surface:` (grep).
- `surface_recipe_from_block` reads `fields()`, so the key becomes required for every surface block.
  That block is scarlatti's alone, so nothing else moves, and a must-reject fixture is added (W1-04).
- `scarlatti.yaml` gains `chords: lockstep_riders`.
- `surface_algebra.md` §3-4 gains the family, and its "the tail is fixed" sentence (line 213)
  states the rider channel.
- NEW `surface/surface_riders.py`: `CHORDS = {"single": no_riders, "lockstep_riders": lockstep_riders}`.

`render_surface` (`surface_render.py:67-115`, 20 → about 23 statements; module 29/80):

```python
    lower = ...accompaniment...                                   # beat_bass, unchanged (line 95)
    riders: RawVoices = _select(table=CHORDS, key=recipe.chords, family="chords")(
        lead=lead, lower=lower, span=spec, frame=frame, grid=harmonic_grid, scoring=scoring)
    ...contracts on lead/lower, unchanged...
    notes = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid, riders=riders)
```

### 8.2 `beat_bass` is untouched, and that is the point

- `beat_bass` reads `events = sorted(lead)` (`surface_beat_bass.py:44`). The gait's
  `_mel_pitch_at` takes the last-sorted tuple per onset (W1-04, `gait_melody_walk`). Riders are NOT
  in `lead`, so the bass search sees exactly G3c's one RH pitch per onset and returns the same bass.
- `introduced_parallels` (`surface_contract.py`) and `assert_lead_in_band` /
  `assert_accompaniment_chord_tones` read lead and lower only, unchanged.
- Riders are certified against BOTH hands' final notes inside the rider step (8.3).

**What this costs musically.** The LH's chord-to-chord motion is the arpeggiating bass's motion.
G3c's LH moves by a third 43.8% vs the corpus's 15.8%, and repeats a pitch 0.1% vs 10.1% (W1-09
gap 1; W1-12 claim 7 verified). Scarlatti's LH chord passages move step-step 32% and hold-hold 28.7%
(W1-02 f). So G3d's LH chords will often move by thirds and never repeat. That is the main musical
risk (section 15); its cure is a bass-motion change, a separate stage.

### 8.3 The rider search (`surface_riders.py`, `surface_rider_pick.py`, `surface_rider_search.py`)

Per hand, LH first then RH. The RH riders sit between the two lines, so they are fitted to the LH
envelope. Each runs per RUN: a maximal stretch of consecutive planned rider onsets in that hand.

**Candidates per onset** (`surface_rider_pick.py`):
- **RH, below the line.** Letters line − 2 (3rd), − 5 (6th), − 7 (8ve), − 4 (5th), in the line's
  key.
  - If the slot chord has a member on that letter (`member_letters`, 4.1), the rider is that member,
    possibly chromatic.
  - A non-member letter is admitted only when the LINE note is itself a non-member: a parallel
    passing third or sixth, "harmony member first, diatonic interval second" (W1-07 implication 6).
  - The 10th is excluded by the span.
- **LH, above the bass**, chord members only (LH added tones 90% members, W1-08):
  - one rider: letters bass + 2, + 4, + 5, or + 7 (the octave);
  - two riders: close-position triads over the bass, {+2,+4}, {+2,+5}, {+3,+5}, each member a chord
    member, span ≤ 12. Close position 92.9% in 3/8; 3-note chords over an octave 0 of 238 (W1-02 a).
  - The octave class is {+7}.

**Lexicographic rank.** No tuned weight, so no knob:
1. **HARD** (only checker ERROR kinds and playability):
   - inside the hand's own range (L003);
   - `can_hold` (span 12, at most 3);
   - no key shared with the other hand's sounding notes, held ones included;
   - no `unresolved_struck_second` across hands: a 2nd struck with the other hand's note where
     neither steps on. The rider's stepping-on is evaluated against the NEXT state of the run, or
     the line note after it, so the search sees it.
   - `unwarranted_chromatic` and `range` are impossible by construction (members, or diatonic
     letters, minted per 4.1); `assert` it.
2. **COST UNITS**, one each, as `fault_cost.cost` counts:
   - a PLANNED rider not struck (the state "none");
   - each WARNING the checker's own predicate would report for this sonority and would not report
     for the line alone: envelope `voice_crossing`, `exposed_second`, `cross_relation`.

   These are read from predicates the checker exports in S4. They are never re-implemented: one
   authority.
3. **TIEBREAK, measured likelihood** (`hand_chords.yaml`):
   - RH: P(interval | line role);
   - LH: P(class | bass register band);
   - P(keep the run's interval class);
   - the gap distribution.

   Then candidate order, which makes it deterministic.

**The search.** Exhaustive dynamic programming (Viterbi) over the run's states, at most 5 per onset
plus "none". It returns the best COMPLETE assignment and never completes greedily past a budget
(operator 2026-10-08). A run with every state hard-refused yields "none" at each of its onsets. Each
"none" costs one unit and is traced with its reason (D003). This is a priced choice inside a complete
search, not a substitute construction. W1-14 question 12 asks whether a dropped tone is a fallback:
it is not, because "none" is a hard-legal state the ranking compares, and the plan's wish is a cost.

**Never.** No rider on a cadence stamp (riders are minted only by `render_surface`). No rider on an
ornamented note (assert). No rider in unison with its line (assert, W1-08).

Contracts. NEW `assert_riders_are_members(riders, lead, grid)` in `surface_contract.py`: every LH
rider is a slot chord tone; every RH rider is one, or the diatonic parallel of a non-member line
note. Must-reject fixtures cover both. The range net `assert_in_range` already covers riders
(`range_guard.py`, 5 statements, iterates every Note).

Trace: one `L2r` line per span, emitted for scarlatti only, giving per hand riders planned, struck,
and dropped with the reason for each drop.

Size of the three new modules: about 50, 60 and 45 statements, each under 80; no function over 30.

---

## 9. Writers, engraving, humanisation, trace

### 9.1 `.note` and `.mid`: unchanged code

A rider is one more row and one more event: same offset, track and duration (`exordium_buildmid.py:286-305`,
`_build_channel_track`). Temperament is tuned into the patch precisely so that one hand's
simultaneity is in tune (`publisher/temperament.py:20`; W1-03). `.mid` and `.human.mid` carry the
same Notes (9.4), so `video_beatmap.quarter_anchors`' per-(channel, pitch) parity holds for
`publish --video` (W1-06 risk 5).

### 9.2 The `<stem>.chords` sidecar

NEW `output/chords_sidecar.py`, about 30 statements: `write_chords(notes, path)` and
`read_riders(note_path, notes)`.
- **Format.** ASCII CSV with header `offset,track,midi`. Offsets go through the .note writer's own
  `note_decimal` (`exordium_buildmid.py:16`), so they match the .note rows character for character.
- **Content.** One row per hand chord whose line note is NOT its lowest member: the line row.
- **When written.** No such chord means no file. Every current genre, whose lines are the lowest,
  writes none, so its compose tree is byte-identical. `q1_diff` counts an extra file as moved
  (`tools/q1_diff.py:72-73,85`), which is why the sidecar does not list the lowest-line chords.

**This is the design's one encoding default.** On disk a group's line is its lowest row unless
named. In memory there is no default: every rider is marked. The decoder makes the two equal, and
the round-trip test proves it (11.5).

**Writers and carriers:**
- `driver_outputs._write_outputs` (`driver_outputs.py:313-355`; module **76/80**, the function
  18/30) gains one call beside `_write_formation`, giving 77/80.
- `publish.py:52-55` `_BUNDLE_SUFFIXES` gains `.chords`, and the runbook's publish section mirrors
  it.
- `tools/bob_sheet.py` does not need it: Bob reads the gesture, not the line.
- `assembly/section_join.join_notes` and `tools/capriccio_fugue.py` join `.chords` with offset shift
  only if Q1 is approved.

### 9.3 LilyPond, MusicXML, stems, staves: fix the shared path once

1. **Member accidentals (a live bug).** `ly_note_tokens.note_token` (`ly_note_tokens.py:49-61`)
   appends the HEAD's `tag.accidental` suffix to every member (line 57). A raised rider over an
   unaltered line therefore loses its sharp in the PDF. For a scarlatti A-minor RH, B5 over G#5
   prints G.
   - Fix: `ly_voice._chord_members` (`ly_voice.py:25`; module **73/80**, function 8) returns
     (note, tag) pairs, and `note_token` (16/30) suffixes each member from its own tag.
   - Moves the `.ly` and `.pdf` of every chorded piece where a member's glyph differs from its
     anchor's. That is a bug fix: the toccata PDFs have missing sharps today (W1-03).
2. **Stems (S3.10).** `stem_assign._solo` (3) and `_group_direction` (13) read the anchor only;
   S3.10 says the member farthest from the middle line decides. `_opposed` (7) compares the anchor
   with the other voice's top, while REJECT 2 compares chord tops (W1-03). Fix all three to read
   the group. Module 54/80. Moves `.ly` and `.mxl` stems of chorded pieces.
3. **A chord stays on one staff (A1).** `staff_assign._grand_staff` is at **29/30** (M-2), with no
   room. NEW helper `output/staff_chords.py`, about 12 statements, runs after `_grand_staff`: every
   member takes its anchor's staff and clef via `member_of`, as A2 and A3 already copy stems and
   beams.
   - A split chord can trip REJECT 1 and refuse the score (W1-03 item 3). At scarlatti's density
     that would be an engraving crash, so it is in scope.
   - Moves only pieces where a split occurred today.
   - `cross_staff.flag_cross_staff` (18/30) skips members when choosing a beam group's first and
     last notes.
4. **The notational anchor stays the lowest member.** `chord_group.py:32-49` decides only MusicXML
   order and the stem/beam carrier: a notation fact, not the line. Its docstring says so. The
   artefact annotation is built from LINE notes (`engrave.py` passes `notes`, and `build_annotation`
   reads `voice_lines`), so the detector reads the true RH melody.

### 9.4 Humanisation: the line is humanised, riders ride it

Today the walks see co-onset members as melodic neighbours (W1-03 item 4):
- `analysis_melodic_voice.analyze_melodic` (leap, peak);
- `timing_inegales._inegales`, whose baroque ratio of 1.5 at an 8th threshold pairs a chord's
  member with the next chord's head;
- `timing_offsets._motor_offsets`;
- `analysis_phrase.analyze_phrases` (phrase peak).

Scarlatti's riders sit exactly on the 8th notes inégales swings, so this is a cause recurring on
every chorded 8th.

The fix happens at the one replay seam, `driver_sidecar` (63/80 statements):
- `build_humanise_sidecar` (`driver_sidecar.py:114-157`, 6 → 7) writes `"rider": true` on a rider's
  dict only. The key is absent otherwise, so a chordless sidecar is byte-identical.
- `humanise_events_and_articulation_from_sidecar` (`driver_sidecar.py:172-230`, 10 → about 13)
  splits riders off with NEW `humanisation/riders.py` (about 25 statements), humanises the LINE
  notes only, then reattaches each rider.
  - Reattaching: the rider takes its line note's performed onset, duration and velocity, and its
    own pitch.
  - Pairing: within each voice, the k-th line note by composed onset is paired with the k-th
    performed note of that voice, and pitches are asserted equal pairwise. A humaniser's output is
    not index-aligned with its input: the no-shaping `Humaniser` re-sorts by (onset, voice)
    (`engine.py:332`), and the shaping one (`engine.py:155`) promises no index order. So pairing by
    index would be unsafe.
- Articulation records are keyed by (voice, onset tick) (`engine.py` `_note_articulations`), so a
  rider shares its line note's record (W1-03).
- `snap_chord_onsets` (`humanisation/chords.py:16-38`) no longer sees a group on the compose path.
  It stays for marker-less input: `tools/humanise_midi.py` re-humanises a bare `.mid`, where chords
  return as co-onset notes with no marker. Its docstring says so, and that tool's line reading of a
  RH chord stays wrong, a documented limitation (W1-14).
- **Played length.** `exordium_played_length._performed_note` (`exordium_played_length.py:146-147`,
  11/30) leaves every member but the last of a co-onset group unshaped. Fix: phrase every member
  alike, with `inter` measured to the next STRICTLY later onset and the same fill and role velocity.
  `_apply_played_length` goes 19 → about 21.
- **Chord roll.** Struck, not rolled. The scarlatti consort's vcsl target does not roll, and the
  only rolling target groups attacks ACROSS voices (W1-03). Untouched.

### 9.5 Breath report

`checker/breath_report.surface_of` (`breath_report.py:59-64`) lists every Note, so an LH triad counts
three attacks. With `runner_by_bar=None` (scarlatti) the runner is the most-attacking voice
(`breath_report_stops.py:34-37`), and `articulated_arrivals` reads co-onset siblings as "the previous
attack" (W1-14). Fix: `surface_of` reads `voice_lines` (line notes). `tools/research/breath_census.py`, which
is opted out of M008, decodes `.chords` and reads lines too, so the census and the `.trace` agree.

### 9.6 Ornaments

`ornament_realise.realise_ornaments` (`ornament_realise.py`, 9/30) asserts that an ornamented note
has no rider at its (voice, onset). `_trill` rebuilds `Note(...)` (line 49), which would drop the
field. Today a trill sits only on the cadence soprano's penultimate note, which has no riders, and
scarlatti plans no body ornament (W1-04). Trills on single RH notes are Scarlatti's own habit:
680 of 703 ornaments (W1-08 g).

### 9.7 Trace and counts

- `.trace` L3 and `batch_summary` `notes=` count Notes, riders included (W1-06). That is already
  their meaning for the capriccio and duetto chords. Unchanged code; the trace line names sounding
  notes in its docstring.
- Rider decisions are traced by the plan's `L1 Hand chords` line and the surface's `L2r` lines,
  scarlatti only.

### 9.8 Line-walking readers: the audit

Each reader below sees a rider as a successive note unless pointed at the line or decoded. Not on
the scarlatti compose path, and unchanged:
- `analysis/device/device_recover.py` (device genres only);
- `tools/texture_gate.py` (invention);
- `tools/bach_ruler.py` (invention ruler);
- `mix/duo_trades_plan._seat_move` (trades; keyboard_2 has none).

These are W1-06's must_audit rows, recorded so a future chorded caller finds them.

Scorer measures — `_harmonic_quality`, `_key_correlation`, the `tension_measure` carriers (W1-06):
- they read one note per voice per attack, and with siblings the first-sorted member wins;
- that is already true for the capriccio and duetto;
- they are report-only dashboards, so section 12 offers a later step S8 to read lines plus sonority.

---

## 10. Byte-identity

Proofs are Q1 runs (`tools/q1.py`, then `tools/q1_diff.py`) of BEFORE against AFTER on the stage's
sets. These are measurements, not tests (E008 forbids golden files, `laws.md:56`). S0a first lists
which genres have co-onset same-track groups at all. Predicted: capriccio and duetto, and no
others.

| step | must be byte-identical | allowed to move, and why it is in scope |
|---|---|---|
| S0 study, miner, table | everything (no reader) | — |
| S1 rider, rule, channel, spelling, producers marked | every genre without chords; capriccio and duetto `.note` `.mid` `.trace` unless S0a lists a member mis-spelled as a line neighbour | `.note` pitch fixes where a member or a line was spelled by neighbour logic. This is the spelling bug the handoff lists as must-fix 5. The producers' riders are marked so the line reading is unchanged. |
| S2 `.chords` + CLI parity + arioso's line (if Q1) | all but capriccio arioso | capriccio arioso: a new `.chords` file, and the `.trace` fault lines at struck arrivals. The checker then reads the planned bass, not its double: a latent misreading in a subsystem the operator did not name (Q1). |
| S3 writers and performance | `.note`, `.mid`, `.trace` everywhere | `.ly` `.mxl` `.pdf` `.human.mid` of capriccio and duetto chords: member accidentals (a wrong PDF today), stems (S3.10), one staff per chord (an engraving refusal), line-only humanisation and played length. Each is a shared-path bug that scarlatti's density (RH 10-15%, LH 18% of onsets) would expose in its own score and render. |
| S4 checker sonority + per-part reach + span 12 + monophonic | every genre without riders | capriccio and duetto `.trace`, only where a rider was never judged and now is (S4a census); capriccio struck-support bass window from the span (Q2) |
| S5 plan | every genre | scarlatti `.trace` gains its `L1 Hand chords` line |
| S6 rider step (audible) | every genre but scarlatti | scarlatti |

"Implement the ruling, not its generalisation" (way_of_working "Standing constraints"). The
capriccio and duetto movements are named, attributable per step, and each is a bug fix on the one
chord path all producers share. Keeping the old behaviour for them would need a second chord path
(L017) or a provenance flag that every writer reads. The operator still decides it: Q1.

---

## 11. Tests (E008: no golden files; every new validator ships must-reject fixtures)

Write the tests as each step is built; run them at the gate only (E009).

1. **voice_line** (`tests/voice_line_test.py`, extending `duetto_devices_test` 444-480 and
   `artefact_detect_test` 220-280).
   - Must reject: a group with two unmarked notes; a group of riders only; a lone rider; a rider
     whose duration differs from its line note.
   - Accept: a RH group whose line is the TOP returns the top. The old lowest-head fixtures are kept,
     now with the upper members marked.
   - `voice_riders`: riders keyed by line onset.
2. **Emission rider channel** (`tests/emit_test.py`). Must reject a rider with no line entry at its
   (onset, duration), and a rider at its line's natural MIDI. Accept: `riders={}` gives the old
   output for the same raw input (an equality of two calls, not a golden file).
3. **Rider spelling** (`tests/grid_harmony_coordinate_test.py`):
   - a raised bass with its octave rider spells both raised, rejecting G#3 + G2;
   - a line F → G# with a rider between them keeps the raise (rejects the revert);
   - a rider never triggers `_revert_augmented_seconds`;
   - a rider natural suppresses a same-slot raise in another voice (OD-3);
   - a rider under a W3 forward raise (raised form not a chord pc) stays natural.
4. **Member letters** (`tests/chord_member_degrees_test.py`):
   - bII in C → Db, F, Ab, and through `spell_voice` "Db", rejecting "C#";
   - V/V → D, F#, A; bVI in C → Ab, C, Eb;
   - an inadmissible numeral is refused.
5. **`.chords` round trip** (`tests/chords_sidecar_test.py`):
   - write then read reproduces the rider multiset exactly;
   - a piece whose lines are all lowest writes NO file;
   - must reject: a sidecar row outside a group of two or more rows; two named rows in one group;
     an offset string that matches no row.
6. **CLI parity** (`tests/check_piece_cli_test.py`). Given a fixture surface with a top-line RH
   dyad run, `check_piece` on the in-memory notes equals `check_piece` on the re-read notes. Twin:
   reading the same .note WITHOUT its `.chords` gives a different line, which shows the sidecar is
   load-bearing.
7. **Checker sonority** (`tests/piece_checker_riders_test.py`). Each must-reject fixture fires where
   today's checker is silent:
   - a rider outside the compass → `range`;
   - an unwarranted chromatic rider → `unwarranted_chromatic`;
   - a rider struck a 2nd from the other hand's line, neither stepping on →
     `unresolved_struck_second`; its twin, where the rider steps on, is silent;
   - an RH rider below the LH line → `voice_crossing`;
   - a shared key → `voice_unison`;
   - a root stated only by a rider → no `chord_not_stated`.

   Negative fixture: parallel octaves between an LH octave rider and the RH line → NOT
   `parallel_perfect` (D013 is between voices).
8. **Per-part reach** (`tests/playability_part_reach_test.py`), on keyboard_2:
   - LH bass + octave (12) → no fault at span 12;
   - LH bass + 13th (an octave and a fifth, 19 semitones) → `hand_reach`;
   - 4 notes in one hand → refused (max 3);
   - a fixture pins the ruled 12: an 11-12 semitone dyad would have been refused at 10.
9. **Plan** (`tests/hand_chord_plan_test.py`):
   - the loader refuses a missing key, an extra key, inconsistent counts, and a figure-plan cell
     without a `subsets` entry;
   - the draw is deterministic per seed, never schedules an index on an ineligible onset, and
     restates slots on a RESTATE bar;
   - `FigurePlan` refuses an ineligible index.
10. **Rider step** (`tests/surface_riders_test.py`). Separate from `surface_figure_test` 132-191,
    whose line fixtures stay on the line:
    - riders only below the RH line and above the LH bass;
    - none on a 16th line note; none on an ornamented note;
    - each rider inside its hand's range; span ≤ 12;
    - "none" chosen and traced when every candidate is hard-refused.
11. **Engraving**: a raised rider over an unaltered line prints its own sharp (rejecting the old
    token); stems from the farthest member; a chord straddling an excursion edge stays on one staff,
    with no REJECT 1.
12. **Humanisation**:
    - each rider gets exactly its line note's performed onset, duration and velocity;
    - inégales pairs line notes only;
    - `.mid` and `.human.mid` carry equal (channel, pitch) counts;
    - played length shapes every member of a group alike.
13. **Ornament + rider** → refused.
14. **`tools/research/probe_notes_moved`** (opted out of M008): an additions-only change must NOT read
    "0% moved". The tool counts only removed notes (`compare`, 4 statements; W1-06). The 2% bar does
    not bind this change, which the operator named, but the tool would print "Revert it".
15. **Breath report**: an LH triad counts one attack.
16. **Mining** (`tests/hand_chord_texture_test.py`), on hand-built rows:
    - lockstep vs unequal release;
    - zero-gate duplicates excluded;
    - a 16th onset ineligible;
    - lower-staff-silent onsets excluded;
    - the table carries no movement identifiers.

---

## 12. Docs, in the same commit (doc drift is a defect)

- **`docs/Tier1_Normative/vocabulary.md` §5**: hand chord, rider, line note (section 3).
- **`docs/Tier1_Normative/laws.md`**:
  - L004 (line 68): crossing between one body's voices is read on their sounding ENVELOPE (line
    and riders);
  - D012 (line 32): riders are judged by the ERROR and sonority kinds and not by D013's
    walks. **This is normative text, the operator's.**
- **`docs/Tier4_Specs/domain.md:252`**: the Note spec, already stale (Fraction timings; no
    `local_key`, no `ornament`), rewritten from `domain_note.py`, with `rider`.
- **`docs/Tier4_Specs/piece_checker.md:273`**: the input invariants (one line per voice; riders
  lockstep) and the LINES/SONORITY lists.
- **`docs/Tier4_Specs/notation_output.md:674-692` (S3.10)**:
  - `close_pac` removed (stale);
  - the anchor is notational, not the line;
  - A1 keeps a chord on one staff;
  - member accidentals;
  - stems as implemented.
- **`docs/Tier2_Architecture/playability.md`** §7 (l.385-397) and §10 (l.514): the per-part reach,
  span 12, and `monophonic` derived.
- **`docs/Tier5_Guides/humanisation.md:37`**: "composed voices are monophonic" restated; riders
  ride their line note.
- **`docs/Tier3_Design/scarlatti_genre.md`**: §2.8 the chord study (the facts cited here), §4 G3d
  (design, prediction, as built), and G3's "What G3 does not address" line 250 updated.
- **`docs/Tier3_Design/surface_algebra.md`** §3-4: the sixth family; the tail's rider channel.
- **`docs/Tier3_Design/duetto_genre.md`** S3.3a: Device D's double is a rider.
- **`docs/Tier3_Design/toccata/toccata_implement.md`** S4f item 5 (the arioso's line, Q1) and
  **`toccata.md`** S6d/S6q: support members and sequence stacks are riders.
- **`workflow/bob.md:32`** and **`workflow/runbook.md`** S5: "rows sharing a track and offset are
  ONE hand's chord, one gesture"; the publish bundle list.
- **`corpus/samples/README.md`** (lines 60-70): the `.note` rule for rider rows and the `.chords`
  sidecar (its line-reading sentence at 66 and the tie order at 70).
- **`data/instruments/harpsichord.yaml:4-11`**: the header comment for span 12.
- **Code docstrings**:
  - `voice_line.py:1-18`, `piece_checker_timeline.py:28-37`, `chord_group.py:1-8`;
  - `humanisation/chords.py:1-25`, `playability/playability.py:1` ("one monophonic line per voice
    today" is stale already);
  - `domain_note.py:33-35`: the ornament comment is already wrong (the .mid sounds it, W1-05);
  - `pseudo_third.py`, `realize_support.py`, `arioso_struck.py`, `publish.py:4-5`;
  - the `_readme.md` of `checker/`, `surface/`, `theory/`, `output/`, `playability/`.

---

## 13. Written prediction: the four-piece recompose

C/1, G/2, Am/2, Dm/4, seeds as in G3c, 3/8 (E012).

### 13.1 What moves and how much

**Lines.** Every RH line note and every LH bass note is identical to G3c's rows for the same seed.
The rider step runs after both lines and neither line reads a rider. The one sanctioned exception:
a rider's natural form suppressing a line raise in the same slot (4.2 rule 3). That needs a rider
pitch class in `raised_natural_pcs` whose raised form is not a chord pitch class — the W3 forward
raise. I expect at most a handful of notes in the four pieces, each traced. Anything else that
moves a line note is a SURPRISE, a full stop.

**RH riders.**
- Only on the eligible onsets: 328 of 1123 RH onsets (M-1); none on a 16th.
- Per piece the share follows the drawn row. I expect 0-15% of RH onsets per piece, median about 6%,
  pooled about 5-9%, i.e. about 55-100 riders. Basis: the corpus gesture rate, per-sonata median
  6.6% [1.4, 11.1] (W1-07 g), hand-safe 9.7% (W1-11), applied to a hand whose eligible share (29%)
  matches the corpus's.
- At least one of the four pieces may be near-chordless in the RH: about 1 sonata in 4 is under 2-3%
  (W1-07 g). See Q3.
- The intervals are mostly a 3rd below, then a 6th, then an octave (W1-07 c).
- About 60% or more of RH riders sit in runs of two or more consecutive chorded onsets, moving in
  parallel with the line.

**LH riders.**
- Only on three-8ths, held-bar and quarter-plus-8th cells; 0 on six-16ths.
- I expect 5-30% of LH onsets per piece, median about 15%, pooled about 10-20%: about 70-135
  chorded LH onsets, about 85-160 rider notes.
- About 80% are dyads.
- Octaves fall where the bass sits at or below about E3: 19-34% of G3c's bass notes are at or below
  MIDI 48 (M-1). Thirds and triads sit higher.

**G/2 and Am/2** share one seed, so they draw one figure plan AND one hand-chord schedule (W1-09;
W1-12 flaw 4). The same onsets are planned and the pitches differ, so treat them as one plan heard
twice.

**Notes added**: about 140-260 over 1798 notes (8-14%). E011 is moot (operator-named fault) and in
any case far above 2%.

**Both hands chording at one onset**: about 1-3% of onsets, not concentrated on downbeats.

### 13.2 Faults that must NOT appear

- Any checker ERROR (E010).
- Any `hand_reach`, any shared key (`voice_unison`), or any envelope `voice_crossing` at a chord
  onset on the four.
- A rider on a 16th, on a cadence stamp, or on the final arrival.
- An RH rider above its line or an LH rider below its bass.
- A rider span over 12.
- An LH rider outside 29-65 or an RH rider outside 53-89.
- A `.note` / `.chords` re-read whose faults differ from the in-memory check under the same
  arguments.
- A rider in the `.ly` printed without its own accidental.
- `parallel_perfect`, `beat_octaves`, `metric_parallels` and `literal_repeat` counts different from
  G3c's on the same seed. These read lines only, and the lines are unchanged.

### 13.3 Where Bob will likely hear FLAWs (not BLOCKERs)

- LH chords moving by thirds and never repeating, because the bass is G3c's arpeggiating bass
  (8.2).
- RH thirds shuttling with the circling RH line (G3c repeated pitch 10.4%, W1-09 gap 2).
- One figure for the whole piece (inherited: every read since G3).

A BLOCKER would be an unresolved clash between a rider and the other hand, or something unplayable.
Both are hard in the generator, so I predict none.

### 13.4 Hard stops

Any one ends the attempt (way_of_working "Hard stops"):
- a checker ERROR;
- a line or bass note moving outside the sanctioned case;
- the first follow-on fault: for example a new `exposed_second` or `cross_relation` warning recurring
  across seeds that the rider costs failed to price;
- a second recompose on the same change;
- any capriccio or duetto movement in S1-S4 that the step's own Q1 prediction did not list;
- a Bob BLOCKER.

**Bob spot-check**: G/2 and Dm/4. One major and one minor, two different seeds. G/2 and Am/2 are one
plan (13.1). The operator's own audition rule is "different seeds".

---

## 14. Ordered build steps

Each step is independently testable. Statement counts are M-2's (module/80, function/30). "Gf" means
grandfathered (first added before 2026-06-29).

| step | what | files touched, with measured headroom | test / proof |
|---|---|---|---|
| **S0a** census (no `src`) | over a Q1 BEFORE of every set: co-onset same-track groups per genre; groups with a raised member; octave pairs of unequal pitch class; LH tenths in one hand (Device D) | `output/chords_study/` script only | gives the per-step whitelist of section 10 |
| **S0b** study → table (dark) | the chord facts of 7.2 | NEW `analysis/hand_chord_texture.py` (~60), NEW `tools/mine_hand_chords.py` (~45), NEW `data/mined/scarlatti_binary/hand_chords.yaml`; `scarlatti_genre.md` §2.8 | test 16; Q1 identical |
| **S1** the rider | the field, the line rule, the rider channel, rider spelling, producers marked | `domain_note.py` 30/80 → 31; `voice_line.py` 21/80 → ~30, `_chord_head` 4 → ~9; `emit.py` (Gf, 12) `spell_and_emit` 11 → ~17, plus `Emission`; `grid_harmony_spelling.py` **79/80** → ~60 (`spell_lines` 17 and `_sounds_natural` 2 move out); NEW `theory/grid_harmony_coordinate.py` (~40); `grid_harmony` re-export; `pseudo_third.py` 75/80 (+0, a keyword at line 181); `realize_support.py` 52/80, `realize_support` 21 → ~23; `realize_support_inner.py` 15 → ~16; `realize_chordal.py` 14 → ~16 (arioso declared LOWER as line in this step); `realize_sequence.py` 14 → ~17; `realize_sweep` (+1 return); `sectional.py` (Gf, 37) `render_model_body` 9 → ~10 | tests 1-3; Q1: identical, except the S0a-listed spelling fixes |
| **S2** round trip | `.chords` writer and reader; CLI parity; publish allow-list; breath_census; the arioso's line → its planned bass (only if Q1 approved, with `section_join` and `capriccio_fugue`) | NEW `output/chords_sidecar.py` (~30); `driver_outputs.py` **76/80** → 77, `_write_outputs` 18 → 19; `tools/check_piece_cli.py` (Gf) `load_note_csv` 6 → ~8; `publish.py` (+1 suffix); `tools/research/breath_census.py` (opt-out) | tests 5-6; Q1: identical, or capriccio arioso only |
| **S3** shared writer and performance fixes | 9.3-9.6 | `ly_note_tokens.py` 36/80, `note_token` 16 → ~17; `ly_voice.py` **73/80**, `_chord_members` 8 → ~9; `stem_assign.py` 54/80 (`_solo` 3 → ~5, `_group_direction` 13 → ~15, `_opposed` 7 → ~8); NEW `output/staff_chords.py` (~12) called after `_grand_staff` (**29/30**, untouched); `cross_staff.py` 21/80, `flag_cross_staff` 18 → ~19; NEW `humanisation/riders.py` (~25); `driver_sidecar.py` 63/80 (6 → 7, 10 → ~13); `exordium_played_length.py` 53/80 (`_performed_note` 11 → ~12, `_apply_played_length` 19 → ~21); `ornament_realise.py` 28/80, `realise_ornaments` 9 → 10; `breath_report.py` `surface_of` | tests 11-13, 15; Q1: `.note`, `.mid` and `.trace` identical everywhere |
| **S4a** dark census of the checker extension | compose the capriccio and duetto Q1 sets with S4b applied, and list new faults by kind BEFORE accepting | — | a new ERROR there is a hard stop: diagnose, then decide with the operator |
| **S4b** checker sonority + playability | 5.3 kinds; per-part reach; harpsichord span 12; `monophonic` derived | `piece_checker.py` (Gf) `check_piece` 28 → 29; `piece_checker_geometry.py` 10/80; `piece_checker_chromatic.py` 58/80, `_check_chromatic_warrant` 16 → ~20; `piece_checker_struck_second.py` 29/80 (`_pair_faults` 14 → ~18, `_steps_on` 5 → ~8); `piece_checker_crossing.py` 36/80 (new envelope helper; `_persistent_relation_faults` **26/30** untouched); `piece_checker_harmony.py` 51/80, `_monophonic` 2 → 3; `piece_checker_exposed_seconds.py`; `piece_checker_dissonance.py` 72/80 (`_check_pair_dissonance` **25/30**: the R015 rider legality goes in a NEW `piece_checker_rider_dissonance.py`); `piece_checker_exposed_sustain.py` 43/80 (`_pair_faults` 17 → ~21); `piece_checker_proximity.py` 39/80 (`_check_masked_resolutions` **26/30**: the masker list comes from a helper); NEW `playability/playability_part_reach.py` (~25); `piece_checker_hand_reach.py` 6/80; `driver_pipeline.py` **78/80** (+0: same call, one more argument); `harpsichord.yaml`; `driver_capability.py` 53/80, `part_instrument` 8 | tests 7-8; Q1 against the S4a list |
| **S5** plan (dark for every genre but scarlatti's trace) | 7.3 | NEW `common/domain_hand_chord.py` (~22); NEW `planner/hand_chord_plan_load.py` (~50); NEW `planner/hand_chord_plan.py` (~45); `domain_figure_plan.py` 22/80, `__post_init__` 13 → ~15; `figure_plan.py` 48/80, `figure_plan_for_piece` 2 → ~4; `periodic.py` (Gf) `build_spans` 17 → ~18 (trace) | test 9; Q1: identical except scarlatti's L1 line |
| **S6** the rider step (audible) | section 8 | `domain_surface.py` 11/80 (+1 field); `surface_recipe.py` (auto); `scarlatti.yaml`; `surface_render.py` 29/80, `render_surface` 20 → ~23; NEW `surface/surface_riders.py` (~50), `surface_rider_pick.py` (~60), `surface_rider_search.py` (~45); NEW `theory/chord_member_degrees.py` (~30); `surface_contract.py` (+ `assert_riders_are_members`) | tests 4, 10; the confirming compose (13) → Bob (G/2, Dm/4) → `d:\downloads\serenda\scarlatti_g3d\` |
| **S7** docs and tools | section 12; `tools/research/probe_notes_moved.py` (opt-out) additions | docs | test 14; `validate.py`; lawcheck |

**S8**, optional and to be ruled at the clean state: the scorer reads lines plus sonority. It moves
the capriccio and duetto score lines.

Before trusting the hook (CLAUDE.md Testing), re-measure every touched module's statement count
directly: `design_scratch/m008_touch.py` does it in one run.

---

## 15. What the goal requires that this design does not address, and the risks

### 15.1 Not addressed

The operator's goal is "spoof Scarlatti". This design addresses chords, but not:
1. **Non-lockstep writing in one hand.** 36% of RH simultaneities: B and C gestures, a held tone
   against moving 16ths (W2-01). The R2 extension (a rider with its own release) is the next stage
   and is not precluded (2.3). The R3 layer is rare in 3/8: 1.7% of RH onsets (W2-01).
2. **LH rests and LH-silent textures.** 12.7% of 3/8 bars have a silent LH (W1-09 gap 3), and 47% of
   RH chords pooled sound with the LH silent.
3. **The ranked non-chord gaps of W1-09**:
   - #1 the LH arpeggiates triads instead of a bass line (gap 1.00): riders inherit it (8.2);
   - #2 no wide RH leaps or long scales;
   - #3 texture never changing;
   - #4 narrow compass;
   - #5 length (52-70 bars vs 114.5);
   - triplets, ties, syncopation, hand crossing.
4. **Thick final chords**, or the optional LH octave at the final. The cadence stamp is shared code,
   and an opt-in there is out of this stage (W1-04).
5. **RH triads and 4-note chords** (8%); acciaccature and intra-hand 2nds; RH tenths (LH silent
   only).
6. **Both hands chording at once concentrated on downbeats**; a per-passage octave habit in the RH
   (K96-like); repeated LH chords (hold-hold 28.7%), which need a bass that may repeat.
7. **Rider parallels or doublings as a cost** (5.4); a within-hand cross relation (4.2).
8. **A melody note on a lowered chord** lettered flat (4.1), the line's issue.
9. **Mix balance.** LH octaves and triads sum on one channel. Bob cannot take that measurement
   (`consort_keyboard_seat.py`, W1-14), so the render goes to the operator and he vetoes
   asynchronously.

### 15.2 Risks, the biggest first

1. **A line-walking reader I missed** misreads riders silently (section 0). The net: `voice_line`'s
   exactly-one-unmarked assert catches a LOST marker, because every `Note(...)` rebuild drops it and
   the gate then refuses. It does NOT catch a reader that ignores the marker. Section 9.8 is my
   audit, built from W1-03, W1-05, W1-06 and W1-14; it may be incomplete.
2. **Collateral on capriccio and duetto** across S1-S4. Each step's Q1 must show only its listed
   movement, so S0a and S4a are measured before the switch. Two live examples of what can surface:
   - Device D's tenth in one hand is likely to file new `hand_reach` warnings on the duetto at any
     span;
   - capriccio and duetto riders inside cadence windows meet ERROR kinds for the first time.

   Each would be a true latent defect revealed, not introduced, but it blocks that genre's audition
   if it is an ERROR (Q1).
3. **The `.chords` encoding has a disk default** ("lowest unless named"). Every tool that copies
   or joins `.note` must carry `.chords`: the publish bundle, `section_join`, `capriccio_fugue`. A
   copy without it re-reads a RH chord's rider as the line. That is the price of keeping every
   other tree byte-identical: `q1_diff` counts a new file as moved.
4. **The musical result may still sound "unlike Scarlatti"**, for reasons 15.1 items 1-3 name. The
   LH chords will move like the arpeggiating bass.
5. **A near-chordless piece by honest draw** (Q3) would read to the operator as "still no chords".
6. **M008 pinch points**: `grid_harmony_spelling` 79/80, `staff_assign._grand_staff` 29/30,
   `driver_pipeline` 78/80, `driver_outputs` 76/80, `ly_voice` 73/80, `check_piece` 28/30,
   `_check_pair_dissonance` 25/30, `_persistent_relation_faults` 26/30, `_check_masked_resolutions`
   26/30. Each is routed to a new module in section 14. An estimate that slips by a few statements
   forces one more split.
7. **G/2 and Am/2 are one plan.** The confirming compose has three independent plans, not four.
8. **The layer study (W3) is unverified.** Only "lockstep now, M2 next" leans on it, and W2-01, which
   is verified (W2-02), already settles that.

---

## 16. The critic's open design questions (W1-14), answered

| # | question | answer |
|---|---|---|
| 1 | representation | marked sibling Notes, one authority (2.1-2.3) |
| 2 | head and line convention; the arioso; a rider above or below | explicit marker set by the producer (2.4-2.5). The arioso's planned bass is the line, Q1. The "real bass" for `unrooted_arrival` and `final_sonority` is the lowest SOUNDING pitch, rider or not (5.3). |
| 3 | naming | hand chord, rider, line note (3) |
| 4 | degree; `degree_in_key`'s bII; local_key | the letter from the numeral, `member_letters` (4.1); the line's key; the prep re-key inherited, not addressed |
| 5 | spelling in the same call; M008 | `grid_harmony_coordinate` with riders in the suppression set and never neighbours; the bug is fixed for every producer (4.2) |
| 6 | intra-hand cross relation | suppressed at spelling; not a fault kind (unmeasured) |
| 7 | checker scope | 5.2-5.3; parallels on lines only; literal_repeat on lines; crossing and unison on the envelope |
| 8 | intra-hand dissonance | excluded from the G3d candidate set; no rule without a ruling |
| 9 | playability | per-part reach from the actuator, span 12 by ruling, max 3, one key hard (6) |
| 10 | duration and hand attribution | lockstep only; the miner's hand-safe filter (7.2) |
| 11 | where planned | the figure plan on salts 929/937; the sixth family after `beat_bass` (7-8) |
| 12 | fallbacks | "none" is a priced state of a complete search, traced (8.3) |
| 13 | .note parity | the `.chords` sidecar plus `read_riders`; the parity test in `check_piece_cli_test` (5.6) |
| 14 | humanisation | the line humanised, riders reattached at the sidecar seam; struck, not rolled (9.4) |
| 15 | mix | delivered for his ear; not blocking (15.1 item 9) |
| 16 | ornament + chord | refused (9.6) |
| 17 | final chord | not addressed (15.1 item 4) |
| 18 | counts and trace | L3 counts sounding Notes (already the capriccio and duetto meaning); new L1 and L2r lines for scarlatti only (9.7) |
| 19 | shared chord-path bugs | fixed once in S1 and S3, collateral named (10), Q1 |
| 20 | E011 | moot (named fault); `probe_notes_moved` fixed for additions (S7) |
| 21 | doc drift | section 12 |

---

## 17. Questions only the operator can rule on

**Q1. Allow the shared chord-path fixes to move the capriccio and duetto?** Their chords take the
same one code path as scarlatti's. Fixing it once moves their outputs:
- the arioso's struck arrivals would be read with the planned bass as the line, not its octave
  double (a new `.chords` file and changed fault lines);
- members no longer spelled as line neighbours (possible pitch fixes);
- LilyPond member accidentals and stems, and a chord kept on one staff (`.ly`, `.mxl`, `.pdf`);
- line-only humanisation and played length (`.human.mid`);
- their riders judged by the ERROR and sonority kinds for the first time. This may file new
  warnings — Device D's one-hand tenth as `hand_reach` — or, after S4a's census, an ERROR.

The alternative is keeping a second chord path for them (L017) or not fixing them.

**Q2. Does the ruled span 12 reach the capriccio?** The ruling names the harpsichord hand, so
`harpsichord.yaml` becomes `span: 12`. Its only composing reader is the capriccio's struck-support
bass window (`sectional_chordal.py:67-71`), so capriccio pieces would move. The alternative scopes
the 12 to the two-hand per-part reading only, and the yaml keeps 10.

**Q3. Keep the honest per-piece density?** Drawing each piece's chord habit from the measured
per-sonata spread means about one piece in four is nearly chordless in the right hand, as 5 of 22
3/8 sonatas are. Keep that, or floor the draw so every audition carries chords?
