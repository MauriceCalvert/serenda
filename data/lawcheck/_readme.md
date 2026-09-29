# lawcheck

**Config data for the law source checkers.** One file per checker in
`workflow/tools/lawcheck/`. These are consumed by the lawcheck tooling (run over `src/` at the
commit gate), NOT by the compose pipeline. All live at `data/lawcheck/` and are found via
`Path(__file__).resolve().parents[3]` from the checker module (`workflow/tools/lawcheck/*.py`
-> repo root -> `data/lawcheck/`).

## r1_units.yaml — the L028 name classifier

Loaded by **`workflow/tools/lawcheck/r1_units.py`** (`load_unit_registry`, cached by path).
L028 forbids dimensionally-nonsense arithmetic (e.g. a duration divided by a ratio); the
checker classifies each identifier by name and flags bad combinations. Classification runs
against the identifier's **last dotted segment, lowercased, in declaration order — first match
wins**; each pattern is a shell glob (fnmatch), never a regex. No match yields `none` (unit)
or `plain` (role).

- `schema_version` — an int (currently `1`); the file's version stamp.
- **UNIT spans** — each key is a unit, its value a list of glob patterns. The classifier
  returns the first span whose pattern matches. ORDER IS LOAD-BEARING (a density name is
  usually also a bar name, so `density` must precede the catch-all `time`). The spans, in the
  order the file declares them:
  - `dimensionless` — conversion factors and declared ratios (`*_ratio`, `*_share`, `*_pos`,
    `ticks_per_quarter`, ...). Not a quantity.
  - `density` — `density`, `*_density`, `notes_per_bar` and kin.
  - `tempo` — `bpm`, `*_bpm`, `tempo`, `*_bpm_per_*`.
  - `notes` — attack/onset/note counts, `period`, `cycle` and kin.
  - `metre` — `metre`, `time_num`, `time_den`, `metre_authority`.
  - `time` — LAST and broadest: `bar`, `*_bars`, `onset`, `duration`, `span`, `beat`,
    `start`/`end`, ... Nothing above it is shadowed because it is consulted last.
- **ROLE spans** — `index` and `total`, same glob-list form, classifying an identifier's role
  (`bar_idx`, `*_index`, `seed` -> index; `total_bars`, `n_bars`, `*_total` -> total).
  Unmatched -> `plain`. The bare loop names `i`/`j`/`k` are deliberately absent (see the file's
  own comment) — a genuine slot clock spelled `i` is caught by L028b3, which ignores the role
  span.

## musical_fields.yaml — the L029 field registry

Loaded by **`workflow/tools/lawcheck/check_l029.py`** (path
`.../data/lawcheck/musical_fields.yaml`). L029 forbids a hardcoded literal on a field that
encodes a musical DECISION the planner should draw per piece from the corpus. `check_l029`
flags a literal assigned (by assignment or keyword arg) to any registered field unless the
value comes from a draw or the line carries a `# lawcheck: L029 <reason>` justification.

- **`fields`** — a list of field names, the governed set. Whether a field belongs here is a
  review-gate, not a query (E007): the list starts narrow and widens as the checker catches
  real sites. Current members are the five `ModelKnobs` (`subject_length_bars`,
  `inversion_distances`, `stretto`, `opening_degree`, `archetype_bias`; `codetta` left with its
  retired knob, 2026-09-15, #0375) plus the
  per-piece axes `density`, `contour`, `surface_rhythm`, `register`. `gait` is deliberately
  absent (excised, axes.md S3a); `surface_rhythm`/`register` are listed though no genre sets
  them yet, so the first site to set one is forced to draw it.

## technique_names.yaml -- the M009 technique allowlist

Loaded by **`workflow/tools/lawcheck/check_m009.py`**. M009 forbids a module named for a genre;
the checker finds candidates mechanically (a module filename segment equal to a single-word
`data/genres/` stem), and this file answers the one question it cannot: whether that word names
a TECHNIQUE (legal) or a GENRE. A listed segment passes. Whether an entry is classified
correctly is a named review-gate (E007); the file's own header states the criterion.

## m011_known_sites.yaml -- the M011 known sites

Loaded by **`workflow/tools/lawcheck/check_m011.py`**. M011 forbids engine code (`src/`) naming
an instrument: a string literal equal to a `data/instruments/` stem or a keyboard's actuator name
(`right_hand`, `left_hand`), or naming an instrument's file (`<stem>.yaml`, alone or ending a path;
operator 2026-09-29), is the violation. The law is not retroactive, so this file lists, per
module, the literals it named on the day the lint landed (the parts core's K0); the lint admits
exactly those. It only shrank: each build stage that converted a site deleted its line in the same
commit, and the parts core's K10 converted the last two (`annotation/build_header.py`,
`exordium/exordium_octave.py`; `docs/Tier3_Design/nvoice_parts.md` S10.6 items 120, 128), so it is
EMPTY and stays empty. Never add to it.

- `schema_version` -- an int (currently `1`).
- `sites` -- a mapping of repo-relative module path to the list of literals it may still name:
  `{}` now. An empty mapping is written `sites: {}`; a bare `sites:` parses as None and the lint
  refuses it.
