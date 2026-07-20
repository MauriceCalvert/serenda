## 2026-07-19 (17:25) — device_schedule length is now a REQUEST (--bars), not a per-seed lottery

Follow-on from the 0163 audition (operator: "if i ask for ~30 bars, any seed must work; searching
seeds goes against the grain"). On branch s/fig163.

Diagnosis first: is resolve_total_bars an estimator or does it influence? It INFLUENCES -- its
return is authoritative: _tile distributes the free bars PROPORTIONALLY across the walked devices to
fill EXACTLY total_bars (span_bars only set proportions), and plan_spine spreads the key journey +
cadence arrival over it. So today length = the R-walk's span-sum (a per-seed lottery: 9..36 bars).

Fix (operator chose "honor --bars / brief target"): length is a REQUEST the seed fills.
- New brief field schedule_bars (stamped from the driver's --bars). When set, the device walk is
  LENGTH-TARGETED: walk._walk_to_length draws mined devices (seed varies WHICH, from the real
  transitions) until their spans + the cadence fill the target, then closes. resolve_total_bars
  honors the request exactly; _tile fits the devices into exactly that many bars.
- Seed varies CONTENT (which devices/cells), request fixes LENGTH. The mined transitions naturally
  pass through sequence.down/pedal/modulate, so a 30-bar walk TRAVELS + VARIES with no template.
- No --bars -> length stays EMERGENT from R (walk._walk_by_r, the old path). Backward compatible.

Confirmed vs prediction (sim then real): seeds 1000-1012 at --bars 30 ALL compose exactly 30 bars,
0 crashes; without --bars, seeds 1005/1007 still self-size to 9. e.g. seed 1007/C --bars 30: WALK
trade.sequence.down.trade.modulate.sequence.down.modulate.close; KEY C@1 G@15 D@24 C@28 (travels the
fifths and returns for the PAC); 30 bars, 537 notes, 0 error/0 warning.

Files: common/domain_brief.py (schedule_bars), driver.py (stamp), device_schedule/walk.py (targeted
walk + R-walk split for M008), composition_model/device_schedule_model.py (_plan_devices target +
resolve_total_bars honor), device_schedule/plan_tree.py (WALK trace shows target vs R). Docs: genre
YAML comment, compose --bars help, model seam comment. Tests: device_schedule_length_target_test.py
(5, falsifiable: any-seed 30 bars / target needs bars_of / no-request stays emergent). Regression:
36 device_schedule/seat tests green. lawcheck clean except the PRE-EXISTING device_schedule_model.py
M008 (150 stmts; my +3 minimal).

Audition (30-bar) delivered to d:\downloads\prelude_fortspinnung_C_1007\ (flac+mid+trace+pdf+note).
Bob: travels C->G->D->C, spins the seatable (2,-3,-3) cell through carrier-swaps + descending-fifths
+ two modulations, PAC home; 0 faults. Rough edge: two figure register jumps at section seams (20st
~b12, 19st ~b24) -- the DEFERRED class-3 seam-leap (finding 0175), now more visible over 30 bars.

NOT committed, NOT merged (ear-gated; awaiting operator audit + commit approval).
