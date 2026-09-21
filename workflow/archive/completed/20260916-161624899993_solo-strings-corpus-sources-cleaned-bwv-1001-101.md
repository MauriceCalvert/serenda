## 2026-09-16 (16:16) — Solo strings: corpus sources cleaned, BWV 1001-1012 extracted to .note, cello source defects filed (#0461)

Operator direction 2026-09-16: compose partitas for solo violin like BWV 1001-1006 (cello 1007-1012 by
analogy). This session assessed what that needs and prepared the corpus; no engine code changed.

Corpus source folder (E:\Music\midi\Bach, outside git):
- Eight files named "for Solo Violin" were arrangements, measured per track (program, compass): 1001
  2.Fugue Allegro (four piano tracks, A0-D7), 1002 7.Tempo di bourree (oboe plus a string bass), 1003
  2.Fuga (one nylon-guitar track), and all five 1004 movements with French titles (piano or keyboard staves
  with a bass). At the operator's request they were moved to E:\Music\midi\Bach_removed_arrangements\
  with a README (not hard-deleted). Grossman's 1997 solo-violin sequences replace them. canonical.db still
  holds the eight until the next build; bach_gestures.yaml and shared_gestures.yaml cite two of them as
  provenance strings only.
- The operator added Grossman's zips (1001-1006, 31 files, 20 already the corpus's own sources byte for
  byte) and whole-suite cello files bwv1007.mid-bwv1012.mid. Those six load as ONE movement each: #0461.

Extraction (main checkout output\, gitignored): 73 .note files, one per movement, output\bwv1001 to
output\bwv1012; tooling and reports in output\solo_strings_extraction\. Rows are written by
corpus.tools.note_format and the canonical quantiser's own functions. Violin: the canonical single-movement
rule; the 20 files with a corpus copy reproduce its rows exactly. Cello: a verified boundary table, five
playback-error repairs (1007 Menuet I, 1008 Sarabande, 1010 Allemande/Courante, 1011 and 1012 Allemande)
and section-anchored bars (A A B B from exact repeat lags, each dance's pickup read off its bars); BWV 1007
matches the corpus's marker-segmented reading bar for bar (65/85/32/48/48/69). A free bar-line tracker
driven by note weight was built first and failed its check -- sarabande beat-2 chords and courante beat-2
basses outweigh the downbeat -- so the structure, not note weight, anchors the bars.

Analysis delivered in chat (files in output\bwv1007\): BWV 1007's suite plan (every dance binary I->V ||
V->minor region->I; B opens with A's head in the dominant; the halves rhyme their cadences; open-string
motto at every head and close) and a rule set for the cello Prelude, then compared on the same measures
with six keyboard/lute/violin preludes and all six cello preludes: an interior tonic arrival at 0.43-0.62 in
all six, a dominant pedal from 0.51-0.74 then a tonic close from ~0.9 in five of six, one figure class per
prelude, a metre-driven harmonic clock.
