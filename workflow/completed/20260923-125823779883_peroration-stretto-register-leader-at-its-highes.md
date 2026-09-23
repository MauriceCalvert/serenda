## 2026-09-23 (12:58) — Peroration stretto register: leader at its highest entry level, follower a double octave away (ruling a)

Ruling (a)'s register fix (charter 5.1 item 15), s/peroration-register: a peroration stretto takes a pinned seat -- the leader aims at the highest level its voice has entered at, the follower a double octave away; the planning band still outranks both (planner/peroration_seat.py, threaded _append_peroration_entry -> _build_entry -> _search_anchor_grid -> _fit_and_assign).

Corpus (tools/probe_peroration_register.py, exact population): 8 of 8 invention cross-voice octave piles stand two octaves apart or wider (partner: BWV 802's single-octave pair); both return piles' leaders stand at their voice's highest entry level (BWV 773, 775). Bach's final entries do not climb above the opening (9 of 15 at it), so the lift never exceeds an already-sounded level.

Confirming compose (5 duetti + invention C/1000 + sinfonia C/1000): seats as predicted (G/1 G5/G3, Am E5/E3, G/1000 D5/D3; C, Dm, invention, sinfonia byte-identical); 0 errors. Missed in the prediction: the link BEFORE the peroration also moves (its band/tail read the entry it hands on to).

Blind Bob on the endings: G/1 FIT, the peroration "a last word ... heard as the peak"; Am NOT FIT elsewhere, its stretto credited as two independent voices; G/1000 NOT FIT where the band blocked the lift ("the opening again"). Residue for the operator: the 1/8 self stretto of a one-bar subject is an echo at any spacing; the band blocks the lift in 3 of 5 cells.
