# WTC prelude device catalogue (consolidated)

Discovered from 48 WTC preludes (17 minor / 31 major) by the device analyser; .x frontier merged by the consolidation pass.

## RULES (substrate)

| name | total | maj | min |
|---|---|---|---|
| `R.metricConsonance` | 48 | 31 | 17 |
| `R.roleBraid` | 46 | 30 | 16 |
| `R.x.motoPerpetuo` | 16 | 11 | 5 |
| `R.subjectTail` | 16 | 9 | 7 |
| `R.x.noParallelPerfect` | 4 | 2 | 2 |
| `R.x.halfbar-echo` | 1 | 0 | 1 |
| `R.x.bass-reserved` | 1 | 1 | 0 |
| `R.x.susp-resolve-step` | 1 | 0 | 1 |
| `R.x.figuration-invariant` | 1 | 1 | 0 |
| `R.x.compound-braid` | 1 | 1 | 0 |
| `R.x.ternary-group` | 1 | 0 | 1 |

## FIGURES (short gestures)

| name | total | maj | min |
|---|---|---|---|
| `F.hold` | 47 | 30 | 17 |
| `F.scale` | 46 | 29 | 17 |
| `F.arpeggio` | 41 | 29 | 12 |
| `F.suspension` | 38 | 23 | 15 |
| `V.neighbour` | 35 | 21 | 14 |
| `F.trill` | 30 | 21 | 9 |
| `V.turn` | 20 | 15 | 5 |
| `F.subject` | 13 | 7 | 6 |
| `V.x.bariolage` | 9 | 6 | 3 |
| `V.x.reiter-note` | 3 | 3 | 0 |
| `V.x.osc-brokenint` | 2 | 1 | 1 |
| `V.x.halfbar-echo-16` | 2 | 1 | 1 |
| `V.x.turn-descent` | 2 | 1 | 1 |
| `V.x.pedal-in-fig` | 1 | 1 | 0 |
| `V.x.brokenthird-return-16` | 1 | 1 | 0 |
| `V.x.run32-lead` | 1 | 0 | 1 |
| `V.x.reit-stepdown` | 1 | 0 | 1 |
| `V.x.quick16-fill` | 1 | 1 | 0 |
| `V.x.ornflick` | 1 | 1 | 0 |

## DEVICES (sequencers)

| name | total | maj | min |
|---|---|---|---|
| `D.close` | 48 | 31 | 17 |
| `D.trade` | 42 | 27 | 15 |
| `D.sequence.down` | 28 | 16 | 12 |
| `D.pedal` | 26 | 17 | 9 |
| `D.cadence.extended` | 23 | 13 | 10 |
| `D.modulate` | 19 | 11 | 8 |
| `D.sequence.up` | 16 | 12 | 4 |
| `D.imitate` | 10 | 4 | 6 |
| `D.x.section-repeat` | 10 | 5 | 5 |
| `D.x.reprise-head` | 7 | 5 | 2 |
| `D.solo` | 6 | 5 | 1 |
| `D.x.duet-run` | 5 | 3 | 2 |
| `D.x.susp-chain` | 3 | 1 | 2 |
| `D.x.picardy` | 2 | 2 | 0 |
| `D.x.voice-accrete` | 2 | 1 | 1 |
| `D.x.dom-prolong` | 2 | 1 | 1 |
| `D.x.circle5` | 2 | 1 | 1 |
| `D.x.halfbar-echo` | 1 | 1 | 0 |
| `D.x.chrom-predominant` | 1 | 1 | 0 |
| `D.x.strata3` | 1 | 0 | 1 |
| `D.x.recur-block` | 1 | 1 | 0 |
| `D.x.osc-lt-ostinato` | 1 | 1 | 0 |
| `D.x.echo-diminution` | 1 | 1 | 0 |
| `D.x.pair-echo` | 1 | 1 | 0 |
| `D.x.chrom-drift` | 1 | 1 | 0 |
| `D.x.running-bass` | 1 | 0 | 1 |
| `D.x.minor-inflect` | 1 | 1 | 0 |
| `D.x.flourish-32-pedal` | 1 | 1 | 0 |
| `D.x.octave-double-run` | 1 | 1 | 0 |
| `D.x.melody-accomp` | 1 | 1 | 0 |
| `D.x.cell-reiterate` | 1 | 1 | 0 |
| `D.x.chromatic-excursion` | 1 | 1 | 0 |
| `D.x.accrue-tutti` | 1 | 1 | 0 |
| `D.x.figure-return` | 1 | 1 | 0 |
| `D.x.motto-return` | 1 | 1 | 0 |
| `D.x.sustain-over-runbass` | 1 | 1 | 0 |
| `D.x.caesura` | 1 | 0 | 1 |
| `D.x.spin` | 1 | 1 | 0 |
| `D.x.voice-drop` | 1 | 0 | 1 |

## Unnamed frontier (`.x` — consolidated)

| name | total | maj/min | definition |
|---|---|---|---|
| `R.x.motoPerpetuo` | 16 | 11/5 | For every bar of the piece, at least one voice sustains an unbroken stream of the fastest present subdivision (16th-note or faster) with no rest-gap spanning the bar; the running pulse migrates betwee |
| `V.x.bariolage` | 10 | 6/4 | One voice reiterates a single fixed axis/pedal pitch on alternate (every-other) grid positions while the interleaved positions state a changing stepwise or triadic line (bariolage / murmuring pedal-os |
| `D.x.section-repeat` | 10 | 5/5 | A contiguous multi-bar block (a whole strain/section) is note-for-note identical to a later equal-length block; detect by hashing per-bar token sequences across all voices and finding a span [a,b] who |
| `D.x.reprise-head` | 8 | 6/2 | The opening head/subject material returns verbatim (or in the home key) later in the piece after a contrasting body; detect a later bar-block whose per-voice token sequence matches the opening bars (b |
| `D.x.duet-run` | 5 | 3/2 | Texture reduces to exactly two sounding voices (an inner voice tacet, so the n vector carries a 0 slot) with the two active voices carrying continuous running figuration (>=~12 sixteenths per bar, or  |
| `R.x.noParallelPerfect` | 4 | 2/2 | For each voice-pair, no two consecutive onsets both carrying a perfect interval against the bass (flag 'P', 5th or 8ve) move in the same direction; successive perfects are always separated by contrary |
| `V.x.reiter-note` | 3 | 3/0 | A single pitch struck on N consecutive equal-value notes within a bar (reiterated-note pulse or repeated tune-note), whether sustaining a harmony or projecting the melody; measure >=2 consecutive equa |
| `V.x.osc-brokenint` | 3 | 1/2 | One voice rapidly rocks between exactly two chord-tones a 3rd-5th apart across the bar (murmuring broken-interval oscillation), the interval preserved while the pair may transpose stepwise; measure >= |
| `D.x.susp-chain` | 3 | 1/2 | Prepared-resolved suspensions (flag s) recur in three or more near-consecutive bars, each resolution feeding the next, forming a suspension chain (often melodically descending); measure >=3 s-flags in |
| `D.x.picardy` | 2 | 2/0 | A minor-mode piece raises the third of the FINAL tonic chord to major (b3 heard throughout the body, natural 3 at the close); measure the tonic-degree harm quality flipping minor->major with DEG 3 in  |
| `D.x.voice-accrete` | 2 | 1/1 | The per-bar sounding-voice count rises monotonically approaching the final cadence, with one or more voices dormant through the body entering only near the close to thicken to the full complement; mea |
| `D.x.osc-lt-ostinato` | 2 | 1/1 | One voice sustains a fixed two-note oscillation (a neighbour/leading-tone pair) in continuous 16ths as a standing ostinato across two or more consecutive bars, whether under static or bar-to-bar-stepp |
| `D.x.dom-prolong` | 2 | 1/1 | The harmony is held on the dominant (harm 5:M) across two or more consecutive bars to prepare the tonic return, whether the bass oscillates or descends stepwise by doubled tones; measure a run of cons |
| `V.x.halfbar-echo-16` | 2 | 1/1 | The bar's running figure is two byte-identical halves (a verbatim intra-bar repeat of a >=half-bar window); measure by comparing a voice's first-half against its second-half note-sequence for exact pi |
| `V.x.turn-descent` | 2 | 1/1 | A recurring single-voice cell that couples a neighbour/turn figure around a pitch with an immediately following stepwise descent (at 8th or 16th grid); measure a turn (3-4 notes) glued to a falling sc |
| `V.x.run32-lead` | 2 | 0/2 | A short stepwise run of demisemiquavers (2-4 :32 notes) functioning as a pickup/lead-in that resolves onto the following longer note or the bar's figuration; measure >=2 consecutive :32 stepwise notes |
| `D.x.circle5` | 2 | 1/1 | A descending circle-of-fifths harmonic sequence: the bass/harmonic root falls a perfect fifth each bar across >=3 consecutive bars (e.g. A-D-G-C) while upper voices spin figuration above; measure cons |
| `D.x.halfbar-echo` | 1 | 1/0 | Within a bar the second half-bar reproduces the first half-bar's cell note-for-note (immediate call-and-echo); measure token-equality of the two half-bar windows of a bar across a span. |
| `D.x.chrom-predominant` | 1 | 1/0 | The bar-initial bass rises chromatically (e.g. F2-F#2-G#2) under diminished/altered harmonies to intensify the pre-dominant just before a dominant arrival; measure a stepwise chromatic ascent of bass  |
| `D.x.strata3` | 1 | 0/1 | Three simultaneous rhythmic strata, one per voice: a sustained melody (half/whole notes), an oscillating eighth-note middle voice, and a running-sixteenth voice; measure three concurrent voices each h |
| `V.x.pedal-in-fig` | 1 | 1/0 | A single voice simultaneously sustains a long held pedal (RHY=1 whole-note) and sounds fast oscillation around it (latent two-part inner pedal); measure a whole-note-duration pitch coexisting with 16t |
| `V.x.brokenthird-return-16` | 1 | 1/0 | A four-16th cell that steps down through a third (X, X-step, X-third) then leaps back up to the starting pitch X, recurring in a voice; measure 4 consecutive 16ths whose first three descend stepwise s |
| `D.x.recur-block` | 1 | 1/0 | A multi-voice texture module is restated intact but TRANSPOSED to a new scale degree (e.g. a tonic module recurring on the subdominant); measure matching per-voice figuration-type sequences between tw |
| `R.x.halfbar-echo` | 1 | 0/1 | Within each figuration bar the second half-bar exactly repeats the first per voice; measure notes[0:8] == notes[8:16] (period-8 within-bar echo) holding across the body bars. |
| `D.x.echo-diminution` | 1 | 1/0 | A pitch group is stated then immediately restated at half rhythmic value (e.g. a chord arpeggiated in quarters, then the same pitches as 16ths); measure an equal-pitch chord-tone group whose immediate |
| `R.x.bass-reserved` | 1 | 1/0 | The lowest voice's per-bar note-count n[B] is 0 through the entire spin and first becomes non-zero only at the final cadence bars, i.e. the true bass is withheld until the close. |
| `D.x.pair-echo` | 1 | 1/0 | Consecutive bars are note-for-note identical one-bar echoes (bar N == bar N+1), typically over a stationary pedal; measure token-equality of adjacent bars across a paired-bar span. |
| `D.x.chrom-drift` | 1 | 1/0 | An extended chromatic-development region: dense non-chord-tone (x-flagged) figuration over diminished/altered harmonies; measure per-bar NCT fraction and the count of diminished (:d) / flat-degree har |
| `D.x.running-bass` | 1 | 0/1 | A continuous stepwise eighth-note bass line (e.g. twelve eighths per bar) drives a pre-cadential passage; measure a bass voice with continuous 8th onsets moving predominantly by step across consecutiv |
| `R.x.susp-resolve-step` | 1 | 0/1 | Every 's'-flagged suspension is prepared as a chord tone on the preceding sub-beat and resolves downward by step to a chord tone, governing dissonance treatment across the whole surface. |
| `D.x.minor-inflect` | 1 | 1/0 | Pre-cadential modal mixture: borrowed lowered degrees b3, b6, b7 inflect the major tonic before the final cadence (harm turns 1:m / b3:d); measure the appearance of flat-degree / parallel-minor harm l |
| `R.x.figuration-invariant` | 1 | 1/0 | One broken-chord figuration contour (e.g. one bass-8th plus four 16ths per beat) is the sole textural surface, its per-beat contour reused unchanged and merely reharmonized on each successive chord ac |
| `R.x.compound-braid` | 1 | 1/0 | A single notated voice reads as a compound (two-line) melody: measure one low/mid 8th-note per beat carrying four upper-register 16th-notes, a stepping bass implied beneath a running 16th arpeggio. |
| `R.x.ternary-group` | 1 | 0/1 | The running figuration segments into consistent 3-note broken-chord groups (sextuplet feel, 6 per beat), each group an arpeggio fragment of the prevailing chord; measure as period-3 chord-fragment seg |
| `D.x.flourish-32-pedal` | 1 | 1/0 | One voice runs a 32nd-note scalar-plus-trill flourish while the remaining voices hold whole-note pedal tones; measure a bar with a single voice at 32nd density over sustained (>= whole-note) held pitc |
| `D.x.octave-double-run` | 1 | 1/0 | The running 16th figure is doubled in parallel octaves between two voices (the same figure an octave or two apart); measure two voices carrying identical pitch-classes/contour separated by an octave o |
| `D.x.melody-accomp` | 1 | 1/0 | A cantabile arrangement where one voice carries the longest-duration singing melody while the lower voice(s) supply faster repeated broken-chord/oscillating chordal figures; measure one voice with the |
| `D.x.cell-reiterate` | 1 | 1/0 | A short melodic cell is restated at the SAME pitch (no transposition) three or more times over a prolonged/shifting harmonic region; measure an identical pitch-set (arpeggio or motif) reiterated >=3x  |
| `D.x.chromatic-excursion` | 1 | 1/0 | Runs of half-bar harmonies foreign to the home key that depart and return WITHOUT a confirmed foreign cadence; measure a span of consecutive harmonies outside the diatonic set that resolves back to th |
| `D.x.accrue-tutti` | 1 | 1/0 | Over the OPENING, the per-bar sounding-voice count grows from thin to full (e.g. 2 voices, a 1-voice dip, 3, then tutti 4); measure a rise in sounding-voice count across the first bars up to the full  |
| `V.x.reit-stepdown` | 1 | 0/1 | An 8th-note motto that reiterates a pitch (2-3 equal 8ths, the repeated note a non-chord tone) then steps down a tone/semitone; measure >=2 consecutive equal-pitch 8ths in a voice immediately followed |
| `D.x.figure-return` | 1 | 1/0 | An earlier single-bar figuration module is restated note-for-note in the carrier (figuration) voice later (e.g. bar 10 soprano == bar 3 soprano); measure token-equality of one voice's bar against an e |
| `D.x.motto-return` | 1 | 1/0 | A fixed multi-voice homophonic head-motto (a matched rhythmic/voicing template) recurs several times through the piece, some statements literal and some transposed; measure repeated occurrences of the |
| `D.x.sustain-over-runbass` | 1 | 1/0 | At a cadential pillar, two or more upper voices sustain a chord/broken dyad (values >= quarter) while the bass alone carries continuous 16ths; measure upper-voice sustains simultaneous with >=6 contin |
| `V.x.quick16-fill` | 1 | 1/0 | A 16th-note pair (or lone 16th) accelerating the prevailing 8th-note flow just before an accented target note; measure two consecutive RHY=16 tokens, or a single RHY=16 resolving into a longer note, w |
| `D.x.caesura` | 1 | 0/1 | The continuous running (16th) figuration halts onto a sustained half/quarter triad for a bar-pair, marking an interior section boundary; measure a bar-pair where the running voice loses its 16th strea |
| `V.x.ornflick` | 1 | 1/0 | A sub-16th ornamental flick (a 32nd/64th grace) decorating a sustained note at a texture seam; measure a note <=32nd immediately adjacent to a note >=quarter in the same voice. |
| `D.x.spin` | 1 | 1/0 | Fortspinnung: an invariant multi-role figuration cell recurs bar after bar with the texture held constant while the half-bar harmony travels through the key; measure a fixed per-voice figuration templ |
| `D.x.voice-drop` | 1 | 0/1 | A single voice falls silent for a whole bar, momentarily thinning the texture to a duo (a different voice may drop in a different bar); measure a bar missing one of the S/A/T voice lines while the oth |
