## 2026-09-14 (18:58) — Artefact labels: the engine's dissonance artefacts, named in the score

The operator cannot read music and cannot recognise a retardation by ear, so "the engine
produces artefacts" was an unfalsifiable claim. This makes it falsifiable: detect what the
engine ACTUALLY produced, name it under the note in the PDF, and print a sheet saying where.

WHAT LANDED.
  * `analysis/artefact/artefact_detect.py` -- the closed-geometry classifier. A non-chord tone
    is named by how it is ENTERED (step / leap / retained), how it is LEFT, and the DIRECTION
    of departure; the cross-product is exhaustive, so there is NO residual branch. That closure
    is the point: the corpus interpreter's residual is exactly what files ~2,000 real Bach
    retardations as `passing` at confidence 0.2, because it has no cell for them.
  * Chord membership is read from `HarmonicSlot.chord_pcs` and nowhere else. A trace line or an
    engraved annotation is prose ABOUT the slot and is never parsed back as data.
  * `Artefact` -- the FOURTH annotation shape. A `Span` is voice-anchored but bar-granular; a
    `Band` is onset-precise but voice-agnostic. An artefact is both at once, so a bar carrying
    three of them would print all three under its downbeat if it were a Span.
  * LilyPond sink `artefact_lyric_lines` (onset-precise, one Lyrics context per voice, riding
    nearest the staff). MusicXML sink emits per-bar `<direction>` words -- deliberately NOT a
    `<lyric>`, which is the sink that broke the MuseScore import and was retired 2026-07-10.
  * `<stem>.artefacts` sidecar: every artefact by kind, RAREST FIRST, with bar and beat. The
    sheet is the index into the PDF -- a label under a note only helps if it can be found.

PROOF THE MUSIC IS UNTOUCHED. Composed invention C/3001 on clean master (worktree
`ninth-baseline`, same base 50e00351) and on this branch: `.note` and `.mid` BYTE-IDENTICAL.
This is an overlay; it alters nothing and feeds nothing back.

RESULT on invention C/3001 (39 bars, 662 notes, 0 errors). All nine kinds occur:
retardation 1 (bar 15), suspension 1 (bar 29), anticipation 3, pedal 5, free 7,
appoggiatura 35, escape 41, neighbour 47, passing 72. Spot-verified bar 15 by hand against
the notes: voice 1 sounds E3 at 13.875, E3 again at 14.0 (retained), F#3 at 14.25 -- retained,
resolving UP by step, contiguous, and E is not in the slot's chord. A retardation.

VERIFIED. 9 new detector checks, each shipping the case it must REJECT (a chord tone is never
an artefact; a rest blocks the reading; a repeat onto a foreign tone is not an anticipation; a
long consonant note is not a pedal; and the suspension/retardation pair, which is the cell the
corpus classifier conflates). 83 targeted annotation + engraving tests green. PDF rendered and
read back: labels legible and time-aligned, `retardation` sitting at bar 15 in the lower voice.

BLAST RADIUS, stated plainly: every ANNOTATED compose now carries the artefact channel in the
PDF and the .mxl. Audio, .note, .mid and the checker are untouched. The channel is dense --
212 labels over 662 notes -- because passing and neighbour tones genuinely are that common; the
sheet exists so the rare ones are still findable. Narrowing the engraved set to chosen kinds is
a compose flag, deliberately NOT built yet: it needs threading through five hops and should
wait until the operator says the density bothers him.

EAR GATE OPEN: d:\downloads\serenda\artefacts (harpsichord) -- .pdf with the labels, .mxl for
MuseScore, .mid, and the .artefacts sheet.
