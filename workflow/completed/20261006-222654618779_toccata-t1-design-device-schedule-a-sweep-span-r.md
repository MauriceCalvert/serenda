## 2026-10-06 (22:26) — toccata T1 design: device_schedule, a sweep span realizer, held-support contract, chord technique

T1 design written (toccata.md S6c) and taken through two critique rounds (one critic, build + music).
Engine reads: the violin/cello passage engine is string-structural (open-string tonic anchor, one grain,
bowed figures only, no hand-over pitch) -- not usable; device_schedule carries T1 with the VM as the one figure
engine. Round 1 FATALs: D.solo cannot sweep (cell tiling re-seated per chord root); one hand cannot hold the
31-44 st compass (36 st per hand; 3 of 5 lines exceed it). Round 2 FATAL: a per-bar, voiceless _REALIZERS
primitive cannot carry the sweep -- it becomes its own span realizer (sibling of the pedal bar loop: new
policy, figure family, vm_figure_bars branch, two-runner span texture with the tacet companion). MAJORs folded:
a held-support contract + texture preset and the full genre key list; per-piece span-length draw; landing and
harmony one decision, needing a forward look-ahead from the span-render loop; doubling not drawn (hand span 10);
no chord member above the runner; per-span harmony hold for the sweep (body_max_root_run is per genre); 4/4
only (3/2 has no half-bar clock and no figures); hand changes only at run boundaries, sourced from the
instrument's ranges, not a split literal. Operator kept T1 = line into Adagio after naming BWV 916 his
favourite (concerto stays T4). Size: T1c (the sweep span) is the large stage.
