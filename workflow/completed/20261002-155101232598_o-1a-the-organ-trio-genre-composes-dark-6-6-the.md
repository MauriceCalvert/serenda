## 2026-10-02 (15:51) — O.1a: the organ trio genre composes dark (6/6); the weave seats only seatable episode cells

O.1a, dark: genre data/genres/organ_trio.yaml (the trio sonata's woven imitative Form on formation/consort organ_trio, lead `lines_lead` per O7). Seeds 1-6 C, mechanical: first run 5/6 -- seed 4 refused `no seat for S[4:9]@+0 in band (36, 62)`: weave_episode.sequence_models seated every half-bar cell pair and asserted on a cell wider than the pedal's compass at every octave. Fixed at source: a cell its part cannot seat at any octave is no model (`seatable`, the same test `seat_octave_for` asserts, so no composing piece can move); test tests/weave_episode_seat_test.py (rejects on a narrowed band). Then 6/6, 0 errors.

lines_lead as predicted: the pedal leads exactly ONE rotating entry in every seed. Ruler (diagnostic): manuals inverted 6-20%, crossings 1.8-10.0 / 10 bars (Bach 4.4), unison 1-8%, median gap 7-9.

Bob blind, seeds 4 and 2: NOT FIT 4/10 and 5/10. Shared #1, organ-specific: the PEDAL plays manual figuration -- continuous semiquavers, the subject in semiquavers at bar 3, a tenor-range line (seed 2 bar 7); Bach's pedal walks in quavers. Inherited woven-Form classes (lane C's): a cell ground to death (seed 4), a two-note rocking mechanism 30-37 (seed 2), the manuals huddling at the close (seed 2 bars 38-39). Earned: real three-way imitation, honest manual swaps, no manual collisions (seed 4). Next unit: the pedal idiom, measured on Bach's two_manual pedal first.

Gate: 834 weave/genre/consort targeted green, lawcheck clean.
