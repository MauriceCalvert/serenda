## 2026-07-30 (12:27) — BWV 855 fugue analysed; device inventory audited against the engine

Analysed the BWV 855 fugue (canonical.db movement 500, 811 notes, 2 streams,
3/4, 42 bars) and audited the devices it uses against the device machinery.
Written up as docs/Tier6_Reference/bwv855_analysis.md.

WHAT WAS MEASURED (all off vNoteStrict, movement 500)
- 9 entries in 4 fifth-related pairs plus a final single; only 2 entries are
  altered (bars 11/13 raise the head third) and both identically. Bars 13 and
  30 are the SAME transposition, major then minor.
- 4 episodes, 2 models. Episode III = Episode I at T+5 with the voices
  EXCHANGED (bars 24/25/27 exact). Episode IV shares bars 35/36 with 15/16 as
  byte-literal repeats (S+0 B+0) -- not a transposition; it enters the same
  absolute fifths chain one link earlier and exits one earlier.
- Every episode starts on the dominant of the key just vacated and falls one
  circle link per bar, 4/4 times. Entry pairs contribute exactly +1 sharp every
  time; the episodes carry all the tonal argument (-1, -2, -2, +1, sum zero).
- The two bare-octave bars (19, 38) are the same move: up a major third from the
  chain terminus to the dominant of the target, in octaves, the scale landing on
  the target's leading tone.
- Texture: 0 empty sixteenth slots in 42 bars, exactly 1 cadence, no voice
  crossing anywhere. Climax C6 at bar 24 is in the COUNTERSUBJECT.

ENCODING DEFECTS FOUND
- Score bar = tNote.bar - 1 (empty leading bar in the source MIDI).
- A velocity-1 D4 at score bar 42 beat 3 sounds after the final chord and is
  harmonically foreign. Every real note is velocity 64. It is a MIDI artifact
  with no tNoteJunk row, so vNoteStrict serves it as a real note. Candidate for
  a velocity-floor junk rule in the canonical build.
- The tempo map runs to tick 60960, past the last note at 49536, including a
  104->15 bpm ritardando governing nothing.

DEVICE AUDIT (7 devices, status in the codebase)
- BUILT: countersubject dovetailing (countersubject_rhythm_life.py, wired into
  countersubject_scoring:186 and the DCP search) and the episode role-swap
  (D.trade / swap_period_bars).
- ABSENT AND HARD-BLOCKED: the bare-octave collapse. is_parallel_perfect_pair
  fires on similar motion into the same perfect class, so one octave bar is ~11
  parallel_perfect faults. Needs a new policy plus a device-scoped exemption --
  the pattern exists (R.picardy is phase-scoped, literal_repeat exempts a pedal).
- ABSENT BY DESIGN: episode recall. The shared _FIFTHS_CYCLE cursor exists so a
  device revisited in the same key renders differently. The literal_repeat law
  would NOT block Bach's version (it fires on 3+ CONSECUTIVE cells; his reuse is
  2 bars, 19 bars apart), so this is reversible.
- ABSENT: seam bleed (VM spans are integer bars), mode-shadow entry (no entry
  ledger). PARTIAL: endgame moves.

DESIGN NOTE
no_parallels, literal_repeat and the fifths-cursor anti-repeat exist to stop a
naive generator droning and copy-pasting. Two of them stand directly in the way
of the two most audible devices in this fugue. They are correct as FLOORS and
wrong as CEILINGS -- the fix is to scope them, not weaken them.

CAVEAT
Harmonic labels in the write-up are a hand reading of the on-beat skeleton; an
automatic triad-template reduction was attempted and discarded (the subject's
chromatic ladder poisons every pitch-class window). Everything else is measured.
All "forced by the material" claims rest on ONE fugue -- the two-part Inventions
are the nearest test set and are already in the corpus.

No code changed. Nothing committed.
