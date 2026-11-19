# Standard Prelude

`standard_prelude` is the shared reference for ornament auditions. It has 16 bars in C major, 3/4 at quarter note = 80. The upper line stays within C5–G5 (72–79) and the lower within F3–C4 (53–60). Both are monophonic, with written breathing room at least every two bars. The builder verifies every non-brass instrument can take at least one complete line under its actuator compass and breath limits. Pair an upper-compatible instrument with a lower-compatible one.

Bars 1 and 5 put upper movement over a held bass. Bars 9–10 reverse those roles. Start comparisons from this plain score and hold tempo, pitches and accompaniment constant unless the test explicitly measures one of them. The blind score review passed with flaws in bars 3 and 7. The checker reported one warning in bar 9.

Prepare the PDF, score MIDI, note stream and compatibility trace with:

```powershell
.venv\Scripts\python.exe tools\standard_prelude.py
```

The original publication is No. 16 on harpsichord. Rebuild it into an empty local publish directory with:

```powershell
.venv\Scripts\python.exe tools\standard_prelude.py --publish --publish-dir output\standard-prelude-publication
```

Omit `--publish-dir` for the canonical collection. The command refuses an occupied No. 16. For instrument comparisons, humanise the same score MIDI for the selected consort and render its performance MIDI through the production REAPER path. Follow the [runbook](../../../workflow/runbook.md) and [loudness calibration](../loudness_calibration.md).
