## 2026-09-28 (21:06) — Minor duetto: VII withheld in 2-voice minor episodes; root under episode home chords; duetto tempo follows the affect

Operator 2026-09-28: the duetto Am/2468 (and its Em Klage recompose) "moves into a major key at
bar 12, too happy". Rulings: (a) the minor dominant, (b) the bass under home chords, (c) the tempo.

Diagnosis (measured): bars 10-12 of the E-minor area sounded D major (Krumhansl 0.88 vs Em 0.63).
The episode chord walk is mode-blind; with ii-dim withheld in two voices, VII was the tonic's only
step neighbour, drawn off i 41% of the time as a dominant (i-VII-i, V-VII-V), the natural 7th
cancelling the leading tone (bar 12, D#5 -> D5). The arpeggiating bass opened every tonic chord on
its 3rd/5th (0 of 6 rooted), so i read as III. The genre pinned tempo 100, sovereign over the affect.
Corpus (hand-read, 7 minor inventions, 153 bars of minor area): VII 13 times, to i 0 times; 11 are
V(7)/III into III (8 in descending-fifths chains, 3 modulating cadences), 2 over a falling bass.

(a) First built as "VII only as the step into III"; refused on the measurement -- the walk took
VII->III (a V-I into the relative major) three times in five bars, key-finder read bars 12-14 as G
then D major, walk major-triad share rose 47% -> 52%. Operator chose: withhold VII in two-voice
minor episode walks (progression_planner._minor_subtonic), as ii-dim already is. Share 47% -> 38%.
VII stays where Bach's is: D.sequence panels and the seam pivot into III.
(b) Literal "root on the arrival downbeat" refused on the corpus (Bach 12%; reversed 2026-08-22).
Operator chose: in episodes, every home chord (function T on the local tonic) on a strong beat
stands on its root in the register bass. Planner stamps RootPinRule(bass, ROOT_PIN_WINDOW_TONIC)
on every episode (root_pin.stamp_episode_root_pins, formal_planner); the one executor resolve
window_root_pin answers it; the carrier rotates a pinned slot onto its root (arpeggio_anchor.
slot_shift via episode.render_root_pin), outranking the #0414 joint anchor.
(c) duetto.yaml tempo pin removed: Freude 93, Klage 38 (derive_tempo_bpm, as the invention).

Confirming composes (before = master, after = branch; seed 2468, subject prize_Am_35_34):
  Am Freude: 0 errors (22 -> 20 warnings), 93 bpm; Em Klage: 0 errors (12 -> 14), 38 bpm;
  invention Dm/1001 cross-check: 0 errors, the free-walk VIIs gone.
  VII left in minor areas only at 10.5 (entry window: the inverted subject's own 7-2-4) and 17.5
  (D.sequence, into VI). Key-finder bars 10-16 (Am piece): Em in 5 of 6 windows (was D, D, Bm ...).
  Episode home chords rooted: Am 12/15 (was 6/16), Em 12/15 (was 8/16); the rest are certified-
  exchange / other-path reps the pin does not reach (bars 24, 42, and 14 or 5.5).
  Notes moved: Am 23.9%, Em 21.0% (listener-named fault, E011 bar does not apply).
Known residue, told to the operator: bars 12-13 still lean G major (0.83 vs Em 0.78) -- the walk
alternates i and III (a third move); the walk is mode-blind, and the canonical cure is a mined,
mode-aware root table (offered as a finding, not chosen). Bob/Chaz read cancelled by the operator;
he ruled "commit it now".

Tests: new episode_minor_subtonic_test + episode_root_pin_test (each with its must-reject fixture),
spun_peer_test updated for the resolver's metre; targeted suites green.
