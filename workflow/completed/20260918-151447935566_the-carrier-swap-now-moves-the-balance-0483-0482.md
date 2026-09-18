## 2026-09-18 (15:14) — The carrier swap now moves the balance: #0483 + #0482 built, seat A/B delivered

Operator 2026-09-18, on the three-way seat A/B: "toccata_G_4_lh -3db is right but when the lh takes
the lead mid-piece it stays ducked". First half RULED: keyboard_bass_seat_db stays -3.0. Second
half was two defects under the one I had just fixed.

DIAGNOSIS. The toccata's trace has bars 11-14 bass-led inside D.trade (carrier-swap). The mix
resolver never saw it: it builds every lead span from FormalPlan.entries, and the device-schedule
model publishes entries=[] (device_schedule_model.py:310, :382), so the timeline was one span,
voice 0, bars 1-21. The carrier WAS recorded -- _swap_roles computes a per-bar soprano/bass
schedule that _trade_specs stamps on each FigurationSpec as lead_role -- on the list the resolver
does not read. (FigurationSpec.lead_voice, the field that looks like the hook, is pinned to 0 on
every device-schedule span and means the figuring upper voice.) Filed #0483. And even a correct
timeline was inaudible: #0482, the ride reaching no velocity-path render at all.

BUILT (worktree s/duck-data, uncommitted, on top of the duck-depth work).

- #0483: `mix/mix_resolve_carrier.py` (new) turns figuration spans into the same
  (lo, hi, leader) timeline the entry reader produces -- soprano = the layout's top seat, bass =
  its REGISTER bass, via common.voice_layout, never a hard-coded index. Gaps (the appended close,
  an anacrusis) hold the carrier beside them, so it is total and gapless. resolve_mix_plan takes
  `figurations` and reads them only when entries is empty; driver_outputs passes plan.figurations.
  6 tests incl. two must-rejects.
- #0482: the CC7 ride is emitted whatever the target, including none. A target-less render takes
  DEFAULT_CC_RESOLUTION_PER_WHOLE, hoisted from target_loader to common/constants_piece (two
  readers now). The emitter moved to exordium_ccrender as `_append_ride`: _build_channel_track was
  ALREADY at 31 statements on HEAD (--new-only passed it, pre-existing) and I had touched it, so
  it is now under the M008 cap rather than left over it. Verified behaviour-preserving: a
  re-compose after the refactor is byte-identical to the delivered variant.

CONFIRMED ONCE, as predicted. toccata_prelude G/4, 21 bars, 297 notes, 0 errors, both variants.
Seat kept: voice 0 CC7 127 -> 64 (-6 dB) over bars 11-14, voice 1 flat 127 (its -3 is VOLPAN).
Seat retired: the hands swap, 127 <-> 90. The .rpp now carries TWO <VOLENV> blocks (it carried
none before), crossing at 29.63 s and 41.48 s = bars 11 and 15 at tempo 81.

DELIVERED `d:\downloads\serenda\carrier_handoff`, flac + .human.mid each (he asked for the mid):
- toccata_G_4_A_seat_retired: leading hand at unity, following hand 3 dB under, either hand.
- toccata_G_4_B_seat_kept: left hand always -3; when it leads the right drops to -6.
Bars 11-14 are the only difference. His pick sets keyboard_bass_seat_db.

OUTSTANDING (must be empty at the commit gate): flip #0482 and #0483 to implemented with a
## Resolution once he picks the seat; docs already updated (render_mix.md 4.1 and 5.2).
