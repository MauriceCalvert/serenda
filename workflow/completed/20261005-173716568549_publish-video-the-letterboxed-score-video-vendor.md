## 2026-10-05 (17:37) — publish --video: the letterboxed score video, vendored ly2video (GPL-3 fork, separate process)

Operator order 2026-10-05: "write a script that does the letterboxed ly2video and add it to the publish procedure". Built on `s/publish-video`, not committed.

- `publish --video` (compose.py `--publish --video`, `publish.cmd <folder> --video`; off by default; `--video` without `--publish` refused up front) adds `<stem>.mp4` to the bundle (`publish._BUNDLE_SUFFIXES`). A video failure refuses the publish (no bundle).
- ly2video vendored at `src/vendor/ly2video/` (aspiers 23f7e5c, GPL-3, COPYING kept), a maintained fork fixed at source for Python 3.14 and Windows, midi-rubato ported in-process, new `--audio/--ffmpeg/--lilypond/--save-midi`; every change listed in its `_readme.md` (GPL s5a). Serenda runs it only as a separate process.
- `publisher/score_video.py` (orchestration), `video_beatmap.py` (beatmap from `.mid` + `.human.mid`, paired by channel/pitch/order, median per onset, one tempo per quarter; refuses count/pitch mismatch, a score silent at quarter 0, a late performance, an engraving whose LilyPond MIDI moves an onset), `video_letterbox.py` (cropdetect band + mux; refuses a video longer than the FLAC). `.ly` gains an opt-in `\midi` block (`write_lilypond(midi=)`, `engrave_score(lilypond_midi=)`, `score_pdf.engrave_ly` shared with the PDF).
- Measured: the prompt's cropdetect `negate,limit=40` keeps only the staff lines (432..663 where the ink spans 405..673); a low limit on the raw video keeps every row (limited-range white negates to 20). Fixed: stretch to full range first, limit 1, 48-px margin (bare stem tips).
- Beatmap sync on 013 duetto D/37, 003, 012: median 3-5 ms, max 26-58 ms. Frames at 0.5, 10, 30, 90 s and the end put the cursor on the note the .human.mid plays then.
- Published 013_Duetto_D_Major_Harpsichord with --video (first run's video un-letterboxed, replaced by the fixed code's); copy in d:\downloads\serenda\video\.
- Also fixed: pyproject py-modules missing four loose modules (packaging_test red on master).
