# tests/fixtures/passage/

The EXPECTATIONS of the passage-engine test harness (`tests/solo_line_frame_fixtures.py`;
`docs/Tier3_Design/cello_prelude_passage.md` §7.10): one `<slice>.yaml` per roster genre whose `line_engine:` is
`passage`, named for the slice that genre names in `plan_models:`.

- **Found through the roster, never by a name in code** (M010). `passage_genres()` reads every passage-engine genre
  (`genre_fixture.engine_genres`) and pairs it with the file of its slice. A genre without a file, a file no genre's
  slice names, and two genres on one slice each refuse at import.
- **Exact.** Every number, key, pitch, seed, combination and text a harness test asserts or builds a fixture from
  lives here: the census counts, the pins and coordinates, the registered pieces' paths and bars, the summits, the
  committed rules as the loader types them -- the values of the records every slice must state (`dominant`, `other`,
  `spacing`, `departure_bass`, `pedal_holds`) among them, so a wrong value is caught by name. An edit here changes what the engine is held to; it is never a tolerance.
  The frame's vocabulary (the Q11 section roles, numerals, figures, timings) and its laws stay in the tests.
- **Held to its shape** (`expected_from`): every table and probe stated, nothing else; each placement row, probe and
  declared must-reject stating exactly its keys.
- **`combinations`** must EQUAL, in order, the combinations the harness derives from the slice's loaded pools
  (mode x metre x timing[mode] x head x the mode's middle options, G11): a pool change fails until its combinations
  are measured and stated here.
- **`census_laws`** lists the surface census's C3 copy laws the genre declares (`fresh_entry`, `close`, `pedal_holds`;
  `cello_prelude_passage.md` §12): each is asserted on every realisation of the genre's census, and the kind
  `census_laws` of `must_reject` names the placement their must-rejects run on. The cello declares all three, the
  violin none.
- **`must_reject`** declares the engine's must-rejects built from this genre's own values (`MUST_REJECT` names the
  kinds and their keys). Each runs under every genre declaring it; every kind must be declared by at least one genre,
  so adding a genre never costs the engine a fixture.

Spelling: a pitch is `midi_name`'s sharp spelling (C4 = 60); lists of pitches, numerals and a bar's notes are
space-separated; a combination is `<mode> <metre> <timing> <head>`, then the drawn middle's roles joined by `+`
where it keeps any (`M3+M4`); a placement `<gate key> <combination>`; a bar is
1-based; a per-metre table (the head pool, the surface's figures, heads and summit run, and each gate key's summit)
is keyed `<beats>/<unit>`.

| File | Genre's slice | Provenance |
|---|---|---|
| `violin_prelude.yaml` | `violin_prelude` | V1's measured numbers (`violin_prelude.md` §11.4, §11.5, §11.11, §11.12), moved verbatim from the tests at the cello rewrite's commit 2; at commit 5 its head pool and surface restated per metre (`3/4`), every number unchanged, and its must-rejects joined by the one-piece record, G2's two 16-slot bass-clock cycles and the fall the clock admits (`cello_prelude_passage.md` §5.4, §7.10); at commit 6 its summits keyed by metre and its mandatory records' values stated, every number unchanged; at the cello's C3 first commit, `pedal_holds` (V1's `once` on every pedal), every number unchanged; at its third, `census_laws: []` |
| `cello_prelude.yaml` | `cello_prelude` | C1's measured numbers (`cello_prelude_passage.md` §7.12, §7.13, §7.5): the gate census (18 placements of nine draws in F minor, F-sharp minor, E and E-flat, the four registered among them), the registered pieces' root paths and every bar their placement fixes, the summits as emitted; written at commit 6, the flip, from the design prototype's census and restated by the build's own run; its must-rejects the 4/4 ones only the cello reaches (a PEDAL, a head); at C2's first commit joined by `lands`, the fixture that proves a section's `lands` load-bearing (M1 of E major 3/4 early 1, `cello_prelude_passage.md` §11); at C2's fourth, RESTATED to C2's measured numbers (§11.2): the middle axis in every combination (18 draws, 36 gate placements), M1 two bars, M3 and M4, the registered pieces' C2 draws, paths and fixed bars (identical over content streams 1..200, never a compose stream); at C2's fifth (S5a), the registered pieces' M1, M3 and M4 first bars restated to their measured V⁶₅ surfaces, the bar sets unchanged; at C3's first commit, `pedal_holds` stated (V1's `once` on every pedal, every number unchanged); at C3's third, RESTATED to C3's measured numbers (§12.2): `pedal_holds` the cello's (`never_on_root`, `never`, `never`), every gate placement's walks and realisations (28,656 over the gate), the registered pieces' paths (statement 22/22/25/21, approach 9/9/7/7, arrival 3/3/2/2 in F minor, F-sharp minor, E, E-flat) and their arrival's first bar (the fresh entry), the `lands` fixture's walks (588 of 1,708), and `census_laws` with its must-reject placement |
