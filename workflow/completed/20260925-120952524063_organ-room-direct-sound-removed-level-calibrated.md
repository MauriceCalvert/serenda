## 2026-09-25 (12:09) — Organ room: direct sound removed, level calibrated to the chamber bus

Operator: publish/006_Prelude_B_Minor_Organ "the render is mushy, too much reverb".

Root (measured, one organ 16th rendered with the room, without it, and through the chamber bus, all at send 0.25, unnormalised): the Lady Chapel IR (position A) holds 66% of its energy in a 4.5 ms direct pulse, so the organ bus replayed every note 42 ms late at +1.6 dB OVER the note, with a tail at -6.7 dB. Total return +2.4 dB above the dry, where the chamber bus returns -10 dB. The 2026-08-23 bus was never level-checked, and its documented 150 Hz high-pass / 45 ms pre-delay never existed (its bytes are the chamber bus's 180 Hz / 30 ms).

Fix: publisher.wet_ir + tools/derive_wet_ir.py write lady_chapel_stalbans_a_w_wet.wav (direct pulse zeroed to 3.7 ms after the peak, every reflection kept at its sample, -7.4 dB so its late tail per unit send matches the chamber bus); reverb_bus_organ.rpp repointed at it. Predicted then confirmed: wet -10.0 dB (chamber -10.0), tail -14.5 dB (chamber -14.1), strongest copy of the note now the floor reflection at -13.6 dB. Docs: reverb_setup.md 2.2/3.5/4.2/7 (wet-only IR rule, calibration, the bus's real settings, stale off-by-default and single-global-room text), ir/_readme, ATTRIBUTION (CC BY changes), stale Renaissance-Organ comments.

Also: organ.yaml certificate re-certified. The committed one hashed an LF organ.rpp (written by repoint_file on 09-21), so no Windows checkout ever matched it; the re-run reproduces the main checkout's uncommitted edit byte for byte.

Renders (audio only, outside Bob): d:/downloads/serenda/organ_reverb_fix/, the prelude on the Pipe Organ and, at his request, on the Renaissance Organ, both through the fixed room.
