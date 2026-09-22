## 2026-09-22 (18:41) — #0404: the owed second-voice measurement, and a fourth mechanism ear-refused

#0404's owed measurement is taken, and it kills the obvious fix.

INSTRUMENT: tools/probe_lower_chordtone.py (new). Three rates per voice against the harmony in
force -- POOLED, AT ONSET, ROOT AT ONSET -- plus whether the note was STRUCK at the change or held
across it. Bach is tHarmony over the preludes slice's 35 TWO-ACTUATOR movements (the same 35/61
split beat_verticals.yaml records, which is the instrument's agreement check); ours is
plan.harmonic_grid. data/mined/ was read first and carries no per-note chord-tone rate for the
lower voice. The probe imports nothing from the build, so its numbers survived the revert.

THE GRAIN WAS THE CONFOUND AND IT IS CONTROLLED. tHarmony names a chord every 0.301 whole notes;
our grid names one about every bar. Bach is therefore read twice, the second time coarsened to one
chord per bar (0.825) by the repository's own bar-root convention. Our six seeds sit at 0.419,
between them.

BACH, 2026-09-22. Lower voice pooled 0.850 (native) / 0.654 (bar grain); at onset 0.954 / 0.923;
ROOT at onset 0.389 / 0.447; STRUCK at the change 0.908 / 0.956. His LOWER voice is the BETTER of
the two on every rate at both grains.

OURS, six prelude seeds read (C/1, C/2, C/3, Bb/4, G/5, Eb/6). Peer pooled 0.529, at onset 0.749,
ROOT 0.467, struck 167/167. Figure (the control) pooled 0.567, at onset 0.886.

THE PROPOSED FIX IS REFUTED. Pooled, the peer is 0.038 BELOW the figure while Bach's lower is
0.017-0.032 ABOVE his upper: the ~0.2 gap under Bach is COMMON-MODE across both our voices, a
property of the surface, not of the second voice. A chord-membership term in
_ranked_peer_positions' non-pinned keys targets exactly that rate.

WHERE THE PEER REALLY IS AT FAULT: at the chord's own onset, and nowhere else. 167 of 167 struck,
so it is a ranking fault a sort key can reach, and it localises to ONE branch with no chord term at
all -- a BASS-LED span's whole-bar downbeat, which root_pin cannot reach because it pins voice 1
for the whole piece. 23/48 (0.479) there against 102/119 (0.857) where the pin reaches the peer;
Bach's own number for that population is 0.98, already in spun_peer_change's docstring.

THE FOURTH MECHANISM: BUILT, GATE-CLEAN, EAR-REFUSED. Routing that onset through the existing
change_rank moved peer.free to 0.854 and the peer to 0.856, left errors at 0 and warnings and note
counts identical seed by seed, and changed only the voice carrying the peer on a bass-led bar.
Blind Bob on prelude C/2 refused, naming the bar the change moved: "the upper simultaneously spikes
21 semitones to its highest note so far ... it reads as a lurch". The cause was in the prediction
before the build -- change_rank ranks `chord` ABOVE `tier` and `in_window`, so a chord tone an
octave away beats one in the register the plan asked for. REVERTED; only the probe is added.

Also settled with Bach's own number: "the bass must state the root at the chord change" is refuted
for the third time -- he states it 0.389/0.447 and our pinned peer already states it 0.639.

Carried, not filed: tests/prelude_cell_pool_test.py's vocabulary check fails at master on a corpus
stamp (motion_preludes_cells.yaml at 2026-08-03 against a 2026-09-21 staged vocabulary). This
branch changes no file it reads.
