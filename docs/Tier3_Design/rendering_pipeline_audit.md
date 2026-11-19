# Rendering pipeline audit

19 November 2026 · Scope: score output, performance MIDI, REAPER/Sforzando, voice balance, room and final loudness. Ornamentation is paused while the render defects are investigated.

## Verdict

The publish route reaches its programme loudness target. It does not verify that the musical lead is audible. Both audited consorts wrote the intended gain ride and REAPER built the post-FX volume envelope, yet the designated upper lead often came out below its accompaniment. Separately, the regulated alto recorder has weak short low notes even in isolation. A single mix-fader or ornament-speed adjustment cannot repair both mechanisms.

The earlier fixed-velocity recorder clips were diagnostic renders. They bypassed the performance mix, certification at the final render step, and programme normalization. Their absolute levels should not be treated as production output. The defect in relative note levels remains after applying common makeup gain. [Recorder SFZ diagnosis](../../workflow/completed/20261119-113906257279_trace-recorder-quiet-notes-to-the-sfz-attack-and.md)

## Ownership from score to audio

| Stage | Authority | Evidence and limit |
|---|---|---|
| Engraving | [Driver score output](../../src/driver_outputs.py) and [notation contract](../Tier4_Specs/notation_output.md) | The score writer reads composed notes, harmonic spelling and score-facing information. It prints composed signs and markings. It never receives the humaniser's timing, velocities, instrument gain ride, or sample envelope. Mechanical playback may expand a sign while engraving keeps it. |
| Performance MIDI | [Driver performance output](../../src/driver_outputs.py) and [mix resolver](../../src/mix/resolve.py) | Humanisation sets durations, timing and dynamics. The consort selects the patch dialect. The score plan supplies lead spans and a nominal level contrast, plus articulation-dependent treatment. The standalone MIDI humaniser has no score-derived role ride. |
| Patch | [Regulation records](../../data/tuning/regulation/_readme.md) and [dialect gate](../../src/publisher/render_dialect.py) | Regulation uses per-sample steady level for held instruments. Temperament certifies pitch and the selected patch. The dialect gate checks expressive controls and switches. These checks do not measure short-note output. |
| Track and room | [REAPER project construction](../../tools/reaper_render.py) | CC7 becomes one post-FX `VOLENV2` per ridden voice. Pan and seat are set on the track. The shared room adds its own contribution via sends. The verified Duetto rides and pan reached both generated projects. |
| Master output | [Publish adapter](../../src/publisher/render.py) and [normalizer](../../tools/reaper_render.py) | Normal publication renders `.human.mid` and applies one programme gain. A programme meter does not compare instruments or restore a missing attack. The earlier production data report PCM sample peaks in dBFS. The repaired delivery route estimates true peak and reports dBTP. [ebu-2020-r128-loudness](../Tier6_Reference/bibliography.md#ebu-2020-r128-loudness) · [itu-2023-bs1770-true-peak](../Tier6_Reference/bibliography.md#itu-2023-bs1770-true-peak). |

## Production verification

Compose the A-major Duetto at seed 12241 with each consort, keeping optional ornamentation plain. Render the generated performance MIDI normally with room and normalization. Render the two individual dry stems with normalization disabled so their levels can be compared on a common scale. Use the first tempo and 4/4 metre declared by these files. A bar enters the balance screen if both tracks have sounding events in it, the upper voice's interpolated CC7 is at least 122 at its midpoint, and the lower voice's is at most 105. Measure integrated loudness over equal full-bar windows of the dry stems. This is a screen for a gain inversion, not a psychoacoustic verdict for each bar.

| Consort | Checker errors / warnings | Raw mix → final LUFS | Final sample peak | Dry stem LUFS, upper / lower | Upper nominally leads and measures quieter |
|---|---:|---:|---:|---:|---:|
| Alto recorder and bassoon | 0 / 21 | −36.4 → −23.0 | −9.0 dBFS | −40.0 / −38.9 | 12 of 25 bars, up to 3.0 dB quieter |
| Flute and cello | 0 / 15 | −34.7 → −23.0 | −7.0 dBFS | −40.5 / −36.3 | 14 of 23 bars, up to 5.6 dB quieter |

Both projects had unity static gains, pans −0.5/+0.5, room sends 0.15/0.22, and a level envelope on each track. Each performance track carried 38 CC7 points with values 101, 113 and 127. In the reciprocal screen, the bassoon was louder in all 18 bars where it nominally led, and so was the cello in its 18 bars. Dry stems establish that the problem occurs before the room. They do not measure how much additional masking the room introduces. The project-wide summary here must stay limited to these two production consorts.

## Findings and repair order

1. **Set a reliable patch response for short unornamented notes.** The certified alto recorder tracks the intended 6 dB steady-state rise with 0.12 dB RMS scatter around the trend. The source sample for F4 and G-flat4 takes about 95 ms after its authored offset before a 25 ms RMS window comes within 3 dB of the sustained reference. The same sample is roughly 18 dB under its own steady RMS in the opening 15–60 ms window. A scratch onset trim recovered 3.2–4.0 dB in the low short-note fundamental windows. A shorter release alone did not recover that level. The 300 ms release is a separate inherited SFZ setting, measured in the source, regulated and tempered files. Validate attacks, repeated-note separation and releases across the complete rank before changing the production patch, then regenerate and re-certify the patch. [Regulation window](../../data/tuning/regulation/_readme.md) · [castellengo-1999-flute-like-transients](../Tier6_Reference/bibliography.md#castellengo-1999-flute-like-transients), figures 4 and 14.
2. **Make foreground contrast an audio acceptance check.** The gain ride compares nominal track seats. It has no measurements of the patches' actual levels for their current pitches, gates and dynamics. On these two consorts it can encode the correct role and still leave the lead below the backing track. First measure common-gain stems in representative windows, then use those measurements to calibrate the balance. Keep role selection with the score plan and the gain correction with the mix. Review held and reattacked support separately, since onset grouping affects segregation independently of level. [Mix authority](../../src/mix/resolve.py) · [elhilali-2009-temporal-coherence](../Tier6_Reference/bibliography.md#elhilali-2009-temporal-coherence).
3. **Label and verify the render route.** Compose and publish should be the baseline for whole-piece comparisons. A standalone MIDI, a project rendered directly, and separately normalized stems answer different questions. Keep the actual route and level controls next to the evidence. The earlier dry solo lacked about 16.4 dB of programme makeup relative to the normal target. The join from `--no-render` to direct REAPER execution also skipped final performance-output checks.
4. **Harden delivery checks separately.** Before the delivery repair, the REAPER adapter verified successful exit and existence at the requested FLAC path. That does not prove the file was written by this run if it already existed. Test with a pre-existing output and a renderer that exits without writing, then require a fresh non-empty result before replacing the destination. Keep true-peak measurement separate from the current sample-peak clamp. Neither issue caused the measured recorder onset deficit.

The two production runs and 69 targeted renderer/publisher checks passed. They cover routing and programme normalization. Physical wind ornament limits and generalization to other instruments remain open. The next acceptance case is the plain recorder line, solo and in a real production mix, with all intended notes clear on first listen.

## Source sample history and current coverage

The September and October changes regulated some **SFZ regions** before mixing. They committed the measurements and gains, then generated and selected adjusted patches. They did not use whole-file normalization as a substitute for evening out the underlying notes. The historical survey measured more patches than it adjusted. [September key-evenness survey](../../workflow/completed/20260925-131707882640_key-to-key-evenness-measured-for-every-instrumen.md) · [Regulation records](../../data/tuning/regulation/_readme.md).

| History | Work |
|---|---|
| 25 September · `813fedf18` | Renaissance organ regulated to its median. The source samples spanned about 6.4 dB. Afterward the centred patch spanned about 0.3 dB. |
| 25 September · `b0d9022f5` | English harpsichord Normal and Lute and the Italian harpsichord used for clavichord regulated to their register curves. The original Lute stop had a roughly 7 dB drop at the top. |
| 29 September · `6077a367f` | Philharmonia cello calibrated per key, bow articulation and dynamic slot. The generated patch records offsets, volume and intonation. Its level measurement uses the first 150 ms. |
| 3 October · `8c475a6e4` | All five recorder render bindings moved to a common 6 dB rise through −14.5 LUFS at each rank's midpoint. In the recorded quartet case, part spread fell from about 16 to 8 dB. |

Decoded the actual Sforzando slots for every entry in [the active render host](../../reaper.yaml) and confirmed the 23 source patches exist. Nine bindings use the regulated copies above and one uses the generated cello. Thirteen use library patches without these Sérenda regulation/calibration records. Those are piano, harp, violin, viola, the three viols, violone, flute, oboe, bassoon, natural horn and natural trumpet. Some bindings share a patch. The viols do not acquire the Philharmonia calibration by sharing the cello sample family name in descriptions. The tenor and bass viol bindings both load VPO's cello stand-in. [Cello calibration](../../data/tuning/calibration/_readme.md) · [Recorder quartet before/after](../../data/tuning/balance/_readme.md).

### Source-wave check on two unregulated winds

Read the WAVs named by the live flute and bassoon SFZs, including their region start offsets. Grouped by keyswitch and velocity crossfade and measured the 20–100 ms window from each authored offset, RMS across channels at the file's native sample rate. These are unweighted source-wave spreads within each group. They exclude patch gain, envelopes, velocity crossfading, CC1, pan and room. They can explain why the mix needs calibrated inputs, but cannot directly set region trims.

| Live library patch | Within-group attack-window RMS spread |
|---|---:|
| VPO flute · sustain samples in Performance | 12.5 dB across 10 samples |
| VPO flute · staccato samples | 5.9 dB across 10 samples |
| VPO bassoon · sustain samples in Performance | 4.6 dB across 13 samples |
| VPO bassoon · forte attack layer | 8.6 dB across 33 samples |
| VPO bassoon · mezzo-forte attack layer | 10.2 dB across 33 samples |

The historical key probe also logged jumps on flute, oboe, bassoon, violin and piano. The current regulation tool refuses controller-crossfaded and velocity-layered patches because one gain per sample cannot establish the response across a layer boundary. For these bindings, measure rendered key × articulation × dynamic response before changing levels. The cello builder provides a precedent for calibrating by region and dynamic slot. Retain both a short attack window and a steady window where the instrument sustains. For acoustic context on attack formation and hearing, see [castellengo-1999-flute-like-transients](../Tier6_Reference/bibliography.md#castellengo-1999-flute-like-transients), figures 4 and 14.

### Follow-up on raw sample playback

The dry calibration found pitch, onset, and gain randomizers in 11 active VPO bindings, with round-robin switching in six of those. Their generated SFZ patches now use fixed playback. The VCSL alto recorder patch contained none of these settings. Its attack and release remain part of the loudness investigation. The per-binding measurements and audition method are in [Dry sample playback and loudness calibration](sample_playback_calibration.md).

## Short-note verification across the active roster

Rendered all 878 supported binding/key pairs dry at the same reference dynamic with actual 50 ms and 125 ms gates. Applied the measured 550 ms calibration gains to the energy results. Each measurement uses the same 400 ms K-weighted window starting at note-on, including release. The working prediction was that the sustained calibration would leave attack and release differences exposed.

| Binding | 50 ms median (dB) | 50 ms span (dB) | 125 ms median (dB) | 125 ms span (dB) |
| --- | ---: | ---: | ---: | ---: |
| harpsichord | -35.49 | 10.75 | -32.12 | 5.33 |
| harpsichord_lute | -33.87 | 8.02 | -30.89 | 4.85 |
| clavichord | -33.87 | 6.19 | -31.21 | 3.92 |
| organ | -40.38 | 11.25 | -35.42 | 6.77 |
| piano | -33.46 | 7.24 | -31.03 | 4.29 |
| violin | -52.71 | 7.60 | -48.01 | 6.17 |
| viola | -53.76 | 5.38 | -48.89 | 4.83 |
| cello | -51.25 | 15.57 | -42.06 | 9.35 |
| viol_treble | -53.76 | 5.38 | -48.90 | 4.83 |
| viol_tenor | -52.47 | 3.44 | -47.91 | 3.00 |
| viol_bass | -40.48 | 4.16 | -35.83 | 3.37 |
| violone | -40.48 | 7.64 | -36.52 | 7.06 |
| harp | -29.31 | 2.28 | -29.18 | 2.14 |
| recorder_soprano | -42.19 | 11.28 | -35.52 | 10.49 |
| recorder_alto | -42.48 | 17.40 | -36.13 | 7.37 |
| recorder_tenor | -43.54 | 12.61 | -36.72 | 9.64 |
| recorder_bass | -44.82 | 15.49 | -37.89 | 7.36 |
| recorder_great_bass | -45.60 | 15.49 | -37.93 | 7.36 |
| flute_concert | -41.43 | 10.84 | -36.07 | 7.10 |
| oboe | -41.15 | 6.95 | -36.03 | 6.69 |
| bassoon | -45.28 | 9.73 | -38.35 | 8.48 |
| horn_natural | -41.76 | 6.88 | -35.85 | 6.58 |
| trumpet_natural | -42.07 | 4.60 | -37.13 | 3.77 |

At 50 ms the median difference between instruments reaches 24.45 dB. Alto recorder varies by 17.40 dB across keys, and about 45% of its median-window energy comes after note-off. For violone the median release fraction is 92%. At 125 ms these fractions fall to 13% and 58%. Boosting the 50 ms levels to the sustained target would also boost overlapping releases. The measured attack body, release, and musical lead each require their own acceptance check. See [florentine-1996-temporal-integration](../Tier6_Reference/bibliography.md#florentine-1996-temporal-integration).

## Delivery repair

REAPER renders to an isolated path. The adapter checks that the new file is a non-empty FLAC and applies programme normalization before replacing the destination. A previous file survives a failed launch, a missing render, or a normalization failure. The peak clamp uses a four-times interpolated estimate of true peak with a -0.5 dBTP ceiling. [ITU-R BS.1770-5 Annex 2](../Tier6_Reference/bibliography.md#itu-2023-bs1770-true-peak).

The full perceptual calibration and foreground-balance repair remain open. The short-gate measurements rule out shipping the 550 ms gains as a complete solution. The next validation needs actual dynamic and articulation coverage and a correction that improves the short-note body without amplifying the inherited release tail.

## Three-consort production audition

Each score had zero checker errors and passed the score review. All three renders passed their production tuning gate and reached -23.0 LUFS. The audition includes mechanical and performance MIDI.

| Piece | Consort | Estimated true peak |
| --- | --- | ---: |
| A-major Duetto, seed 12241 | Alto recorder and bassoon | -9.0 dBTP |
| A-minor Duetto, seed 12242 | Violin and cello | -7.8 dBTP |
| C-major Trio Sonata, seed 2 | Two flutes and cello | -8.3 dBTP |

The audition uses deterministic sample playback and the repaired delivery path. The short-gate data are isolated calibration measurements; the audition pieces do not carry experimental per-key gains.

## Violin and cello audition follow-up

The listener reported that the violin was drowned out in the A-minor Duetto, seed 12242. The dry stems share the production mix settings and were measured before programme normalization. The violin measures -32.6 LUFS and the cello -37.4 LUFS. The violin is ahead in all 22 bars that met the original nominal-lead screen. The cello is behind in 18 of the 19 screened bars where it leads. The nominal foreground ride therefore has a measured failure in the cello direction in this piece, while bar-integrated levels miss the reported violin problem.

Measure the first 50 ms or 125 ms after each violin note-on when violin CC7 is at least 122 and a cello note overlaps the window. Compare K-weighted energy between the stems. Of the 231 overlapping onsets, the violin is below the cello in 93 dry 50 ms windows and 100 room-enabled windows. The largest deficits are 11.1 dB dry and 14.2 dB with room, both at bar 16 on E5. At 125 ms the counts drop to 36 dry and 49 with room. The violin's median MIDI gate is 155 ms, compared with 242 ms for cello. Adding the room changes cello stem loudness by +1.2 LU and leaves the violin stem at -32.6 LUFS to one decimal place.

This establishes an attack-level imbalance before the room and an additional room contribution in this example. The same MIDI was rendered dry at the same programme target for a controlled audition. A blanket violin gain would also raise the violin during cello leads, where the cello already regularly measures below the violin. The corrective target is enough attack contrast to follow the current lead, in both directions. Window energy screens level and leaves spectral masking and auditory grouping to the audition. [elhilali-2009-temporal-coherence](../Tier6_Reference/bibliography.md#elhilali-2009-temporal-coherence).

### Accepted violin–cello audition

The operator accepted the dry A-minor Duetto at -23 LUFS with the violin SFZ's controller-dependent delay removed and up to 2 dB of extra attenuation on held cello accompaniment. The additional attenuation followed the existing lead ride and ramped into the held part of the cello note. Cello lead phrases kept their original gain. Both MIDI files were unchanged. The accepted scratch audition is `duetto_Am_12242-dry-held-cello-down-2dB.flac`.

The controlled release test supports applying the correction to held accompaniment. After removing the violin delay, the cello still exceeded the violin in 43 of 101 first-50-ms windows over held cello notes. Shortening cello release from 400 ms to 30 ms changed none of those 43, though it cleared eight remaining deficits around cello reattacks. This acceptance applies to this consort and the auditioned treatment. Production applies the violin correction in the generated SFZ and the held-note attenuation in the post-sampler track envelope.

### Production control and correction to the stem diagnosis

The REAPER violin template carried +12 dB on its project master. The cello template used unity. Rendering isolated voices selected each voice's template and inherited its master, whereas the full duet selected one master for both. The earlier violin/cello stem comparisons therefore contained a 12 dB violin advantage. Their reported relative levels and foreground counts describe that diagnostic setup. Correcting the old dry stems for the measured 12 dB offset gives -44.6 dB for violin and -37.4 dB for cello on the BS.1770 programme meter. The cello is louder in all 22 screened violin-lead bars, by up to 11.9 dB. The original audit should have checked the master gain before comparing stems. The earlier loudness grids also need a common-master check for cross-group absolute comparison. A fixed template gain does not change the spread within a patch rendered through that template.

The renderer now sets a unity master for every generated project. The accepted duet's 12 dB relative static balance is explicit in the consort, using a -12 dB cello seat and a unity violin seat. The extra held-note duck remains up to 2 dB on top of the role ride. The dry production result reproduced the accepted audition with a waveform residual 73.9 dB below the reference. Dry and room-enabled production renders both measured -23.0 dB on the BS.1770 programme meter. All four consorts using the changed violin patch passed tuning recertification.

### Matched patches at unity master

Both patches played the same 20 pitches, MIDI velocity 74, and matched CC1 values in the same dry 0 dB master project, with no consort seats or role rides. The violin used the corrected delay setting. The table reports median paired cello-minus-violin gate-window loudness in dB using K-weighted stereo energy.

| CC1 | 125 ms | 550 ms |
| ---: | ---: | ---: |
| 60 | +2.27 dB | +8.62 dB |
| 74 | +1.34 dB | +7.70 dB |
| 96 | -0.30 dB | +2.45 dB |

At CC1 60, increasing the gate from 125 to 550 ms raised the cello's median paired level by 9.13 dB and the violin's by 2.31 dB. At CC1 74 the increases were 8.94 and 2.31 dB. The cello's sustained build-up and the two different controller responses explain why a single level offset cannot match the patches across dynamics and note lengths. The -12 dB cello seat is specific to the approved duet. It reproduces the listening reference while per-note, per-dynamic calibration remains open.

The saved violin project was the only non-unity master among all 25 tracked REAPER projects. Its fader is now 0 dB. The generator and the launcher both enforce unity, and the four consorts that use the violin template were re-certified after the template edit.
