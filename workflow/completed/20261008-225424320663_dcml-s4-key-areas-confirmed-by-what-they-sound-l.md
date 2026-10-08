## 2026-10-08 (22:54) — DCML S4: key areas confirmed by what they sound, local-mode cadences, load order by root rank

dcml_programme.md S4 built: key areas confirmed by what they sound; local-mode cadences; load order by root rank.

Main checkout first (step 1): the legacy scarlatti.db (nothing held it) deleted with its sidecars;
scarlatti.db built under the scarlatti profile from the 69 DCML sonatas, certify GREEN. canonical.db
rebuilt from scratch (DCML root, S1-S3), certify GREEN; the previous DB kept as
corpus\canonical.db.prev-20261008. Against it: every one of the 1,975 old movements keeps its id, 89
DCML movements appended and preferred for BWV 806-817 and 1013, 34 movements change metre or key (S2/S3).

The instrument: dcml_agreement --keys inferred re-reads key areas through the build's own detector
(interpret_keyarea_detect.inferred_key_areas), K names read scarlatti.db, and keys report agreement on
the EXPERTS' home and away stretches. The split is the gate: "home key throughout" scores 71.9% on the
suites, above every detector setting, so a rule that suppresses modulation climbs the total.

Built (interpret 3.2.0): a window area is kept only if the pitch classes its key adds over the key in
force (minor with raised 6/7) carry >= 3% of its duration -- or, adding none (relative major), the old
key's own fall below 3%; a non-opening area under 2 bars folds into its predecessor; interior cadences
classify in their area's mode. Keys, same as the experts, home/away: suites 52.4/66.6 -> 59.4/71.4 (dev),
solo works 49.3/60.7 -> 59.1/64.1, Scarlatti 62.6/59.3 -> 73.1/68.4 (held out). Chords unchanged;
cadences up slightly everywhere, our unmatched suites 174 -> 158. A 3-bar floor and theta 5% refused.

Refused at a wall: widening the arrest arm for HC/IAC. The bass at the experts' cadences is no longer than
any strong-beat bass note (both populations median 2x the movement median, 1.0-1.3x the previous four);
the best duration rule for HC reaches 12% precision. An HC is a phrase fact; we have no phrase layer.

Found and fixed (load 2.4.0): sources loaded in sort order of their absolute paths, so a DCML root spelled
D: loaded before the E: roster and one spelled d: after it -- the rehearsal and main builds minted
different ids for 1,902 movements. Roots now load by rank (committed, played, DCML), main's order.
M008: the confirmation lives in its own module, interpret_keyarea_detect.py.
