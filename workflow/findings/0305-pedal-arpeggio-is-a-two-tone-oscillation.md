---
id: 0305
slug: pedal-arpeggio-is-a-two-tone-oscillation
severity: high
disposition: open
scope: src/register/chord_ladder_pos.py, src/realizer/realize_broken_chord.py, src/realizer/realize_span.py
rules: [L025]
blocked_by: []
---

# `F.arpeggio` over a HELD PEDAL is a two-tone oscillation, not an arpeggio — and it literal-repeats by construction

## Repro

```bash
python tools/compose.py --genre prelude_arch --home-key C --seed 1000 --out output/prelude_arch
```

Bars 29–31 are the GATHER (a held **V** pedal, G in the bass, chord G–B–D). Bars 32–33 are the
PEDAL (a held **I**, C in the bass, chord C–E–G). The figure voice over them, from the `.note`:

```
bar 29  B4 D5 B5 D6 B4 D5 B5 D6
bar 30  D6 B5 D5 B4 D6 B5 D5 B4 D6 B5 D5 B4 D6 B5 D5 B4
bar 31  B5 D6 B4 D5 B5 D6 B4 D5 B5 D6 B4 D5 B5 D6 D5 B4
bar 32  E4 G4 E5 G5 E4 G4 E5 G5
bar 33  E5 G5 E4 G4 E5 G5 E4 G4 E5 G5 E4 G4 E5 G5 G4 E4
```

**Two pitch classes each.** G never sounds in the figure over the G pedal; C never sounds over
the C pedal. The checker reports it as what it looks like from outside:

```
bar 30: [error] literal_repeat (soprano) -- voice 0 loops a 4-event cell 7x across bars 30-31
bar 33: [error] literal_repeat (soprano) -- voice 0 loops a 4-event cell 3x across bars 33-33
```

`literal_repeat` is a HARD fault. It is a symptom here, not the defect.

## Root cause — arithmetic, not tuning

`register/chord_ladder_pos._ladder_rungs` excludes the chord ROOT from the figure's ladder. That
is **D4, operator-ruled**, and its own docstring gives the reason:

> The root is EXCLUDED because the bass states it — measured at 83.3% of spans, against 1.7%
> before the bass-root fix.

On a **triad** that leaves exactly two rungs (the 3rd and the 5th), so
`rungs_per_octave(slot) == 2`. `realize_broken_chord` then sets

```python
span_rungs = _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=ctx.slot)   # 2 * 2 == 4
step = (ctx.notes_before + k) % span_rungs
```

so the whole bar's figure is a **four-pitch cycle** — {3rd, 5th, 3rd+8ve, 5th+8ve} — and
`notes_before` only rotates the phase within it.

Over a *walking* span this is fine and is what the design intends: the slot changes every bar, so
those four pitches are four different pitches every bar, and the root is genuinely restated
underneath. **Over a held pedal both halves fail at once.** The slot is constant for the whole
span, so the four pitches never change; and the bass states the root **once and then holds it**,
so there is no restatement — the figure is the only moving voice, and it is the one voice the
root has been removed from. D4's justifying premise is precisely the thing a pedal span breaks.

It follows arithmetically, not statistically: **any triad pedal span of two or more bars
literal-repeats.** A seventh-chord pedal fares better (3 rungs, `span_rungs == 6`) but still omits
its root.

## Scope — this is NOT `prelude_arch`'s

The path is shared VM code: `realize_span` routes every `figure_family == "pedal"` span to
`F.arpeggio`, so `device_schedule`'s `D.pedal` hits it identically. It has stayed invisible
because `D.pedal` is a rare, short draw — at seed 1000 the shipped `prelude` genre's walk draws no
pedal device at all (`output/prelude_baseline/prelude_C_1000.trace` has no `L2v realizer VM gather`
line). `prelude_arch` is the first Form whose **closing two phases are both pedals**, which is why
it surfaced here.

Filed rather than fixed, per `way_of_working.md` § *When you find an issue*: it needs its own
analysis, it revisits an **operator ruling** (D4), and any repair changes the realised notes of an
ear-approved shipped genre, so it wants an ear gate that is not this session's.

## What a fix must address, that a local tweak would not

- **Do not simply re-admit the root.** `assert_gaps` refuses a root-bearing ladder for a stated
  reason: root/3rd/7th tiles to a SECOND at the octave seam, so the run stops re-detecting as
  `F.arpeggio` and the mine's keep-gates stop meaning what they say (#0294 S4.2 chose between
  skipping the seam rung and dropping the root; D4 dropped the root). Re-admitting it project-wide
  reopens that.
- **The pedal is the case D4 did not measure.** The 83.3% figure is over spans whose bass walks.
  The honest question is whether a HELD-bass slot should take a different ladder, not whether D4
  was wrong.
- **Widening the cycle is not enough on its own.** Even with three rungs the pitch set is static
  across a static chord; what a real 846 pedal does is move the *inner* voice and the register,
  not just the rung count. `FigurationSpec.held_inner` already exists for the "sustain the
  figure's lowest chord tone so it rings under the arpeggiated upper" idea and is currently
  written by nothing.
- **`_ARPEGGIO_SPAN_OCTAVES = 2` is a second, independent contributor** and must not be tuned as
  a workaround: it is the extent the cascade climbs, and the literal repeat comes from the pitch
  SET being closed, not from the octave span.

## Consequence while open

`prelude_arch` composes, and every structural claim it was restored for holds (the phase bank,
the descending-fifths spin, one terminal cadence). Its two closing phases carry the `F.arpeggio`
recipe as designed, but what they SOUND is a two-note oscillation, so the piece is **not fit to
audition** on the pedal phases. See `docs/Tier3_Design/vm_migration.md` § 5.6b.
