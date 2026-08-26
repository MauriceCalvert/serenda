## 2026-08-25 (17:43) — Prelude per-piece governing currency (#0330 Stage 2 Lever 1)

Landed #0330 Stage 2 Lever 1: a device-schedule prelude now draws its governing
currency per seed, so seeds inhabit different rhythmic worlds instead of all
being perpetual sixteenths ("cut from the same cloth").

- Corpus-grounded is_prelude_suitable (dropped the exemplar-tuned short-fraction
  bias; density>=3, coverage>=0.15, held<3/4, finest>=1/16). Pool rebuilt
  corpus-wide to 81 cells (16th=37, 8th=30).
- Per-piece currency drawn from the FEASIBLE set (currencies with a seatable cell
  for the piece) at Bach's ~24% eighth rate -- the metre pattern, no fallback
  (operator: "fallback is illegal"). Decided at the seat stage in a new module
  device_schedule_currency; every span's cell re-derived onto the seated head,
  which also fixed a latent climax/liquidation-loss bug.
- metre_exclude holds the wider pool's compound/half metres for Stage 3.

Realized 8th-world rate 12% (bounded by 8th-cell seatability). Operator ear:
16th fine, 8th barely passable, leave it. A minority of seeds hit the open #0329
register-trajectory / #0314 chord-statement class (exposed by the richer pool) --
deferred and filed as #0331. Integrated to master + maurice @ 15121ad8; 94
targeted tests green.
