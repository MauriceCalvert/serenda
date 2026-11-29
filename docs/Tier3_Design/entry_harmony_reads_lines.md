# Entry harmony reads the lines — design (#0462)

**Status: §3.1 and §3.3 LANDED for the block-rendered genres (invention, duetto); §3.2 DROPPED (§8); the woven sinfonia unchanged (§4). No audition: the change removes a checker error and leaves restatements as on master.** Operator ruling 2026-09-16: *"planner listens"* — the chords under a
subject statement are fitted to what the statement actually sounds, per half bar, then *"design the wider fix"*
(both frozen lines, in the exposition, the answer and every later entry). Ear-gated: nothing merges before an A/B.

## 1. The defect

The harmonic planner gives an entry bar ONE whole-bar chord and never reads the countersubject:

- a key-arrival bar (bar 1 always) is a fixed tonic, the subject unread
  (`planner.harmonic_planner_lines._entry_bar_proto`);
- any other entry bar best-fits only the subject degrees at beat 1 and mid-bar;
- the tonal answer's key windows best-fit the answer at the window start, beat 1 and mid-bar
  (`planner.harmonic_planner_answer`).

Meanwhile the lines carry chromatics the planner cannot see. The exposition **bakes** each frozen line's stored
alteration into its pitches (`exordium.exordium_recipe_material`); later entries **bake nothing** and take every
raise from the grid (`entry.entry_renderer` → `spell_lines`). Two faults follow from one cause:

1. **A baked chromatic over a slot that does not contain it** — the checker's `unwarranted_chromatic`. Observed:
   finding #0462 (C# over `i`, bar 1), and on master `90b1587d` `invention Dm 1000` bar 2 (G#, the countersubject's
   raised 7th under the answer, over `v`).
2. **A restated subject that loses its leading tone** — predicted, not yet observed: a raised 7th off the sampled
   beats gets no raise from the grid, so the later statement sounds the natural 7th.

## 2. What Bach does (canonical.db, measured 2026-09-16)

| question | measurement | reading |
|---|---|---|
| How is a raised 7th left? (minor, single-line, bars 1-4, 207 movements) | 32% leap, 54% step up, 10% step down (natural 7th steps down 37%) | the leading-tone speller (`theory.leading_tone`) matches Bach; it is not the fault |
| What is under a leaping raised 7th? | dominant-family bass 86 of 89; leap target 5 or 2 ~80%, b6 ~10% | it is a **dominant chord tone** |
| Chords per bar, 4/4 (`tHarmony`, beat runs, neighbour collapsed) | inventions one 32% / two+ 68%; sinfonias one 20% / two+ 80% | a whole-bar chord under a statement is un-Bach |
| Chromatic notes vs the chord under them | inventions 71% chord tone, 16% semitone figural, 13% neither; sinfonias 82 / 10 / 7 | a non-figural chromatic is a chord tone |
| Leaping raised 7th vs its chord | inventions 50 chord tone / 3 neither / 4 figural; sinfonias 45 / 2 / 2 | the rule below holds 95% |
| Bar 1 (367 minor movements) | first sounding degree 1 in 72%; raised 7th leaps in bar 1's first half in 14 movements | the arrival bar opens on the tonic unless the line says otherwise |

## 3. The design

### 3.1 One statement of what an entry sounds

The planner reads the entry's lines from **the same emission the renderer uses**, not a mirror of it. Each
renderer's raw step is its own function -- `exordium.exordium_span.exordium_raw` (the recipe, octaves chosen,
accidentals baked) and `entry.entry_renderer.entry_raw` (the treatment, accidentals baked, seated into compass) --
called once by the renderer before spelling and once by `composition_model.imitative_sounding.entries_sounding`,
which hands every note to `plan_harmonic_grid(sounding=...)`. The planner used to re-derive the subject from
`pair.subject_degrees`, a second statement that never read the countersubject.

### 3.2 Every statement carries its accidentals -- DROPPED 2026-09-16 (operator, after §8)

> Refuted by the blind Bob read (§8): baked stored spellings false-relate between the two lines at every
> restatement. Restatements stay diatonic and grid-spelled, one mode per slot, exactly as on master. Kept below as
> the record of what was tried.
>
> **REINSTATED for same-mode entries by M3c.3 (2026-10-02, his rulings: "fix and land", then (A) "widen the gate";
> `output/nvoice_parts/m3/m3c3/design_v2.md`):** an IN-MODE development entry restates its row's stored spelling
> (`entry/entry_alteration.py`), while the episodes keep planning from the unaltered frame. What refuted §3.2 --
> stored spellings false-relating between the lines -- is now removed at the LIBRARY: a row whose raised leading note
> meets its natural within a beat, at the home statement, the answer or any invertible distance, is refused or loses
> that distance (`counterpoint.false_relation.leading_note_relations`). A raised 6th against its natural, which Bach
> writes freely, is not refused.


A development or peroration statement bakes its lines' alterations exactly as the exposition does. The alteration is
the ONE spelling rule, `theory.leading_tone.leading_tone_alterations(degrees, pitch_levels, entry_key)`: in a minor
entry it equals the stored alteration, in a major entry it is all zeros.
Built as ONE rule with no treatment exceptions: `entry_renderer_treatments._emit_line` spells every line it emits
(statement, stretto, mirror stretto, each fragmentation cell, and the inversion's mirrored line) over the whole line,
before R016 truncation. The exposition still bakes its stored alterations, and the answer keeps #0436's exact
transposition (`answer_alterations`). The stored-equals-rule contract is a library test
(`entry_harmony_windows_test`), not a runtime assert: it holds for every committed row.

### 3.3 The slot rule

Entry bars are cut into **harmonic windows**: two half bars in a simple duple metre, the whole bar otherwise (the
B3 clock's precedent; every imitative genre today is 4/4). A tonal-answer key window is intersected with them. For
each window, over every note of every entry line sounding in it:

1. **Hard — the warrant.** Every chromatic note that is not figural (the checker's own test: a semitone to a licit
   neighbour in its line, no longer than `FIGURAL_CHROMATIC_MAX_DURATION`) must be a chord tone. A raised natural
   `p` is the leading tone of the degree above it, so the candidates holding it are `V` with the raised third
   (`force_dominant`) when that degree is the tonic, and `V/x` (`secondary_target = x`) otherwise -- an applied
   dominant is a candidate only when its own leading tone sounds, never because it merely contains the pitch as a
   root or fifth (built: V/iii outscored V/V on an F#-to-G by list order until this). "Licensed" is ONE
   predicate, `theory.grid_harmony_warrant.pitch_is_licit`, moved out of the checker and read by both. The figural
   neighbour is the diatonic one: its own slot is not chosen yet, and a diatonic pitch is licit under every chord.
   The neighbour must touch the chromatic in time. The entry-only stream omits intervening episodes and cadences,
   so adjacent entries in that stream cannot license a chromatic across a gap.
2. **Arrival.** The first window of a key-arrival bar is the tonic unless (1) excludes it.
3. **Soft — best fit.** Among the admitted candidates, the root whose chord covers the most **sounding duration**
   (every note, not two sampled beats); a COVER TIE goes to the candidate whose ROOT is the note the bass is
   playing as the window opens (`harmonic_planner_sounding.bass_pc`, the rule the corpus interpreter reads Bach's
   bass by), and only then by `_ROOT_PREFERENCE` (#0467, operator ruling 2026-09-21). Cover still decides first and
   alone: weighting the root above thirds and fifths everywhere was REFUSED, because it moves windows that are not
   tied. Two triads a third apart tie whenever the window sounds only their two shared tones, and the fixed order
   then chose blind to the bass — labelling a chord whose root nobody plays.
4. **An unlicensable chromatic is a fault, not a crash (D015).** A window whose chromatics no candidate holds takes the
   best fit over every candidate and the checker reports `unwarranted_chromatic` (an E010 error), so the surface still
   renders for diagnosis. Stored alterations come only from the leading-tone speller (raised 7th, and 6th into it),
   and the transposed answer's from #0436, so every committed line's chromatic is some candidate's leading tone; only
   a line from outside that rule reaches this (built: a first draft asserted, and the planner's own test fixtures --
   pairs with no stored alteration -- showed that aborting there is exactly what D015 forbids).

The windows then pass through the existing passes unchanged (dominant prep, seam pivots, `resolve_protos`), which
already turn `force_dominant` / `secondary_target` into chord pcs and `raised_natural_pcs`.

## 4. Scope and predictions

- **Changes:** the grid under entry bars of the BLOCK-RENDERED imitative genres -- invention and duetto. Canons,
  dances, preludes, episodes, cadences and figuration never reach the entry path (their `plan_harmonic_grid` calls
  pass `entries=[]`) and stay byte-identical.
- **Not the woven sinfonia (found at build, 2026-09-16).** Its surface is laid by the weave AFTER the grid is planned
  (`driver._render_body_stages`, `composition_model.woven.is_woven`); it never renders the exordium or the entry
  renderer, so there is nothing of its sound to read at plan time. The first build read the unplayed exordium anyway
  and crashed `sinfonia Cm 1000` seating a line the piece never plays (master composes it, 0 errors). The woven path
  keeps the whole-bar subject fit (`harmonic_planner_lines`, `harmonic_planner_answer`) untouched, and so do the
  weaver's approved anchors. Harmony that reads the weave's own lines is a separate design.
- **Predicted on `invention Dm 1000`:** the bar-2 G# window becomes `V` of A minor; the piece checks 0 errors; bar 1's
  numerals become two per bar.
- **Predicted audibly:** later home-key statements keep the subject's leading tones; a note of a free or companion
  voice in a window that turns dominant may be raised with it (the grid raises every sounding instance, #0360's
  rule). Harmony under entries moves twice a bar.
- **The weaver's approved sinfonia anchors are untouched** (the woven path is unchanged).

## 5. What this does not address

- Whether the constructed countersubject's own chromatic choices are good (the operator's parked minor-pair
  diagnosis, §4.7 ruling 1 of `sg_engaging_subjects_solution.md`).
- Harmonic rhythm finer than the half bar (31% of 4/4 invention bars carry three or more chords).
- Non-duple entry metres: specified (whole-bar windows) but no genre exercises them.
- The pair gate still judges subjects without harmony (`TWO_VOICE_NON_ERROR_KINDS`); the rule moves the warrant to
  where the piece is planned, it does not certify the library against it.

## 6. Verification

- **Falsifiers** (`tests/entry_harmony_windows_test.py`): a minor subject whose raised 7th leaps inside the arrival
  half MUST get `V` there; one whose raised 7th steps up to the tonic MUST keep the tonic (figural); a held raised
  7th MUST get `V` (the figural duration cap); an F# held into G MUST get `V/V`, not `V/iii`; a window with a
  chromatic no candidate holds MUST plan on with no invented chord (D015); the fit MUST read every note; a major
  line MUST carry no accidental; every swept library line MUST be stored as the one rule spells it. The planner reads
  the renderers' own raw functions (`exordium_raw`, `entry_raw`), so "the planner's lines equal the renderer's" is
  structural, not a test.
- **One confirming compose** per prediction in §4, checker error-clean first (E010), then Bob → Chaz.
- **Ear:** A/B pairs (master vs branch) on minor inventions and one sinfonia, whole pieces, blind.

## 7. Outcome of the confirming compose (2026-09-16) -- HARD STOP, operator's call

`invention Dm 1000`, master `90b1587d` vs this branch (`output/f0462_base`, `output/f0462_branch` in the worktree):

- **Predicted and confirmed.** Errors 1 -> 0: the bar-2 G# is licensed. 19 notes change, every one a leading-tone
  spelling in a development or peroration statement, which now sounds as composed (bar 3 bass Bb-C -> B-C#, the
  melodic-minor ascent the exposition already had; bar 14 a descending G# -> G). The parallel octaves (bars 9, 18,
  21, 24, 27), the bar-8 exposed second and the bar-29 cross relation are unchanged, all pre-existing.
- **Not predicted: six new `chord_not_stated` warnings** (bars 2, 9, 18, 24, 27; warnings 7 -> 14). Two chords a bar
  means a half-bar window often sounds only two chord members, and the duration fit can pick a chord whose third
  member never sounds -- bar 9's first half sounds D and Bb, `iv` and `VI` tie on cover, and `iv` wins on order with
  its G unsounded. Warning tier (D012), so it does not gate (E010), but it is a follow-on fault of this change.

Not tuned then: the obvious lever (break cover ties toward the chord with fewer unsounded members) is a fit rule the
checker would then agree with, and whether to add it is the operator's decision, not a reaction to the count.

**SETTLED 2026-09-21 (#0467).** The operator ruled the tie on the SOUNDING BASS, not on the unsounded-member count,
and §3.3 item 3 now states it. His refusals stand recorded: weighting the root above thirds and fifths everywhere
(it moves untied windows), and leaving it a warning (the label drives the figuration written over it). Measured over
a 282-piece population (invention x 8 keys x 5 seeds, duetto x 8 keys x 29 seeds, plus sinfonia / prelude / minuet
controls): 51 pieces move, 12 of them in the notes and 39 in the label alone; `chord_not_stated` 740 -> 709 bars,
total warnings 1371 -> 1324, error-clean 203 -> 203 and NOT ONE piece worse on any count. Bach corroborates the rule
over the 15 two-part inventions (`tHarmony`, the T2 identifier that withholds on a root tie, so an ambiguous
window's root comes from its flanking context and never from its bass): of the 102 windows where this chooser's
cover ties, 44 carry a label that is one of the tied roots and 43 of those 44 have that root SOUNDING; the candidate
order agrees with him in 16/44; in the 25 ties where the bass moves the pick, Bach backs the bass 10 and the order 0.

The four warned bars of §7's own repro are NOT what this fixed -- `invention Dm 1000` is byte-identical under the
rule, and on master its bar 9/18/24/27 warnings are already gone (the countersubject changed under #0463). Its one
surviving `chord_not_stated`, bar 2, is the WARRANT path and not a tie: the G# leaves `force_dominant` V the only
admitted candidate, and its root E is silent.

## 8. Blind Bob read (2026-09-16) -- HARD STOP: §3.2 is refuted

Operator: "just audition what you think is good, no a/b". Six error-clean candidates (invention Dm, Am, Gm, Cm, C;
duetto Dm, seed 1000) went to Bob blind: **all six NOT FIT**, nothing delivered.

**One fault Bob hears is this change's.** In the four minor inventions (one shared subject) the countersubject's
raised 6th rubs a semitone against the subject's natural (lowered) 6th at every development/peroration entry -- bars
3, 6, 12, 15, 18, 30, 33, beat 3.5. Those are the notes §3.2 changed (Dm bar 3 bass Bb-C -> B-C#). On master the
restatements were diatonic and `spell_lines` kept ONE mode per slot (OD-3 "suppress"), so Bb stood in both voices.
Baking the stored melodic-minor spelling into the pitches puts it beyond that suppression (a baked raise reads as a
natural input), and the checker is blind to it: B natural is licit as the melodic-minor 6th of a slot that raises the
7th, and `cross_relation` only looks for the natural form of a pc the slot itself raises.

So "a restatement sounds its composed accidentals" is false as stated: the library certifies a pair with
`unwarranted_chromatic` and the false-relation class outside the two-voice gate (an abstract pair realises in one key),
so the two lines' stored spellings were never judged against each other. The exposition does not expose it only
because it states the countersubject against the ANSWER, never against the subject in the home key.

**Proposed (operator's ruling owed):** drop §3.2 -- restatements stay diatonic and grid-spelled as on master -- and keep
§3.1/§3.3, which the exposition's baked chromatics alone justify (the #0462 error). The predicted "restatement loses its
leading tone" (§1 fault 2) has no observation behind it and Bob did not hear it.

**Faults Bob heard that predate this branch** (not this change's): the bar-2 tonal answer bending (#0436's), parallel
octaves in the descending-scale episodes (bars 9, 18, 21, 24, 27), literal bar repeats, voice unisons at the close,
register lurches (Dm bars 2-3, Cm bars 11-20), the duetto's countersubject offset a semiquaver. Crashes also predate it:
`invention Em 1000` (#0438) and `sinfonia Gm 1000` (#0379).

## 9. Why the checker was blind (2026-09-16, `s/sg-pair-spelling-blind`)

The checker had two separate gaps in `cross_relation`, and the Dm clash went through both:

1. **It read only the declared raises.** `pitch_is_licit` licenses the melodic-minor 6th (the slot raises the 7th),
   but the false-relation test asked `natural_form`, which returns only a raise the slot DECLARES. So B natural
   in D minor was licit to one check and not a raise to the other. Both now read one warrant,
   `grid_harmony_warrant.licit_raise_of`.
2. **It read only one voice order.** The loop walked the lower-index voice's notes against the higher, so a raise in the
   bass against its natural above was never reported. The §3.2 build put the raised 6th in the bass. The test now reads
   every ordered pair.

On the §3.2 build's Dm output the checker reported one `cross_relation` (bar 29, a raised 7th in the soprano). A
voice-symmetric scan of the same `.note` finds the six Bob heard as well (bars 3, 6, 12, 15, 30, 33). The library gap
behind the pair itself (stored spellings never judged against each other) is finding #0463.
