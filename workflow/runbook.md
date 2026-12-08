# Operational Runbook — compose / render / engrave / publish / audition

In PowerShell, run `.\tools.cmd` to browse or search for a task. The [launcher guide](../tools/launcher/_readme.md) lists direct commands and explains how to add actions.

For a first launch, run `.\setup.cmd` from the checkout in PowerShell. Use `.\launch_composer.cmd` to reopen Composer after setup. The commands below are for the shell paths through composition, engraving, rendering and publication. Check a tool's `--help` for its accepted options.

All paths use forward slashes (they work in both PowerShell and the Bash tool as
Python arguments). Run compose/render from your **external worktree**
(`serenda-wt/<topic>`), never the main checkout.

## 0. Preflight (do this once per shell, before ANY compose)

**Cap the BLAS thread pool FIRST.** Uncapped, every process's OpenBLAS sizes a
thread pool to the core count, so a compose worker pool OOMs on this machine: it
emits *garbage pieces* (register overflow, fault floods, spurious hard failures) —
silently, so a bad repro looks like a code bug — or every seed dies (2026-10-01:
90 of 90 at `--workers 32`, "OpenBLAS error: Memory allocation still failed").

The caps have ONE home, `tools/blas_caps.py`, and the tools apply it themselves:
`compose.py`'s seed pool caps its workers before it starts them, and the sweep,
DCP and probe tools cap at import, before the engine loads — each by `setdefault`,
so a value set in this shell wins. Set them in the shell anyway: it is what caps
the work compose runs in its OWN process (`--publish`, a suite / partita assembly)
and any ad-hoc python.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

PowerShell equivalent:

```powershell
$env:OPENBLAS_NUM_THREADS=1; $env:OMP_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
```

**Heavy jobs take the MACHINE LOCK.** Two 32-worker jobs at once exhaust this
machine's commit (32 GB, no pagefile; 2026-09-30: 23 composes lost to MemoryError),
so every heavy job queues on one lock shared by all sessions and worktrees
(`tools/machine_lock.py`, an OS lock in the repo's common git dir that dies with its
holder). `tools/q1.py compose` and a `tools/compose.py` batch of more than one
worker take it themselves (a single-worker compose does not, and a compose a Q1
runs is inside the Q1's lock); a waiter prints whom it waits for. Wrap any other
pool -- a plan-mirror sweep, a census, an ad hoc script -- and look before starting:

```powershell
.venv\Scripts\python.exe tools\machine_lock.py status
.venv\Scripts\python.exe tools\machine_lock.py run --label "plan-mirror sweep" -- .venv\Scripts\python.exe <script> <args ...>
```

**Stopping a compose stops its WORKER too.** `tools/compose.py` composes each seed in a pool worker (a
`python.exe ... --multiprocessing-fork` child whose command line names `parent_pid=<the compose's pid>`, not the
checkout), so killing the compose -- or a `timeout`, or a shell loop around it -- leaves the worker composing on
(2026-10-07: ten such orphans ran for up to an hour beside a re-sweep). Kill the children whose `parent_pid` is the
process you stopped, and nothing else (another session's pool has its own parent).

New auditions go to the operator's ear. Use the Bob-sheet procedure for requested blind review. Composer writes its runs under `output\composer\`, and the separate **Publish** action writes to `publish\`.

**Seed convention for auditions:** one piece, a fresh seed **starting at 1000**
per new piece; **keep the same seed while iterating** on that piece so before/after
is apples-to-apples.

---

## 0a. Rebuild the canonical corpus (Bach)

From the **main checkout** — the corpus DBs are gitignored and main-checkout only (a
worktree may rehearse a build into its OWN `corpus\` folder; it never writes main's DB).
Certify is the mandatory final gate and runs on every invocation.

```bash
tools\corpus\build_canonical.cmd E:\Music\midi\Bach
```

**A third root: the DCML scores** (dcml_programme.md S1, 2026-10-08). The build's optional
second argument (default `d:\downloads\serenda\sources\dcml\canonical`) is the folder of
expert-annotated scores transcribed to MIDI; selection prefers them over every played file of
the same movement (BWV 806-817, 1013). It lies OUTSIDE the repository (CC BY-NC-SA 4.0) and is
written, deterministically, from the DCML corpora before the first build on a machine:

```bash
.venv\Scripts\python.exe tools\corpus\dcml_to_midi.py --dcml d:\downloads\DCML --out d:\downloads\serenda\sources\dcml
```

**The Scarlatti corpus** (dcml_programme.md S7, 2026-10-08): `corpus\scarlatti.db`, the canonical
schema built by the same chain under the `scarlatti` profile from the 69 DCML sonatas (the same
converter writes its root, `...\dcml\scarlatti`). Same rules: main checkout, certify last.

```bash
tools\corpus\build_scarlatti.cmd
```

Its catalogue, `docs\Tier6_Reference\scarlatti_catalogue.yaml`, is GENERATED from DCML's metadata
(`tools\corpus\dcml_catalogue.py --dcml d:\downloads\DCML --corpus scarlatti_sonatas --catalog K
--out docs\Tier6_Reference\scarlatti_catalogue.yaml`); regenerate it, never edit it.

**Two source roots** (violin_prelude.md §5.4, operator ruling 2026-09-23). The argument is the
PLAYED roster; the second root is the checkout's own **`corpus\sources\bach\`**, which is
COMMITTED (tracked in git, in every checkout) and is the source of truth for BWV 1001-1012 —
repaired to the NBA, one actuator per movement, written-out repeats folded; its `_readme.md`
says how it is written. `source_exclusions.yaml` retires the 74 played copies of those works
(`superseded_by_committed`), and certify invariant 19 holds the corpus to the committed
`_manifest.yaml`. A committed file is stored in `tFile.path` as
`<repo>/corpus/sources/bach/<name>` and resolved against the RUNNING checkout, so a DB built in
a worktree is CURRENT in the main checkout as long as the committed bytes agree; the build and
certify refuse a `--committed` folder that is not the running checkout's own.

That is the whole thing, and it is **smart and idempotent** (operator ruling 2026-08-04):
run it any time. It reads the DB's own `tDerivation` stamps and redoes only the stale
suffix of the chain — nothing when the corpus is current, interpret alone (~13 min) after
a Tier-2 code change, decorate + interpret after a decoration change, and a from-scratch
rebuild (deleting the file itself) only when Tier 1 is stale or the file is not a
canonical corpus. A `-journal`/`-wal` sidecar refuses outright: another session is
mid-write, or a crashed writer left a corpse — you adjudicate, the driver never guesses.
The stamps record CODE versions; since #0473 the build also records what that code READ, so
an INPUT change now plans REBUILD and names the input that moved — a source added, removed,
renamed or changed in place (in either root), an edit to `bach_catalogue.yaml`, an edit to
any rule YAML under `src/corpus/tools/canonical/`, or an edit to the committed
`corpus\sources\bach\_manifest.yaml`. You no longer delete the DB by hand for those: the
driver's REBUILD branch does it. Certify gates the same fact as invariant 17. **A corpus
built before the input fingerprint existed cannot say what it read, so the first run after
that landed plans REBUILD once, by design.** If you do need to force one anyway (PowerShell):

```powershell
Remove-Item corpus\canonical.db, corpus\canonical.db-wal, corpus\canonical.db-shm -ErrorAction SilentlyContinue
```

The two steps it runs, if you need them separately (paths relative to the checkout):

```bash
.venv\Scripts\python.exe tools\corpus\canonical_build.py --sources E:\Music\midi\Bach --committed corpus\sources\bach --db corpus\canonical.db
```

```bash
.venv\Scripts\python.exe tools\corpus\canonical_certify_cli.py --db corpus\canonical.db --sources E:\Music\midi\Bach --committed corpus\sources\bach --exclusions src\corpus\tools\canonical\source_exclusions.yaml --catalogue docs\Tier6_Reference\bach_catalogue.yaml
```

`canonical_build.py` runs the merged load pass (parse → identify → segment → elide →
write, E17), then quantise, quality, select and the views, in one invocation. There is
no separate load/identify/segment step any more: a note cannot be stored until its file
has been identified and segmented, because `tFile.work` is NOT NULL.

**HAZARD — never `copy` a live corpus DB (#0200).** A plain file copy of a `.db` with a
stale `-wal` sidecar produces a target that opens, certifies green, and holds the **wrong**
corpus (the copy misses the uncommitted WAL pages). To duplicate a corpus DB, clone through
SQLite's backup API (`sqlite3.Connection.backup`), or checkpoint and delete the `-wal`/`-shm`
sidecars before copying. Related: `rawDuration` in the legacy DBs is a MIDI **gate time**, not
a notated duration — never read it as note length.

**What green looks like** — the shape of a correct run over the full source folder (the
2026-09-23 rehearsal, 1,926 sources after exclusions — 1,853 played plus the 73 committed
movements of BWV 1001-1012 — the split cello suites of #0461 now arriving through the
committed root; measured on that rehearsal, about 12 min for the build to converge and 9 min
to certify):

```
tFile: 1,822     tMovement: 1,975     tActuator: 8,104     tNote: 3,489,737
refused unpositioned: 62   unidentified: 40   multi_work: 2
certify: GREEN (0 violations)
```

A refusal is a *recorded* decision, not a loss: every one names the rule that made it,
and `tFileReject` is queryable. `unpositioned` is the sub-movement-letter residue
(`4a.Sarabande`), `multi_work` the two anthologies whose constituent works are all
encoded individually anyway.

Phases 8 (decorate) and 9 (interpret) **are in the chain**, and `canonical_certify`
covers them — invariant 13 for the decoration layer, 14 for Tier 2, and 11 for field
discipline across both. Both stay separately invocable
(`tools/corpus/canonical_decorate_cli.py --db ... --ran-at ...`, and
`tools/corpus/canonical_interpret_cli.py`), so a Tier-2 change costs one pass rather than
a re-import of 1,884 sources.

The `src/analysis/` harness reads the entity model too, so the corpus can be read through
`analysis.io.canonical_reader` rather than with hand-written SQL.

---

---

## 1. Compose

```bash
python tools/compose.py --genre <genre> --home-key <KEY> --seed <N> --out <dir>
```

Or the root **`compose.cmd`** wrapper, which bakes in the §0 BLAS-thread caps and this
checkout's own venv (`.\compose.cmd --genre <genre> …` in PowerShell; `compose.cmd …`
from cmd). Same args as `tools/compose.py`, same exit-code contract.

- **Key spelling** (`--home-key`, alias `--home`): MAJOR = bare letter (`C`, `Eb`,
  `F#`); MINOR = append `m` (`Am`, `Ebm`, `F#m`). Sharps or flats both resolve.
  Omit to seed-draw from the affect. (Note: it is `--home-key`, **not** `--key`.)
- **Chromatic fantasia.** Use `--genre chromatic_fantasia --home-key Ebm --seed 1002`. The seed draws a sectional route, remote minor keys, and manual textures. Use a minor home key in 4/4.
- **Intrada.** Compose with `--genre intrada --home-key F --seed 1000`. Four parts on the `recorders_viol` consort in
  4/4: two or three strains, each closed by a chord held a semibreve in every part, a minor home ending on its major
  tonic. The seed draws the strain plan, the opening call and the departures; the `.trace`'s `L2x` lines list every
  phrase and every departure with its bars (`docs/Tier3_Design/intrada/_readme.md` §5). `--bars` is refused.
- **Passacaglia.** Compose with `--genre passacaglia --home-key Dm --seed 1000`. The isolated opening states the four-bar pedal ground in half notes. The same ground repeats in exact dotted halves from bar 5 through the body. Use a minor home key. The standard scoring has three parts. A four-part consort with a dedicated bass player or actuator adds a chordal support line above the unchanged bass ground (for example, use `--consort organ --consort-layout toccata`). Composer lists the voice counts available for the selected consort. To preserve the pedal timings in playback, render the score MIDI.
- **Genre variants.** `--genre canon --list-variants` lists the variants with part counts and default consorts. Use `--variant octave_accompanied` or `--variant contrary_accompanied` for Canon, `--variant arch` for Prelude, or `--variant sweep`, `--variant pedal_entrance`, `--variant chord_flourish`, `--variant running_imitation`, `--variant prepared_suspension`, `--variant pedal_ostinato`, `--variant contrary_expansion`, `--variant echo_dialogue`, `--variant manual_sequence`, `--variant pedal_solo`, `--variant tonic_pedal`, `--variant rhetorical_pause`, `--variant repeated_note`, `--variant trill_opening`, `--variant register_opposition`, `--variant antiphonal_chords`, `--variant chordal_proclamation`, `--variant parallel_flourish`, `--variant fragmented_gestures`, `--variant cadential_feint`, `--variant scale_chord_alternation`, `--variant chromatic_descent`, `--variant recitative_declamation`, `--variant abrupt_contrapuntal_entry`, `--variant harmonic_crescendo`, `--variant arpeggiated_opening`, or `--variant dissonant_attack` for Toccata. Omit the flag to select `standard`. The standard Toccata draws its opening idiom from the occasion's default palette using the seed. A named Toccata variant or an explicit `--idiom` pins the opening style. Toccata variants using the manual-and-pedal form are written in 4/4. Pedal Entrance opens with the pedals alone, followed by a four-part reply. Fragmented Gestures opens with clipped figures exchanged between the manuals. Both accompanied canon settings live in `data/genres/canon.yaml`, and their briefs record `genre: canon` and `variant:`. A YAML brief can state `variant:`; `--consort` independently overrides the selected variant's default when its formation fits.
- **Vectors instead of a genre preset:** `--occasion invention --form device_schedule`.
  A genre is shorthand for an occasion/form/idiom point;
  explicit vectors override the preset. Omit `--form`/`--idiom` to infer/seed-draw.
  The Form must be one the occasion admits (`legality.yaml`), and `--idiom` only on
  a Form that dispatches on it — `device_schedule` and `prelude_arch`
  (the prelude's Forms) take none, so `--occasion prelude --form device_schedule` alone.
- **SHELVED genres do not compose** (operator 2026-09-21). `bourree`, `hornpipe`, `minuet`
  and `sarabande` are stopped for ANY purpose — not a sweep, a census, a blast-radius probe, nor
  a single confirming compose. `compose.py` refuses both `--genre <dance>` and
  `--occasion <dance>`, naming the shelf; the genre survey skips them before its worker pool, so
  a sweep never queues one; the every-preset audition sweep (`tools\allgenres.py`) skips them
  from its default roster, logging each and listing it as `shelved` in `allgenres_summary.txt`,
  and refuses `--only <dance>` by name. The presets, Forms and grammars all stay on disk — un-shelving is
  deleting one line from `common.constants_taxonomy.SHELVED_PRESETS`. The ENGINE still composes
  them, deliberately, so the five test files that keep the periodic machinery alive keep working;
  they are the only dance composes left in the repository. **If a change can only be exercised
  through a dance, say so and STOP.**
- **Solo lines** (`form: solo_line`, one line on one staff), both on the `passage` engine: `violin_prelude` (V1
  of `docs/Tier3_Design/violin_prelude.md` §11) and `suite_solo` (C1 of
  `docs/Tier3_Design/cello_prelude_passage.md`; the cello's weave engine is deleted). Each draws its own metre
  and key itinerary from the seed, and a brief whose metre or key journey is not the drawn one is refused; the
  frame also fixes the length (the violin 22–29 bars; the cello 23–32 since C2 -- M1 two bars, then one or two
  two-bar keys after the pin as the drawn middle says, `cello_prelude_passage.md` §11 -- where C1's ran 22–27).
  - **Violin.** V1's gate is four pre-registered pieces, each composed ONCE and read blind (§11.12):
    `--home-key B --seed 1004`, `G --seed 1006`, `Bb --seed 1000`, `Bm --seed 1003` -- released by the operator's
    ear on 2026-09-24 (§11.15). They are the taste baseline V2 and the cello are read against. They were rendered
    by re-humanising each `.mid` with `tools/humanise_midi.py <stem>.mid <stem>.human.mid --consort
    violin --profile violin/baroque --intensity 0.4`, then `tools/reaper_render.py --mid
    <stem>.human.mid --consort violin --out <stem>.flac` (§3). (Recorded with `--target vpo_ks`, retired
    2026-09-29; the `--consort` form writes the same bytes -- screened on B 1004.)
  - **Cello.** C1's gate is four pre-registered pieces (§7.13), each composed ONCE and read blind, landing on
    Bob's verdict (§7.14): `--home-key Fm --seed 1006` (3/4, 24 bars), `F#m --seed 1002` (4/4, 22),
    `E --seed 1002` (4/4, 27), `Eb --seed 1012` (3/4, 22). **Read 2026-09-25 (§7.16): 1 of 4 FIT (F minor), 30
    of 31 credits, so C1 has not landed**; the next stage is §6.5's one redesign round. They were rendered, on the
    VPO cello, with `tools/humanise_midi.py --profile cello/cantabile --target vpo_ks --intensity 0.4`, then
    `tools/reaper_render.py --consort cello`, to `d:\downloads\serenda\OURS_cello_v1\` -- files the render gate
    now refuses (they arm the VPO keys 36/40, which the Philharmonia cello plays as full-level C2/E2 notes). **THE
    cello recipe is the compose**, which carries the consort mix (the patch's own keys 24/25, the fills, the string
    ring): `.venv\Scripts\python.exe tools\compose.py --genre suite_solo --home-key <K> --seed <N> --humanise
    cello/cantabile` (the genre sets intensity 0.4; each voice's dialect is its consort mix's, so no flag), then
    `.venv\Scripts\python.exe tools\reaper_render.py --mid <stem>.human.mid --consort cello --out <stem>.flac`
    -- or add `--render` to the compose. `tools/humanise_midi.py <mid> <out> --consort cello --profile
    cello/cantabile --intensity 0.4` is the route for EXTERNAL MIDI (Bach's own notes): it arms 24/25 too, but it
    has no plan to phrase from -- fixed 4-bar phrases, no lead/duck, no fills, string ring or CC7 ride -- so it does
    not reproduce the compose's performance. **C2** (§11) is built on
    `s/cello-c2`, NOT registered or composed: the same four seeds now draw 25, 25, 30 and 25 bars (F minor one key
    after the pin; F♯ minor, E and E♭ two). Every tonic places but **B major, which refuses** at
    the coordinates (the apex D♯5 lies above the cello's compass top D5). C, C minor, G and G minor place, but
    sound their tonic or dominant pedal on a source's own open string (a landmark by construction, §7.13), so no
    gate piece is in them. **C1 is released for its four gate keys only** (§7.2): every other key composes (102/102 placements, 0 errors), but C, C♯, D, C minor, C♯ minor, D minor and E♭ minor are **known-faulty, bottom-heavy** (the operator's *"tessitura leans heavily to the bottom"*), and G, G minor, A♭, A, B♭, A minor, G♯ minor, B minor and B♭ minor sit **high, out of family**, until the register stage. The faults Bob is predicted to name, most likely first (§7.13): the mechanical,
    bar-copying surface; stasis in the 4/4 pin bars; too short, nothing pulls; the floor rising into M2.
  - **The anti-copy gate** (`docs/Tier3_Design/cello_prelude_passage.md` §7.8), on every registered piece after
    the checker and before any read:
    `.venv\Scripts\python.exe tools\analysis\anticopy_cli.py --slice <slice> --db D:\projects\serenda\corpus\canonical.db --note <piece>.note --trace <piece>.trace`.
    Exit 1 = a HARD hit (four or more bars equal in contour AND root motion to a source's, or equal in contour
    where the source has no roots): a design fault, never a redraw. It REPORTS the longest exact interval run per
    source (flagged above 13) and the LANDMARK hits (a source's pedal, pin or departure bass, same pitch, same
    tonic, same frame role; `data/anticopy/landmarks.yaml`), which must equal the piece's committed landmark list.
  - **The read protocol** (§7.11; this runbook and the design doc, NOT `bob.md`, so no other genre's reads
    change): one isolated reader per piece, given `workflow/bob.md` and ONE `piece_X.note` whose body is the
    composed file's, carrying no genre, key or seed (the key goes in a private file). The prompt, verbatim: *"You
    are BOB. Read `<repo>/workflow/bob.md` first. Then read ONE piece, `<path>/piece_X.note` (CSV
    offset,midi,duration,track,bar,beat,pitch): a complete prelude for unaccompanied `<instrument>` by a composer
    you know nothing about. Read EVERY note, bar by bar. Open no other file and do not search the disk. Give FIT
    or NOT FIT; what is good; the faults, most serious first, each with its 1-based bars; one sentence a listener
    would say; then the opening, the key, what returns, the lowest line, the figure against the harmony, the high
    point and the ending. Finally: does any passage sound COPIED from a piece you know — the same notes, or the
    same passage plan bar for bar? Name the piece and the bars, ours and the source's, or say "none". A genre, a
    method or a family resemblance is not a copy; say so if that is all you hear."* Answer schema: `verdict, good,
    faults[{bars, fault}], one_sentence, opening, key, what_returns, lowest_line, figure_and_harmony, high_point,
    ending, copied[{piece, our_bars, source_bars, kind}]`.
  - **The COPIED adjudication** (§7.14, fixed before any read): Chaz counts a naming as COPIED only when its
    `copied[]` maps source bars one-to-one onto ours for **four or more consecutive bars**, as the same notes or
    the same passage plan bar for bar (the HARD gate's own length). No bar mapping, a mapping shorter than four
    bars, or *"the outline is borrowed"* is RESEMBLANCE: recorded with its bars, never a stop.
  - **The DB-backed gate tests** (`tests/analysis/anticopy_test.py`, `tests/analysis/checker_bowed_preludes_test.py`,
    Bach's twelve bowed preludes through the checker) need `canonical.db`, which a worktree lacks: run them with
    `SERENDA_CORPUS` set to the main checkout's corpus (PowerShell: `$env:SERENDA_CORPUS = 'D:\projects\serenda\corpus'`;
    `tests/analysis/conftest.py`) and record that they RAN. A skip at a gate is not a green.
- **Consort** (`--consort <name>`): override the genre's `consort:` — audition a genre
  on a different instrument body (`organ`, `recorder_duo`, …). It is the retired
  `instrumentation:` key's successor and feeds the scoring/compass, so it **changes the engraved piece**. The
  humanisation follows automatically: the consort is who plays, so the humanise **instrument**
  is derived from its rows' `profile:` (operator ruling 2026-08-24) — `--humanise`, if given, only picks the
  **style** (`baroque`/`cantabile`); no `--humanise` is needed. A consort whose voices name
  different profiles humanises each voice through its own (per-voice humanisation, 2026-09-15);
  their tempo terms must agree, or the compose throws naming them. A consort may also bind a
  keyboard hand per voice (`--consort flute_harpsichord`: flute + harpsichord right hand + left
  hand; `data/consorts/_readme.md`).
- **Length:** `--bars N` (`--total-bars`) requests the piece length; a device_schedule
  genre (the prelude) runs a length-targeted walk and the request is narrowed by the final
  cadence's own span, so the piece comes out at exactly N (#0346). The other models ignore
  the request and keep their own length.
- **Canon search diagnostics.** The console reports the subject draw and the formal plan's strict-pair solve separately. The plan reports body bars, spans, vocabulary size and node budget. Long searches report the node count and current onset every 100 nodes. Completed traces retain the same lines.
- **Arch phrase relief.** The trace lists directed SPIN sequence approaches to key arrivals and GATHER, and feasible phrase ends where the figure is augmented over existing harmony. The terminal cadence remains the full close.
- **Ornaments** are controlled by `--ornament plain|moderate|ornate` on `compose.cmd` or `tools/compose.py`. The default is `plain`. An explicit flag can override `ornamentation:` in a YAML brief and applies to every movement of an assembly. Moderate allows one compact figure per phrase. Ornate budgets three units, with a long figure or compound using two. Parts need a declared timing floor and a suitable score site.
- **Time signature** (`--metre N/D`) pins the composing metre for an inline or file brief.
  The resolver refuses a metre outside the chosen form, mode and formation's palette.
- **Duration:** a YAML brief's `duration_seconds` sets a flexible target at the resolved playback
  tempo, including the final close. Device schedules aim for the target after reserving the close.
  Imitative, periodic and arch planners budget within their authored body range, subject to the
  form's structural floor. Self-sized forms keep their written layout. The resolved brief retains
  the request. Use either `duration_seconds` or `--bars`.
- **Tempo:** `--tempo BPM` overrides the genre tempo.
- **Render** (`--render`): voice each composed seed's `.human.mid` to `<stem>.flac` beside
  it, in the same run (§3) — through the piece's own consort, reverb per
  `--reverb`/`--no-reverb`, the REAPER `.rpp` removed. The renders run one seed at a time
  after the batch (REAPER is single-instance), and a failed render throws. A piece carrying
  checker errors is still rendered, for diagnosis (D015), and logged as not fit for audition
  (E010). Each voice's MIDI dialect is its consort mix's (`target:`), so a sustained consort
  carries its dynamic CC and switch keys with no flag, and `reaper_render`'s render gate judges
  every voice by its own dialect -- nothing is waived (as for publish).
  Refused beside `--publish` (it renders already), `--mechanical` (no `.human.mid`) and for a
  suite/partita.
- **Multiple seeds / batch:** repeat `--seed` (it appends); `--workers K` parallelises.
- **A woven piece** (organ trio, trio sonata, sinfonia, fugue4) composes in one process: its subject is the first
  whose certificate covers its plan, woven once by the executor (plan_execute.md S7.3). The substitute walk and its
  `--walk-workers` pool are gone.
- **Brief file instead of flags:** pass the YAML path positionally (mutually
  exclusive with `--genre`).
- **Exit code is a STATUS, never a count** (finding #0287): `0` = every requested
  piece was produced, `1` = at least one was not. A counterpoint fault does **not**
  make it non-zero — D015 logs the fault and generation continues — so read fault
  counts off the dashboard's `errors` column and `batch_summary.txt`, never off
  `$?`. Same contract for `--publish` and for the suite/partita assembly path.

### What a plain compose writes to `<dir>` (stem = `<genre>_<home_key>_<seed>`)

| file | what |
|---|---|
| `<stem>.note` | mechanical score, legible text (gesture analysis; the urtext opening) |
| `<stem>.formation` | the piece's FORMATION line, one line built from its formation binding (`docs/Tier3_Design/nvoice_parts.md` §8.3) — what Bob is told beside a multi-part `.note` (§5, `tools/bob_sheet.py`) |
| `<stem>.lines` | ONLY where a same-track chord's line note is not its lowest row (the scarlatti right hand's grips, `docs/Tier3_Design/scarlatti_grips/design.md` S7.1): CSV `offset,track,midi`, one row per such chord naming its line; no such chord, no file (every other genre) — §5 *Reading a chord* |
| `<stem>.mid` | **mechanical** score MIDI — deterministic; sounds composed ornaments |
| `<stem>.human.mid` | **performance** render — humanised timing/velocity (this is what REAPER renders) |
| `<stem>.mxl` | MusicXML — **annotated** for a plain compose (MuseScore imports the analysis overlay; §2), clean urtext for `--publish` |
| `<stem>.ly` | LilyPond source (self-describing/annotated for a plain compose) |
| `<stem>.pdf` | engraved PDF (compiled from the `.ly`; needs LilyPond) |
| `<stem>.trace` | the run's own explanation (Chaz reads this); the breath report's line (§6a5) |
| `<stem>.brief` | the resolved/expanded brief (every field, YAML) — reproduces the run (but a `.brief` written before the parts core's K12 by a consort-less compose carries `instrumentation: null`, now a retired knob, refused as input: delete the `instrumentation: null` line, or compose from the keys `publish_folder._PASSED_KEYS` projects); `drawn_subject` names the library subject the piece played (§6) |
| `batch_summary.txt` | the per-seed dashboard |

- **NOT written by a plain compose:** `.flac` (§3) — `--render` adds it. The `.brief` **is**
  written by every compose, beside the `.note` — by the driver itself, first at the subject draw
  (before planning and the body run), then again after the body. A seed the body refuses therefore
  still leaves its `.brief`, naming the subject it drew, and its `.trace` -- the plan and every
  decision up to the refusal, closed by a `Refused:` block carrying the refusal's full message (an
  episode rejection names every path it tried and why each declined) -- with no `.note` beside them
  (#0377), and so no `.formation`: the driver writes that beside the `.note` only.
- **Full bundle** (once a `.flac` is rendered by the `allgenres_survey` HQ audition, or any
  device-schedule HQ render): the `.flac` supersedes the `.human.mid` (its only render
  source), so the `.human.mid` is **dropped**. The delivered folder is then
  `.note` · `.formation` · `.mid` · `.flac` · `.pdf` · `.brief` · `.trace`. A score-only batch (no `.flac`)
  keeps the `.human.mid`. Two renders keep it: `--publish` bundles it (§4), and `--render`
  removes only the `.rpp`, so the `.human.mid` stays for a re-render without recomposing.
- `--mechanical` disables the humanisation pass → **no `.human.mid`** (so `--render` is
  refused beside it).
- `--humanise INSTRUMENT/STYLE` sets the profile (default `harpsichord/baroque`, built from the
  default binding's rows' `profile:` in `data/formations/_defaults.yaml` under the style `baroque`;
  the parts core's K9b). Under a consort only its STYLE is read (above). With no consort an explicit
  `INSTRUMENT/STYLE` is taken verbatim, and a bare `STYLE` takes its instrument from the default
  binding's rows.
- Exit code is a STATUS, never the fault count — see the bullet above (#0287).

#### The LEAN census recipe (a before/after sweep, notes only)

A population census compares `.note` surfaces. It does not need the engraving or the
performance render, and four of the nine artefacts measured below are neither (the parts core's K9c
has since added the `.formation` sidecar, one more file in each row):

```
tools\compose.py --genre <g> --home-key <k> --seed <n> --out <dir> --no-pdf --no-annotate --mechanical
```

**Measured 2026-09-21, invention C/1000, one piece:**

| | files | size | wall clock |
|---|---|---|---|
| plain `--no-pdf` | 9 | 109 KB | 8338 ms |
| `--no-pdf --no-annotate --mechanical` | 5 | 61 KB | 7861 ms |

It drops `.ly`, `.mxl`, `.artefacts` and `.human.mid`, and **the `.note` is byte-identical** --
`--mechanical` skips the humanisation pass, which never touched the composed notes. So the
comparison surface is unchanged and `.note` + `.formation` + `.trace` + `.brief` all still ship.

**Do not reach for it to buy throughput.** The saving is 44% of the FILES and BYTES and only
**~6% of the wall clock** -- the compose itself dominates, and engraving plus humanisation are
noise beside it. Use it to keep a 160-piece sweep from writing 14 MB nobody opens, not to make
one run faster. `--render` needs no suppressing: it is `store_true` and already off by default,
so a sweep was never producing audio.

---

## 2. Engrave & PDF (LilyPond / MusicXML)

Engraving is folded into compose — no separate step, no `SERENDA_NOTATION` env
dance needed for the normal path.

- **`--annotate` is tri-state** (default depends on mode): **ON** for a plain
  compose (a self-describing score — tonal/rhetorical marks + per-voice
  device/passage spans under the staves), **OFF** for `--publish` (clean urtext).
  `--annotate` / `--no-annotate` force it either way. **Both backends carry the
  overlay on a plain compose** (operator ruling 2026-08-24): the `.mxl` gets the
  analysis as `<direction>` marks (boundary/`Mod` marks, the tonal-journey keys
  band, the harmonic-grid chords band) so **the auditioned MuseScore import shows
  the modulations** — never a `<lyric>` (the import-breaking sink stays retired).
  `--publish` keeps the `.mxl` clean urtext. The header dashboard is never engraved
  (it duplicates the `.trace`).
- **`--pdf` default ON** (`--no-pdf` to skip). Compiling needs LilyPond installed.
- **`SERENDA_NOTATION=1`** is only the legacy knob to engrave the *urtext without
  analysis* when annotation is off — not needed for the annotate-on default.

**LilyPond binary:** auto-discovered on PATH, in WinGet install locations, or under
`C:\Program Files\lilypond-*\bin\lilypond.exe` (newest wins). Current install:
`C:/Program Files/lilypond-2.24.4/bin/lilypond.exe`. The `.ly` is compiled through
a temp `score` stem so a `#` in the home-key filename never reaches LilyPond (it
reads `#` as a Scheme prefix). If you ever need a one-off manual compile, use
`output.pdf_compile.compile_pdf(ly_path=..., out_pdf=...)` rather than calling
`lilypond` by hand — it applies the `#`-safe copy and the right flags.

---

## 3. Render to REAPER (the audition FLAC)

**Render is ALWAYS on the `.human.mid`.** Rendering the mechanical `.mid` through
REAPER is forbidden — it plays dead-flat and reads as boring. Humanisation is the
sanctioned performance layer and is what a listener hears.

```bash
python tools/reaper_render.py \
    --mid <dir>/<stem>.human.mid \
    --consort harpsichord \
    --out <dir>/<stem>.flac
```

**One step from compose:** `python tools/compose.py … --out <dir> --render` composes, then
renders each seed's `.human.mid` to `<dir>/<stem>.flac` through this same tool (via
`publisher.render.render_flac`, the edge `--publish` uses) and removes the `.rpp` itself (§1).
Each voice's dialect comes from its consort mix, so there is nothing to choose. Call `reaper_render.py`
directly to render an existing `.human.mid` through another consort, or with `--voice` /
`--no-render` / `--no-normalize`.

**Every render names a consort** — the genre YAML's `consort:`, or `--consort <name>`. A genre
that binds none (today `invention` and `prelude_arch` among the live genres; `hornpipe` and
`sarabande` bind none either but are SHELVED and do not compose) renders only with
an explicit one: `reaper_render.py --mid <stem>.human.mid --consort <name>` (the command above),
or `compose.py … --consort <name> --render` / `--publish`, which also composes the piece for that
consort (§1). Without one, `reaper_render.py` refuses before reading the MIDI or composing, and
`compose.py --render` / `--publish` refuse at the render, each naming `--consort`. There is no
consort-less fallback: the `--template` clone-one route was deleted (operator ruling 2026-09-16).

- **The render gate** (`publisher.render_dialect`, 2026-09-29) runs on every rendered voice before
  the project is built, so a refusal writes nothing. The MIDI must speak the voice's mix dialect: no
  switch arm outside its mix's map (an old `.human.mid` armed at the violin's 36/40 refused on the
  Philharmonia cello), and a cc / keyswitch voice (VPO, the cello) must carry a moving dynamic CC and
  its arms over its first 100 sounding notes (*"no moving CC1 … the render would be dead-flat"*). A
  velocity voice (harpsichord, organ, recorder) needs nothing. The patch must speak what its mix
  declares: its loudness CC, its switch range. `--allow-flat-dynamics` is now ONLY for a
  deliberately flat, unarticulated measurement MIDI (`tools/measure_key_evenness.py --scale-mid`);
  it waives the curve and the arms, never a foreign arm or the patch rule. `--target` is retired and
  refused.
- **Reverb defaults ON** (shared convolution room, St Margaret's IR); `--no-reverb`
  for a dry render.
- REAPER exe defaults to `C:/Program Files/REAPER (x64)/reaper.exe`
  (config: `reaper.yaml` `executable:`). Tuning checks and renders run `-renderproject`. A licensed REAPER
  (`reaper-license.rk` in its resource folder) runs on a hidden desktop of its own, so no window reaches the
  screen; an unlicensed one opens on the Windows desktop, where its evaluation notice and any other prompt
  must be answered (`publisher.reaper_desktop`, operator 2026-12-08). A hidden render stopped at 30 minutes is a
  modal dialog no one can see: open the `.rpp` in REAPER by hand to see it. REAPER exits when the render completes. Sérenda stops a render
  that runs for 30 minutes. The FLAC is written at 24 bits (`reaper.yaml` `render_format`, operator 2026-09-16 --
  a render leaves REAPER quiet, peaks near −19 dBFS, so the meter reading about −25 dB is expected); a
  LUFS-I loudness normalise to −23 LUFS is applied post-render
  (`--no-normalize` to skip). Composer shows the current stage and elapsed time below Compose during composition, playback preparation and publishing.
  The meter shows a live percentage while REAPER exposes one. Play opens the piano roll and starts automatically when the audio is ready.
  The piano roll shows the playback position, duration and playback mode.
  REAPER writes a staging file; a fresh, readable FLAC replaces the requested destination only after normalization succeeds. The limiter uses an estimated true-peak ceiling of -0.5 dBTP.
- **`reaper_render.py` can also self-compose** (`--genre/--seed/--key`) instead of
  `--mid`, but for an audition compose first (so the mechanical `.mid`/`.trace`/
  `.pdf` match) and render the `.human.mid` it produced.
- **Artifacts to clean:** the render drops a `<stem>.rpp` and (in self-compose
  mode) a `_compose_<genre>_None/` intermediate dir next to `--out`. **Never
  deliver the `.rpp`** — remove it and the intermediate dir. (`compose.py --render`
  removes its own `.rpp`.)

### Ensembles (`reaper.yaml` `fx_sources:`)

- Keyboards: `harpsichord` (VCSL English Normal, keys F1-F6; operator 2026-09-16, replacing the Flemish Full whose samples stop at C6. The English samples start at A#1, so the fx_source loads a generated copy, `Harpsichord, English - Normal (down to key 29) (regulated).sfz`, whose F1-A1 play the A#1 sample transposed down and whose every struck sample sits on the rank's register curve (neighbouring samples jumped 2-3 dB) -- on a new machine, write it with `tools\extend_sfz_compass.py --source <the library's .sfz> --lowest-key 29 --write` then `tools\regulate_sfz.py --source <that (down to key 29) copy> --record data\tuning\regulation\harpsichord_english_normal.yaml --write`, and likewise the Lute stop's with `harpsichord_english_lute.yaml`), `harpsichord_lute` (the same English harpsichord on its Lute stop: the harpsichord mix's `accompanying_registration`, which the global balance rule plays wherever the harpsichord accompanies solo instruments, e.g. flute_harpsichord), `clavichord` (VCSL Italian harpsichord stand-in, through its `(regulated)` copy: `tools\regulate_sfz.py --source <the library's .sfz> --record data\tuning\regulation\harpsichord_italian.yaml --write`), `organ` (VCSL Renaissance Organ - Full, keys C2-C7; operator 2026-09-25. Its samples stop at F6, so the fx_source loads a generated copy, `Renaissance Organ - Full (up to key 96) (regulated).sfz`, whose F#6-C7 play the E6 sample transposed up and whose every sample sounds at one loudness (the top octave was 5 dB under the tenor) -- on a new machine, write it with `tools\extend_sfz_compass.py --source <the library's .sfz> --highest-key 96 --write` then `tools\regulate_sfz.py --source <that (up to key 96) copy> --record data\tuning\regulation\renaissance_organ.yaml --write`, which applies the committed trims), `piano`.
- Bowed: `violin`, `viola`, `cello`, `viol_treble`, `viol_tenor`, `viol_bass`, `violone`.
- Plucked: `harp`.
- Winds: `recorder_{soprano,alto,tenor,bass}`, `flute_concert`, `oboe`, `bassoon`.
- Natural brass: `horn_natural`, `trumpet`.

Listening condition: Werckmeister III, A4=415, harpsichord ensemble, reverb on. The
temperament (`reaper.yaml` `tuning:`) is tuned into each voice's patch by `reaper_render`: every
voice track loads a copy of its library patch with each key's `tune=` set to the sample's own
correction plus the key's tempered offset, written beside the library's own as
`<patch> (werck3 on C).sfz` (#0469; the render writes it, so a new machine needs no step, and a
copy is never edited by hand). The reference pitch is each fx_source's; Sforzando's own Scala
field never reached the audio (#0366). Chords and double-stops in one voice are in tune.

**Every render is certified in temperament before REAPER runs** (#0412), on two questions:

- *Does every voice load its patch tuned to the declared temperament?* Read off the Sforzando
  slots written into the project (`publisher.temperament.assert_tuned_patch`).
- *Does each tuned patch sound its offsets, at full size, in every register, at A4 = 415?* The
  consort's **temperament certificate**, `data/tuning/certificates/<consort>.yaml`, measured once
  per consort on a probe: every key of every voice's sounding compass, 40 notes a key, rendered
  through two generated patches with the same fixed sample selection, one at the declared
  temperament and one at equal temperament. Comparing note pairs isolates the temperament shift.

### Portable organ samples

Build the organ pack and local REAPER config on the rendering machine. Use the same config and local certificate directory for the probe and render. The build downloads the verified public VCSL samples, applies the existing organ compass extension and loudness trims, and writes a Sforzando project pointing to its local SFZ. The probe measures the generated patch and stores its certificate outside the committed certificate directory.

```powershell
.venv\Scripts\python.exe tools\composer\build_reaper_pack.py organ --config render_samples\reaper-portable.yaml
.venv\Scripts\python.exe tools\certify_temperament.py --consort organ --consort-layout ground --reaper-config render_samples\reaper-portable.yaml --certificate-dir render_samples\certificates
.venv\Scripts\python.exe tools\reaper_render.py --mid <piece.human.mid> --consort organ --consort-layout ground --reaper-config render_samples\reaper-portable.yaml --certificate-dir render_samples\certificates --out <piece.flac>
```

The builder can also export the piano-roll harpsichord and flute samples as SFZ. The flute export has no VPO articulation switches. A full render needs a patch that conforms to the selected mix's MIDI dialect and passes its own probe.

A missing or stale certificate refuses the render and names the command that makes one. For a keyboard layout, pass `--consort-layout` alongside `--consort` to both the render and certification commands. For example, use `--consort organ --consort-layout ground` for the passacaglia's manual and pedal binding.

```
.venv\Scripts\python.exe tools\certify_temperament.py --consort <consort>
```

A certificate goes stale when its consort's voice index, mix or compass changes, when an
fx_source is re-saved or repointed, when a library patch's `.sfz` (and so its tuned copy)
changes, or when `reaper.yaml` `tuning:` does — the render detects all of these and names the command.

**After updating REAPER, Sforzando or a sample library, re-certify every consort by hand**
(operator ruling 2026-09-16). Those are not keyed, so nothing detects the change: run the command
above once per consort in `data\consorts\`.

**The open strings** (`docs/Tier5_Guides/bowed_string_dynamics.md` §8.2-8.4, 2026-09-29): a bowed
instrument's mix may carry an `open_strings` block -- a note on an open string ringing either way,
and a sympathetic resonator bank on its track. Its `enabled:` in
`data\humanisation\mix\<instrument>.yaml` is THE SWITCH, one per instrument. **The cello renders
with its open strings ON** (the operator's *"approved"*, 2026-09-30): every cello render carries the
downward open-string rings and the bank, and the certificates of the four consorts holding a cello
-- `cello`, `flute_cello`, `violin_cello` -- were measured with it. Every other
instrument is OFF. Turning another one on (or changing a number in the cello's block) is a data
edit and nothing else, but the bank sits in the chain the probe measures, so it stales the
certificate of every consort holding that instrument, and the render refuses, naming the command
above, until each is re-certified.
The first render with a bank installs `serenda\sympathetic_strings.jsfx` into REAPER's own
`Effects` folder (`%APPDATA%\REAPER\Effects`), from the committed copy.

A consort's probe takes about a minute to a few minutes; its two renders land in
`output\temperament_probe\<consort>\` (50-800 MB a consort, not read again once the certificate
is written — delete them). A certificate that does not certify is a render defect to report, not
something to re-run. Every consort but `harp` holds a certificate: the harp's undamped strings
defeat the probe, and by operator ruling it stays uncertified — so it does not render — until a
genre binds it (#0421).

`.venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>`
still prints a per-voice reading of any piece, as a diagnostic: it cannot certify a voice whose
samples tune themselves, and read a flute whose bends reach it at full size as EQUAL (#0409,
#0412). The Philharmonia cello tunes no sample of its own (no `pitch_random`), so there its
reading IS evidence: the Fm 1006 prelude read UNDECIDED through the patch as first landed and IN
TEMPERAMENT (rms 2.46 cents) once every region was tuned to the pitch the render plays.

**The generated cello patch** (`P:\Philharmonia\Cello\cello-philharmonia.sfz`) is built from its
committed calibration record, `data\tuning\calibration\cello_philharmonia.yaml`
([its readme](../data/tuning/calibration/_readme.md)). A certificate cannot see its regions'
own tuning (each region's `tune=` sounds in both twins), so the patch has a probe of its own,
every region played alone and read against its key's declared pitch:

```
.venv\Scripts\python.exe tools\research\probe_patch_intonation.py --consort cello
```

(exit 0 when the median region is within 3 cents and none beyond 10; about 20 s; delete
`output\patch_intonation\` after). On a new machine, prepare the samples and build WITHOUT
`--measure`: the builder measures them again, refuses unless they answer the record, and writes
the patch the certificates were measured on:

```
.venv\Scripts\python.exe tools\prepare_philharmonia_cello.py --archive P:\Philharmonia\Strings.zip --out P:\Philharmonia\Cello
.venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello --write
```

After a library change, re-measure deliberately (`--measure --write`), close the intonation loop
(`probe_patch_intonation.py --write`, build `--write`, probe again), commit the record, and
re-certify every consort with a cello: `cello`, `flute_cello`, `violin_cello`.

**Instrument-against-instrument balance** — how loud each instrument of a consort sounds against
the others on the SAME notes and velocities, and where a performed piece's part levels come from
(patch, velocity, register, seat):

```
.venv\Scripts\python.exe tools\measure_consort_balance.py --consort <consort> --human-mid <piece.human.mid>
```

It writes `output\consort_balance\<consort>.yaml` and the probe `.mid`; commit the record under
`data\tuning\balance\` (its `_readme.md`).

**Key-to-key evenness** — how evenly each instrument of a consort sounds across its keys (a sample
that pops, a register that sinks), rendered and read in seconds a consort:

```
.venv\Scripts\python.exe tools\measure_key_evenness.py --consort <consort>
```

It prints each voice's spread, register trend, neighbour jumps net of the trend (with the samples
they fall between) and a verdict, and writes `output\key_evenness\<consort>.yaml`. Re-run it
whenever a patch changes. `--scale-mid <x.mid>` writes a slow chromatic scale of the same voices
at the same fixed dynamic, for the ear. The method: `src\publisher\_readme.md` §5.1.

---

## 4. Publish (the packaged deliverable)

**"Publish" means the publish procedure — NEVER a copy into Downloads.**

```bash
python tools/compose.py --genre <genre> --home-key <KEY> --seed <N> --publish
```

A **Sonata da chiesa** is a four-movement assembly for the violin and cello consort.
Compose it with `tools/compose.py --occasion sonata_da_chiesa --home-key D --seed 1000 --out output/sonata`.
The movement directories hold the Grave, Fugue a due, Adagio and Vivace in order.
In Composer, select `sonata_da_chiesa` and click Compose, then Play. Score links to the movement PDFs.
Publish from Composer to bundle one PDF, one FLAC master, one MP3 copy and one score video for the full work.
Add `--render` to write one FLAC for the complete assembly in the output folder.
The joined performance retains the movement tempi and pauses for one second after each movement's release.
The Vivace develops figures in a related key before the return and coda.
The Adagio takes the relative key. Other movements take the work key.
The fugue draws a generated subject and countersubject from the committed two-part library.
The other movements use original phrase-exchange rules in `data/grammars/sonata_*/`.
The Corelli scores serve as research references.

A **capriccio work** (a capriccio with its fugue inside, a multi-movement assembly) publishes through its own tool:

```bash
python tools/capriccio_fugue.py --occasion capriccio_work --home-key Am --seed 1001 --publish
```

It composes and joins the movements in a staging folder and refuses unless the checker passes the joined work
(E010). It then bundles it (`publisher/publish_work.py`): the tagged FLAC through the suite's consort with reverb,
ONE PDF of the movements in order (each its own score under its heading, the work's title "Capriccio and Fugue in
<key>"), and one MusicXML a movement, `<stem>.m1.mxl`, `<stem>.m2.mxl` ... in place of the one `.mxl`. Also bundled:
the joined `.note`, `.mid`, `.human.mid`, `.formation`, `.trace`, and the work's `.brief` (its occasion, key, seed,
fugue seed and consort, and each movement's genre, seed, consort and subject). `--index N` picks the slot. There is
no `--video` for a work, and `publish.cmd <folder>` does not take one: re-publish a work with the tool, from its
`.brief`'s inputs.

The Publish button in Composer runs the standalone publisher on the completed run folder. The left pane tracks recomposition, audio rendering, engraving, score video creation and saving the publication. To run the same pipeline from a shell, give it the folder:

```
publish.cmd d:\downloads\serenda\duetto
```

(`tools/publish_folder.py`; `--humanise` as below.) The folder must hold exactly
one `<stem>.human.mid` with its
`<stem>.brief` and `<stem>.note`. It re-composes the piece from the `.brief`'s own inputs
through this same publish procedure, then exits 1 unless the bundle's `.note` equals the
folder's byte for byte, so it never ships a different piece under that name. The `.human.mid`
and FLAC are re-humanised at the publish condition (0.4).

- Writes `publish/NNN_Title_Key_Mode_Consort/` (including for explicitly titled pieces) (auto-indexed; `--index N` to force
  a slot, refuses to overwrite). The bundle uses a declared allow-list (
  `publish._BUNDLE_SUFFIXES`): `.note`, `.formation` (the FORMATION line `tools/bob_sheet.py`
  reads beside a published multi-part `.note`, §5), `.lines` (only where the piece writes one, §1 and §5
  *Reading a chord*), `.mid`, `.human.mid`, `.flac`
  (Werckmeister-III/415, rendered through the ensemble), an MP3 copy, `.mxl`, `.pdf`, resolved
  `.brief`, `.trace` -- plus `.mp4` by default (below). The REAPER `.rpp` is a build intermediate carrying absolute
  machine paths and is **never bundled** (unlike the manual audition path in §5, which
  drops it by hand); the `.ly` is compiled but not kept. This differs from §5's manual
  audition bundle, which renders via `reaper_render` and keeps no `.human.mid` (the
  `.flac` supersedes it, §1).
- **Score video (on by default)** adds `<stem>.mp4`: the PDF's engraved
  score scrolling under a cursor that follows the bundle's own `.flac`, letterboxed to the band
  the staves use (1920 wide; the height fits any staff count), the last frame held through the
  reverb tail. Use `--no-video` to omit it on either route. Explicit
  `--video` without `--publish` is refused before anything composes. The cursor is synced by a
  ly2video beatmap built from the bundle's `.mid` (score time) and `.human.mid` (the FLAC's
  performance time), with tempo boundaries at each score quarter and at the first attack.
  During a written opening rest the score is visible and the cursor appears at the first
  performed attack. The video is rendered by the vendored
  **ly2video** (`src/vendor/ly2video/`, a GPL-3 fork run as a separate process, never imported),
  through the `imageio-ffmpeg` binary and the installed LilyPond (TiMidity++ is not needed).
  **When asked for, a video failure REFUSES the publish** (no bundle is written, as for a
  PDF/LilyPond failure; never a silent skip): a beatmap whose `.mid` and `.human.mid` disagree,
  an engraving whose LilyPond MIDI disagrees with the written onsets in the `.mid` (the beatmap
  still includes the sounded attacks of written ornaments), a video running longer than
  the FLAC. It adds a few minutes to a publish (`publisher/score_video.py`).
- Annotate defaults **OFF** for publish (clean urtext); `--annotate` re-enables a
  self-describing published PDF.
- `--reverb`/`--no-reverb`, `--pdf`/`--no-pdf` apply.
- **`--humanise` applies (#0488).** It shapes the bundled `.human.mid` and `.flac` only,
  never the engraved surface, so the `.note` is byte-identical whatever it is. Each voice's
  MIDI dialect is its consort mix's (`target:`), so a **sustained** consort's bundle carries
  its dynamic curve and switch keys with no flag (`--humanise cello/cantabile --publish`), and
  a **plucked** one its velocities. `publish.cmd` takes `--humanise` too -- a `.brief` does
  not record the style, so re-state it there: `publish.cmd <folder> --humanise cello/cantabile`.
  `--target` (#0488's operator-chosen dialect) was retired 2026-09-29 and is refused.
  `--mechanical` beside `--publish` is **refused**: a mechanical render carries no dynamic
  at all.
- The genre must **bind an ensemble** to be publishable (publishing renders through
  the ensemble's Sforzando fx_sources; there is no default render).
- **Publish REFUSES an error-carrying piece (E010).** `publish_piece` gates on the
  checker before it renders: any checker **error** throws (naming the fault) and no
  bundle is written — a piece with errors is not fit for audition. Drive `error_count`
  to zero first; a diagnostic compose to `--out` still renders the faulty surface
  (D015). Warnings do not gate.
- The GitHub snapshot includes the published catalogue and its MP3 recordings. FLAC masters stay local and are gitignored.
- **Rebuild the exhibition** with `tools.cmd publish rebuild`. It discovers numbered bundles under `publish/`
  and takes one brief from each. It keeps slot numbers, gaps and curated bundle names, and pins
  the recorded subject when the brief identifies a draw. Works with movements publish together.
  The command rebuilds the PDF, FLAC, MP3, video and other bundle files and generates both exhibition pages
  in a staging directory beside `D:\downloads\publish`. It installs the new export only when every
  bundle and both indexes succeed. On failure, the output names the failed bundles and staging path.
  A successful rebuild backs up any previous export. Use `tools.cmd publish rebuild --list` to preview the discovered slots.
- **The exhibition page** `publish/index.html`: `tools.cmd publish indexes` (it runs `tools/publish_html.py` on
  the checkout's own venv) rewrites it from
  `tools/publish_page/template.html` (title, explanation, and the markers `<!-- PIECES -->` and `<!-- TUNES -->`),
  one row per `NNN_` bundle: a video.js player on the MP3 (or FLAC for older local bundles), the title, the `.pdf`, the MusicXML (one link per
  movement of a work), the `.brief`. Bundles whose brief names the genre `partite` (variations on a borrowed tune) go in the second
  table; a folder without an index (`publish/_superseded/`) is skipped. Links are relative; the players need the page
  SERVED (`python -m http.server` in `publish/`) or published, since a browser may refuse a `file://` audio source.
  Re-run it after every publish. It writes the French twin `publish/indexfr.html` in the same run, from
  `tools/publish_page/indexfr.html`, its titles translated by `tools/publish_page/florence.yaml` ("<name> en <key>
  <mode>, <consort>"); a phrase missing there stops the run, naming it -- add it to the vocabulary. Each run also
  copies the logo beside the titles, `docs/assets/logo-readme.png` (the README's), to `publish/serenda_logo.png`; a
  template whose `<h1>` does not show it stops the run.

---

## 5. Audition delivery SOP (the full end-to-end)

**Gate before presenting:** the **checker must be clean first (E010)** — a piece
carrying any checker error is not fit for audition and never reaches the ear (the
publish path enforces this). Only then get ALL-CLEAN from **Bob** (perceptual read of
the `.note`) AND **Chaz** (architectural read of the `.trace` + code). Iterate the
generation/fix until all three are clean — never present a piece either persona faults.

**Deliver to `d:/downloads/serenda/<stem>/`** (where `<stem>` = `<genre>_<home_key>_<seed>`).
The delivery channel IS this folder — **not** a chat attachment / `SendUserFile`.
An audition is not "delivered" until the files are in that folder.

**The bundle (eight files):**

| file | source |
|---|---|
| `<stem>.flac` | REAPER render of the `.human.mid` (§3) |
| `<stem>.mid` | the **mechanical** score MIDI (NOT `.human.mid`) |
| `<stem>.trace` | from compose |
| `<stem>.pdf` | from compose (engraved score) |
| `<stem>.mxl` | from compose — **annotated** on a plain compose (§2): the MuseScore-importable score carrying the tonal/chord/`Mod` overlay, for eyeballing the modulations (operator 2026-08-24) |
| `<stem>.note` | from compose (mechanical score) |
| `<stem>.formation` | from compose — the FORMATION line the multi-part blind read gives Bob (below) |
| `<stem>.brief` | from compose — the resolved brief (every compose writes it, §1) |
| `<stem>.lines` | from compose, ONLY where the piece writes one (a ninth file then; *Reading a chord* below) |

**Reading a chord** (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S4.6, S7.1). Rows of a `.note` sharing a
`track` AND an `offset` are ONE hand's chord (a *grip*, vocabulary.md S5), never extra voices. Its LINE is one row: the
upper hand's line is its TOP row, the lower hand's its BOTTOM row (the bass); the rest are grip tones. Where a line is
not the group's lowest row (the scarlatti right hand) the compose names it in `<stem>.lines` (`offset,track,midi`);
with no sidecar every chord's line is its lowest row (every other genre: the duetto's Device D double, the
capriccio's sequence stacks and arioso octaves). The readers:
- `tools\check_piece_cli.py` decodes the sidecar (`output.note_lines.mark_lines`), so it checks the line the compose
  gate checked: on the same arguments the in-memory and the re-read piece give the same faults. Keep the `.lines` with
  its `.note` when you move a piece; without it the CLI reads the right hand's lowest row as its line.
- `tools\research\repetition_cli.py` (`tools\research\repetition_load.py`) reads the rows with chords intact: a lenient superset of the
  line gate (a chord's members only ever make a cell less literal).
- `tools\research\breath_census.py` and `tools\bob_sheet.py` read rows; Bob reads the gesture by the hand convention above
  (`workflow/bob.md`) and is never given the sidecar.
- `tools\research\grip_scan.py` (census and the S11.4 scan) reads through the CLI's decoder.

End-to-end (seed 1000):

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
D=d:/downloads/serenda/prelude_C_1000
python tools/compose.py --genre prelude --home-key C --seed 1000 --out "$D" --render   # .note .formation .mid .human.mid .mxl .ly .pdf .trace .brief .flac
ls "$D"   # verify flac/mid/trace/pdf/mxl/note/formation/brief all present before saying "delivered"
```

`--render` plays the genre's own consort. To audition a different body, either compose with
`--consort <name>` (it changes the engraved piece, §1) or render the `.human.mid` directly
through `reaper_render.py --consort <name>` (§3).

Then run Bob (on the `.note`) and Chaz (on the `.trace`), and only present once both
are clean.

**The multi-part blind read** (docs/Tier3_Design/nvoice_parts.md §8.3; `workflow/bob.md`'s FORMATION line). A
piece in which more than one player sounds is not a read without its FORMATION line, so Bob reads it this way:
one isolated reader per piece, given `workflow/bob.md` and ONE `piece_X.note` -- the composed `.note` copied to a
neutral name, never the `<genre>_<key>_<seed>` stem -- and the piece's line, which the driver wrote beside the
`.note` as `<stem>.formation` when it composed the piece (since the parts core's K9c; a published bundle carries it
too, §4). `tools/bob_sheet.py` assembles the sheet from that sidecar:

```
.venv\Scripts\python.exe tools\bob_sheet.py <dir>\<stem>.note <out_dir> [--name piece_X]
```

It copies the `.note` byte for byte to `<out_dir>\piece_A.note` (`--name` picks another neutral name, never one
carrying the stem), writes the prompt below with the path and the line filled in to `<out_dir>\piece_A.prompt.txt`,
and prints it. It REFUSES a piece with no `.formation` (composed before K9c: compose it again -- the line is never
written by hand nor rebuilt from the `.brief`), a piece of ONE part (the solo protocols of §1 read those), and an
existing file. `tools\print_formation_line.py <piece.brief>` still prints the line a `.brief` resolves to, from the
same function; the read takes the piece's own sidecar. The prompt, verbatim: *"You are BOB. Read
`<repo>/workflow/bob.md` first. Then read ONE piece, `<path>/piece_X.note` (CSV
offset,midi,duration,track,bar,beat,pitch). Its score information: `<the formation line>`. Read EVERY note, bar by
bar. Open no other file and do not search the disk. Answer bob.md's questions, faults most serious first, each
with its 1-based bars."* The line in the prompt is the one piece of information beyond the notes. At a stage's
gate a moved piece and its pre-stage piece are read under the SAME prompt (a fault in both is inherited). The
SOLO protocols of the violin and cello preludes (§1) are NOT this one and are unchanged: for one part the line adds
nothing to "unaccompanied <instrument>".

---

## 6. Producing the `.brief` outside `--publish`

A plain compose **does** write a `.brief` beside the `.note` -- §1's table is
correct and this section's old "only `--publish` writes a `.brief`" was wrong
(verified 2026-08-15: a plain `--out` compose emitted one). Use the recipe below
only to resolve a brief WITHOUT composing -- to inspect what a genre/seed would
produce, or to rebuild a `.brief` missing from a delivery folder. Save the recipe as a file (a session: its
scratchpad; never a heredoc, operator 2026-09-30) and run it from the worktree root with the checkout's own python,
`.venv\Scripts\python.exe resolve_brief.py` (adjust genre/key/seed/bars):

```python
import sys, dataclasses
from pathlib import Path
sys.path.insert(0, "src"); sys.path.insert(0, ".")
from driver_scoring import GENRES_DIR, AFFECTS_DIR
from brief.brief_resolver import resolve
from brief.brief_dump import dump_brief

GENRE, KEY, SEED, BARS = "prelude", "C", 1000, None   # BARS = your --bars, or None
brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                brief={"genre": GENRE, "home_key": KEY, "seed": SEED})
if BARS is not None:
    brief = dataclasses.replace(brief, schedule_bars=BARS)
out = Path(f"d:/downloads/serenda/{GENRE}_{KEY}_{SEED}/{GENRE}_{KEY}_{SEED}.brief")
dump_brief(brief, out, drawn_subject=None)   # nothing composed, so no subject was drawn
print("wrote", out)
```

`dump_brief(brief, path, drawn_subject=...)` serialises the resolved `ResolvedBrief`
to YAML with alphabetical keys. Fractions are written as strings and tuples as lists.
`drawn_subject` names the committed library subject the piece played (`ComposeResult.drawn_subject`).
`subject_stem` records the pin requested with `--subject` and is null for a seed draw.
This recipe resolves the brief alone, so `drawn_subject` is null.

---

## 6a. The gesture floor (is a composed SET inside Bach's region?)

A floor, never a score (`docs/Tier3_Design/gesture_floor.md`). It judges a SET of at least ten
two-voice pieces, so compose them into ONE `--out` directory first (§1; every `.note` there
needs its `.brief`), then, reading the corpus DBs in the MAIN checkout:

```bash
.venv/Scripts/python.exe tools/analysis/gesture_floor_cli.py --corpus D:/projects/serenda/corpus --composed <dir> --against telemann,handel,pachelbel,vivaldi,rameau
```

Exit 0 = PASS, 1 = FAIL. The report leads with the verdict, then NEAREST (every region's centre
distance), INSIDE (the set's centre shift against Bach's farthest genre, and the genres that set
it) and the features that carry the distance, largest first. The roster above is every legacy
DB with at least ten two-voice pieces; a smaller region is refused, never judged. To reproduce
the floor's measurements (the ruler battery on canonical.db, and all four rules on known sets):

```bash
.venv/Scripts/python.exe tools/analysis/gesture_floor_measure.py --corpus D:/projects/serenda/corpus --against telemann,handel,pachelbel,vivaldi,rameau
```

---

## 6a2. The N-voice prelude S0 plan census (N=2)

A MEASUREMENT over HEAD's plan data, never a gate (`docs/Tier3_Design/prelude_voices.md` §10 S0). It
builds each plan of `data/mined/nvoice/plan_census_2v/plan_population.yaml` once, by a tools-side mirror of
`compose`'s plan prefix (no render), measures items (i)-(viii) and re-stages every artefact of that folder.
It reads the registration beside it first and refuses one it does not implement; it refuses to run on a
dirty draw path (`src/`, `data/`). About two minutes for the 82 plans:

```bash
.venv/Scripts/python.exe tools/research/census_nvoice_plans.py
```

Exit 0 always; the verdicts are `predictions.yaml`, the refused plans `negative_results.yaml`. `--topic
<dir>` (under `data/` or `output/`) runs a copy of the registration and population instead. Re-prove the
plan mirror (plan-equal to a real compose, one seed per genre) whenever compose's plan prefix changes.

---

## 6a3. The part kinds' Bach calibration (`part_fusion`, `part_collision`)

A MEASUREMENT, never a gate (`docs/Tier3_Design/nvoice_parts.md` S5.4; `checker_bach_calibration.md`, the K9d head
note). It runs the checker's ruler core on the parts census's clock over every measured movement of the reviewed part
map, reports each class per composer (Bach the calibration, the legacy DBs evidence only), and ASSERTS the hard check
(BWV 1039/2 census bars 6-15 fire neither kind; a failure prints the notes at whole notes 10.25-10.75 and stops). The
bounds come from the named shipped formation. From the worktree, reading the main checkout's corpus; about ninety
seconds:

```bash
.venv/Scripts/python.exe tools/research/nvoice_part_kinds_calibration.py --corpus D:/projects/serenda/corpus --bounds-from trio_3 --listed trio_sonata,obbligato
```

It writes `data/mined/nvoice/part_kinds_calibration/calibration.yaml`: the per-class rows with every hit by movement
and 1-based census bar, every attack rule 2 exempted with the bass's two pitches, the same-language check of the
checker's fused bars against the census's own, and the 6/4-type movements under both beats.

---

## 6a4. The subject library's mines and Bob's bare-subject sheets

`docs/Tier3_Design/subject_quality_first.md` (2026-09-29). **The heads and spin mine** re-mines J.S. Bach's
opening heads voice-faithfully and his spin census, writing BOTH `data\mined\_corpus\subject_heads.yaml` and
`data\mined\_corpus\subject_spin.yaml` (their keys: `data\mined\_corpus\_readme.md`). Run it from a WORKTREE
against the main checkout's corpus, which it opens read-only; about 32-38 s:

```
.venv\Scripts\python.exe tools\research\mine_subject_openings.py --db D:\projects\serenda\corpus\canonical.db
```

`--out-dir` defaults to `data\mined\_corpus`. It reads both tables back through the library's own loaders
(`counterpoint.subject_heads_library`, `counterpoint.spin_table`, and `counterpoint.subject_endings` for
`subject_spin.yaml`'s `endings` and `close` sections -- Bach's subject endings by opening degree, ruling E1, and
how he reaches his last note, addendum A5), so a table the library would refuse fails here, and prints the numbers
the design predicts (heads by selection, skips, distinct shapes and rhythms, where the heads start in the bar, the
class prior and 12-slot schedule, the spin headlines and diagnostics per head length, Bach's ending shares and the
library's ending weights over all seven degrees, the close by kind, approach and value pair). Two runs are
byte-identical. Both tables are read live -- the class prior orders every sweep frame, and the library subject
composer draws its heads, operation chain and close from them -- so a re-mine that moves either re-orders the library and
moves the subjects that the historical composer census generates.

**The library composer's census** (`tools\subject_library_census.py`, subject_quality_first.md P6 verification
item 2 and addendum A11). It composes compose_batch's own units -- seeds 0-99 x C / Am x openings 1 / 5 x the
12-slot library schedule for each frame length, in parallel worker processes (BLAS
threads capped; the operator's 32 workers, capped by the cpu count and by the free commit above an 8 GB reserve),
and prints every stop rule with its verdict (STOP / pass) beside the number, and the diagnostics against Bach
(no-subject rate by class and refusal cause, re-strike sites, the fault ledger, the A7 refusals, distinct operations
per band, the first operation, SEQ steps against their own expectation, holds, ambitus, notes, the close and the
ending, broken chords, twins, distinct heads, the metre). About 35 s for both frame lengths; two runs are
identical. A STOP returns the change to design, never to a knob.

```
.venv\Scripts\python.exe tools\subject_library_census.py [--bars 1 2] [--units 100] [--workers 32]
```

**Bare-subject sheets for Bob** (`tools\bob_subject_sheet.py`, the calibration and gate reads). Each selected
manifest row becomes ONE single-track `.note` -- the subject alone, exactly as its demo sounds it -- under an
unguessable token; the KEY mapping tokens back to rows goes to a CSV OUTSIDE the read folder. Give it a FRESH,
EMPTY read folder (a non-empty one is refused, so the folder holds nothing but the sheets), a key path outside it
(a key inside it, or an existing key, is refused), and one of two selections:

```
.venv\Scripts\python.exe tools\bob_subject_sheet.py --manifest data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --span subjects --first 12 --out <read folder> --key <key.csv outside it>
.venv\Scripts\python.exe tools\bob_subject_sheet.py --rows <rows.csv> --out <read folder> --key <key.csv outside it>
```

`--span` is `prizes` or `subjects`; `--rows` names rows by a `manifest,stem` header, so one read may span several
manifests, and any further column rides into the key verbatim. The key's columns are `token, manifest, stem,
head_class, notes, faults` (the fault ledger's live recount, `;`-joined), then the carried ones. The tool writes no
prompt file (the read folder must hold only the sheets): brief Bob per `workflow\bob.md`, blind, perceptual
vocabulary only -- per file, *would you develop it as a subject; where does it go; what fault, if any*; per sheet,
*is this material fit for a library a composer draws from, and why*. Score his answers against the key afterwards.

---

## 6a5. The breath report and its census (how long the motion runs unbroken)

A MEASUREMENT in mode `report`, never a fault and never a gate (`docs/Tier4_Specs/breath_report.md`; stage BR of the
N-voice parts lane). It reads his 30-second rule on the finished surface: the stretches of unbroken motion between
interruptions (a runner rest of a quaver or more, a general hold of a felt beat, an articulated arrival), in seconds
at the `.brief`'s `tempo_bpm` -- never the playback `--tempo` -- every stretch past 30 s with its excess, one past
the 65 s ceiling flagged `OVER 65 s`, and every planned phrase breath no interruption marks named `missed`.

**Per piece, in the `.trace`:** the driver traces one line beside the gate, `Breath report (report, never gating):
q=<bpm>; <n> stretches; longest <s> s = <bars> bars = <crotchets> crotchets, b<bar>.<beat>-b<bar>.<beat>; past 30 s:
...; planned breaths <n>, missed <bars or none>`. It reaches every `.trace`: at the end of a flat trace (the arch,
the imitative, canon and solo-line genres), after the FAULTS / SCORES footer of a device walk's tree (the
prelude); in both, before the REGISTER block.

**Over a Q1 root (every genre), or one compose's folder:** read-only, a few seconds for the whole of Q1:

```
.venv\Scripts\python.exe tools\research\breath_census.py D:\q1\<root> [--pieces] [--json <rows.json>]
```

It prints a table per genre over distinct pieces (by `.note` md5): pieces, the longest stretch's median and maximum
in seconds (and which piece), the pieces with a stretch past 30 s and past 65 s, the planned breaths and those
missed. `--pieces` adds every piece's report line, `--json` one row per composed piece for a comparing script. It
reads each piece's `.note`, `.brief` and `.trace` (the texture's runner turns and the `L2br Breath b..` lines); no
genre is labelled one arc. Exit 0 always.

---

## 6a6. The swell co-run mine (A3b.0)

What each mined swell of `data\mined\motion_preludes\break_grammar.yaml` is made of -- an ornament, a figure fill or a
co-run, which actuator is the figure and which joins it, the co-run's per-bar classes (B / F / C), its relation and
sign -- written to `data\mined\motion_preludes\swell_corun.yaml` (keys: `data\mined\_readme.md`). Read-only on the
main checkout's corpus, a few seconds:

```
.venv\Scripts\python.exe tools\research\mine_swell_corun.py --db D:\projects\serenda\corpus\canonical.db
```

Its rules are its docstring, stated before the first run. Two runs are byte-identical.

---

## 6b. Compose on YOUR OWN subject (import a `.mid`)

Write a subject in your notation program, export it as a single unaccompanied line, and the DCP
machinery gives it a certified countersubject, an answer and (on request) a CS2 — after which a
piece can be composed on it like any library subject. The subject is FROZEN, exactly as a composed
one is; only the countersubject is solved, so your line comes back note for note.

```
.venv\Scripts\python.exe tools\machine_lock.py run --label "import mine" -- .venv\Scripts\python.exe tools\dcp\dcp_subject_import.py --midi data\counterpoint\imported\_sources\mine.mid --key C --name mine
```

The `.mid` must sit in `data\counterpoint\imported\_sources\` (an out-of-repo path is refused, so the
row stays reproducible). `--key` is the key the `.mid` was written in (major is the bare root, minor
appends `m`); the stored subject is keyless. Add `--voices 3` for CS2, `--head-notes N` to say where
the head ends (it decides whether the answer comes out tonal or real), `--bars N` if the derived bar
count is wrong, `--demos N` for how many to render and hear. The skeletons the subject admits, and
the rows CS2 layers onto, are independent, so they solve on `--workers` processes (default the
hardwired 16; the result is the serial run's whatever the count) -- a pool, so it runs under the
machine lock as above.

One import writes one subject and a RANKED SHORTLIST of countersubjects for it —
`import_mine_00` best first — into `data\counterpoint\imported\<frame>\`. Listen to the demos,
then compose on the one you like:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --seed 1000 --subject-library imported --subject import_mine_00
```

**A partite on your tune** (docs/Tier3_Design/partite_genre.md): import it into the LINE frame
(`--invertible false`; `--harmonic-rhythm half_bar` when its last bar closes 2-1 inside one bar), then
compose with a brief naming `genre: partite`, the tune's `metre`, `subject_length_bars`,
`subject_library: imported` and `subject_stem: import_<name>_00` (only the tune is read; the partite
composes every line itself):

```
.venv\Scripts\python.exe tools\compose.py ..\_prompts\scarborough8_partite.brief.yaml --seed 1000 --out output\partite
```

Or skip the import: put the tune's `.mid` in `data\counterpoint\imported\_sources\` and name it in the brief
with `tune: <name>`; the `.mid` declares its key by its own key signature (partite_genre.md S13). No countersubject is
solved, so the fugal refusals below do not apply: it may open on any degree, and on a pick-up padded into a
bar 1 of its own (the tune proper on bar 2's downbeat).

```
.venv\Scripts\python.exe tools\compose.py ..\_prompts\<tune>_partite.brief.yaml --seed 1000 --out output\partite
```

The imported tree is PIN-ONLY (no blind seed draw reaches it) and it ACCUMULATES, so a second
import does not disturb the first and a re-sweep of the committed library cannot delete either.
Re-importing the same `--name` replaces its own rows and nothing else.

**What it will refuse**, each naming its own fix: two notes sounding at once, notes on two
channels, an anacrusis, an onset off the 1/16 grid, a line running past its frame, an opening
degree other than 1 or 5, an ambitus beyond a twelfth, and -- the two that are about harmony, and
are reported apart because their fixes differ -- a close that fits no skeleton's final slot, or a
note no skeleton can SPELL (a chromaticism the diatonic legal set cannot carry).

Your subject picks its own harmony: every skeleton is enumerated with its FINAL slot drawn, not
pinned to V, so a line that cadences onto its tonic has somewhere to live. **A non-4/4 subject
imports AND composes**, for any x/4 metre: the countersubject mine's per-beat tables are the
CROTCHET beat, so 3/4 and 2/4 draw from the same pool 4/4 does (#0493). A denominator other than
4 -- 6/8's beat is a dotted crotchet -- still refuses, naming the table. Pinning an imported
subject in another metre needs a BRIEF, because `--subject` alone resolves in the genre's own
frame and will not find it:

```yaml
genre:               invention
home_key:            Dm
seed:                1000
metre:               [3, 4]
subject_length_bars: 4
subject_stem:        import_mine_00
subject_library:     imported
``` Everything *else* the composer checks (six notes, two note values before the close, no
augmented second, no oscillation) is REPORTED and not enforced — it is your subject.

**Do not expect a prize.** A grail turns up in 0.04% of swept pairs; yours will almost certainly
list as `ordinary`, which is not a failure. Full detail: `data\counterpoint\imported\_readme.md`.

## 7. Log the work

After the pipeline + Bob/Chaz checkpoint, write ONE activity-log entry (body on
stdin — never hand-edit the log; `log.py` stamps a unique filename so parallel
branches never conflict). Call the tool's `.py` directly with the checkout's venv
python — a bare/`cmd //c` `.cmd` is not found from a tool shell (CLAUDE.md
Environment/Shell):

```bash
echo "what changed, what was auditioned, the verdict" | .venv/Scripts/python.exe workflow/tools/log.py "Short title"
```

(The `.cmd` wrapper — `.\log.cmd "Short title"` — is the operator's interactive form.)
