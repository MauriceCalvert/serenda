---
id: 0246
slug: pedal-phases-abandon-the-surface-and-close-on-a-bare-octave
severity: medium
disposition: open
scope: src/figuration/figuration_pedal.py, src/composition_model/prelude_arch.py, src/cadence/cadence_render_pipeline.py
rules: [D017, E003]
blocked_by: []
---

# The arch's last seven bars drop the running surface, repeat themselves transposed, and close on a bare octave

## Repro

```
python tools/analysis/pin_prelude_cli.py --corpus <canonical.db> --movement 1564 \
    --key Cm --seed 42 --bars 32 --family spun_dialogue --out out.note
```

The piece runs semiquavers in both voices for 25 bars, then stops doing so:

```
bar 26  G3 held as 1/2 x2, upper jabs A#5 / G5 / A#4, ends on TWO identical A#4 semiquavers
bar 27  the same pitch set as bar 26, reshuffled
bar 28  as 26-27 with B natural for A#
bar 29  C3 held as 1/2 x2, upper D#5 / C5 / D#4   <- bars 26-27 transposed
bar 30  as 29, reshuffled                          <- bars 26-27 transposed
bar 31  F4/F2, D4/G2, B4          -- iv - V, no suspension, no ornament, 3 notes
bar 32  C5 + C3                   -- pitch classes {0}. A BARE OCTAVE, no third.
```

Three independent blind evaluators reached the same verdict on this passage without
prompting: *"it does not end, it stops"*; *"the last five bars reduce to three pitches per
two-bar unit over two chords"*; *"a bare two-voice iv-V-i with no suspension and no
ornament, reached from five bars of stasis"*.

The real Bach the same evaluators were comparing against does the opposite at the identical
structural moment: it holds its dominant pedal for five bars with the oscillation locked and
the head note climbing chromatically **into** the dissonance, then breaks into new ascending
entries over the retained pedal, then into spread chords and free runs.

## Cause

These are the `pedal` spans. `prelude_arch` plans five figuration spans -- three
`spun_gesture` (bars 1-25) and two `pedal` (bars 26-32) -- and only the spun family carries
the invariant cell (`prelude_arch.build_spans`: the cell is filled onto spans whose
`figure_family` is the spun one; the pedal spans are explicitly *"untouched"*). So whatever
figure the piece has been spinning for 25 bars is simply dropped for the last seven, and
`figuration_pedal` fills them from its own vocabulary instead.

That is the design working as written. What the design does not do is give the pedal phase
anything to intensify **with**: no accumulation, no registral climb, and no reference to the
material the piece is made of. The result reads as running out rather than arriving.

## Against D017

D017 requires the final cadence to be *"a genuine, distinctly audible cadence"* and permits
the strength-5 decoration menu there -- cadential trill, hemiola -- reserved for exactly this
one moment. A bare octave with no third and no suspension takes none of it. The law is
satisfied in the letter (a cadence is present and audible) and unused in the spirit: the one
place the engine is allowed to decorate is the place it decorates least.

## Two things to separate before fixing

1. **The bare-octave final is a taste question**, and open-fifth/octave finals are
   period-legitimate. It is listed here because it lands at the end of a passage already
   judged inert, not because an octave close is wrong per se. The operator's ear decides.
2. **The transposed self-repeat (bars 29-30 = bars 26-27) is not a taste question.** It is
   the literal-repeat class, and #0236 is already open on the checker's exemption being too
   narrow. Whether these bars should have been flagged by `literal_repeat` is a concrete
   question with a yes/no answer, and it should be answered before any of item 1 is touched.
