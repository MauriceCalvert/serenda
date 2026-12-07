# G3d design B -- the struck chord as a NOTE-LEVEL FIELD

*Record (2026-12-07):* one of three competing G3d proposals; the built design is `../design.md` (Design C as base).
Names proposed here only (`Note.struck`, `StruckTone`, `.struck`, `struck_plan`, ...) were never built. Its citation
keys point at session scratch that was not kept; the studies are kept beside this file: `wf1/NN` (or `NN`) is
`W1-NN_agentK.md` (K = NN - 1), `wf2_release/01` / `02` are `W2-01_release.md` / `W2-02_release_verify.md`,
`wf3_layer_partial/01` is `W3-01_layer_UNVERIFIED.md`; the `b_*.py` scratch scripts were not kept. The genre is
`essercizio` since 2026-10-11.

Designer B, 2026-10-09. Read-only: nothing under `src/`, `tests/`, `data/`, `docs/` or `workflow/` was edited. Three
scratch scripts were written and run, all under `output/chords_study/design_scratch/`, all prefixed `b_`:
`b_m008.py` and `b_m008_more.py` (statement counts), `b_corpus_eligible.py` (scarlatti.db, `mode=ro`) and
`b_g3c_eligible.py` (the four G3c `.note` files). (One stray empty file, `b_m008_more.py`, was first created by a
mistaken empty heredoc and then overwritten through the Write tool. No heredoc ran any code.)

**Where this belongs.** CLAUDE.md puts designs under `docs\`, never `output\`. This file is a judging input. The chosen
design and its prediction go into `docs/Tier3_Design/scarlatti_genre.md` as a G3d section (step 0 below).

---

## 0. Verdict, in ten lines

1. **One representation.** A line `Note` carries its struck tones as a field, `Note.struck: tuple[StruckTone, ...]`.
   Each `StruckTone` is `(pitch, degree)`. The `Note` *is* the line, so the line is never inferred from register.
2. **One reading module.** `common/struck_chord.py` holds `sounding_pitches(note)`, `sounding_notes(notes)`,
   `attach_struck` and `fold_struck`. Every reader of sounding pitch goes through it. The rule is mechanical: **a reader
   that reads raw notes today gets `sounding_notes`. A reader that reads lines today gets the field Notes.** Both are
   the identity when no Note carries struck tones.
3. **Migrate all three live producers in this stage** (step 4): Device D, the toccata's struck support, and the
   arioso's struck arrivals. The prelude's `close_pac`, which the handoff counts as a fourth producer, **does not
   exist in `src/`**; that is doc drift (S1.1). After step 4, a co-onset same-voice group is *refused* in `RawVoices` and
   in `voice_lines` (L017 enforced, not hoped for).
4. **The pre-spelling channel is separate.** `spell_and_emit(raw, grid, struck=...)` takes struck tones on their own
   channel. `RawNote` is never widened (72 files unpack it). Each struck tone is spelled in the **same `spell_lines`
   call** as a *one-note line*: it joins the cross-voice suppression and is never a neighbour.
   `grid_harmony_spelling.py` (79/80 SLOC) is **not touched**.
5. **Checker.** Line kinds stay on lines. The ERROR kinds `range`, `unwarranted_chromatic` and
   `unresolved_struck_second` read the sonority, and so do the hand-envelope kinds `voice_crossing`, `voice_unison`
   and `cross_relation`. Each change is one predicate through `sounding_pitches`, because the line Notes *carry*
   their tones into every `VerticalPair`. `check_piece` grows by one statement (28 to 29 of 30).
6. **The plan.** Which onsets are struck is drawn pre-grid, **per piece**, as budgeted runs of bars. The draw takes a
   level from the 22 measured sonatas and lives in a new `struck_plan.yaml` with its own salts. Which tones is decided
   at render by a sixth surface family, `struck: hand_struck`. That family is an exact dynamic program (DP) over each
   span, run after `beat_bass`, so **every G3c line row is unchanged**: G3d is purely additive.
7. **Playability is hard; warnings are costs.** Each hand must fit within the ruled 12, hold at most 3 notes, stay in
   its own actuator range and never share a key with the other hand. The ERROR kinds are hard too, through
   `fault_cost.is_hard_kind`. Crossing is a cost. A planned chord left unstruck is a priced, traced choice, not a
   fallback.
8. **Disk.** A chord is written as extra `.note` rows, with no new column. A `<stem>.struck` sidecar is written only
   for pieces that have struck tones; it names the struck rows so a re-reader can rebuild the field. Parity of
   `check_piece_cli` against the in-memory check is a test.
9. **Performance.** Only the line is humanised; each struck tone copies its line's humanised onset, duration and
   velocity. The consort's played-length pass phrases a chord as one group.
10. **Collateral, all deliberate and listed in S8.** Chordless genres stay byte-identical. For the duetto and toccata,
   `.note` and `.mid` are unchanged except a few predicted toccata bass spellings. Their `.human.mid`, their `.ly` at
   chords and their fault reports move.

---

## 1. What is established: inputs read, claims verified, two new measurements

### 1.1 Verified against the source (the readers can be wrong)

| Claim (source) | Verified | Evidence |
|---|---|---|
| The line reader takes the LOWEST co-onset member as head | yes | `src/theory/voice_line.py:23-35` (`_chord_head`, `min(group, key=pitch)`; equal durations asserted) |
| The checker splits into lines through it | yes | `src/checker/piece_checker_timeline.py:28-38`; `check_piece` `piece_checker.py:192` |
| Raw-note readers in `check_piece` | yes | `piece_checker.py:230-285`: `exposed_second_over_sustain` and `unresolved_struck_second` take `notes` but split into lines internally (`piece_checker_exposed_sustain.py:48`, `piece_checker_struck_second.py:33`). `check_pitch_field`, `check_repeat_runs`, `check_final_sonority`, `_check_span_boundaries`, `check_chord_stated`, `check_rooted_arrivals`, `part_faults` and `handoff_faults` read raw notes. |
| Device D emits sibling Notes, a tenth above the lower-seated line, appended after the ties | yes | `src/episode/pseudo_third.py:181`, `render_finalise.py:183-193` |
| Toccata struck support: members as co-onset tuples in the bass's RawVoices | yes | `src/realizer/realize_support.py:94-97`; members ascending (`support_plan.chord_members:70-82`, `tuple(sorted(...))`) |
| Arioso struck arrivals: the bass doubled an octave BELOW, so today's head is the double | yes | `planner/arioso_struck.py:89`, `realize_chordal.py:32-33` (`sorted(line + struck)`); `ChordalPlan.struck` `common/domain_chordal.py:45-47` |
| The prelude's `close_pac` is a live producer (handoff item 1, `notation_output.md` S3.10) | **NO** | `grep close_pac src` finds nothing; it survives only in `docs/Tier4_Specs/notation_output.md:676`, `prelude_planner.md:244` and the archives. That is **doc drift**, fixed in step 0. |
| `spell_and_emit` spells a voice's co-onset members as melodic neighbours | yes | `src/emission/emit.py:36-47`; `spell_line` passes read `midis[i+1]` (`grid_harmony_spelling.py:92-113`) |
| `spell_lines` suppression reads every line, its own included, on the first pass | yes | `grid_harmony_spelling.py:318-330`, `_sounds_natural:334-344` |
| LilyPond prints the head's accidental suffix on every member | yes | `src/output/ly_note_tokens.py:49-60` (`suffix` from `tag` = the head's); `ly_voice._chord_members:25-35` passes members without their tags |
| The keyboard_2 body has no hand reach check | yes | `data/formations/keyboard_2.yaml` `hand_span: null`; `playability_hand_reach.reach_bodies:31-50` skips it |
| `Instrument.monophonic` is hard-coded and has no reader | yes | `src/driver_capability.py:113`; `grep .monophonic` finds only `dto_builders.py:81` |
| The harpsichord hand span (10) is read by generation | **partly** | `composition_model/sectional_chordal.py:63-71` (`bass_window`: `ceiling = compass[1] - hand.span`, `reach = hand.span`) is the only composing reader. `body_reach` *replaces* the span (`playability_body_reach.py:45-61`). `tools/research/census_nvoice_seats_test.py:164` **asserts the instrument file differs from R8's 12**. |
| `figure_plan_load` validates by exact key set | yes | `planner/figure_plan_load.py:70-71`; module at 61/80 SLOC |
| The miner keeps one pitch per onset | yes | `tools/research/mine_keyboard_texture.py:35-49` (SQL `max`/`min(midiNote) ... group by onset_tick`) |
| The surface stamps `local_key = spec.from_key` on every note | yes | `surface/surface_render.py:115` |
| `beat_bass` reads one RH pitch per onset and returns diatonic positions | yes | `surface_beat_bass.py:44-62` (`events = sorted(lead)`; returns `(b.onset, b.duration, b.pos_midi(p), (p % 7) + 1)`) |
| A Neapolitan (bII) can reach a G3c/G3d grid | **no** | Numerals in the four G3c traces: I, ii, iii, IV, V, vi, vii, i, III, iv, VI, VII only. There are no applied chords and no flat-prefixed numerals. The internal spelling is sharp-only by ruling (`theory/grid_harmony.py:80-95`; `domain_harmony.py:33-38`). |
| The duetto puts Device D on the harpsichord | yes | `data/genres/duetto.yaml:79` `consort: harpsichord`; gate `episode_pseudo_third.py:11-19` checks `max_simultaneous >= 2` only. **A one-hand tenth is 15-16 semitones, over the ruled 12.** This is a discovery (S5.4, operator question 3). |

### 1.2 The corpus facts this design rests on (cited, not re-measured)

- **The lockstep class is the stage's scope.** RH 63.7% of 3/8 simultaneities and LH 92.3% share one release
  (`wf1/07` S(b), `wf1/02`; verified `wf1/10`, `wf1/11`, `wf1/13`). With the LH sounding (staff ≈ hand), RH R1 is 66%
  (`wf2_release/01` S4; verified `02`).
- **RH chords** are on the 8th grid (92.8%) and on 8th+ IOIs (32.9% vs 7.6% on 16ths). They are 92% dyads: 3rd 47.9%,
  6th 26.0%, 8ve 10.7%. The added interval depends on the line's role: R → 6th 60% / 8ve 25%; 3 → 3rd 62.5%; 5 → 3rd
  69%; 7 → 3rd 82%; non-member → 3rd 59% / 6th 33% (`wf1/07` (a)-(c)). Chords run in passages (P(bar | prev bar) 73.5%
  vs 11.7%), and a restated figure keeps its slots 75.4% of the time (`07` (e)). A parallel 3rd's top moves by step
  83.9% of the time (`07` (d)). The line on top is a convention, not a finding (`wf1/10`, `wf1/12` H6, `wf1/13`). It is
  kept because `figure_plan.yaml` was mined on the top (`07` S(a)).
- **LH chords:** the bottom is the bass 86-91% (`02`, `09` S1.3). One added tone 78%, two 20%. Close position, span ≤ 12
  for 99.3% (`02` (a)). Runs: P(C|C) 82% vs 4% (`02` (f)). The LH never chords on six-16ths cells (1/1722, `02` (b)).
  It is thinner at cadence arrivals (`02` (d)), and there is no oom-pah-pah (`02` (b)).
- **Hands:** span per hand ≤ 12 (RH 96.6%, LH 99.4% struck). No shared key (0/1874 in 3/8). Crossing at a chord onset
  2/1886 in 3/8. Both hands chording at once is rare and favours downbeats (`wf1/08` (b)-(d), verified `13`). The final
  arrival of each half is one note per hand in 62% of halves (`08` (f)). Scarlatti keeps line-to-line perfects at 0.4%
  but writes chord-tone parallels freely, 79-87% of them octave doublings (`08` (h), `13` claim 7).
- **A degree per tone:** 7.5% of RH dyad bottoms lie outside the local key (`07` (c)). The line-to-tone interval is not
  the plain diatonic reading for 7-9% of tones (`09` S1.5). In the tonicised key the diatonic 3rd/6th below the top
  holds 96% of the time (`11` claim 7).

### 1.3 New measurements, made because the plan needs a cut nobody made (`b_corpus_eligible.py`)

The draw needs density per **strikable** onset (the 8th grid, IOI ≥ an 8th, the LH sounding for the RH), and the LH
shape as a function of the bass's register. The cut: 3/8, 22 single-metre sonatas, lockstep (≥ 2 distinct pitches,
gate > 0, one release). The reader reproduces `07`'s per-sonata RH gesture rate exactly (median 6.6% [1.4, 11.1]), so
the two agree.

| Fact | Value |
|---|---|
| RH struck share of ELIGIBLE onsets, per sonata | median **16.9%** [Q1 3.9, Q3 23.9], min 0, max 80.7, n=22 |
| LH struck share of ELIGIBLE onsets, per sonata | median **22.9%** [10.9, 36.2], min 0, max 68.1 |
| LH lockstep share of ALL lower onsets, per sonata | median 14.0% [5.5, 26.3] |
| Bar persistence on eligible bars | RH P(s\|s) 78.0% vs P(s\|¬s) 7.6%; LH 78.8% vs 10.5% |
| **LH struck shape by the bottom note's register** | bottom < 48: **8ve 91%**. 48-54: 3+ notes 36%, 8ve 30%, 3rd 12%, 5th 11%, 6th 9%. 55-59: **3rd 44%**, 3+ 32%, 6th 12%. ≥ 60: **3rd 56%**, 3+ 24%. |
| Both hands struck at a common 8th-grid onset | 121/4333 = 2.8% |
| RH struck top reached and left by step | 59% (by step in only 10%, out only 16%, neither 15%) |

The register cut matters. Scarlatti's LH chooses its shape by where the bass sits: octaves low, thirds and triads near
C4 (`02` (e) gives the medians: octave bottom 45, 3rd/6th bottom 60). G3d's LH shape therefore depends on the bass
band, not on a global draw.

`b_g3c_eligible.py` (the four G3c pieces; no co-onset group in either track, so G3c truly has zero chords):

| piece | bars | RH onsets / eligible | LH onsets / eligible | LH eligible by band (<48 / 48-54 / 55-59 / ≥60) |
|---|---|---|---|---|
| C/1 | 52 | 208 / 79 (38%) | 134 / 86 (64%) | 20 / 37 / 23 / 20% |
| G/2 | 70 | 334 / 74 (22%) | 180 / 139 (77%) | 15 / 37 / 25 / 22% |
| Am/2 | 70 | 334 / 74 (22%) | 180 / 139 (77%) | 12 / 34 / 28 / 26% |
| Dm/4 | 66 | 247 / 101 (41%) | 181 / 134 (74%) | 29 / 33 / 19 / 19% |

G/2 and Am/2 share seed 2, so they share one figure plan (`wf1/09` S2; `12` flaw 4) and will share one struck plan.

---

## 2. Representation (L017) and the head/line convention (item 1)

### 2.1 The field

`src/common/domain_note.py` (30/80 SLOC, capped; `__post_init__` 5/30):

```python
@dataclass(frozen=True)
class StruckTone:
    pitch:  int   # concert MIDI, as sounded (post-spelling)
    degree: int   # 1-based degree in the LINE note's local_key: the letter the engraver spells (0179, L025)

@dataclass(frozen=True)
class Note:
    ...                                  # pitch, onset, duration, voice, degree, local_key, ornament: unchanged
    struck: tuple[StruckTone, ...] = ()  # struck tones: struck WITH this line note and released with it
```

`__post_init__` checks the field only when `self.struck` is non-empty, so the hot path is unchanged. The checks are in a
private `_assert_struck`:

- every element is a `StruckTone`;
- pitches are strictly ascending and lie in 0-127;
- **no tone equals the line pitch** (`chord_group` and `humanisation._assert_distinct` both refuse a unison);
- every degree is 1-7;
- `self.ornament is None` (an ornament on a struck chord is refused at construction, which answers critic Q
  "ORNAMENT + CHORD").

Onset, duration, voice and local_key are *the Note's own*, so "same onset and same duration" holds by construction and
a tone needs no key of its own (all LH tones share the bottom's key, 0 exceptions, `wf1/02` S(a)). The record is
frozen and the tuple is frozen, so Notes stay hashable for `metric_members` (`wf1/05` S(1) verified equality, `replace`
and pickle on a probe).

**The field does not preclude the next stage (R2, M2).** R2, a tone with its own release, extends `StruckTone` with
`release: Ticks | None = None`; `None` means with the line. M2, a layer with its own onsets, cannot ride a line note,
since its onsets are not the line's. It needs its own part-internal stream, which is the next stage's (and the
operator's) decision. Nothing in this design assumes a part has no second stream except the co-onset refusal in
`voice_lines` (S2.4), whose message would then name the layer index.

### 2.2 The one reading module

New `src/common/struck_chord.py` (about 30 SLOC; name unique under M006):

- `sounding_pitches(note) -> tuple[int, ...]`: the line pitch and its struck tones, ascending. **This is the accessor
  every sonority predicate reads.**
- `sounding_notes(notes) -> list[Note]`: each chorded Note becomes its group of Notes (the line plus one sibling per
  tone, `replace(note, pitch=t.pitch, degree=t.degree, struck=())`, sharing onset, duration, voice and local_key), in
  ascending pitch. Every other Note passes through untouched, in input order. With no struck tone anywhere it returns
  the list unchanged, which is what makes every other genre byte-identical.
- `sounding_count(notes) -> int`: `sum(1 + len(n.struck) ...)`, for the trace and batch counts.
- `attach_struck(notes, extra) -> list[Note]`: folds sibling Notes onto the line Note at the same (voice, onset).
  It asserts exactly one line note there, with the same duration. Device D uses it (S2.3).
- `fold_struck(rows, struck_rows) -> list[Note]`: the re-reader's inverse, from `.note` rows and a `<stem>.struck`
  set (S7.1).

**Why ascending order:** it reproduces today's in-memory order for every migrated producer. Device D appends the
double after its real note (`render_finalise.py:190`), and `driver.py:421` sorts stably by (onset, voice), so the lower
real note comes first. Support members are sorted and lie above the bass (`support_plan.py:77-82`, `member_options`
`above > 0`). The arioso uses `sorted(line + struck)`, so `m-12` comes before `m` (`realize_chordal.py:33`). The `.mid`
writer sorts by (tick, kind) and keeps input order on ties (`exordium_buildmid.py:33-80`), so chord note-ons come out
in the same order and the `.mid` is byte-identical.

### 2.3 The head/line convention, and what happens to each producer

**There is no head inference on the composing path.** The Note's `pitch` is the line. Where a producer places its
tones is the producer's business:

| Producer | Line (the Note) | Struck tones | Today's head | Change |
|---|---|---|---|---|
| **G3d RH** (`surface/surface_struck.py`) | the `sequence_head` line | below it (3rd, 6th, 8ve, 5th) | n/a | new |
| **G3d LH** | the `beat_bass` bass | above it (8ve, 3rd, 5th, 6th, close triads) | n/a | new |
| **Device D** (`pseudo_third.py`) | the real lower-seated line | the double, a diatonic tenth above | lowest = the line | unchanged reading. `render_finalise.py:190` calls `attach_struck(notes, doubled_notes(...))` instead of `notes + doubled`. `pseudo_third.py` (75/80) is not edited: its candidates stay probe Notes for its own certification. |
| **Toccata struck support** (`realize_support.py`) | the bass | the certified members above | lowest = the bass | unchanged reading. The members move to the struck channel (S4.2). |
| **Arioso struck arrivals** (`arioso_struck.py`, `realize_chordal.py`) | the **planned bass `m`** | its octave below, `m-12` | lowest = `m-12`, **the double** | **the reading changes**: the line becomes the planned bass. This is the one deliberate head move (S8). |

The engraver keeps its *notation head*: `output/chord_group.py:13`, lowest = the stem carrier. That is a typesetting
fact about which notehead carries the stem, not a claim about the line. `notation_output.md` S3.10 is reworded to say
so (S10).

**Can a RH tone sit above the line, or a LH tone below the bass?** Structurally yes: the arioso's double is below its
line, and the RH top is a non-member 25% of the time (`08` S0). G3d's producer places RH tones below and LH tones above,
asserted at construction. The **real bass** for `unrooted_arrival` and `final_sonority` is the lowest *sounding*
pitch. Both kinds already read raw notes and keep reading them through `sounding_notes`, so the double of an arioso
arrival stays the bass they see.

### 2.4 L017 enforced: why two representations are not kept

Keeping the three producers on sibling Notes beside the field would mean every sonority reader handles both forms,
`voice_lines` keeps its lowest-head inference (wrong for any future top-line chord), the arioso keeps reading its
double as its line, and `.note` re-reads need two folding rules. So, after migration (step 4):

- `spell_and_emit` **refuses** a co-onset group inside one voice's `RawVoices` list ("carry struck tones on the struck
  channel"). Any unknown producer would surface here at the step-4 all-genre Q1 run, which makes it a census.
- `voice_line._chord_head` becomes a **refusal**: "co-onset same-voice Notes: a struck chord is ONE Note carrying
  `Note.struck`; a producer emitted siblings, or a reader expanded before reading lines". This also catches the worst
  silent misread, a reader that passes `sounding_notes` into a line reader.
- `humanisation/chords.snap_chord_onsets` stays. It no longer meets a composed chord (S7.4), and it keeps serving
  `tools/humanise_midi.py`, where a `.mid` chord comes back as siblings. That tool's lowest-head reading is
  documented as its limitation.

Plan-level facts are not surface representations and stay: `Strike.members` (`common/domain_support.py`) and
`ChordalPlan.struck` (`domain_chordal.py:45-47`). They are what a realizer *turns into* the field.

---

## 3. Naming (item 2)

`vocabulary.md` S4, after **Part**, a new entry:

> **Struck chord · struck tone** -- a *struck chord* is ONE part's line note sounded together with one or more
> *struck tones*: pitches the part strikes with that note and releases with it (same onset, same duration). One
> harmonic gesture of one part (the operator, 2026-10-09: *"a chord is one harmonic gesture, not N voices"*), never a
> voice and never a step of the line. The line note is the `Note`; its struck tones ride on it (`Note.struck`). Not a
> *chord tone* or *chord member*, which keep their meaning: a member of the slot's chord. A struck tone may or may not
> be a chord tone. Producers: the scarlatti hands (G3d), Device D's double, the toccata's struck support and struck
> arrivals. Its disk form is extra `.note` rows plus the `<stem>.struck` sidecar.

The term collides with nothing. `grep -ri "struck tone"` finds nothing in `src/` or the normative docs. It extends a
sense the code already uses: `ChordalPlan.struck`, "a part's notes struck WITH its line" (`domain_chordal.py:45`).
`part_slices.TopLine.struck` (attacked pitches) and `unresolved_struck_second` (a 2nd attacked together) use "struck"
for *attacked*, which is the same root sense, so neither is renamed.

---

## 4. Degree and spelling (item 3)

### 4.1 Minted how

A struck tone's degree comes from **diatonic position arithmetic on the line note's own position, in the line's frame
key** (`frame.local_keys[i]`, the key the line's degrees were minted in), never from `degree_in_key` on the pitch:

- RH: `pos_tone = pos_line - k`, with k = 2 (3rd), 5 (6th), 7 (8ve) or 4 (5th).
- LH: `pos_tone = pos_bass + k`, with k = 2, 4, 5 or 7, or two of them for a close triad.
- `natural_midi = key_pos_midi(local_key)(pos_tone)` and `degree = pos_tone % 7 + 1`. This is the same L025 computation
  the line's tuples use (`surface_beat_bass.py:62`).

The line's position is recovered from its `(natural_midi, degree, local_key)` by a small exact inverse,
`struck_positions.position_of`, which asserts a match. `beat_bass` already holds `p`. Because the letter comes from
position arithmetic, **the interval to the line is always the intended diatonic interval**: a 3rd is a letter-3rd even
when chromatic. That covers the 3-9% of tones whose semitone reading is ambiguous (`08` S(spelling), `09` S1.5).

**The raise** is the shared engine's. The natural pitch is raised exactly where the slot's `raised_natural_pcs` says,
so a tone's alter is 0 or +1 on its own letter, never a double accidental. Migrated producers keep their own mint:
support members use `degree_in_key` (`realize_support.py:97`), which is exact for their natural triad members, and
Device D uses `_pl_to_midi`.

### 4.2 Spelled in the same call, never as a neighbour

`src/emission/emit.py` (grandfathered, added 2026-06-24; `spell_and_emit` 11/30):

```python
StruckRaw = dict[tuple[int, Fraction], tuple[tuple[int, int], ...]]   # (voice, onset) -> ((natural_midi, degree), ...)

def spell_and_emit(raw: RawVoices, harmonic_grid: HarmonicGrid, struck: StruckRaw | None = None) -> list[Note]:
```

- The input lines are the voices' lines as today, **plus one single-note line per struck tone**, appended after them
  and sorted by (voice, onset, natural_midi). That is the whole change to spelling:
  - `spell_line` on a one-note line has no `i+1`. Pass 1 raises iff the pc is in `raised_natural_pcs` (the slot rule),
    and the descent exception, pass 2 and `_revert_augmented_seconds` cannot fire.
  - `spell_lines`' suppression (`_sounds_natural`) reads every line, so a struck tone **suppresses and is suppressed**
    like any line: one mode per slot, across hands and **within a hand**. The first pass reads the line's own voice
    too (#0245), and later passes skip only the line under test, which is the struck tone itself. So the critic's
    *intra-hand cross relation* (a struck G# under its own line's G) cannot be written.
  - `grid_harmony_spelling.py` (79/80) is untouched.
- Notes are minted as today, then each `(voice, onset)` key's tones attach as `StruckTone(pitch=spelled, degree)`,
  sorted ascending. The function asserts: a line tuple exists at the key; no tone equals the line's *spelled* pitch;
  `RawVoices` holds no co-onset tuple within a voice (step 4).
- With `struck` absent or empty, the `lines` list is identical, so the output is byte-identical.

**What this changes for the toccata (deliberate, step 4).** Today the support members sit *inside* the bass line
list, so the bass's pass-1 descent test and pass-2 ascending-submediant test read a member as the bass's next note.
Two latent defects follow:

- a bass that falls by step keeps a raise that is not a chord tone; and
- a bass F → G# in a minor key is left an augmented second when a struck chord sits on the F: pass 2 sees the member,
  not the G#, and the revert never sees F and G# as adjacent.

After the migration the bass is spelled as its own line. Predicted: few toccata bass notes move, each one of these two
decisions (S8, hard stop 6).

### 4.3 The Neapolitan, and the "bII must spell flat" requirement

The engine's internal spelling is sharp-only by the operator's 2026-09-14 ruling (`grid_harmony.py:80-95`): a
non-diatonic pc is a raised natural, and "the flat reading of the same pitch class is an ENGRAVING decision taken
downstream against context". That engraving decision is not built for any note. Today a bII *line* note would
engrave as C# in C, and so would a struck tone minted as above.

What the field guarantees is that every struck tone carries **its own degree**. The day the flat reading is built (the
tone carries the upper letter's degree while sounding the raised natural below, `spelling.py:16-18`: "a lowered one -1
(a flat) automatically"), a bII member spells Db through the same code that will spell its line. A struck tone never
spells differently from, or worse than, its own line. No G3d grid draws a bII (S1.1), so building it now would be
untested code with no caller. **This is operator question 5**, because it reverses the stated internal convention.
Fixture now: a struck tone whose degree is *not* `degree_in_key(pitch)`, for example the diatonic 3rd below a raised
leading tone in a re-keyed frame, keeps its minted letter through `spell_voice`.

### 4.4 M008 headroom here

| Module / function | Now | After |
|---|---|---|
| `emission/emit.py` | 12/80 (grandfathered) | about 22 |
| `spell_and_emit` | 11/30 | about 19. The co-onset refusal and attach go in a new helper `emission/emit_struck.py` (about 15) if it nears 25. |
| `theory/grid_harmony_spelling.py` | 79/80 | **79** (untouched) |

---

## 5. Checker (item 4)

### 5.1 Two readings, from one object

`check_piece` today passes `by_voice` (lines) to the line kinds and raw `notes` to the sonority-ish kinds. With the
field, **`by_voice` is the field Notes**, one per gesture with its tones on board, so a sonority predicate reads
`sounding_pitches(vp.na)` straight off the `VerticalPair` (`piece_checker_applicator.py:26`; `_walk_ticks` still sees
one monophonic list per voice). The only orchestration change:

```python
sounding: list[Note] = sounding_notes(notes)        # +1 statement: check_piece 28 -> 29/30 (module grandfathered)
```

`sounding` is passed in place of `notes` to the raw readers (`piece_checker.py:232, 236, 241, 244, 263, 267, 284,
285`), so their inputs are *exactly today's* for the migrated producers. Field `notes` still goes to `_split_by_voice`
and to the two readers that split internally (`:230-231`).

### 5.2 Per kind

| Kind | Tier | Reads in G3d | Change |
|---|---|---|---|
| `range` | ERROR | **sonority** | `_check_ranges` (`piece_checker_geometry.py:21`, 10/30) loops over `sounding_pitches(n)`. The compass is the body union (`PairScope.range_of`); a hand's own range is playability's (S6). |
| `unwarranted_chromatic` | ERROR | **sonority** | `_check_chromatic_warrant` (`piece_checker_chromatic.py:102`, 16/30): each struck tone needs the **harmonic warrant only**, `pitch_is_licit(pitch, slot)` with no `into_slot` ascent, plus the retrieved-gesture clause. A struck tone has no stepwise neighbour, so the figural warrant does not apply. |
| `unresolved_struck_second` | ERROR | **sonority across voices** | `_pair_faults` (`piece_checker_struck_second.py:43`, 14/30): every (pa, pb) pair with pa from `sounding_pitches(na)` and pb from `sounding_pitches(nb)` at a common attack. "Steps on" for pitch p of gesture `idx`: the voice's next *contiguous* gesture holds some sounding pitch within a step of p (the chord moving as voices, `wf1/01` S(summary)). A 2nd *inside* one hand is not this kind (G3d never strikes one, S6.2). |
| `final_sonority` | ERROR | sonority | unchanged code; fed `sounding` |
| `span_boundary`, `dead_repeat` | ERROR | sonority | unchanged code; fed `sounding` (struck tones share timing; `dead_repeat` is bowed-only) |
| `literal_repeat` | ERROR | **lines** | unchanged. Struck tones cannot make a loop the line does not, and folding them into the cell only makes the gate more lenient (`wf1/01` consumers). |
| `parallel_perfect`, `beat_octaves`, `metric_parallels` | WARNING | **lines** | unchanged. D013 is stated between voices; a struck tone is not a voice. Scarlatti writes chord-tone parallels at 4.5% cross-hand and 5.4% within a hand, mostly octave doublings (`08` (h), `13` claim 7). |
| `voice_crossing` | WARNING | **hand envelope** | relation `vp.na.pitch < vp.nb.pitch` (`piece_checker_crossing.py:136`) becomes `min(sounding_pitches(na)) < max(sounding_pitches(nb))` |
| `voice_unison` | WARNING | **shared key** | `==` becomes `set(sounding_pitches(na)) & set(sounding_pitches(nb))` |
| `cross_relation` | WARNING | **sonority** | `_check_cross_relations` (`:48`, 22/30): struck tones join both the raised and the natural candidates across voices |
| `chord_not_stated`, `unrooted_arrival`, `monotone_pitch_field`, `part_fusion` / `part_collision`, `unmarked_handoff` / `part_never_leads`, `hand_reach` (bodies with `hand_span`) | WARNING | sonority | unchanged code; fed `sounding` |
| `unprepared_dissonance` (R015), `masked_resolution`, `exposed_second_over_sustain` | cadence-scoped | **lines** | **not extended in G3d** (S13). Struck tones are planned only in figuration spans, never in a cadence stamp, so these could only be warnings for them. The producer prices the same consonance predicate as a cost (S6.4). |
| `exposed_second` | WARNING | lines | not extended (S13) |
| `bar_shape_repeat` | WARNING | lines | unchanged |

New module `src/checker/piece_checker_sonority.py` (about 25 SLOC) holds the shared predicates: `hands_cross(upper,
lower)`, `shared_key(a, b)`, and `steps_on_any(line, idx, pitch)`. The checker kinds above **and** the G3d producer
(S6.4) both call them, so one authority defines what a crossing or an unresolved struck 2nd is (L017).

### 5.3 How a struck-tone parallel or doubling is priced

**It is not priced in G3d, and that is the rule working, not a gap.** `fault_cost` reads only the checker's own
verdict (`checker/fault_cost.py:1-15`), and no checker kind reads a struck tone's parallel: D013 and W4 stay on lines by
the decision above, on the corpus evidence. The `CLAUDE.md` "Out of the rut" ruling forbids a per-module veto or cost
list. A doubled leading tone across hands is Scarlatti's too: 6.6% of leading-tone onsets, 10.4% in 3/8, in V/vii°
(`08` (h)). If Bob or the operator names audible doubling octaves, the fix is a cost in `hand_struck` for that named
fault ("a rule a listener named is a cost"), never a veto. Both precedents *veto* this WARNING kind:
`pseudo_third._drop_parallels`, and `realize_support.certify:59-67`, which drops parallel members. That contradicts
the 2026-10-07 ruling. Their behaviour is **not changed here** (S13), because changing it moves their notes.

### 5.4 Crossing and unison across hands

Both kinds read the envelope and the shared key (S5.2). Shared body only: `PairScope` visits keyboard pairs. In the
producer, a **shared key is hard** (playability: one key struck for two parts, `fault_cost` docstring and
`playability_hand_reach._one_key_twice`), while an envelope crossing is a **cost**.

### 5.5 `.note` re-read parity

`tools/check_piece_cli.load_note_csv` (`:33`, grandfathered) folds rows through `fold_struck` when `<stem>.struck`
exists. It **refuses** a file that has co-onset same-track rows but no `.struck`, because such a file carries no line
identity ("re-compose it"). The re-read then gives the field Notes the compose held: pitch, onset, duration, voice and
tones, with degrees set to 1, as the CLI already does for lines; no kind reads a degree (L025/0179).

Parity is exact for the kinds the CLI can evaluate. The CLI passes no grid, spans or cadences, so the chromatic, harmony
and span kinds are absent from it, as they are today. **Test** (in `tests/check_piece_cli_test.py`, owned by step 3):
for a chorded fixture, `check_piece(field notes)` must equal `check_piece(fold(the written .note + .struck))` under
identical arguments. This compares two paths in one run, not a stored output (E008).

`tools/research/repetition_load` (the pre-audition loop gate) keeps reading rows "chords intact" (`checker/repetition.py:103`).
That reading is a *lenient superset* of the compose gate's line reading: a loop found there implies a loop in the
lines. So it cannot pass a piece the compose gate fails, and is documented, not changed.

---

## 6. Playability (item 5)

### 6.1 The rule

Per hand (each part of `keyboard_2` is one actuator), at every gesture:

- `len(sounding_pitches) <= max_simultaneous` (3, `harpsichord.yaml:30, 43`);
- span ≤ the hand's span, **12 by the 2026-10-09 ruling**;
- every pitch inside the hand's **own actuator range**. This is the same range `range_guard.assert_in_range` already
  holds every generated note to (`common/range_guard.py:14-30`, `inst.in_range`), so it refuses nothing a chordless
  genre writes.

Across the hands: **no shared key**. The test is `ActuatorReach.can_hold` (`playability_reach_model.py:33-56`),
unchanged. All of this is **hard in the producer** (`fault_cost` docstring: playability is hard).

### 6.2 The checker's report

New `src/playability/playability_part_hand.py` (about 20 SLOC): `part_hand_faults(notes, scoring)` for bodies that state
**no** `hand_span`, each part read through its own actuator. The actuator is found by matching the part's compass, the
`sectional_chordal.bass_window:63-71` precedent. It is reported as the existing `hand_reach` WARNING kind
(`piece_checker_hand_reach.py:17`), so no new kind or tier is needed and the `constants_piece` partition is
untouched. It is called beside `reach_bodies` at `driver_pipeline.py:336`. A chordless `keyboard_2` piece has one
pitch per gesture, which can never fail, so the report is byte-identical.

`keyboard_2.yaml` `hand_span: null` **stays null**. Its meaning (`formation_rules.py:93`) is a ruled span for a body
whose hands carry several parts (R8), which `keyboard_2` is not.

### 6.3 The span value (the ruling)

The default implementation follows the ruling's wording, "the harpsichord hand span": `data/instruments/harpsichord.yaml`
right_hand and left_hand `span: 10 → 12`, with its header comment rewritten (R8 and the instrument now agree).
**Collateral, verified (S1.1):**

- the toccata's and capriccio's chordal body window (`sectional_chordal.bass_window`) moves: its ceiling drops by 2 and
  its reach rises by 2, so their notes move;
- `tools/research/census_nvoice_seats_test.py:164`'s premise ("the ruling must still differ from the instrument file") becomes
  false and must be restated.

Since this moves a genre he did not mention, **its scope is operator question 1**. If he scopes it to the scarlatti
hands, the 12 is stated on the scarlatti binding instead, and the toccata keeps reading 10.

### 6.4 In the producer: the gap between the hands, and `monophonic`

- **Gap.** Struck tones sit between the hands. Shared key: hard. Envelope crossing: cost, through
  `piece_checker_sonority.hands_cross`. The consonance of a struck tone against the other hand's sounding pitches on a
  pulse is a cost, through the checker's own `chord_context_consonant` (`piece_checker_consonance.py:23`). In the
  corpus the LH chord's top sits a median 9 semitones under the RH (`02` (e)), and crossing at a chord onset is 2 in
  1,886.
- **`Instrument.monophonic`.** `driver_capability.part_instrument:113` derives `monophonic = (max_simultaneous == 1)`
  instead of hard-coding True. It has no reader, the `.brief` dump carries no Instrument, and `asdict(ResolvedBrief)`
  holds none, so the change is output-neutral. `playability.md` S7's "declared but inert" line is updated.

---

## 7. The plan: the music (item 6)

### 7.1 Where each decision lives

| Decision | Where | When | Why |
|---|---|---|---|
| per-piece density (RH, LH) | `planner/struck_plan.py` | pre-grid, in `figure_plan_for_piece` | A005 (RNG only in the planner); a per-sonata trait (`b_` S1.3) |
| which bars and onsets | same | pre-grid | needs only the drawn cells (eligibility), the restate roles and the seed |
| RH passage interval class (3rds vs 6ths) | same | pre-grid | measured run classes (`07` (d)) |
| which tones | `surface/surface_struck.py` (`hand_struck`) | render, after `beat_bass` | needs both lines, the slot, the frame and the hands |

The draw is **not** in `figure_plan.yaml`. Its loader validates exact keys and is at 61/80 SLOC, and a `chords:` block
(about 25 statements of validation) would overflow M008. The facts go into a **sibling table in the same slice**,
`data/mined/scarlatti_binary/struck_plan.yaml`, written by the same miner run, with its own exact-key loader,
`planner/struck_plan_load.py`. `figure_plan.yaml` and its loader are byte-unchanged.

### 7.2 What is mined (R10: study, then rules, then compose; composing never reads a named sonata)

`tools/research/mine_keyboard_texture.py:35` `_staff_bars` keeps the top or bottom note per onset. A new sibling reader,
`_staff_onsets` (every pitch, gate and release per onset, with gate > 0 and duplicates dropped), feeds a new
`analysis/keyboard_struck.py` and `analysis/keyboard_struck_table.py`. `_staff_bars` becomes the projection of
`_staff_onsets` (top or bottom) **only if** a re-mine writes `figure_plan.yaml` byte-identically. That is a build-time
screen; if it fails, the two readers stay separate.

The table holds per-sonata **counts**, never names (the pairs are anonymous, so no named sonata is read):

```yaml
corpus_stamp: {...}
metres:
  3/8:
    movements: 22
    grid: "1/8"            # the strikable onset grid  (the miner's definition, read back by the planner)
    min_value: "1/8"       # the strikable line-note value
    pieces: [[rh_struck, rh_eligible, lh_struck, lh_eligible], ...]   # one row per sonata, unnamed (22)
    upper:
      run_bars: {1: n, 2: n, 3: n, ...}        # lengths of runs of struck bars
      within_bar: {downbeat: {n, struck}, other: {n, struck}}
      restate_keep: {n, kept}                  # a RESTATE bar keeps the bar before's struck slots
      run_class: {third: n, sixth: n, mixed: n}
      interval_by_role: {root: {third: n, sixth: n, octave: n, fifth: n}, third: {...}, fifth: {...},
                         seventh: {...}, other: {...}}
    lower:
      run_bars: {...}
      within_bar: {downbeat: {...}, other: {...}}
      band_edges: [48, 55, 60]
      shape_by_band: {"<48": {octave: n, third: n, fifth: n, sixth: n, triad_53: n, triad_63: n, triad_64: n},
                      "48-54": {...}, "55-59": {...}, ">=60": {...}}
```

All facts are lockstep-only (one release). The RH facts are taken where the lower staff sounds (staff ≈ hand,
`wf2_release/01` S4), because G3c's LH never rests (`09` S2.3). The eligibility predicate (`grid`, `min_value`) is
defined in `common/` and read by both the miner and the planner, so they cannot drift (L017).

### 7.3 The draw (`planner/struck_plan.py`, salts 929 for RH and 937 for LH, module-private like `figure_plan.py:31-32`; checked unused)

1. **Level.** One row of `pieces` is drawn uniformly, giving the target shares of eligible onsets
   `level_rh = rh_struck/rh_eligible` and `level_lh` likewise. Drawing one row keeps a sonata's RH and LH character
   together; the joint distribution is measured, not authored.
2. **Budget.** `T = round(level × eligible onsets of the piece)`, per hand. Eligible means a cell onset on the 8th grid
   with a value of at least an 8th, read from the already drawn `cells` and `lower_cells`, so the six-16ths cells never
   qualify (`02` (b), `07` (b)).
3. **Runs.** Until T onsets are struck: draw a run length from `run_bars`, draw a start uniformly among eligible bars
   not yet struck and not adjacent to a run, and strike that run's eligible onsets at the measured `within_bar` rates.
   The last run is cut to land exactly on T. Persistence (P(s|s) about 78%) is then a *consequence*, which is checked
   in the prediction rather than tuned.
4. **RESTATE bars** (from the figure plan's roles) keep the previous bar's RH slots at the measured `restate_keep` rate
   (about 75%, `07` (e)).
5. **RH passage class.** Each RH run draws a class (third, sixth or mixed) from `run_class`.
6. **Trace (D003)**, new and scarlatti-only:
   `L1 Struck plan: RH level 17% (T/E onsets), runs bars a-b(third), ...; LH level 23% (...)`.

**Data shape.** `common/domain_figure_plan.FigurePlan` (22/80; `__post_init__` 13/30) gains three **required** fields:

- `struck: tuple[tuple[bool, ...], ...]`, aligned to `cells`;
- `lower_struck: tuple[tuple[bool, ...], ...]`, aligned to `lower_cells`;
- `struck_class: tuple[str, ...]`, per bar: "third", "sixth", "mixed", or "" for an unstruck bar.

`__post_init__` asserts alignment and that every flagged onset is eligible. The fields are required so there is no
silent default. Only scarlatti builds a `FigurePlan`; the tests constructing it are updated.
`draw_figure_plan` (23/30) calls `draw_struck(...)` once, giving about 24/30; its RH and LH streams are untouched, so
roles, cells, shifts and lower_cells are bit-identical.

### 7.4 Which tones: `hand_struck`, the sixth surface family

**The recipe.** `common/domain_surface.SurfaceRecipe` gains `struck: str`. `surface_recipe.py` reads `fields()`, so the
key is automatically required (`:19`). Only `scarlatti.yaml` declares `surface:`; verified by `grep -rln "^surface:"
data/`. Its block gains `struck: hand_struck`. The genre's `.brief` gains the field, which is scarlatti-only.
`surface_algebra.md` S4 records the sixth family.

**The dispatch** (`surface_render.render_surface`, 20/30, rising to about 23/30). After `lower` (`:95-98`) and before
`spell_and_emit` (`:104`):

```python
struck = _select(table=STRUCK, key=recipe.struck, family="struck")(
    lead=lead, lower=lower, span=spec, frame=frame, grid=harmonic_grid, scoring=scoring, tracer=tracer)
notes = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid, struck=struck)
```

`assert_in_range` (`common/range_guard.py`) loops over `sounding_pitches`, which is identical for every chordless
note. `introduced_parallels` (logging, `:107`) keeps reading the lines.

**`hand_struck`** is split across three modules for M008:

- `surface/surface_struck.py` (about 40 SLOC): the dispatch and the trace;
- `surface/struck_candidates.py` (about 50): candidates and previews;
- `surface/struck_dp.py` (about 45): the DP.

For each span it does the following.

1. **Planned onsets.** From `span.figure_plan`'s flags for the span's bars, it asserts that each planned RH onset is a
   `lead` note with exactly that onset and value, and each planned LH onset a `lower` note.
2. **Candidates** per onset, each with a preview of its sounding pitch (the slot's raise rule) and its letter (S4.1):
   - **RH**: tones below the line from `interval_by_role[role]`, every interval with at least a 5% share for the
     line's role in the slot. The role is read from the line pc against `slot.chord_pcs` and `root_pc`.
   - **LH**: shapes above the bass from `shape_by_band[band(bass)]`, **restricted to slot chord members**
     (`wf1/02` (a): 90% of LH added tones are members). A member raised by the slot is admitted the way
     `arioso_voicing.chord_tone_degrees` admits a genuine raised tone (`surface/arioso_voicing.py:26-46`).
   - **"none"** at every planned onset.
3. **Hard filter** (the ERROR kinds through `fault_cost.is_hard_kind`, plus playability):
   - `range` (each hand's own actuator range);
   - `unresolved_struck_second` (`piece_checker_sonority.steps_on_any`, evaluated on DP *transitions*, because
     stepping on depends on the hand's next choice);
   - can_hold per hand (span 12, at most 3 notes);
   - no shared key across the hands.

   `unwarranted_chromatic` cannot arise by construction (natural or slot-raised pitches only), so it is asserted after
   spelling rather than filtered.
4. **Objective**, lexicographic, all terms read from the checker's severity or from measured tables, no authored
   weight:
   1. the checker WARNING units the choice writes, through the shared predicates (envelope crossing, cross relation);
   2. the planned onsets left unstruck;
   3. a style cost of `-log p`:
      - the measured interval given the line role (RH);
      - the measured shape given the band (LH);
      - keeping the passage class across a run (measured share of constant-class runs);
      - for a RESTATE bar, keeping the previous bar's intervals (`restate_keep`);
      - consonance against the other hand's sounding pitches on a pulse (`chord_context_consonant`).
5. **Exact DP** over the union of planned onsets of either hand in the span. The state is (RH choice, LH choice), at
   most 4 × 8. It returns the minimum-cost **complete** assignment. There is no budget, so there is nothing to
   complete greedily.
6. **Construction asserts** after spelling: every RH tone lies below its line, every LH tone above its bass, every LH
   tone is a member or a slot-raised member (`assert_accompaniment_chord_tones` over the LH tones, `surface_contract.py`),
   and the hard predicates still hold on the *spelled* pitches. A suppression revert could in principle change a
   tone; it is refused loudly, never silently patched.
7. **Trace (D003)**:
   `L2s struck bars a-b: RH k/n planned struck (3rd x, 6th y, 8ve z), m unstruck (reasons); LH k/n (8ve, 3rd, triad ...)`.

"none" is how "fallbacks are illegal" is honoured. An onset the plan wanted but cannot legally strike is a *choice in
the search*, priced by term 2, so the DP never drops a playable chord. Every such onset is traced with its reason. A
drop rate above 10% of planned onsets is a hard stop (S11), because it would mean the plan's eligibility rule is wrong.

### 7.5 `beat_bass` interaction

`beat_bass` reads one RH pitch per onset (`events = sorted(lead)`, `surface_beat_bass.py:44`; `_mel_pitch_at`). The
struck channel is built **after** both lines and never merged into `lead`, so `beat_bass`, `gait_bass` and
`_bass_beats` are untouched and **the bass line is G3c's exactly**. The RH line is too: the struck draw uses its own
salts, and the struck tones cannot move a line pitch (S4.2: a struck tone is natural only where its slot does not
raise it, so it introduces no new natural into a raising slot). The cost is that the bass knows nothing of the struck
tones. That is acceptable because every cross-hand constraint lives in the DP (step 3, hard; step 4, cost).

### 7.6 The measured facts the plan obeys, item by item

| Measured fact | How G3d obeys it |
|---|---|
| Chords on the 8th pulse, on 8th-or-longer line notes, never on running 16ths | Eligibility rule; the `FigurePlan` assert |
| In passages, P(chord bar \| chord bar) 73-78% | Runs from `run_bars`; persistence predicted |
| Density per piece from the measured spread | One `pieces` row per piece |
| RH 3rd/6th (8ve, 5th) below, by line role; parallel runs | `interval_by_role`, the run class, the class-keeping cost |
| LH 8ve/3rd/5th above the bass, close triads | `shape_by_band`, members only |
| Repeated chords | **Not addressed** (S13): `beat_bass` keeps its motion preference, so a struck chord repeats only where the bass repeats |
| Three 8ths struck | Three-8ths cells are eligible; `within_bar` |
| Cadence arrivals thinner; final arrival one note per hand | Struck tones are planned only in figuration spans; cadence stamps stay soprano plus bass (`cadence_render_pipeline.py:302-306`), so the final arrival is one note per hand. The optional LH octave is **not addressed** (shared cadence code). |
| Both hands at once rare, on downbeats | Independent draws give about 3-5% overlap, against the corpus's 2.8% (`b_` S1.3). The downbeat preference is **not modelled** (S13); the overlap is predicted. |

---

## 8. Byte identity (item 8)

The screen is `tools/q1.py` before and after each step, across every genre (E008: a screen, not a test). Before step 3,
`.struck` is added to `q1_diff.TEXT_SUFFIXES` so struck rows are compared.

| Genre | `.note` / `.mid` | `.human.mid` | `.ly` / `.mxl` | `.trace` / batch_summary | Why it is in scope |
|---|---|---|---|---|---|
| Every chordless genre | identical | identical | identical | identical | every seam is the identity on empty `struck` |
| **duetto** (Device D episodes) | identical (S2.2 order) | **moves** where Device D sounds | moves where a double's accidental differs from its head, and at stems | fault lines **may gain `hand_reach`** (the one-hand tenths, S6.2) and envelope warnings; counts identical (`sounding_count`) | L017 migration; the must-fix humanisation, LilyPond and stem bugs; the playability report the ruling makes true |
| **toccata / capriccio** | identical except predicted **bass spellings** (S4.2); **plus the chordal body if the span ruling is instrument-wide** (S6.3) | moves at chords | moves at chords | arioso arrivals read the planned bass (`m`) as line, so fault and annotation lines there may change | L017; the spelling must-fix; the ruling |
| **scarlatti** | G3c rows **unchanged**, struck rows added, a `.struck` file | changes | changes | new L1/L2 lines, counts include struck tones | the stage |

The shared-path fixes deliberately allowed to move other genres, and why each is in scope:

1. LilyPond member accidentals. This is a live bug: a raised member loses its sharp and a natural member gets a forced
   natural. Scarlatti's RH dyads would expose it every bar (for example G#-B under E in A minor).
2. Stems from the chord's extremes, per `notation_output.md` S3.10's own spec, and `_opposed` agreeing with REJECT 2.
3. A chord stays on its head's staff at an excursion edge. Otherwise REJECT 1 and a `<staff>` mismatch follow, and the
   LH's 3rd dyads around C4 will sit at the split.
4. Played length phrases a chord as one group.
5. Line-only humanisation. Today members are read as melodic neighbours, so inégales swing them apart.

The handoff (item 4) lists each of these as a must-fix, and each moves only pieces that already have same-voice chords.

---

## 9. Writers, humanisation, trace (item 7)

### 9.1 `.note`, `.mid`, and the `.struck` sidecar

- `driver_outputs._score_render_events` (`:82-121`, 8/30; module 76/80): `note_events` iterate
  `sounding_notes(all_notes)`, and `score_events` iterate `sounding_notes(realise_ornaments(...))`. Both changes are
  in place with no new statement. `realise_ornaments` passes unornamented Notes through untouched
  (`ornament_realise.py:59-72`), and the Note invariant keeps trills off chords, so `_trill`'s `Note(...)` rebuild
  (`:49`) can never drop a field.
- **`<stem>.struck`**, new module `output/struck_sidecar.py` (about 25 SLOC): `write_struck_rows` and
  `read_struck_rows`. Header `offset,track,midi`, one row per struck tone, sorted, `note_decimal` offsets, ASCII. It is
  written **only if** a piece has a struck tone, so a chordless output is byte-identical. The call goes where the
  `.note` is written: `driver_outputs.py` 76 → 77/80. The publisher bundle copies it when present.
- **Re-readers that fold:**
  - `tools/check_piece_cli.py` (S5.5);
  - `assembly/section_join.py` (48/80) gains `join_struck` with the same offset shift, and `tools/capriccio_fugue.py:78`
    joins the sidecars before `check_piece_cli` runs on the join (`:122`);
  - `tools/research/breath_census.py` and `tools/research/repetition_load.py` read rows, as the in-process readers now do (S9.4), so no
    fold is needed.
- **Rule for agents and Bob** (`corpus/samples/README.md`, `workflow/bob.md`, runbook S5): rows sharing a track and an
  offset are one part's struck chord. In a composed piece, the line row is the one *not* listed in `<stem>.struck`.

### 9.2 LilyPond and MusicXML

- `engrave_score` (`output/engrave.py`, 24/30): `build_score_source(notes=sounding_notes(notes))` in place.
  `build_annotation(notes=notes)` keeps the field lines, so the artefact detector reads the line (`wf1/03` risk 6).
  Each sibling carries degree and local_key, so `spell_voice` (`spelling.py:68-118`) is satisfied.
- `ly_voice._chord_members` (8/30) returns `(note, tag)` pairs, and `ly_note_tokens.note_token` (16/30, rising to
  about 19) suffixes each member from **its own** `tag.accidental` and courtesy. The tie and `\trill` stay
  chord-level.
- `stem_assign` (54/80): `_solo` and `_group_direction` take the chord member farthest from the middle line;
  `_opposed` compares the chord's top or bottom, consistent with `layout_check_rules` REJECT 2.
- New `output/staff_chord_unit.py` (about 12 SLOC), called in `staff_layout.resolve_layout` (19/30 → 20) right after
  `assign_staves`: every member takes its head's staff and clef through `member_of`. `staff_assign._grand_staff` is at
  **29/30** and is not touched.
- `cross_staff.flag_cross_staff` (18/30): members are skipped (`member_of`) when picking a group's first and last notes.
- MusicXML `mx_note.build_note` is unchanged; it is correct once members share their head's staff (`wf1/03`).

### 9.3 Humanisation and the consort

- **Line-only.** `driver_sidecar.build_humanise_sidecar` (`:114`, 6/30; module 63/80) writes `"struck": [pitches]` on a
  note entry **only when non-empty**, so a chordless sidecar is byte-identical. `_SidecarNote` gains
  `struck: tuple[int, ...] = ()`; an absent key is the empty encoding, not a default.
- **Expansion after shaping.** A new `humanisation/struck_events.py` (about 15 SLOC) is called inside
  `engine.humanise_with_articulation` (`:155-235`, module grandfathered) after `shape_ensemble` and before
  `performed.sort`. Each PerfNote's `index` finds its struck pitches, and one `HumanisedNote` per tone is emitted with
  the **line's** humanised onset, duration and velocity.
- **Which walks see only the line.** The melodic, inégales, motor-offset and phrase-peak walks
  (`analysis_melodic_voice`, `timing_inegales`, `timing_offsets`, `analysis_phrase:61`) never see a struck tone, so
  they read the line (`wf1/03` risk 7, `14` missed: phrase peak). `_note_articulations` keys one record per gesture.
  `assert_performable` admits the co-onset, equal-duration siblings (`wf1/03` precedents).
- **Played length.** `exordium_played_length._apply_played_length` (19/30, rising to about 23) groups co-onset events
  of one channel. The group's inter-onset gap runs to the next strictly-later onset, and its fill and role velocity
  apply to every member, which fixes "only the last member is phrased" (`:125`).
- **`publish --video` parity.** The `.mid` comes from `sounding_notes(performed)` and the `.human.mid` from the expanded
  humanised events, so the (channel, pitch) multisets are equal and `video_beatmap.quarter_anchors` (`:89`) holds.
  Must-reject test: a sidecar note with N struck pitches yields 1 + N human events.
- **Struck or rolled?** Struck together. The scarlatti consort's vcsl target does not roll, and rolling is the
  operator's taste (`wf1/03`).
- **Mix.** LH octaves and triads sum on one channel (`mix/consort_keyboard_seat.py`). Bob cannot measure balance
  (CLAUDE.md), so the render is delivered for the operator's ear and the duck is re-tuned only if he names an
  imbalance.

### 9.4 Trace, counts, scorer and reports

The counts become sounding counts, which is identical for every genre today:

- `tracer_plan_lines.render_span_line` (12/30) counts `1 + len(n.struck)` per Note, in place;
- `driver.py:436` passes `trace_render_total(sounding_count(all_notes))`;
- `tools/compose_run.py:130, 140` take `notes=` from `sounding_count`. The module is at 78/80; the change is in place.

`driver_pipeline._gate_and_score` (18/30 → 19; module 78 → 79/80) computes `sounding = sounding_notes(all_notes)` once
and passes it to `hand_reach_faults` (bodies), `trace_breath_report`, `attest_entries`, `score_piece` and
`trace_realized_register`. These are the raw readers, so their inputs are today's exactly. `check_piece` and the new
`part_hand_faults` get the field Notes.

One consequence is stated, not hidden: for scarlatti the breath report's runner (most attacks per bar,
`breath_report_stops.py:35`) and the smoothness score read struck rows as attacks and intervals. Both are report-only
(S13).

### 9.5 Guards against silent loss

The field's characteristic risk is a pass that rebuilds a `Note` by naming its fields and so drops the tones. On the
three chorded paths the field survives:

- `render_surface` → `replace(local_key)` → `periodic.render_model_body` → the driver sort → `apply_breaths`
  (keyboards verbatim, `replace(duration)` elsewhere);
- `spell_and_emit` → `sectional.py:132` `replace`;
- `render_finalise:190` → `episode_renderer:277` `replace`.

Asserts are added where a rebuild could meet a struck Note: `theory/harmony_realise.tie_suspensions` (18/30, `:109`
next to the ornament assert) refuses to merge a chorded note. Each producer gets a unit test that its emitted Notes
carry the field.

---

## 10. Tests: must-reject fixtures for every new validator (item 9; E008, no golden files)

1. **Note** (`tests/domain_note_test.py`): refuse a tone equal to the line pitch; unsorted tones; duplicate tones; a
   degree of 0 or 8; ornament plus struck; a non-`StruckTone` element. Accept a valid dyad.
2. **`struck_chord`**: `sounding_notes` gives 1 + N Notes sharing onset, duration, voice and local_key, in ascending
   pitch; a chordless list comes back as the same objects; `fold_struck` refuses a struck row with no line row, a group
   whose every row is struck, and an uncovered co-onset group.
3. **`spell_and_emit`**: refuse a co-onset group in a voice's `RawVoices`; refuse a struck key with no line tuple;
   raise a struck tone in a raising slot; suppress a struck raise against another hand's natural. **Toccata repro:** an
   A-minor bass F → G# with a struck chord on the F must spell F# (pass 2). This fails on today's members-in-line path,
   which is the regression the step fixes.
4. **`voice_lines`**: refuse co-onset same-voice Notes, with the struck message. `duetto_devices_test.py:444-480` and
   `artefact_detect_test.py:220-280` are rewritten to pin the field reading.
5. **Checker**:
   - `range` fires on a struck tone out of compass;
   - `unwarranted_chromatic` fires on an unlicensed struck tone;
   - `unresolved_struck_second`: a RH struck tone a 2nd from the LH line with neither stepping fires; one that steps on
     through its next chord does not;
   - crossing fires on the envelope (a RH tone below the LH top);
   - unison fires on a shared key;
   - `cross_relation` fires between a struck tone and the other hand;
   - **parity**: `check_piece(field)` equals `check_piece(fold(written .note + .struck))`; the CLI refuses co-onset
     rows with no `.struck`.
6. **Playability**: `part_hand_faults` fires on a LH chord spanning 13, on 4 notes in one hand, and on a struck tone
   outside the hand's own range; a chordless `keyboard_2` piece yields none.
7. **Plan**:
   - `FigurePlan` refuses a flag on a 16th onset, a flag off the 8th grid, and misaligned flags;
   - `struck_plan_load` refuses a missing key, an extra key, a negative count, and `pieces` rows with struck greater
     than eligible;
   - `draw_struck` lands exactly on T for a fixed table and seed (a behaviour test, not a golden file), and never
     flags an ineligible onset.
8. **`hand_struck`**: refuse a RH tone above its line or a LH tone below its bass (assert); the DP returns "none" with
   a traced reason when every candidate is hard-illegal; a playable candidate is never dropped.
9. **Writers**:
   - a chorded Note yields N `.note` rows and N−1 `.struck` rows; a chordless piece writes no `.struck`;
   - humanised events are 1 + N with the line's onset, duration and velocity;
   - played length phrases every member alike;
   - `join_struck` shifts offsets and refuses a mismatch.
10. **LilyPond**: a raised member over a natural head prints the member's sharp and no forced natural on the head;
    stems come from the extremes; a chord straddling the split stays on the head's staff, so layout REJECT 1 does not
    fire.
11. **`tie_suspensions`**: refuse merging a chorded note.
12. **`probe_notes_moved`** (E011 tool): an additive-only change reports moved > 0. The tool's `compare` (`:72`)
    counts the maximum of the one-sided differences. The E011 bar does not bind G3d either way, since the operator
    named the fault.

---

## 11. Docs changed in the same commits (item 10)

- `docs/Tier1_Normative/vocabulary.md` S4: **struck chord / struck tone** (S3).
- `docs/Tier4_Specs/domain.md`, Note spec (`:252`): rewritten from `common/domain_note.py`. It is already stale (no
  Ticks, no local_key, no ornament); add `StruckTone` and the invariants.
- `docs/Tier4_Specs/piece_checker.md` input invariants (`:273`), and the lines-versus-sonority table (S5.2).
- `docs/Tier2_Architecture/playability.md` S7 (`:385`, `:397`) and S10 (`:514`): the per-part reading, span 12,
  `monophonic` derived.
- `docs/Tier5_Guides/humanisation.md:37`: "monophonic" becomes "monophonic lines; a struck chord's tones follow their
  line".
- `docs/Tier4_Specs/notation_output.md` S3.10 (`:674-694`): notation head versus line; stems; the staff unit; member
  accidentals; **delete the stale `close_pac` sentence**. Also `docs/Tier4_Specs/prelude_planner.md:244`.
- `workflow/bob.md` (`:32`), `workflow/runbook.md` S5, `corpus/samples/README.md` (`:65`): the composed-chord row rule
  and `.struck`.
- Docstrings: `theory/voice_line.py:1-18`, `checker/piece_checker_timeline.py:28-38`, `playability/playability.py:1`,
  `humanisation/chords.py:1-25`, `episode/pseudo_third.py:1-31`, `realizer/realize_support.py:12-13`,
  `planner/arioso_struck.py:6-8`, `common/domain_note.py:33-35` (the ornament comment is already wrong: the `.mid`
  *sounds* the sign).
- `docs/Tier3_Design/scarlatti_genre.md`: the G3d section (S1 numbers including `b_`, this design, the prediction).
  S4 G3's "What G3 does not address" is updated.
- `docs/Tier3_Design/surface_algebra.md` S4: the sixth family `struck`.
- `docs/Tier3_Design/toccata*.md` (support members and arrival octaves are struck tones; the arioso's line is the
  planned bass) and `duetto_genre.md` S3.3a (Device D rides the field).
- `data/instruments/harpsichord.yaml` header comment (S6.3).

---

## 12. Written prediction for the confirming recompose (item 11)

The four seeds are those of G3c: **C/1, G/2, Am/2, Dm/4**, in 3/8, with 52, 70, 70 and 66 bars (body unchanged).

**What does not move.** Every G3c line row: the RH line, the LH bass, every rest and the cadence stamps. The check: take
each G3d `.note`, remove the rows listed in its `.struck`, and the result must equal G3c's `.note` byte for byte.

**What is added.** Struck rows only, inside figuration spans, never in a cadence stamp.

**How many**, per piece; the levels are traced on the L1 line:

- **RH struck onsets = round(level_rh × E_rh) − traced drops.** E_rh is 79, 74, 74 and 101.
  - At the corpus median level (16.9%) that is about 13, 13, 13 and 17 struck onsets: about 6% of C/1's 208 RH onsets,
    4% of G/2's and Am/2's 334, and 7% of Dm/4's 247. The corpus's per-sonata lockstep median is 6.6%
    [1.4, 11.1].
  - Across seeds the level is one of the 22 measured rows, so expect 0-12% of RH onsets per piece.
- **LH struck onsets = round(level_lh × E_lh) − drops.** E_lh is 86, 139, 139 and 134.
  - At the median level (22.9%): about 20, 32, 32 and 31, which is 15-18% of LH onsets. The corpus median is
    14.0% [5.5, 26.3].
  - Range: 0-40%.
- **G/2 and Am/2 get identical struck slots** (seed 2, one plan); only their tones differ by key.

**Where.**

- RH: on three-8ths bars, quarter notes and held notes only, never in a six-16ths bar. In runs of about 1-5 bars;
  realised bar persistence about 70-85% (corpus 78%).
- LH: on three-8ths, held-bar and quarter-plus-8th cells.
- Both hands struck at one onset: at most 5% of common eligible onsets.

**What.**

- RH dyads only: 3rds 45-60%, 6ths 20-35%, octaves 5-15%, 5ths ≤ 5%. This mixture comes from `interval_by_role` and
  matches the corpus's 47.9 / 26.0 / 10.7 (`07`). The tone follows the line by step in a majority of run onsets
  (corpus 59%).
- LH, weighted by G3c's bass bands: octaves about 25-35%, 3rds about 20-30%, close triads about 15-30% (thinned where
  the bass sits at 60 or above, because the LH's own range tops at 65 and the RH sits close), 5ths and 6ths about
  10-15%. Corpus 3/8: 3rd 32%, 8ve 28%, 3+ 21%, 6th 7%, 5th 7% (`02`).

**Faults that must NOT appear:**

- any checker ERROR: in particular `range`, `unwarranted_chromatic` or `unresolved_struck_second` on a struck tone;
- `voice_unison` on a struck tone (a shared key);
- `hand_reach` on a scarlatti piece;
- a struck tone on a 16th, off the 8th grid, or in a cadence bar;
- a RH tone above its line or a LH tone below its bass;
- any G3c line row moved.

**Warnings.** `chord_not_stated` does not rise, because struck tones can state roots. `voice_crossing` rises by at most
1 per piece.

**Hard stops**, any one ending the attempt (way_of_working):

1. any checker ERROR in the four;
2. a G3c line row moved: the additivity claim is false, so the design is not understood;
3. a realised struck count ≠ the traced target minus the traced drops;
4. drops above 10% of planned onsets: the eligibility rule is wrong;
5. the step-4 `RawVoices` or `voice_lines` refusal firing in any genre, which means an unknown co-onset producer
   exists: stop and census it;
6. the migration (step 4) moving a chordless genre, or moving duetto or toccata `.note`/`.mid` outside the classes in
   S8 (toccata bass spellings of S4.2 only);
7. a second recompose on the same change; a surprising result.

**Bob.** C/1 (major) and Am/2 (minor): one major and one minor, *different seeds* (the session memory's audition rule).
Not G/2 with Am/2, which share one plan. A BLOCKER would be a struck clash heard as wrong, an unplayable hand, or a part
vanishing. Muddy low 3rds and heavy octave basses are expected FLAW or TASTE material. Deliver to
`d:\downloads\serenda\scarlatti_g3d\` for his ear.

---

## 13. Ordered build steps, each independently testable (item 12)

M008 figures were measured with `workflow/tools/lawcheck/check_m008._statement_lines` and `git log --diff-filter=A`
(`b_m008*.py`). Format: *now → after (cap)*. "g" means grandfathered (added before 2026-06-29).

| Step | What | Files and M008 | Proof (at the gate, E009) |
|---|---|---|---|
| **0** | Docs and term only: vocabulary; the G3d section in `scarlatti_genre.md`; the `close_pac` drift | docs only | review |
| **1** | Field and reading module | `common/domain_note.py` 30 → ~42/80 (`__post_init__` 5 → 7, plus `_assert_struck` ~8); new `common/struck_chord.py` ~30; `common/testing/dto_builders.py` 56 → 58 (`a_note` gains `struck`) | fixtures 1-2; Q1 all genres **identical** (nothing sets the field) |
| **2** | Spelling channel | `emission/emit.py` 12g → ~22; `spell_and_emit` 11 → ~19/30 (helper `emission/emit_struck.py` ~15 if needed); `surface/surface_types.py` 12 (re-export `StruckRaw`) | fixture 3 except the refusal; Q1 identical (no caller passes `struck`) |
| **3** | Every reader through the seam | `driver_pipeline.py` 78 → 79/80 (`_gate_and_score` 18 → 19); `driver.py` (g); `driver_outputs.py` 76 → 77/80; new `output/struck_sidecar.py` ~25; `checker/piece_checker.py` (g; `check_piece` 28 → 29/30); `tracer_plan_lines.py` 31 (in place); `tools/compose_run.py` 78/80 (in place); `output/engrave.py` (24/30 in place); `driver_sidecar.py` 63 → ~67; new `humanisation/struck_events.py` ~15; `humanisation/engine.py` (g); `exordium/exordium_played_length.py` 53 → ~57 (`_apply_played_length` 19 → ~23); `tools/check_piece_cli.py` (g); `assembly/section_join.py` 48 → ~56 (`join_struck`); `tools/capriccio_fugue.py`; publisher bundle; `tools/q1_diff.py` suffix; `tools/research/probe_notes_moved.py` (opt-out); `theory/harmony_realise.py` 47 → 48 | fixtures 5 (parity), 9, 11, 12; Q1 identical |
| **4** | **Migration and L017 enforcement** | `realizer/realize_support.py` 52 → ~54 (`realize_support` 21 → 23); `realize_chordal.py` 14 → ~16; `realize_sweep.py` 47 and `realize_sequence.py` 14 return `SpanRaw` (+1 each); `composition_model/sectional.py` 37 → 38 (`render_model_body` 9 → 10); `episode/render_finalise.py` 33 → 34; `theory/voice_line.py` 21 → ~19 (refusal); refusal in `emit_struck`; rewritten tests | fixtures 3 (refusal and the toccata repro), 4; Q1: chordless identical; duetto and toccata per S8, **with every moved note attributed** |
| **5** | Shared engraving fixes | `output/ly_note_tokens.py` 36 → ~39 (`note_token` 16 → ~19); `ly_voice.py` 73/80 (in place); `stem_assign.py` 54 → ~60; new `output/staff_chord_unit.py` ~12; `staff_layout.py` 50 → 51 (`resolve_layout` 19 → 20); `cross_staff.py` 21 → 22 | fixture 10; engrave one toccata and one duetto piece (layout check passes) |
| **6** | Checker sonority and the per-hand reading | new `checker/piece_checker_sonority.py` ~25; `piece_checker_geometry.py` 10 → 12; `piece_checker_chromatic.py` 58 → ~64; `piece_checker_struck_second.py` 29 → ~37 (`_pair_faults` 14 → ~18); `piece_checker_crossing.py` 36 → ~38; new `playability/playability_part_hand.py` ~20; `piece_checker_hand_reach.py` 6 → 8; `common/range_guard.py` +1; `driver_capability.py` 53 (in place, `monophonic`) | fixtures 5-6; Q1: chordless identical; duetto and toccata reports only (predicted: duetto `hand_reach` for the tenths, no new ERROR) |
| **7** | The span ruling | `data/instruments/harpsichord.yaml`; `tools/research/census_nvoice_seats_test.py:164` | as the operator scopes it (question 1); Q1 toccata moves attributed to `bass_window` |
| **8** | Mining | `tools/research/mine_keyboard_texture.py` 47 → ~52 (`_staff_bars` 8 → projection); new `analysis/keyboard_struck.py` ~60 and `analysis/keyboard_struck_table.py` ~50; `data/mined/scarlatti_binary/struck_plan.yaml` | re-mine: `figure_plan.yaml` **byte-identical**; the table reproduces S1.3's numbers |
| **9** | The plan | new `planner/struck_plan_load.py` ~55 and `planner/struck_plan.py` ~60; `common/domain_figure_plan.py` 22 → ~30 (`__post_init__` 13 → ~18); `planner/figure_plan.py` 48 → ~50 (`draw_figure_plan` 23 → 24, `figure_plan_for_piece` 2 → 3); `composition_model/periodic.py` (g, passes the tracer) | fixture 7; existing `figure_plan_test` and `surface_figure_test` (lines unchanged) |
| **10** | Render | new `surface/surface_struck.py` ~40, `surface/struck_candidates.py` ~50, `surface/struck_dp.py` ~45; `common/domain_surface.py` 11 → 12; `surface/surface_recipe.py` 12 (reads `fields()`); `surface/surface_render.py` 29 → ~32 (`render_surface` 20 → ~23); `data/genres/scarlatti.yaml` | fixture 8 |
| **11** | The four composes, once | -- | S12 prediction; Bob C/1 and Am/2; log; ask to commit |

---

## 14. What the goal requires that this design does not address, and the risks (item 13)

### 14.1 Not addressed (CLAUDE.md, *Designing*)

- **Non-lockstep RH writing.** This is 36% of RH simultaneities. R2 is a held tone with its own release; M2 is a layer
  with its own rhythm (`wf2_release/01`, `wf3_layer_partial/01`, unverified). These are the next stage. The field
  admits R2 by a `release` on `StruckTone` but does not build it.
- **LH-silent textures.** 47% of 3/8 RH chords pooled sound with the LH staff silent (`09` S1.4), and G3c's LH never
  rests (`09` S2.3).
- **Chord kinds not built:** RH triads and 4-note chords (8%), LH 4-note chords (3%), acciaccature and inner 2nds
  (`08` (e)), chord sevenths (the grid draws triads only), and LH non-member tones (10%).
- **Repeated LH chords** (corpus hold-hold 28.7%, `02` (f)). `beat_bass`'s motion preference is kept, so G3c's bass is
  untouched.
- **The LH register gap.** G3c's LH is low and narrow (`09` S2.4). G3d chooses shapes by band, so low basses get
  octaves; it does not move the bass up for 3rd dyads.
- **The final arrival's optional LH octave**, and any cadence chord: shared cadence stamp code.
- **The Neapolitan's flat spelling** (S4.3, operator question 5) and applied-chord tones: the harmony is G2's.
- **Both hands at once concentrated on downbeats**: the draws are independent.
- **Cadence-scoped kinds** (R015, `masked_resolution`, `exposed_second_over_sustain`) and `exposed_second` against
  struck tones. Struck tones never fall in an authentic-cadence window here, and the producer prices consonance
  instead, but the checker does not *see* a struck tone's weak-beat or strong-beat dissonance in G3d. Bob sees it in
  the `.note`. This is the first extension if a listener names one.
- **Annotation.** A non-member struck tone gets no artefact label.
- **The precedents' parallel vetoes** (`realize_support.certify`, `pseudo_third._drop_parallels`) still veto a WARNING
  kind, against the 2026-10-07 ruling. They are put on the outstanding list, not changed: it moves their notes and
  belongs to their own sessions.
- **Report-only readings for scarlatti:** the breath report's runner by attack count; smoothness reads struck rows as
  intervals; `repetition_cli` reads chords intact.
- **The larger G3c-versus-corpus gaps that are not chords** (`09` S2): an arpeggiating LH, an RH without leaps or
  scales, the length, one figure per piece. **Chords alone will not make G3c "sound like Scarlatti"**; they remove the
  gap the operator named.

### 14.2 Risks

1. **Silent loss through a rebuilt Note** (S9.5). Mitigated by the per-producer field tests and the
   `tie_suspensions` assert. A rebuild added later (`stack_seat.seat`'s `replace(pitch=)` transposes the line only)
   could still drop or mis-transpose tones; its paths never carry chords today.
2. **Scope.** The migration (step 4), the engraving fixes (step 5), the sonority readings (step 6) and the span (step
   7) each touch the duetto and the toccata, which the operator did not name. Each is a separate step with its own
   screen, so each can be held without blocking G3d's own steps 8-10. **But** holding step 4 leaves two
   representations, and the design then needs a temporary sibling-reading path, which is exactly what L017 forbids.
   This is operator question 2.
3. **The duetto's one-hand tenths** become visible as `hand_reach` warnings (S6.2). That is a real defect surfaced, not
   introduced: Device D's gate checks note count, not span. Operator question 3.
4. **The toccata's spelling moves** (S4.2) are predicted rare but not counted. No toccata compose exists in any
   checkout to measure on, so the step-4 Q1 is the measurement and hard stop 6 governs it.
5. **The per-piece level can be near zero.** 2-3 of the 22 sonatas have no chords in one hand, so a seed can draw a
   nearly chordless piece: the operator's complaint again. Operator question 4.
6. **Pseudo-replication.** G/2 and Am/2 share one plan, so Bob must read C/1 and Am/2.
7. **The DP's previews versus the spelled result.** Cross-voice suppression could revert a struck raise after the DP
   chose it. This is asserted after spelling; it is never patched.
8. **The key stamp.** `render_surface` stamps `spec.from_key` (`:115`) while degrees are minted in
   `frame.local_keys[i]`. A re-keyed dominant-prep bar would misspell the *line* first (`wf1/04` risk 7). The struck
   tones share the line's frame exactly, so they are never worse. This has not been verified on an engrave (G3c
   composed with `--no-pdf`), so engrave the four at the gate.
9. **Size.** About 14 new modules and edits to about 40. Every touched capped function stays at or under 30 by the
   counts above. The tightest are `check_piece` (29/30, grandfathered module), `driver_pipeline.py` (79/80) and
   `driver_outputs.py` (77/80).
10. **Balance.** LH octaves and triads may sound heavy. Bob cannot judge it, so the operator's ear decides
    asynchronously.

---

## 15. Operator questions (only his to rule)

1. **The span-12 scope.** Taken literally ("the harpsichord hand span"), it edits `harpsichord.yaml`. That also moves
   the toccata and capriccio chordal body, whose bass window and support reach read the same hand span
   (`sectional_chordal.bass_window`), and it retires the census test's premise. Harpsichord-wide, or the scarlatti
   hands only?
2. **Migrate the existing chords now?** L017 says one representation. Moving Device D, the toccata's struck support
   and the arioso's struck arrivals onto the field moves their `.human.mid`, their `.ly` at chords, a few toccata bass
   spellings (latent augmented seconds fixed), and the arioso's line reading (the planned bass instead of its octave
   double). Their `.note` and `.mid` stay the same otherwise. Migrate in G3d (recommended), or keep two
   representations until a toccata or duetto session?
3. **Device D's tenths.** The duetto's pseudo-third puts a tenth (15-16 semitones) in one harpsichord hand, beyond your
   ruled 12. Once its doubles ride the field, the per-hand reading reports them as `hand_reach` warnings. Report them
   and leave Device D for a duetto session?
4. **Per-piece chord density.** Draw it from the full measured spread, where a seed may give a nearly chordless piece
   as some sonatas are, or from the chordal part of the spread for the audition pieces?
5. **The Neapolitan.** Your 2026-09-14 ruling makes internal spelling sharp-only, so a bII line or struck tone engraves
   C# in C today. No bII is drawn on this path yet. Build the flat engraving reading now, or with G2's Scarlatti
   harmony, the first stage that can draw one?
