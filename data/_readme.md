# Data

Start with the genre. It leads to a Form, an Idiom and the data their loaders read. The settings here govern what the engine can write and how the players perform it.

| What changes | Where to look |
| --- | --- |
| Form, Idiom and defaults | `genres/` holds the presets. `taxonomy/` holds the admitted points and the work plans for assemblies. |
| Devices and figures | `grammars/` holds the live grammars, including device schedules and bowed preludes. `figuration/` holds diminutions and bass figures. `exordia/` and `treatments/` describe entries and transformations. |
| Subjects | `counterpoint/subjects.yaml` feeds Composer's catalogue. `counterpoint/subjects/` holds committed frame manifests and pins. `counterpoint/imported/` holds imported and certified material. |
| Harmony and counterpoint | `harmony/` names functions, `cadences/` holds policies and templates, and `episode/` holds rhythm transforms and solver settings. `rules/` holds active configurations alongside reference tables. |
| Affect | `rhetoric/` holds affects, rhythmic shapes and tension curves. |
| Players | `formations/` declares parts and bodies. `instruments/` defines actuators, compasses and physical limits. `consorts/` binds the formation to instruments and the mix. `register/` and `seat_targets/` support register decisions. |
| Performance | `humanisation/` holds styles, instrument profiles and mix data. `tuning/` holds temperaments, calibration and playback settings. |
| Evidence | `mined/` holds slice exports and cross-slice tables. `selection/` fixes the populations. `anticopy/` stores landmarks for comparison with source pieces. |
| Repository checks | `lawcheck/` configures the checks for the repository's laws. |

The folder guides give the accepted keys and the owning loaders. Each mined slice records the population or command behind it. Some measurements are promoted into the grammar tree and some are read in place. Check the reader before rebuilding either.

Corpus-dependent rebuilding runs in the main checkout, where the databases live. Composition uses the committed data.
