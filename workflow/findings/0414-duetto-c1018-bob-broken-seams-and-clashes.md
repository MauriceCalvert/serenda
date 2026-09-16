---
id: 414
slug: duetto-c1018-bob-broken-seams-and-clashes
severity: medium
disposition: open
scope: episode.render_certified_exchange, episode.render_certified_arpeggio, episode.solver_pair, driver_pipeline._render_episodes
rules: [L004, R015, D012]
blocked_by: []
---

# Bob finds duetto C/1018 broken at two exchange seams and two clash-dense bars

Filed 2026-09-16 from the #0377 Step 4 Bob -> Chaz checkpoint. #0377 (c) made duetto C/1018
composable (`prize_C_22_56`: 46 bars, 806 notes, **0 errors**, 4 warnings). An isolated Bob read
(only `workflow/bob.md` and the `.note`, under a neutral name) called it **BROKEN**. None of the four
passages he names comes from the #0377 rule, which acts at one rep (bar 32 beats 3-4, F4 F4 F4 then
E4). Bob lists that rep under "marking time, not broken", in the same class as the
carrier-realised kadenz reps at bars 8 and 20.

## Bob's broken passages (his words, condensed)

1. **Bar 26 beat 1.5 to bar 27 beat 1:** 9 of 16 semiquaver slots are dissonant. F natural and F
   sharp sit in one figure, and D natural then D sharp in the bass. A held E4 over D#3 never
   resolves.
2. **Bar 28 beats 1.5-3.5:** a passing F#3 in the bass is held a whole crotchet across beat 2, a
   minor ninth against G5. Then a C4-against-B2 ninth, which the bass doubles before it resolves.
3. **Bar 33 beat 4 to bar 34 beat 1:** the upper voice drops two octaves onto a repeated bare fourth
   (F5/C4, then F3/C3) and merges into the bass register.
4. **Bar 9 beat 4.5 to bar 10 beat 1 (medium confidence):** an unresolved ninth (D5 over C3), then
   both voices leap (down 17 and up 7 semitones) onto a downbeat second.

He also flags parallel octaves at beats 1.25-1.5 of bars 9, 18, 27, 30 and 36, all entry downbeats.
The checker reports those as `parallel_perfect` warnings.

## Chaz: attribution (trace-first)

- **Pre-existing, identical on master.** Master (`d90cf185`) refused this piece at bar 32 rep 3.
  Its `.trace` matches the fixed compose line for line through line 199: the plan, every stamp, and
  every rep's realising path up to that rep. Passages 1, 2 and 4 lie inside that prefix:
  - 1: episode 25-26. Rep 2 is the plain certified arpeggio; rep 3 is transform
    `diminish_aggressive` (joint pair solve), over the harmony `Am v -> V/v -> Em i`.
  - 2: episode 28-29, rep 0, plain certified arpeggio.
  - 4: the bar 9 inversion stamp into episode 10-11 rep 0, certified exchange.
- **Unmasked, not caused.** Passage 3 is the bar 33 `mirror_stretto` stamp into episode 34-35 rep 0,
  certified exchange. A certified exchange never reaches the solve, and the episode's seams come from
  the bar 33 stamp, which renders before every episode (`_render_episodes`). Master never rendered
  it.
- **Two mechanism classes, neither root-caused here:**
  - (a) Exchange seams (passages 3 and 4): the certified exchange seats its register afresh at the
    episode's first rep, and nothing bounds the leap from the stamp's last note. Since the physical
    `max_leap` excision (`c87fa7b3`) seam leaps are bounded nowhere, which was flagged then as
    needing an ear check. These are two instances.
  - (b) Weak-beat dissonance density (passages 1 and 2): off an authentic cadence, R015,
    `masked_resolution` and held dissonances are soft costs or warnings (D012). The certified
    arpeggio's seat gate and the joint solve's `_pair_dissonance_cost` both admit a surface where
    most semiquavers clash and a passing note is held across a beat.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1018 --out output\f0414 --no-annotate --no-pdf --mechanical
```

## Not measured

- Whether (a) and (b) recur across the duetto pool or are specific to this subject.
- Why no checker rule reports passage 3's bare-fourth two-octave drop.
