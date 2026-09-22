## 2026-09-22 (18:54) — The exposition answered at the octave: the line's key is the ENTRY's, not the grid's

The operator, after blind Bob refused a three-voice sinfonia naming the exposition: *"solve the
octave fault here."*

## The fault

A sinfonia's exposition answered at the OCTAVE instead of the fifth: the second entry was a
note-for-note copy of the first, exactly -12, with no answer anywhere in the piece. Measured over
five seeds on two consorts, **4 of 9 runs**.

**I first reported this as consort-caused and that was WRONG.** It is not. The mixed consort
`sinfonia_trio` faults at the same rate (seeds 2010 and 2012) as `recorder_trio` (2004, 2011). The
sharpest control, found by an adversarial reader: `subject_C_1489_359` is the SOUNDED subject of a
clean run and the PLAN subject of a faulting one; `subject_C_1490_360` is the reverse. **The outcome
tracks the PLAN subject, not the played one and not the consort.** A consort's only reach is
`subject_source_dcp_select._select_row` -- `consort_admits` / `register_admits` narrow the pool
before the seed index -- so it changes WHICH row the seed lands on. Selection, not mechanism.

The fault fires when the plan subject's head opens on **degree 5**, which is precisely what makes
its answer TONAL (`counterpoint.answer.derive_answer_type`).

## The root: two correct designs, neither aware of the other

1. `entry_planner_answer.exposition_key` keys a tonal answer to the DOMINANT and emits
   `key_windows` whose first window, at offset 0, is the **HOME** key -- its head notes answer at
   the fourth. Correct, and #0436's whole point.
2. `harmonic_planner_answer._entry_window_protos` turns that window into a grid slot starting at
   **the entry's own downbeat**. Correct: the harmony under the tonal head IS at home.
3. `weave_station_key.station_key` reads the block's key from the slot at **the block's downbeat**
   -- *"a subject entry is one statement in one key"*. Correct for every other block.
4. So the exposition's answer was handed the HOME key. `weaver_exposition._exp_step` mints at
   `level=0` and never read `entries[k].local_key` at all.
5. `weave_place`: `base = seat_octave * 7 + (degrees[0] - 1) + level`. Same key, same level, one
   lower seat -- the answer differs from the subject **by the seat alone. An exact -12,
   arithmetically forced.**

The trace was innocent throughout and says `L2 Entry bar 2 D statement voice=1` in every run,
faulting or not: the PLAN always wrote the dominant. Only the realisation lost it.

## The fix: each fact read from the authority that owns it

`weave_station_key.station_at_key` transports a complex to a key the PLAN names, beside
`station_complex` which looks one up in the grid. `weaver_search`'s exposition branch takes the
former with `entries[k].local_key`. **The LINE's key is the entry's; the HARMONY's key is the
grid's.** One behavioural line; `station_complex` now delegates to `station_at_key` so there is one
transport, not two.

| | before | after |
|---|---|---|
| recorder_trio 2004 | -12 octave copy | **-5 answer** |
| recorder_trio 2011 | -12 octave copy | **-17 answer** |
| sinfonia_trio 2010 | -12 octave copy | **-17 answer** |
| sinfonia_trio 2012 | -12 octave copy | **-17 answer** |
| the other five runs | answer | **byte-identical** |

4 of 4 repaired, 5 of 5 untouched, all ten error-clean. Subject substitutions FELL rather than rose
(recorder 2004: 18 -> 7). **`invention C/2003`, `duetto G/2005` and `sinfonia G/2004` on its own
consort are byte-identical** -- none of the three the operator passed by ear moved.

**Blind Bob, on the very piece he twice refused for having no answer, now reads it unprompted:**

> Subject on D5, track 0. **Real answer at the upper fifth, A4**, track 1, at one bar's distance.
> Third entry at the lower octave, D4, track 2. That is a **textbook three-voice exposition** at a
> one-bar time interval, and it is why bars 1-3 read as clean.

His previous read of the same seed: *"the exposition has no answer -- entries are on G5, G4, G3,
every one at the octave."*

### What this does NOT address, and it is stated in the module

The weave realises a block at ONE key, so the answer now sounds a REAL answer at the fifth
throughout -- the tonal head's fourth is not separately minted. The grid still carries the tonal
head, so the accompanying harmony keeps it. Closing that needs the weave to split a block at its
key windows, which is a change to the BLOCK GRAIN and not this change.

### The fixtures bite

Five new checks across `weave_station_key_test` and `weaver_search_test`. The wiring one records
the key each exposition step is actually handed, by delegating to the real candidate stream, so it
gates the CALL and not Example A's seating. **Proved falsifiable by reverting the one line: it
turns `check_the_exposition_entry_is_woven_in_its_own_key_not_the_grids` red, and restoring it
green.** Note for a future session: Example A's bands refuse ANY non-home key on its bar-2
exposition step, so a behavioural fixture through `weave_itinerary` cannot exercise this -- that is
a property of the reference complex, not of the fix.

## The A/T/B rescoring that this session also carries

`recorder_trio` was SOPRANO/alto/bass when it landed; blind Bob refused its sinfonia on register
fusion and the measurement agreed -- soprano [72,95] over alto [65,91] overlap by 19 semitones, so
the clamp squeezed both lines into one band. Operator: *"Swap the soprano for recorder_tenor."*
Now ALTO/TENOR/BASS, centres 78.0 / 71.5 / 64.5, stepping evenly by 6.5 semitones.

| same sinfonia, same seed | A/T/B | S/A/B | `sinfonia_trio` |
|---|---|---|---|
| top two within an octave | 0.738 | 0.875 | 0.497 |
| top two within a fifth | 0.426 | 0.470 | 0.128 |
| outright unisons | 10 | 15 | 2 |
| mean gap, voice 0 -> 1 | 9.5 st | 6.3 st | 12.0 st |
| floor at the subject returns | 62 | 67 | 54 |

Every number moved the right way and none reached `sinfonia_trio`. **That residue is the recorder
family, not a defect:** a recorder consort's sizes step by a fourth where flute / bass recorder /
bassoon step by nearly an octave. RECERTIFIED (the S/A/B certificate was stale -- voice 0's mix and
compass both changed): alto A4 415.41, tenor 414.28, bass 414.70, every band's slope on 1.0, fit
<= 0.07 cents. Both recorder consorts pass `assert_certified` against a freshly derived key.

## Bob still refuses, and his new fault is the family ceiling

> The bottom voice is written as a second inner voice, not as a bass [...] Give the bottom voice its
> own register band. It must have a floor around **G2-D3** [...] Target a total three-voice ambitus
> of roughly four octaves, not the two and two-thirds here.

Measured on the fixed piece: `recorder_trio` ambitus 32 st, bass floor **54**; `sinfonia_trio`
ambitus 45 st, bass floor **40**. **`recorder_bass`'s compass floor is 53.** Bob is asking for
43-50, which is below the instrument -- his spec is unreachable on three recorders and is already
met by the mixed consort. It is the blend-for-clarity trade the consort file states in its own
header, now with a number on it, and not a code defect.

## Two things recorded and NOT done

1. **I wrote `#0533` into the code as this fault's finding number. It does not exist -- I invented
   it.** Every reference is stripped; the code describes the fault instead. The next free id is
   0527 if the residual tonal-head work is ever filed, and it was not filed: the operator has not
   been asked.
2. `driver_weave._weave_body_substituting` documents the plan as *"pair-invariant across the
   frame"* and reuses it across subject substitutions -- but `EntrySpec.key_windows` is computed
   from `pair.answer_type` and `answer_step_runs(pair)`, emphatically pair-dependent. On
   recorder_trio/2004 the grid's bar-2 windows describe `subject_C_1492_346` while
   `subject_C_1488_384` sounds. Real, separate, measured, **not fixed**.

## Gates

103 weave tests pass; `lawcheck --new-only` exit 0; `validate.py` OK on 490 findings; the composed
surface is byte-identical on recompose.
