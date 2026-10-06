## 2026-10-06 (20:37) — Plan fidelity S31: the replayed last third is a tonic-bound return; the shape-only cure refuted by the walk

Bob's "the last third replays the opening", re-measured against Bach with one matcher on both corpora:
- Whole-texture loops: NOT the fault (ours 0.9% of last-third bars, 3 of 54 pieces; Bach 6-9% of movements).
- The subject head at its opening pitch in the last third: ours 1.75 per piece (32 of 51 with >= 2), Bach 0.54 (3 of 50 with 2, none with 3).
- Tonic-bound: 96% of our last-third head statements are in the tonic, Bach's 60%.
- The return comes early: final tonic area begins at a median 0.71 of the piece (ours) vs 0.92 (Bach); pooled final-tonic share Bach 3-part fugues 0.074, 4-part 0.102, sinfonias 0.142; our woven genres take the inventions' 0.209 because the journey is placed by the device_grammar slice.

Tried: a separate genre key journey_stations (woven genres -> sinfonias' shares, 0.151). REFUTED at the targeted tests -- a structural wall: the inventions device walk seats its return-station blocks in the return area, and 3 bars cannot hold them; every woven seed 1 refused all eight subjects. Reverted after the one attempt; no compose run (the countersubject re-sweep holds the machine lock).

The cure is design: a woven device grammar, or a return station whose blocks the walk may place before the tonic arrival. Record: plan_fidelity_spec.md S31.
