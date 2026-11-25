# `data/canon/presets/` — canon rows (A003)

Each file is one **row** of the general canon model (`docs/Tier3_Design/canon_engine.md`
§10.2), not a module: a `canon:` block that `canon.canon_spec.spec_from_block` parses into
a `CanonSpec`. A genre selects one with `canon: {preset: <stem>}` (and may overlay
individual keys); `--canon-preset <stem>` overlays at the brief. Grammar: `docs/Tier1_Normative/grammar.md` §10.1.

A preset names a **derivation**, never a treatment: generators (composed subject lines or
given cantus firmi), image voices (each an affine `TransportMap` of a generator), free and
cantus voices, a time structure (open / periodic / spiral) and a key plan. Every named
canon type — at the unison … ninth, contrary motion, crab, augmentation, mensuration,
per tonos, double, enigma — is a row here; the engine branches on no type name (M009/M010).

Presets are added **as they are auditioned**, stage by stage (design §11):

| stem | what |
|---|---|
| `octave_below` | the shipped 2-voice octave canon (finding #0136) in v2 form — the same `CanonSpec` the genre's v1 block translates to (delay 4 bars) |
| `octave_accompanied` | that octave pair (at a 2-bar lag) **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon (R-5, §11.1): the bass harmonises the grid inferred from the pair, in the home key, alternating motivic subject statements with free running passagework (`canon.canon_bass`). The `canon_engine` genre's audition preset; operator-approved 2026-09-02. The octave-accompanied genre plans a tonal departure and return, with dominant and tonic windows at the arrivals. The opening head is sequenced at recurring continuation spans. The bass states short head fragments and favours running cells whose attacks complement the strict pair. A duration request sizes the body before subject rehearsal, with the final cadence reserved. Composer reports the bass solve separately. The solver checks each candidate at the active seam and certifies the complete pair at the end. It indexes the fixed upper voices and their chord coverage once for each harmonic slot. |
| `third_above` | a canon at the THIRD, the follower a third above the leader (Stage 3, §11.2): the interval makes the pair harmonic on its own — no accompanying voice. Tonal; a structural crossing, so a genre using it either takes a distinct-body consort (the retired third-canon genre used `violin_cello`) or declares the crossing planned with `crossing_exempt: true` and rides one keyboard (`third_accompanied`, #0354) |
| `contrary` | a canon in CONTRARY MOTION (Stage 3, §11.2): the follower a diatonic inversion (about the tonic) of the leader — the two lines draw opposite contours. Tonal; structural crossing (a distinct-body consort — the `canon_contrary` genre uses `violin_cello` — or a `crossing_exempt` preset on one keyboard, #0354) |
| `fifth_inverted` | a canon at the FIFTH BY INVERSION (Stage 3 gate example / Goldberg 15's type, §11.2): the follower a fifth away AND inverted — both transforms at once (level 4 + inversion). Tonal; structural crossing (the retired fifth-canon genre used `violin_cello`; `fifth_accompanied` takes the `crossing_exempt` keyboard route instead) |
| `contrary_accompanied` | A delayed strict inversion and an independent bass. The genre overlays a planned tonal departure and return, reserving an extra subject length for continuation in the contrasting key. The connective bass alternates motif statements with running cells that group eighth notes. The bass reads the inferred chord grid and checks both realised counterpoint pairs. The bass completes the required chord tones in each finished harmonic window. It checks metric perfects and false relations against both strict voices. Each bass overlap outside the chord is classified in the trace. A vertically dissonant outside tone needs a prepared or stepwise treatment, and the pre-cadential endpoint can move off its tonic preference to meet that constraint. The dux is planned as phrases (`phrasing:`, canon_engine.md §11.14): roughly six-bar phrases per key station, the whole subject restated on its own degree of each later key, each other phrase entering on a triad degree at its register target, a thinned cadence bar holding a tonic-triad arrival at each phrase end, and a register target by formal role. The draw also ranks subjects by Bach's canon-leader pace. |
| `third_accompanied` | the `third_above` pair **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon at the third (R-5, §11.6). `crossing_exempt: true`: a canon's images cross by construction (invertible), so declaring the PLANNED crossing lets the pair ride a SHARED KEYBOARD body — its retired genre scored it on `harpsichord3` (the Goldberg accompanied-canon texture, two hands / one keyboard), auditioned solely on harpsichord. Since #0354 the pair actually sits a THIRD apart on that keyboard (`canon_compass.seat_centres` seats by this preset's own map, not by an authored octave), which is what made the genre composable at all — and it is why the flag's checker half was owed -- paid by #0356, which carries the declaration to the checker as the image pairs exempted over the body. The free bass seeds an octave below the lower strict voice (`canon_bass._bass_anchor`) and the solver's spacing cost keeps it clear — no register cage (#0349 update b) |
| `fifth_accompanied` | the `fifth_inverted` pair **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon at the fifth by inversion (R-5, §11.6). Same shape as `third_accompanied`: `crossing_exempt: true`, previously scored on `harpsichord3` in its retired genre |

Every preset a live genre uses now declares `harmonic_grid: inferred` and `inferred_unit: beat`
(canon_breathing_solution.md Stage B): the harmony is READ OFF the strict pair per beat rather than
declared as a ground the pair contradicts, and that one grid serves the free bass, the checker and
the close. `octave_below` keeps `harmonic_grid: ground`: it is the reference form of the shipped v1
lock's translation (R-1, the measurement baseline) and no genre reads it.

**Every preset must DECLARE `solver: {max_fast_run: N}`** — it has no default, and omission
refuses at parse (L031: a default may not select a disabling value). `0` means no breathing cap and
is legal, but it must be written and meant: `octave_below` declares 0 because the v1 lock's dense
16th surface is its character (R-1), while every live preset declares 4. `octave_accompanied` was
the one that omitted the key, and that silence disabled three guards at once — the draw's
dense-subject filter, the candidate breathing filter and the vocabulary's run cap — so its solve
exhausted the node budget on all forty draws and looked from outside like a hang. The operator ruled
it onto 4 with its siblings (2026-09-05); it now composes in 8 s, and its subject changed with the
cap, so it is ear-gated.

Fill defaults, refuse loudly: an unknown key, a real canon at an unattested interval, a
structural crossing on a shared body, a section split outside an open body, a `solver:` block
omitting a required key — each is a load refusal naming the fix (`canon_spec_refuse`,
`canon_spec_time`, L021).
