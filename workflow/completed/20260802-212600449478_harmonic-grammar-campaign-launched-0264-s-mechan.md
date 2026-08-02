## 2026-08-02 (21:26) — Harmonic grammar campaign launched; #0264's mechanism corrected on measurement

Launched `docs/Tier3_Design/harmonic_grammar_campaign.md` on `s/harmgram`. The gate it
waited on is OPEN: `analysis_pipeline_completion.md` Stage 0's four findings (#0252 ruled
rule 2, #0253, #0254, #0261) are all implemented, the single rebuild landed 2026-08-02
(1,953 movements, 993 carrying a genre against 192 before), certify and
catalogue_agreement both GREEN. Rows A1-A4 and A6 now measure against settled ids.

## Step 0 -- #0264, and its mechanism corrected

The finding blamed `figuration_spun_seat._bar_bases` for choosing the figure's octave and
the support's octave independently. That was implemented first, and its reject fixture was
then run: **the old rule produced ZERO seat collisions** over `prelude_fortspinnung` G/1000
and Dm/1000 and `wtc_prelude` C/1000, every spun bar. A surprise is a full stop
(way_of_working), so the bars were measured instead of patched.

`prelude_fortspinnung` Dm/1000 bar 13 -- the bar Bob quoted at "three semitones between the
hands" -- is a BASS-LED `spun_dialogue` bar. Its two seats are a clean octave apart. The
moving peer sits at 65 against a figure sweeping up to 62. The seat was never the cause.

**The real defect is an A007/L017 fork in the module that exists to prevent it.** The
expression `(m >= clear_midi) if fig_is_upper else (m <= clear_midi)` -- L004 and nothing
more, satisfied by one semitone -- was written out FOUR times across the spun second-voice
textures, and `clear_midi = min/max(fig_pitches)` three times. The ruled minor-sixth
clearance beyond it existed in ONE texture (the held support) and in ONE direction
(bass-led). The moving peer and the suspension support never asked the question at all.

Now one authority in `figuration_spun_vertical`: `figure_clear_midi`, `on_own_side`,
`clears_the_figure`. The constant moved from a private
`figuration_spun_support._BASS_LED_SUPPORT_CLEARANCE` to
`common/constants_figuration.FIGURATION_SUPPORT_CLEARANCE` (L002: across modules now). The
locked parallel shadow is deliberately not a caller -- a fixed diatonic sixth already meets
the gap and widening it would destroy the idiom.

## A prior ear-scoped ruling reversed, on measurement

The support's clearance was bass-led only, because a symmetric one "would deepen every
soprano-led bass ... a fifteenth down, deepening the bass for nothing". That was reasoned
from a bar constructed inside its own test and never measured on a piece. Measured over
three pieces, every soprano-led spun bar, bass-led-only against symmetric:

    piece            support min      support mean     tightest sustained pair
    fortspinnung G     38 -> 38        53.8 -> 53.6          2 -> 9 semitones
    fortspinnung Dm    38 -> 38        52.5 -> 52.2          7 -> 10
    wtc_prelude C      35 -> 35        45.2 -> 44.2          2 -> 8

No bass gets deeper -- the lowest note is IDENTICAL in all three. What moves is the top of
the left hand (57 -> 52), which is Bob's own "already high for a left hand". And with the
old scoping restored, G/1000 bar 15 measures exactly the two semitones he quoted, plus a
third instance nobody had seen (`wtc_prelude` C/1000 bar 5). #0244 ruled the GAP; the
direction was an inference laid on top of it.

## The seat fix, kept and not overclaimed

`_bar_bases` now picks the support's octave against the figure's chosen one
(`_support_octave`) rather than beside it. Only the SUPPORT yields -- the figure's octave is
the planner's (L025, #0229), and re-deciding it in the seat is the failure #0229 measured in
35 of 60 pieces. The hole is real and reachable (the role targets are an exact octave apart,
but a soprano-led `ascend` develop span opens the figure's home an octave BELOW its target,
landing it on the support's target exactly) and no shipped genre currently reaches it, so it
ships with a UNIT reject fixture rather than a piece-level one. Said, not dressed up (E007).

## Gates

`tests/spun_hand_clearance_test.py` (10 new checks) plus the spun-family and
composition-model blast radius: 65 + 91 green. #0264 rewritten with the measured mechanism,
refuted original preserved as #0265's was; campaign sections 2.3 and 5 updated.

## Owed

The ear. The peer and suspension textures move in every bar where they were sitting inside
the figure, and the suspension now declines to lean where it would have leant inaudibly --
that reach is what needs auditioning, not the interval, which #0244 already ruled. Queued
for the campaign's Step 6 blind A/B.

## Noted in passing

`.claude/settings.json`'s SessionStart hook loads four of the seven documents CLAUDE.md
mandates in the foreground -- `way_of_working.md`, `ontology.md` and `axes.md` are silently
absent from every session. Flagged for a separate session, not fixed here.
