## 2026-08-23 (14:50) — Invention key-journey calibrated to mined per-mode dwell

Replaced the invention's hardcoded development key-journey (data/genres/invention.yaml:
development_journey_major [V, vi, ii], development_journey_minor [III, v, iv]) with a
corpus-mined, dwell-weighted draw. Ear-gated; NOT byte-identical.

WHY: measured against the 15 Two-Part Inventions the hardcoded lists were miscalibrated --
minor's iv appeared in 1 of 15 movements while the natural bVII was OMITTED and the relative
major III was a seed-lottery; major missed IV and iii.

MINE: tools/mine_invention_journey.py (reuses journey_mine's pure core: key_area_itinerary over
tKeyArea, per home mode) -> data/mined/inventions/invention_journey.yaml. Bars-weighted dwell per
home-relative key area, split by home mode. VALIDATED on one movement first: BWV 775 (D minor)
reproduces its tier-2 digest itinerary byte-for-byte (incl. the II=E major the resolver can't
express). Mined non-tonic dwell: major V74 vi36 ii21 iii17 IV13; minor v49 VII31 III22 iv3.

DRAW: planner.invention_journey.draw_route -- enumerate every guard-passing dev route of length
3 and 2, weight by PRODUCT of tokens' dwell (weighted-sampling-without-replacement over the
admissible set), seed-pick. KEEPS journey_mode_balance's 0.44 opposite-mode guard (the sole
admissibility test) and no-fallback (L030 throw if none). Length out of scope: a _LONG_ROUTE_PROB
prior holds the retired ~25-33% full-route rate so product weighting doesn't collapse to 2 areas.
draw_mode_balanced_route (invention-only, now superseded) removed; its guard kept + reused.

WIRING: composition_model.imitative.journey_labels now calls draw_route(invention_dwell()) instead
of reading merged[development_journey_{mode}]. Only ImitativeModel uses this method (canon
overrides). invention.yaml fields retired with a comment. Salt unchanged (SEED_FORM_JOURNEY_SALT).

VERIFY (sweep invention --home-key {Am,Cm,C,G} --seed 1000..1005):
- Distribution tracks corpus: minor v40% III30% VII24% iv5%; major V34% vi22% IV18% ii15% iii7%.
  III/VII restored (were dropped/omitted), iv rare; major gets IV/iii. In pieces: retired minor
  went to iv (Cm->Fm, Am->Dm); calibrated goes to III/VII (Cm->Eb/Bb, Am->C/G).
- Opposite-mode bar fraction: minor mean 0.238/max 0.30, major mean 0.193/max 0.30 (corpus mean
  0.255; cap 0.44). Never breached.
- E010: G_1000 error-clean. Checker-safe: NO new fault kind; raw fault stream net-lower (6611 vs
  6813 over 24); +13 gated errors all pre-existing chord_not_stated thin-harmony (#0314), shifted
  by visiting new areas -- out of scope (prompt decouples the thin-2-part task).
- Bob (blind): changed journeys "directed, not arbitrary ... goes somewhere and comes home" (Cm),
  "a coherent tonal argument, not a wander" (G). Faults he named = verbatim episode bars, two-pitch
  peer, compound-sixth shadow, final-bar unison collapse = OPEN §8 defects (#5-#8) / #0314, in
  layers the journey does not touch.

TESTS: tests/journey_mode_balance_test.py rewritten for draw_route (12 pass): never strands home
mode over 200 seeds x both modes; throws on all-opposite alphabet (no-fallback); III+VII present
across seeds (not a coin-flip); deterministic per seed. lawcheck green; M008 direct: invention_journey
65 stmts, all functions <=30. validate.py OK.

DOCS: harmonic_grammar_campaign.md 5.27 (measurement log); invention.yaml comment; module docstrings.

Awaiting operator ear-audition + commit approval. Not committed. NOTE: the changed minor journeys
carry the pre-existing thin-2-part errors, so a fully error-clean CHANGED piece awaits the
thin-2-part task (out of scope, sequence independently).
