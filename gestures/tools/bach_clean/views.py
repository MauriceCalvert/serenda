"""Rebuilt view DDL for the clean DB (spec S5): ``vNote`` and ``vPiece`` with the dead
``optimalquantiser`` / quantise-error machinery stripped, plus the new ``vWork``
work-summary view. Kept as data (SQL text) so p6 just DROP+CREATEs them.
"""
from __future__ import annotations

VNOTE: str = """
CREATE VIEW vNote AS
SELECT n.ID, p.ID AS Piece, n.track, i.name AS instrument, n.voice,
       n.bar, n.beat, n.midiNote, s.note || s.octave AS name,
       n.offset, n.duration, n.rawOffset, n.rawDuration, p.sourceFile
FROM tNote n
     JOIN tScale s ON n.midiNote = s.ID
     JOIN tTrack t ON n.track = t.ID
     JOIN tPiece p ON t.piece = p.ID
     JOIN tInstrument i ON i.ID = t.instrument
ORDER BY n.ID
"""

VPIECE: str = """
CREATE VIEW vPiece AS
WITH Trk AS (SELECT piece, COUNT(*) AS Tracks FROM tTrack GROUP BY piece),
     Nt AS (SELECT t.piece, COUNT(*) AS Notes FROM tNote n JOIN tTrack t ON n.track = t.ID GROUP BY t.piece),
     M AS (SELECT piece,
              MAX(CASE WHEN type='polyphony' THEN value END) AS Polyphony,
              MAX(CASE WHEN type='keypitch' THEN value END) AS KeyPitch,
              MAX(CASE WHEN type='keymode' THEN value END) AS KeyMode,
              MAX(CASE WHEN type='inferpitch' THEN value END) AS InferPitch,
              MAX(CASE WHEN type='infermode' THEN value END) AS InferMode,
              MAX(CASE WHEN type='timenum' THEN value END) AS TimeNum,
              MAX(CASE WHEN type='timeden' THEN value END) AS TimeDen,
              MAX(CASE WHEN type='tempo' THEN value END) AS Tempo,
              MAX(CASE WHEN type='occasion' THEN value END) AS Occasion,
              MAX(CASE WHEN type='bwv' THEN value END) AS BWV
           FROM tMeta GROUP BY piece),
     Inst AS (SELECT t.piece, COUNT(DISTINCT i.ID) AS NumInstruments,
                     GROUP_CONCAT(DISTINCT i.name) AS Instruments
              FROM tTrack t JOIN tInstrument i ON t.instrument = i.ID GROUP BY t.piece)
SELECT p.id, p.sourceFile, p.name, c.fullname,
       COALESCE(Trk.Tracks,0) AS Tracks, COALESCE(Nt.Notes,0) AS Notes,
       COALESCE(M.Polyphony,'missing') AS Polyphony,
       COALESCE(M.KeyPitch,'missing') AS KeyPitch, COALESCE(M.KeyMode,'missing') AS KeyMode,
       COALESCE(M.InferPitch,'missing') AS InferPitch, COALESCE(M.InferMode,'missing') AS InferMode,
       COALESCE(M.TimeNum,'missing') AS TimeNum, COALESCE(M.TimeDen,'missing') AS TimeDen,
       COALESCE(M.Tempo,'missing') AS Tempo, COALESCE(M.BWV,'missing') AS BWV,
       COALESCE(M.Occasion,'missing') AS Occasion,
       COALESCE(Inst.NumInstruments,0) AS NumInstruments,
       COALESCE(Inst.Instruments,'None') AS Instruments
FROM tPiece p
     LEFT JOIN tComposer c ON p.composer = c.id
     LEFT JOIN Trk ON Trk.piece = p.id
     LEFT JOIN Nt ON Nt.piece = p.id
     LEFT JOIN M ON M.piece = p.id
     LEFT JOIN Inst ON Inst.piece = p.id
"""

VWORK: str = """
CREATE VIEW vWork AS
SELECT p.ID, p.name,
       (SELECT value FROM tMeta WHERE piece=p.ID AND type='bwv' LIMIT 1) AS bwv,
       (SELECT value FROM tMeta WHERE piece=p.ID AND type='occasion' LIMIT 1) AS occasion,
       (SELECT value FROM tMeta WHERE piece=p.ID AND type='keypitch' LIMIT 1) AS keypitch,
       (SELECT value FROM tMeta WHERE piece=p.ID AND type='keymode' LIMIT 1) AS keymode,
       (SELECT COUNT(DISTINCT voice) FROM tNote n JOIN tTrack t ON n.track=t.ID WHERE t.piece=p.ID) AS voices,
       (p.name IS NOT NULL) AS in_scope
FROM tPiece p
"""
