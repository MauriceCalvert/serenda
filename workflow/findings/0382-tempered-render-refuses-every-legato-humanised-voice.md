---
id: 382
slug: tempered-render-refuses-every-legato-humanised-voice
severity: high
disposition: open
scope: publisher.temperament, humanisation
rules: [L021]
blocked_by: []
---

## Problem

Since `732eb5f2` (2026-09-15, #0366) every render plays Werckmeister III as a per-note pitch bend,
and `publisher.temperament.temper_track` refuses a channel where a note starts while another still
sounds and the two need different bends ("One pitch wheel serves the whole channel"). The
humanisation lengthens a melody voice's gate by `melody_legato` (`baroque` 1.32, `cantabile` 1.28;
`src/humanisation/articulation.py:38`), so a voice humanised with a legato profile overlaps ITSELF:
consecutive notes of one voice, on that voice's own channel. The harpsichord profile does not.

Measured 2026-09-15 on composes at C, seed 1000 (overlapping onsets per voice channel in the
`.human.mid`, then `tools/reaper_render.py --no-render`, which runs the temperament step):

| piece | humanise profile | overlaps per voice | render |
|---|---|---|---|
| `prelude` | harpsichord | 0, 0 | tempers |
| `invention` | harpsichord | 0, 0 | tempers |
| `canon_third` | violin | 0, 41 | refuses (tick 241, channel 1), forced to harpsichord |
| `sinfonia`, `--subject prize_C_1010_13` | flute_concert | 94, 30, 82 | refuses (tick 2752, channel 0), forced to harpsichord AND through its own `sinfonia_trio` |

So the sinfonia and the string-consort canon cannot be rendered to FLAC at all, through their own
consort or under the harpsichord audition condition; `compose --render` and `--publish` reach the same
assert. Every genre humanised with a legato profile is exposed.

## Repro

```
python tools/compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --out <dir>
python tools/reaper_render.py --mid <dir>/sinfonia_C_1000.human.mid --consort harpsichord --allow-flat-dynamics --no-render --out <dir>/x.flac
```

`AssertionError` at `src/publisher/temperament.py:100`.

## Why its own session

The assert is right -- one pitch wheel cannot tune two sounding pitches -- and it names the complete
answer, per-note channels (`performance_render_model.md` S9.3; MPE, :219). The routes are design
choices with ear consequences: allocate a channel per sounding note at render time so legato
survives in tune, or let a legato overlap end where two bends differ. Either reaches every consort's
render. It surfaced in the 2026-09-15 survey close-out, where it blocked the FLAC A/B of the weaver
anchors (delivered as `.mid` instead).
