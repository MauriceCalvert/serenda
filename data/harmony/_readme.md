# Harmony

`functions.yaml` gives each diatonic root degree its harmonic function. The planner reads the table when naming the chords in the harmonic grid.

The keys are degrees 1 through 7. The function labels describe a degree's place in the key. The planned chord and its local key carry the sounding detail. A harmonic function is one part of the plan, alongside the chord's quality, voicing and metric placement.

`src/planner/harmonic_planner_functions.py` loads the table once per process. `harmonic_planner_resolve` reads it when resolving slots.
