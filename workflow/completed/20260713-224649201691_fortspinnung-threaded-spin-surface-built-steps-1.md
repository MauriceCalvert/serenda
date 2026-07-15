## 2026-07-13 (22:46) — Fortspinnung threaded-spin surface built (steps 1-8)

Implemented the §4 THREADED SPIN surface for the fortspinnung circle-of-fifths Form
(docs/Tier3_Design/fortspinnung_circle_of_fifths.md), build-order steps 1–8.

WHAT LANDED (all on s/fortspinnung-circle):
1. Theory re-home (closes finding 0162): harmonic-minor scale/degree/chord/step_below +
   local_degree → theory/harmony_scale; chord_tone_ladder/nearest_index/seat_on_pc →
   new theory/chord_ladder. The doomed tower's scale.py + figure.py ladder/seat are now
   thin re-export shims (single definition, tower behaviour-preserved). Live edge
   figuration_inner_fill repointed to theory. Tests: theory_chord_ladder_test.
2. spin_model_from_subject_pair (figuration/melody_core/head_from_subject): the WHEEL's
   variable-length fort-zone GestureCell (joining interval + fort zone; degenerate zone
   → km+fort concat; sanity reach cap 12). Tests in head_from_subject_test.
3. Register controller figuration/spun_thread_seat.refold_anchor (pure) + the SEAT-SAFETY
   PROOF (spun_thread_seat_test) — keeps the ladder window in compass for the worst case;
   passes before any render (build-order requirement).
4. spun_thread renderer: spun_thread_figure (uniform-semiquaver currency, threaded
   step_below across the barline, band refold, per-cycle rotation de-correlation) +
   figuration_spun_thread orchestrator (MIDI→Note degree bridge, range guard as net).
   Registered in the family dispatch + VALID_FIGURE_FAMILIES. FigurationSpec.spin_model added.
5. Active descending-fifths bass spun_thread_bass: wheel roots on strong beats, walk-side,
   contrary-biased, CONSTRUCTIVE D013 veto (figure's motion INTO the beat + imperfect seam
   verticals — agrees with the checker's find_pair_parallels by construction). RED D013
   fixtures in spun_thread_bass_test.
6. Form wiring: HEAD=spun_gesture (kopfmotiv cell), two WHEEL spans=spun_thread (fort spin
   model), carrier-swapped + inverted on the second span. fortspinnung_form_test updated.
7. De-correlation (per-cycle rotation + seam inversion) + literal-repeat gate — 0 literal
   repeats across the sweep.
8. Ear gate: Am seed 1000, 32 bars, humanised (harpsichord/baroque), rendered to .flac
   (Werckmeister III / A4=415, VCSL Flemish Full, reverb-on). Delivered .mid + .human.mid
   + .flac to D:/Downloads.

RESULT: fault-clean. 60-seed minor sweep → 54 CLEAN, 0 FAULTED, 0 crashes, 6 HEAD-cap
rejects (finding 0164, a pre-existing spun_gesture-HEAD limit). Am/1000: 504 notes, 0
errors/0 warnings, all pitches 35–89 (in the harpsichord compass). lawcheck clean on all
touched files (fixed a pre-existing M008 on arpeggio_inner_fill, surfaced by the 0162 repoint).

KEY DESIGN RECONCILIATION: the design assumed the WHEEL seat reserves the model's reach (like
spun_gesture, cap 5). Real subject fort zones reach ~7, so a cap-5 wheel would reject most
seeds. The chosen ladder-clamp renderer is compass-safe for ANY reach (proven), so the spin
model cap became a generous sanity bound (12) and the HEAD kept the tight 5. Documented at source.

BOB (perceptual, structural proxy — NOT the ear oracle): the harmony genuinely SPINS the
circle of fifths (the bass roots trace I-IV-vii-iii-vi-ii-V descending), the currency is a
real running semiquaver surface, and the line threads across barlines with per-bar
de-correlation (no dead loops). Faults: (a) with this seed's WIDE fort model (reach 7) the
figure roves the chord across ~2 octaves with big bounces (e.g. a 12th within a bar) — reads
as a broad broken-chord arpeggiation rather than a TIGHT spin; (b) the bass-led WHEEL-B carrier
swap opens a ~4-octave gap between the low running figure and a high, near-static repeated root
line — a hollow two-line texture. Structure is right; surface polish is the open question the
ear must settle.

CHAZ (architectural): both faults are consequences of admitted design points, not bugs.
(a) the contour→ladder reach-scaled move + reflection lets a wide model sprawl; a leap-size
clamp or a narrower-model preference would tighten it. (b) the carrier-swap register roles
(fig_target LOW, walk_target HIGH+lift) plus a bass generator seated in a high voice yield the
gap + the static high root line; a closer register pairing, or a genuinely melodic (not bass)
complement line for the bass-led span, would fill it. Both are post-audition tuning levers,
outside the fault-clean/seat-safe contract this build guarantees (design §10).

STATUS: awaiting operator audition of D:/Downloads/fortspinnung_form_Am_1000.flac. No commit
without approval (ruling 2026-07-03).
