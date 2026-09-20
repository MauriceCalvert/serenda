## 2026-09-20 (16:37) — 0481 landed: the range errors were the CLOSE, not an episode -- 122 to 1

Findings drain, unattended. #0481 implemented; #0504 filed for the residue.

THE DIAGNOSIS WAS WRONG, AND THAT IS THE RESULT. #0481 read "an episode's figuration sounds above
the voice's compass", 122 range errors in 16 of 200 pieces. Root-causing its own worked case
(invention G/1002) put every one of that piece's 12 errors in bars 37-38 -- the APPENDED FINAL
CADENCE, whose 23 v0 notes the trace attributes to `L3 Cadence bar 38`, with the register plan
TACET across both bars because the close sits past the body. The "stream of G6/F#6 figuration" is
the retrieved Bach final's own soprano.

THE ROOT. A retrieved final is Bach's pitches, so it is never respelled -- transposed by a
pitch-class delta and shifted by WHOLE OCTAVES, which is what keeps his spacing intact.
`_octave_shift` chose that shift musically and then applied three SINGLE-ENDED safeties (raise the
bass off its floor, raise the soprano off the top floor per #0316, lower the soprano under its
ceiling while the bass stays up). Where two disagree the loop exits with the gesture still out of
compass. G/1002 exactly: soprano needed 12k in [-50,-2], bass needed 12k in [-9,39], intersection
EMPTY -- no whole-octave placement exists, although the gesture (53 semitones) is narrower than the
compass (60). The ceiling safety was blocked because dropping 12 put the bass under the keyboard.
The renderer had no move; the DRAW was the only place an alternative still existed.

THE FIX. `src/cadence/final_seat.py`, the one authority for where a gesture may sit: the whole-octave
shifts putting every line inside its voice's compass, read as ONE SHARED shift for the two-voice
frame (it moves as one body, so it can be stuck where each line alone would fit) and independently
per voice for an N-voice draw. The DRAW filters on it (`FinalCadenceRequest.compasses`, the per-BODY
range the checker gates on) and walks past an unseatable final -- certify what you deploy, L030. The
RENDERER keeps its musical choice and clamps into the legal set; an already-legal shift is returned
unchanged, which is why a clean close does not move. `voice_layout.body_compasses` pairs ordering
with compass in one place.

MEASURED BEFORE CODING (the thing that made the design safe): of the fit two-voice finals, 1 of 31
is unseatable in G major, 0 in C/Am/Dm; NO three-voice final is unseatable in any. So the filter
cannot empty a pool. `close_coverage_guarantee_test` now carries the seat as a dimension and holds
it over the whole roster x every affect x both modes x every offered metre x 4 seeds.

CONFIRMED, predicted first. G/1002: 12 errors -> 0, same 38 bars, same 5 warnings, close seated at
v0 66-69 / v1 38-64 inside 29-89. Then a 160-piece sweep (invention, duetto, sinfonia, canon x
C/G/Am/Dm x seeds 1000-1009 -- the finding's own set less the 1-bar/2-bar split #0468 now draws
per seed):

                        before (finding)   after
  range errors                 122           1
  pieces carrying one       16 of 200    1 of 160
  sinfonia bass errors          14           0
  fully error-clean             --     144 of 160

The sinfonia's 14 bass errors were the SAME class -- the N-voice per-voice seat -- not episode
figuration. Remaining errors in the sweep are other classes (14 unwarranted_chromatic, one each of
unprepared_dissonance, masked_resolution, literal_repeat), untouched by this.

THE RESIDUE IS REAL AND IS NOW #0504. One note: invention C/1009 bar 36, an F#6 a semitone over the
F6 ceiling in a `plain certified arpeggio`, also 5 semitones above the frame's planned apex 85.
That IS the class #0481 described, at 1/122 of the rate. Filed separately -- different subsystem,
different root -- rather than buried in a finding whose diagnosis has been corrected. Its sketch
notes that `episode_planner_octaves._assign_octaves` calls `nearest_register_octave` WITHOUT the
`compass` argument that exists for #0438's pedal, as the first place to look; NOT traced.

WHAT THIS UNBLOCKS. #0481 was the blocker on the SG audition (15 otherwise-clean pieces lost to one
defect). 144 of 160 are now error-clean and the class is gone from duetto, sinfonia and canon
entirely.

TESTS. `tests/final_seat_test.py`, 13 cases. Must-reject fixtures: a line wider than its compass; a
line NARROWER than its compass whose window falls between two octaves; two lines each seatable with
no shared shift; a mismatched compass count; clamping with no legal seat. Plus an end-to-end
guarantee over 9 keys x 5 variants x both voice counts through the real renderer, and a check that
at least one real final IS unseatable and is never drawn -- so the guarantee cannot pass vacuously.

Gates: lawcheck --new-only clean, validate 469, 217 targeted tests green, every touched module
under the M008 cap (measured directly).
