## 2026-08-23 (06:40) — overnight #0314: modulating episodes arpeggiate (sweep 14->4)

Landed the modulating-episode arpeggio, closing the core of #0314 (the deep root open
for 17 finding-updates: an Am->C descending episode fell to the joint/figure net, which
dropped chord thirds and clashed).

Two commits on s/0318-voice-crossing (NOT ff'd):
  * @3befe803 -- enable `_arpeggio_mode` for modulating episodes + `_fit_octave`
    (octave-place each candidate in its carrying voice's compass; MODULATING-ONLY so
    static seeds are byte-identical; keyed by role-position ranges[0]/[1]). Sweep 14->5.
  * @056cd353 -- consistent carrier: a modulating episode is one line not a hand-trade,
    so the leader arpeggiates it throughout (no per-bar swap). Cleared the bar-24 pinch.
    Sweep 5->4.

Repro: invention --home-key C --seed N --bars 30 --tempo 80 --subject prize_Cm_45_45.
Sweep now 1000 0, 1001 1, 1002 1, 1003 0, 1004 2 = 4 (from 14). Static 1000/1003
byte-identical. Tests (render_repetition_arpeggio_mode_test new, falsifiable both sides;
episode arpeggio suite 38) + lawcheck + validate green; module 62/80.

Bob (blind, 4 reads) tracked it: head-blur gone, bars 22-23 "one continuous sparkling
idea", bar-24 role-swap + octave-vault gone, "clean, coherent, idiomatic". Contour taste
fork for the operator (both Bob-idiomatic): the consistent carrier reads as a rising
semiquaver sweep where the per-bar version was a descending arc -- one line away.

RESIDUAL 4, all Bob-inaudible-or-vocabulary (the operator boundary): 2 free-tail
dropped-thirds (1004 24.3, 1002 30.3 -- the episode's directed tail on the figure path;
Bob hears a clean descending run; a deep free-tail subsystem OR a checker-scoping call),
1 masked (1004 24.5 -- family-3, the tiering ruling; generator veto proven L030-rejecting),
1 retrieved-final (1001 -- no clean replacement in the brief). Finding 0314 (16, 17).
