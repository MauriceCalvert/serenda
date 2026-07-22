# Bach prelude device catalogue

Discovered from 54 preludes (29 minor / 25 major) by the two-part device analyser.
Part 1 = analysis/device_probe.py (decorate); Part 2 = model pattern-matching. See docs/Tier3_Design/device_analyser.md.

## RULES (substrate)

| name | total | maj | min |
|---|---|---|---|
| `R.metricConsonance` | 53 | 25 | 28 |
| `R.roleBraid` | 49 | 24 | 25 |
| `R.subjectTail` | 15 | 8 | 7 |
| `R.x.octaveDouble-hands` | 1 | 1 | 0 |
| `R.x.chromatic-dim-substrate` | 1 | 1 | 0 |
| `R.harmonicRhythm-uniform` | 1 | 1 | 0 |
| `R.x.figurationInvariant` | 1 | 1 | 0 |
| `R.x.rhythmic-stratification` | 1 | 0 | 1 |
| `R.x.fortspinnung-spin` | 1 | 0 | 1 |
| `R.x.threeStrataBraid` | 1 | 0 | 1 |
| `R.x.chromaticVoiceLeading` | 1 | 0 | 1 |
| `R.x.voiceReserve` | 1 | 0 | 1 |
| `R.x.figurePairing` | 1 | 0 | 1 |
| `R.x.octaveDisplaceMelody` | 1 | 0 | 1 |
| `R.x.pervasive-accented-dissonance` | 1 | 0 | 1 |
| `R.x.suspension-chain-glue` | 1 | 0 | 1 |

## FIGURES (short gestures)

| name | total | maj | min |
|---|---|---|---|
| `F.scale` | 50 | 22 | 28 |
| `F.arpeggio` | 41 | 22 | 19 |
| `F.suspension` | 41 | 19 | 22 |
| `F.hold` | 28 | 14 | 14 |
| `F.trill` | 21 | 9 | 12 |
| `F.subject` | 15 | 5 | 10 |
| `V.neighbour` | 12 | 7 | 5 |
| `V.turn` | 5 | 4 | 1 |
| `V.x.osc2-adj-16` | 2 | 0 | 2 |
| `V.x.axis-oscillation` | 2 | 1 | 1 |
| `V.x.turn-tail-neighbor` | 1 | 1 | 0 |
| `V.x.osc-third-tremolo-32` | 1 | 1 | 0 |
| `V.x.neighbor-ostinato-16` | 1 | 0 | 1 |
| `V.x.turn-head-32` | 1 | 0 | 1 |
| `V.x.osc-return-cell-16` | 1 | 0 | 1 |
| `V.x.pedal-osc-32` | 1 | 1 | 0 |
| `V.x.tremolo-3rd-64` | 1 | 1 | 0 |
| `V.x.bar-trill-64` | 1 | 0 | 1 |
| `V.x.mordent-flick-64` | 1 | 0 | 1 |
| `V.x.pedalAltLine-16` | 1 | 1 | 0 |
| `V.x.scale-32` | 1 | 0 | 1 |
| `V.x.neighbor-run` | 1 | 0 | 1 |
| `V.x.tremolo-64` | 1 | 0 | 1 |
| `V.x.pedal-oscillation` | 1 | 1 | 0 |

## DEVICES (sequencers)

| name | total | maj | min |
|---|---|---|---|
| `D.close` | 50 | 24 | 26 |
| `D.sequence.down` | 42 | 17 | 25 |
| `D.trade` | 38 | 20 | 18 |
| `D.pedal` | 32 | 16 | 16 |
| `D.modulate` | 18 | 9 | 9 |
| `D.solo` | 13 | 6 | 7 |
| `D.imitate` | 11 | 6 | 5 |
| `D.sequence.up` | 4 | 2 | 2 |
| `D.sequence` | 3 | 2 | 1 |
| `D.x.picardy-close` | 2 | 0 | 2 |
| `D.x.section-repeat` | 2 | 1 | 1 |
| `D.cadence.extended` | 2 | 2 | 0 |
| `D.x.altABAB-sequence` | 1 | 1 | 0 |
| `D.x.trill-carrier-alternation` | 1 | 1 | 0 |
| `D.x.figuration-ostinato` | 1 | 1 | 0 |
| `D.x.regime-shift` | 1 | 1 | 0 |
| `D.x.rhythmic-strata` | 1 | 0 | 1 |
| `D.x.migrating-trill` | 1 | 0 | 1 |
| `D.x.headReturn-literal` | 1 | 1 | 0 |
| `D.x.figureSpin-harmony` | 1 | 0 | 1 |
| `D.x.oscOverPedal` | 1 | 0 | 1 |
| `D.x.diminution-restate` | 1 | 1 | 0 |
| `D.x.chromatic-swell` | 1 | 0 | 1 |
| `D.x.paired-bar-ostinato` | 1 | 1 | 0 |

## Unnamed frontier (`.x` — discovery not yet consolidated)

| name | total | maj/min | definition |
|---|---|---|---|
| `R.x.chordProlong-halfbar` | 3 | 3/0 | each half-bar's figuration is a chord-tone prolongation (arpeggiation/decoration) of that half-bar's inferred harmony; harmony refreshes at most twice per bar.  |
| `R.x.unbrokenPulse` | 3 | 1/2 | Moto-perpetuo substrate: a continuous 16th stream that never stops but migrates between voices; every figure must fill, or be covered on, the 16th grid. |
| `D.x.picardy-close` | 2 | 0/2 | Final cadence of a minor-mode piece resolves to a MAJOR tonic triad (raised third). A minor/major separability marker. |
| `R.x.chromaticVoiceLeading` | 2 | 0/2 | Pervasive semitone voice-leading and dense dissonance/suspension substrate; harmony inflected by b6/b7/#4/b2/nat-7. DATA NOTE: only bars 1-22 are coherent 4-voi |
| `V.x.osc2-adj-16` | 2 | 0/2 | 16th-note oscillation of two adjacent scale pitches (written-out trill); the recurring figuration atom, here in both voices every bar |
| `R.x.x.unbroken-16th-handed` | 2 | 2/0 | Continuous-16th substrate: at least one voice sounds on every 16th of the grid; the stream is unbroken (moto perpetuo) and handed between voices. The governing  |
| `V.x.burst32` | 2 | 1/1 | A short (3-4 note) scale/turn compressed into 32nds, accelerating out of the prevailing 16th flow — a written-out ornament, either direction. Descending bar1(E4 |
| `D.x.head-recap` | 2 | 1/1 | The opening subject+counter (bars 1-2) restated verbatim mid-piece to re-anchor the tonic — a rounding / ritornello-like return. bar49 = bar1, bar50 = bar2. |
| `figure.x.reiter-pedal-16` | 2 | 1/1 | DEFINING figure (bariolage): a running 16th line in which every alternate 16th reiterates ONE fixed pitch (a written-out pedal/monotone) while the interleaved 1 |
| `device.x.ritornello-restatement` | 2 | 1/1 | A multi-bar opening block returns verbatim (or as a repeated section) at structural pillars: bars 17-19 replicate 1-3; bars 65-96 replicate 33-64 (a literal rep |
| `R.x.harmonicFig-halfBar` | 2 | 1/1 | the entire surface realises exactly one chord per half-bar (the harm labels): both hands arpeggiate/neighbour the current chord, so the melody is subordinate to |
| `D.x.restate-block` | 2 | 0/2 | Literal restatement of a whole section (1-16 == 17-32, 33-52 == 53-72): a binary form with both repeats written out (verified by identical harm + note-counts). |
