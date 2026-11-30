## 2026-11-30 (23:15) — Promote the 3-voice layer for the 3-4 and 4-4 frames

The full 3-voice layer ran over the seven promoted 2-voice frames (tools\dcp\dcp_layer_all.cmd, resumed at 8 workers after a 16-worker MemoryError) and was packed and promoted into data\counterpoint\subjects.

Candidates: 3-4 1-bar 1,521; 3-4 2-bar 599; 4-4 1-bar 694; 4-4 2-bar 22; the three compound frames (6-8 1 and 2 bars, 12-8) 0, so they get no 3-voice frame. The two 3-4 frames are new; the two 4-4 frames replace the old rows. The pin check refused twice; five rows (four in the 1-bar frame, one in the 2-bar) were carried verbatim into pinned_subjects.yaml.

A trial layering 3-4 2-bar rows under 6-8 2-bar made pairs in 6 of 8 units and accepted 2: layer_one takes the row as given and does not check it against the metre. Whether that reuse is musically right is untested; no code changed.

Not verified: composing the pinned pieces from the carried rows, the composer drawing the 3-4 frames, the test suite.
