# Standard Prelude

`standard_prelude` is the shared reference for ornament auditions. It has 16 bars in C major, 3/4 at quarter note = 80. The upper line stays within C5–G5 (72–79) and the lower within F3–C4 (53–60). Both are monophonic, with written breathing room at least every two bars. The builder verifies every non-brass instrument can take at least one complete line under its actuator compass and breath limits. Pair an upper-compatible instrument with a lower-compatible one.

Bars 1 and 5 put upper movement over a held bass. Bars 9–10 reverse those roles. Start comparisons from this plain score and hold tempo, pitches and accompaniment constant unless the test explicitly measures one of them. The blind score review passed with flaws in bars 3 and 7. The checker reported one warning in bar 9.

Prepare the PDF, score MIDI, note stream and compatibility trace with:

```powershell
.venv\Scripts\python.exe tools\standard_prelude.py
```

The original publication was No. 16 on harpsichord; it has since been withdrawn from the canonical collection, and slot 16 is free. Rebuild it into an empty local publish directory with:

```powershell
.venv\Scripts\python.exe tools\standard_prelude.py --publish --publish-dir output\standard-prelude-publication
```

Omitting `--publish-dir` writes No. 16 into the live canonical collection. The command refuses a publish directory whose slot 16 is already taken. For instrument comparisons, humanise the same score MIDI for the selected consort and render its performance MIDI through the production REAPER path. Follow the [runbook](../../../workflow/runbook.md) and [loudness calibration](../loudness_calibration.md).

## First turn audition

The first Standard Prelude comparison replaces only the upper E5 eighth at bar 5 beat 2.5, over held C4, with F5–E5–D5–E5. It keeps the G5 arrival, accompaniment and 80 BPM. The layout writes out four 32nds. A candidate right-hand fingering is 4–3–2–3, leaving 5 free for the G5 arrival. See [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn), §30. Both scores passed with zero checker errors and one warning at bar 9. Blind review passed the turn. Harpsichord and fixed-registration organ used identical events within each A/B outside the host, matching attack velocity, with 93.75 ms inter-onset spacing and respective gates of 68.75 and 67.19 ms. The combined amplitudes of harmonics 3–6 at the three candidate pitches were compared in a Hann window from 30 to 75 ms after each scheduled onset. The intended pitch led for all four notes in both upper stems and both mixes. Dry mixes measured -31.95/-31.45 LUFS on harpsichord and -20.14/-20.16 LUFS on organ for plain/turn. Both instruments' own pairs use common gain and unity masters. The acoustic test supports audibility for these patches and this figure. Skilled-player limits on a real organ registration remain open.

## Wind and string comparison

The approved bar 5 comparison also ran on alto recorder with bassoon and on violin with cello. Both performances used 93.75 ms attack spacing and 67.19 ms gates with identical events outside the host within each pair. The violin has an in-position execution on the A string, with D5 as the first finger, E5 as the second, F5 as the low third and G5 as the fourth. The sampled performance inherited the host articulation for the four attacks. A real continuous-bow transition and a fresh bow attack are different tests. For recorder, initial transient and successive finger changes both matter. See [lampis-2024-bowed-string-transients](../../Tier6_Reference/bibliography.md#lampis-2024-bowed-string-transients) and [castellengo-1999-flute-like-transients](../../Tier6_Reference/bibliography.md#castellengo-1999-flute-like-transients), figure 4.

Using the same harmonic comparison as the keyboard test, all four violin pitches led at 30–75 ms in the upper stem and mix. F5 trailed D5 at 20–60 ms, then led in the mix by 1.6 dB at 30–75 ms and 5.8 dB at 50–90 ms. The recorder F5 led by 1.4 dB in the mix at 20–60 ms. D5 was ahead by 0.9 and 1.0 dB in the later windows. The isolated recorder showed the same order, with the bassoon removed. The other three recorder attacks led in every window, with at least 6.2 dB separation in the mix. The follow-up note-removal controls below resolve this result as a measurement artefact. Plain/turn clip loudness was -27.87/-27.88 LUFS for the winds and -29.85/-30.00 LUFS for the strings. The score passed with zero checker errors and the existing one warning. Blind review passed both formations.

## Recorder approach articulation

The recorder's first F5 was tested with one earlier release on the preceding D5. The performance gate went from 353.13 to 259.38 ms and its gap before F5 grew from 62.5 to 156.25 ms. The four ornament attacks, all other MIDI events and the approved score were held fixed. Dry production renders with 0 dB masters measured -27.88 LUFS in both mixes. The F5 margin against the stronger alternative in the 30–75 ms window was -0.93 dB in the original mix and -0.95 dB with the earlier release. Both isolated recorder stems measured -0.86 dB. The shorter D5 moved from a -1.5 dB sampler lane to a -0.5 dB lane. The release-only input change therefore leaves the existing gate-dependent calibration in the comparison. This rejects earlier release as a practical fix under production conditions. The comparison cannot establish the behaviour of the patch's release at fixed note gain. See [loudness calibration](../loudness_calibration.md).

## Recorder pitch measurement correction

The operator heard the original and earlier-release takes as identical. Two diagnostic upper-stem renders kept production gain and removed one MIDI event at a time. In the 30–75 ms window after F5 onset, muting D5 left the original stem at -32.92 dBFS RMS to 0.01 dB, while muting F5 reduced it to -69.06 dBFS RMS. The apparent D5 in the upper-harmonic probe persisted with D5 muted. The D5 sixth harmonic lies close to the F5 fifth harmonic, so the short-window upper-only comparison could score the F5 spectrum as D5. A repeat using the fundamental and the next two harmonics identifies all four intended pitches in the upper stem and mix in all three windows. In the 30–75 ms window, the first F5 leads by 31.9 dB in the isolated stem and 8.2 dB in the mix. The production release comparison remains a confirmed null result. The data support pitch formation for this sampled turn at 93.75 ms spacing and a 67.19 ms gate. A skilled-player minimum remains unmeasured.

## No. 2 Lower mordent

The second Standard Prelude ornament substitutes a lower mordent E5–D5–E5 at the same bar 5 host. The two short attacks are 32nds and the return is a 16th. This matches the shared signed-mordent MIDI rhythm while keeping the audition score written out. C. P. E. Bach describes the short mordent as a device for enlivening and connecting notes. See [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn), Part I, chapter 2, section 5 §1.

The change is confined to the host in the score and performance, with 93.75 ms between attacks at 80 BPM. Both dry, unity-master production mixes and isolated upper stems gave the expected E5–D5–E5 order using the fundamental and lower harmonics in the 30–75 ms windows. The minimum winning margin was 20.5 dB in the harpsichord mix and 19.3 dB in the organ mix. Plain/mordent clips measured -31.95/-31.50 LUFS on harpsichord and -20.14/-20.15 LUFS on organ. The checker reported zero errors and the existing bar 9 warning. Blind score review passed. This audition tests the rendered figure and leaves physical timing thresholds unchanged.

## Nos. 7-10 written figures

The four remaining figures are written out at the selected host with unchanged total duration. The delayed turn holds the main pitch for half the host and uses the remaining half for the turn. The terminated trill preserves the upper start and replaces the last upper stroke with the lower auxiliary before returning to the main pitch. The ascending slide approaches the main pitch through two lower diatonic notes. The acciaccatura is the explicitly measured on-beat upper crush variant. These are narrow score realisations; selection and automatic placement are deferred. See [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn), §§3–4, and [Slide rules](../../Tier6_Reference/cpe_bach_rules.md#slide-rules).

## Follow-on ornaments

The operator approved all four final excerpts. The original ten are now approved on the Standard Prelude harpsichord reference.

- Appoggiatura direction and duration are independent. Audition a long upper form and a lower approach first. The usual half and two-thirds rules have contextual exceptions. French port de voix warrants a source-specific execution. [C. P. E. Bach, Appoggiatura Rules](../../Tier6_Reference/cpe_bach_rules.md#appoggiatura-rules) · [Couperin, L'Art de toucher](https://fr.wikisource.org/wiki/Page:Couperin_-_L%27Art_de_toucher_le_clavecin_%281717%29.djvu/32).
- A post-note grace needs a following destination and a timing relation. Retain source-specific names for Springer, accent and chute until their executions are checked. Tirata fills an interval between two structural anchors.
- An explicit arpeggiation needs a chord and a roll direction. The existing performance chord roll offers reusable timing. Use a chord-bearing excerpt. Bowed reiteration and clavichord Bebung are distinct techniques. [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn), Introduction §11.
- Prefixed trill, lower appoggiatura with mordent, and slide into trill can reuse component realisations. Each needs a shared host budget and a checked join. Bach distinguishes doppelt-cadence, doppelt-cadence und mordant, and trillo und mordant in his [ornament table](https://s9.imslp.org/files/imglnks/usimg/b/b6/IMSLP220143-WIMA.768b-i2v.pdf).

## Long appoggiaturas

The long upper and lower appoggiaturas share a selected-host implementation. The auxiliary takes half a simple value or two-thirds of a singly dotted value. Exceptions require explicit context. At bar 5 of Standard Prelude the alternatives F5-E5 and D5-E5 both occupy the same E5 quarter. The lower variant adds a strong-beat dissonance warning. Both passed blind score review and both pitches registered in each dry harpsichord render. Only the matched FLAC excerpts are in Downloads. See [C. P. E. Bach, Appoggiatura Rules](../../Tier6_Reference/cpe_bach_rules.md#appoggiatura-rules).

## Springer and compound ornaments

The operator approved both long appoggiaturas. The next selected-host auditions use bar 5 of Standard Prelude at 80 BPM. The Springer inserts F5 between E5 and G5 late in the bar. Its written form requires a contiguous destination in the same voice, two scale steps away via a passing note. The three compounds use the same E5 quarter on the downbeat. The prefixed trill starts D5–E5–F5–E5 and continues with two upper-start trill cycles. The lower appoggiatura with mordent uses D5–E5–D5–E5 and gives its opening D5 half the host. The slide with trill uses C5–D5–E5 followed by two upper-start cycles. These are measured arrangements. The historical table and treatises give related forms and contextual alternatives. See [bach-1720-ornament-table](../../Tier6_Reference/bibliography.md#bach-1720-ornament-table), [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn), chapter 2, and [couperin-1717-clavecin](../../Tier6_Reference/bibliography.md#couperin-1717-clavecin).

Right-hand C5–G5 lies inside the harpsichord actuator range. One finger per key suffices for all four patterns. The shortest interval between attacks is 93.75 ms, with at least 70 ms sounding gate on the consecutive 32nds in the audition. The actuator lists a provisional 36 ms floor for alternating-key turns. Harpsichord plectrum measurements describe individual attacks. These auditions establish pitch formation in this patch at the chosen rate. See [chadefaux-2013-harpsichord-plectrum](../../Tier6_Reference/bibliography.md#chadefaux-2013-harpsichord-plectrum).

All four scores had zero checker errors and passed blind score review. The appoggiatura with mordent adds the bar 5 strong-beat ninth warning from the approved long lower appoggiatura. Dry production mixes and isolated upper stems used 0 dB masters and common gain. Comparing the fundamental and next three harmonics at A415 from 23–65 ms after each measured onset, the intended pitch led in every window. The smallest margins were 2.7 dB in the mix and 11.2 dB in the stems. Downloads contains the four matched FLAC excerpts of bars 3–6.

## Ornamented variation

The operator approved the Springer and the three compounds. The [ornamented variation](standard_prelude_ornate.ly) is a separate, hand-placed audition for solo harpsichord. It keeps the 16 bars, C-major layout, phrase rests and final tonic of No. 16. The 27 figures raise the two hands from 96 to 168 attacks at quarter note = 92. Bars 9–10 carry the decoration in the left hand while the right hand supports it. The cadence holds the D in bar 15 before the terminated trill and settles on the original final C.

The score passed the checker with zero errors and two fifth warnings, the original one in bar 9 and an added one in bar 12. Blind score review passed and flagged the bar 5 prefixed trill as a possible momentary stall. At 92 BPM a straight 32nd is 81.5 ms. Across the humanised 32nds, the shortest measured attack spacing was 61.1 ms and the shortest gate was 53.0 ms. The intended pitch led its neighbouring candidates for all 51 fast notes in the dry mix and the corresponding isolated stem at A415. The smallest margin was 3.1 dB. The render and the plain 80 BPM reference use the same harpsichord and dry production settings, a 0 dB master, and no programme normalization.

## Automatic placement audition

The operator approved the hand-placed variation. The first automatic policy uses the existing ornamentation presets on the fixed two-voice harpsichord reference. Plain preserves the existing score. Moderate permits one compact figure per four-bar phrase. Ornate budgets three units per phrase, with long appoggiaturas, extended trills and compounds costing two units each. There is at most one selected site per bar, and a figure is used at most once within a phrase. Site ranking rewards a continuing line and a still other hand, favours the Springer when there is a real destination, and prices new figures against the other hand's sounding pitches. The spelling comes from the local key. The pitch and attack spacing checks use the bound hand's capability and the audition tempo.

```powershell
.venv\Scripts\python.exe tools\standard_prelude_ornament.py --ornamentation ornate --audition-tempo 92 --out output\standard-auto
```

At 92 BPM the policy chose eight figures in bars 1, 2, 6, 7, 9, 10, 14 and 15. The choices include five types. Two Springers are in the left hand. The score grew from 96 to 112 attacks, with zero checker errors or warnings. Blind review passed and flagged the repeated A in the original bar 3 bass. The dry production mix and both isolated stems used a 0 dB master and common gain. Across all 24 attacks in the selected figures, the shortest performance spacing was 69.3 ms and the shortest gate was 58.4 ms. The intended pitch led its neighbouring candidates in each mix and stem window at A415. Only the audition FLAC was delivered.

## Compose presets

All active composition routes use the same optional score pass. The CLI takes `--ornament plain|moderate|ornate` and resolves it to the existing brief key. Plain is the default. Assembly runs forward the requested setting to their movements. In a composed piece the phrase boundaries come from the plan. Optional placement preserves signed figures, chord strikes, imitative entries, cadences, metric groupings and the coupled lines of a strict canon. An independent canon accompaniment can take figures. The local checker admits a replacement only when it adds no hard fault. The final piece checker still reads the entire decorated score.

The harpsichord uses its declared turn timing. Its provisional 75 ms two-attack score floor reserves headroom against the 61.1 ms minimum performance spacing measured in the hand-placed 92 BPM audition. Organ manuals use a conservative 105 ms alternating-attack floor against the tested 93.75 ms figure. Pedalboard timing is undeclared. The violin and concert flute use provisional upper-appoggiatura floors of 120 and 125 ms. Alto recorder, bass recorder and bassoon use 128, 145 and 155 ms respectively for the two-attack figure. These are score margins for a single adjacent-note figure with time to establish pitch. The lower winds have extra margin for pitch establishment. The cello retains the 127 ms upper-appoggiatura floor. Fast repeated figures remain licensed only on parts with a declared alternating-attack floor. These values need further instrument-specific audition. See [almeida-2009-flute-fingering-transitions](../../Tier6_Reference/bibliography.md#almeida-2009-flute-fingering-transitions), [castellengo-1999-flute-like-transients](../../Tier6_Reference/bibliography.md#castellengo-1999-flute-like-transients), [lampis-2024-bowed-string-transients](../../Tier6_Reference/bibliography.md#lampis-2024-bowed-string-transients), and [bach-1753-versuch-turn](../../Tier6_Reference/bibliography.md#bach-1753-versuch-turn).

The four-score gate returned zero errors on prelude C/1000, Essercizio E-flat/217, cello prelude A minor/14 and sinfonia A minor/1000. The last three traces recorded 37, 11 and 7 figures respectively. The two small opening excerpts are from the checker-clean harpsichord prelude and cello prelude, both of which passed blind review. The intended auxiliary registered in both openings under dry production settings at unity master.
