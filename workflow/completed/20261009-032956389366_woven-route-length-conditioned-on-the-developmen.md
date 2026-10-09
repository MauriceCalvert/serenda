## 2026-10-09 (03:29) — Woven route length conditioned on the development seating it (driver_route)

The woven development's route length is a condition of its draw (driver_route); entry_spacing stays held behind a weave BLOCKER priced as a warning.

Cause: with the inventions' re-mined station shares, every woven refusal was a drawn THREE-key development route (9 of 24 refuse; 0 of 40 two-key routes). The walk needs 6-7 bars in one key, never shrunk. A drawn three-key route no subject plans is now drawn again one key shorter: the best-ranked route of the same prior the development seats. compose restarts with development_keys: 2 pinned, so the .brief records it. A pinned or two-key route is refused as before (form_refusal). Code:
- driver_route.py (new);
- driver_weave.plannable / form_refusal (first_plannable kept for the census tools);
- driver.compose;
- development_keys accepts 2;
- imitative.journey_labels takes (keys,) and excludes the dominant only for one key;
- spun_plans.drawn_prefix(extra=);
- tests/woven_real_plans applies the same condition.

On the stamped table (landed): 64 of 64 woven plans plan (seeds 1-16 of fugue4, organ trio, sinfonia, trio sonata). The two master refuses, fugue4 A 12 and sinfonia A 12, compose checker-clean on two-key routes; Bob read both. Every seated route is byte-identical: invention C/1000, sinfonia Dm/1001, fugue4 C/1, trio Gm/1002, organ trio F/6.

With the re-mined table (NOT landed): 64 of 64 plan too, but organ trio F/6, rescued onto a two-key route, carries a Bob BLOCKER at bar 32. The two manuals strike unprepared minor seconds together (A4/B4, B4/C5) and both leave by leap: a dominant_prep episode's line a step above the peroration statement's tail. The checker reports it, as WARNINGS (unprepared_dissonance, masked_resolution), and a warning is a cost the weave may pay, never a veto (2026-10-07) -- so the weave paid it. The table stays held behind that (data/mined/_readme.md). Bob passed the other three formerly refused pieces, and the four re-mined set pieces.

Tests: driver_route_test (new; rejects redrawing a two-key or pinned route); driver_weave_test fixture; toccata_omissions accepts 2. 141 pass in the woven set; lawcheck is clean.

Bob (blind) passed fugue4 A/12 and sinfonia A/12, no BLOCKER. FLAWs: fugue4's last two bars park tenor and bass on A3, with no root-position close; the sinfonia never breathes (bars 3-22).
