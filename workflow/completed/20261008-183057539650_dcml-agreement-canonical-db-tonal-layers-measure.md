## 2026-10-08 (18:30) — DCML agreement: canonical.db tonal layers measured against expert labels

Built `tools/corpus/dcml_agreement.cmd` (branch s/dcml-validate): a read-only measurement of canonical.db's
derived tHarmony / tKeyArea / tCadence against the DCML corpora's expert labels (external, CC BY-NC-SA 4.0, passed
by --dcml, never committed). First check of the tonal layers against a human reading.

Alignment is per score measure, walked in played order (dcml_align): bar numbers and a single global shift both
failed on measured cases -- MIDI that plays some repeats, pickups laid out differently on a repeat (BWV 806 Courante I),
two dances in one file (812/814 Menuet I and II), humanised onsets (812 Sarabande, 1/96 wn), and a repeat the MIDI
plays that the score does not mark (809 Courante). All 89 suites movements and all 68 solo movements align.

bach_en_fr_suites (BWV 806-817): 62 measured, 27 WITHHELD (no metre in our MIDI -> no tonal layer at all).
  chords: 68% of label time covered by a span; of covered, root 65%, root+triad 61%, root+quality 42%, bass 63%;
          root by confidence band 0.5-0.75 49%, 0.75-1 66%, =1 74%.
  keys:   same 54%, fifth-related 28%, relative 7%, parallel 4%, other 7%.
  cadences: PAC 137/284 found (48%), HC 9/105, IAC 6/117, EC 0/12; 136 of our 290 have no DCML cadence near.
          No systematic offset: found cadences sit at distance 0 (133 PAC), misses are >= 3 bars away.
bach_solo (BWV 1001-1013): 66 measured, 2 withheld; coverage 47%, root 61% of covered, key same 52%;
  PAC 28/119 (and DCML's 1001-1008 carry no cadence labels at all).

Readings, not yet acted on: key areas lean to the dominant (28% fifth-related) -- tonicisations read as
modulations or area boundaries late; HC/IAC detection is near zero; confidence does track root accuracy
(49 -> 74%), so it is a usable signal.
