# Blinded genre holdout

**The relational features helped in this sample.** The low-effort Codex runs got 7/12 with
the full feature packet and 4/12 with pulse recurrence alone. They recognized all three
toccatas, two inventions, and two fugues. They never predicted prelude from the full
packet. Four mistakes from the pulse condition became correct and one correct pulse
prediction became a mistake.

## Protocol

The [comparison pilot](genre_comparison.md) supplied the 12 labelled calibration movements.
Before extracting test features, the holdout was fixed at inventions BWV 773, 776, and 778,
the unused WTC I pairs BWV 848, 849, and 851, and the catalogue-labelled toccatas BWV 564/1,
566/1, and 844/1. BWV 844 is titled *Toccatina No. 4 Scherzo* in the corpus. All 24 preferred
encodings had a known fixed metre. The inventions already belonged to the wider mined
invention roster. They were held out from this calibration packet, along with the nine
other test movements. Prior exposure in model training is unknown.

The read-only source was `corpus/canonical.db`, queried through `vMovement` and
`vNoteStrict`. The test used non-junk attacks and release gates without release doubt.
Exact, whole-stream octave doublings were collapsed, keeping the lowest actuator ordinal.
The features describe encoded streams. WTC labels are compared within one book, and two of
the three holdout toccatas are organ movements.

The seed 20261122 shuffled case order before the anonymous IDs were assigned. Each
condition used four fresh, ephemeral Codex CLI calls, with three cases per call and low
reasoning effort through the existing adapter. Both conditions used the same case IDs,
batches, calibration roster and response schema. The prompt asked for one of four genre
labels per case, a confidence grade, and a short justification using the supplied values.
Calibration examples carried labels. Test cases carried only an ID and feature values.
The models received no BWV numbers, titles, source paths, musical excerpts, key or metre
labels, instrumentation, or explicit actuator counts. The catalogue key was joined after
the eight prediction files had been written. Each condition returned exactly 12 unique
predictions.

## What the models received

| Feature | Measurement |
| --- | --- |
| Pulse-grid recurrence | Fraction of occupied bars with the most common set of intra-bar attack times. This was the entire pulse-only condition. |
| Actuator-grid recurrence | Same statistic, with intra-bar attack time paired with the actuator that produced it. |
| Entry order and sounding overlap | Time from earliest to latest first attack in bars, and the fraction of delayed first attacks with a reliable sounding gate in a previously active stream. An unknown overlap does not supply positive evidence. |
| Opening-head reuse at entry | Longest exact timing prefix and longest exact timing-plus-transposition prefix against the first 32 attacks of the earliest stream, measured at each confirmed overlapping delayed first attack. |
| Reuse in an active stream | Longest exact timing-plus-transposition prefix of at least eight attacks found after the first attack of a different stream. |
| Opening-bar reuse | Whether the opening bar, with at least four attacks in each of two streams, reappears at least two bars later with its roles exchanged, with exact attack phases and at least 90% matching pitches at each stream's own transposition. The independent late-return feature gives the relative position of the last same-stream transposed copy in the second half. |
| Sustained overlap | Longest reliable gate with at least four attacks in other streams and the number of other attacks under that gate. |
| Change in attack coordination | Share of occupied attack times shared by at least two streams, sampled in eight consecutive sections of the movement. |

Rounded fractions are at three decimal places. A bar is measured from the movement's
canonical origin using the exact MIDI tick length. A note's gate comes from MIDI release
evidence. The experiment does not assign stream-to-voice identities or infer score
durations from the release times.

## Results

| Anonymous case | BWV | Catalogue | Full packet | Full confidence | Pulse only |
| --- | --- | --- | --- | --- | --- |
| X01 | 778/1 | invention | **invention** | low | fugue |
| X02 | 776/1 | invention | **invention** | high | prelude |
| X03 | 849/2 | fugue | toccata | low | invention |
| X04 | 566/1 | toccata | **toccata** | low | invention |
| X05 | 844/1 | toccata | **toccata** | low | **toccata** |
| X06 | 851/2 | fugue | **fugue** | high | **fugue** |
| X07 | 849/1 | prelude | fugue | low | toccata |
| X08 | 773/1 | invention | fugue | high | toccata |
| X09 | 848/1 | prelude | invention | high | **prelude** |
| X10 | 848/2 | fugue | **fugue** | medium | invention |
| X11 | 851/1 | prelude | toccata | low | invention |
| X12 | 564/1 | toccata | **toccata** | high | **toccata** |

| Full packet | Predicted invention | Predicted fugue | Predicted prelude | Predicted toccata |
| --- | ---: | ---: | ---: | ---: |
| Invention | 2 | 1 | 0 | 0 |
| Fugue | 0 | 2 | 0 | 1 |
| Prelude | 1 | 1 | 0 | 1 |
| Toccata | 0 | 0 | 0 | 3 |

### Where the features worked

- BWV 848/2 and 851/2 begin overlapping delayed entries whose opening heads match 22 and
  30 attacks at one transposition. The pulse condition missed BWV 848/2.
- BWV 776 combines 93.8% recurring pulse with 18.8% recurring attack ownership and only
  one eighth of a bar between first attacks. The pulse classifier guessed prelude.
  BWV 778 also brings in both streams within one eighth of a bar despite only 21.7%
  pulse recurrence. The full packet got both.
- In BWV 564/1, only 0.7% of attack times are shared in each of the first two eighths
  of the movement. The share rises to 36.4% in the fourth. In BWV 566/1 it rises from
  2.9% in the first eighth to 45.2% in the fourth. Their overlapping first entries
  reproduce only one exact opening attack. The model used the changing coordination
  and the short entry matches as evidence. One prelude and one fugue also drew the
  toccata label, so accuracy among toccata predictions was 3/5.

### What the errors require the representation to distinguish

- **A delayed answer can open an invention.** In BWV 773 the second stream enters in
  bar 3, exactly two bars after the first. The first stream still sounds and the second
  repeats all 32 examined attacks under one time and pitch shift. The classifier called
  it a fugue with high confidence. The same local relation can participate in different
  exposition plans. The model needs evidence about what the parts do after the answer.
- **An exposition may have an ordered chain of entries with short exact matches.**
  In the BWV 849 fugue, new streams enter in bars 4, 7, 12, and 14. All four enter
  over sounding earlier streams. Their exact entry prefixes against the first opening
  stream are 5, 1, 1, and 1. A nearly four-bar gate spans 54 other attacks. The compressed
  view of latest entry, longest match and longest gate drew the model toward toccata.
  A record of the whole entry sequence and a matcher that can follow local transformations
  would expose evidence this packet discarded.
- **A late first attack can be a small local event.** In the BWV 851 prelude the latest
  entrant starts in bar 25 and contributes seven of the 786 attacks. The packet gave
  its 24.75-bar delay the same status as an exposition entry. This pushed the model to
  toccata even though half the bars share the same full attack grid.
- **A prelude can sustain the pulse while the streams exchange its material.** BWV 848/1
  keeps the same pulse grid over 98.1% of occupied bars, but the same stream-and-onset
  grid over only 24.0%. It transfers 32 exact opening attacks into the other already
  active stream. The full model called it an invention with high confidence. BWV 849/1
  stretches the steady-figuration picture further. Its occupied-bar pulse grid recurs
  in 33.3%, yet an overlapping stream entry copies six attacks and the model calls it
  a fugue. The earlier WTC prelude calibration set covered the steady-grid subtype.

The test measures combined features against one pulse statistic. It cannot attribute the
gain to a feature family or establish genre-wide error rates. For the grammar, the failure
cases point toward an ordered record of entrances, parallel activity, material identity
and transformation, and the amount of subsequent activity attached to each entry. A
piece-level delay or recurrence score loses the distinction between a structural entrance
and a briefly active stream.
