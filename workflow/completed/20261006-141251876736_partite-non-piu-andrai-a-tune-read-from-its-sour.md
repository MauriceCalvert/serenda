## 2026-10-06 (14:12) — Partite: Non piu andrai -- a tune read from its source, pick-up and opening on 3; Bob NOT FIT, delivered for his ear

Operator: "borrow a tune from mozart" -> Figaro's "Non piu andrai" (the Amadeus scene), first period, 8 bars of C major + a 1-beat pick-up; he chose "extend the importer". Worktree serenda-wt\figaro, design partite_genre.md S13.

Built (uncommitted):
- A partite TUNE read at compose time from data\counterpoint\imported\_sources\<name>.mid by the importer's own reader (brief `tune: nonpiu`; the key is the .mid's own key signature). No countersubject solved, so the fugal rules (downbeat, opening degree 1/5) do not apply.
- The pick-up is carried at the end of the frame (rotation), so the statements tile from the downbeat; the last statement drops it and holds its C into the close. The first statement has no "Non piu" (no piece-level anacrusis in the engine).
- `prolong`: a tune's harmony may stand across a bar line (the subject graph never repeats a chord; Mozart's bars 2-4 die without it). Tune route only, so 013/014 do not move.
- The ornament leaves figured notes (dotted pairs, semiquavers) as written, and a repeated cell is never filled the same way three times running (his choice, S13.7).
- The brief_keys test that was red on master is fixed (the episode resolver now uses the keyword reader form).

Screen: Scarborough partite + invention/duetto 1000-1003, 9 pieces byte-identical (baseline = exported HEAD via PYTHONPATH).
Compose seed 1000: 50 bars, 0 errors, 18 warnings. Bob (blind): NOT FIT -- octave shadowing in bars 19-24 (the syncopated walk against a tune that strikes every beat; new with this tune), never leaves C major (the Form and the tune), circling lines. Delivered anyway at his request: d:\downloads\serenda\partite\non_piu_andrai_partite_C_1000_v1.{flac,mid}.
