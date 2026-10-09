export const meta = {
  name: 'analysis-opening',
  description: 'Opening-grammar analysis of a genre-coherent work-set: profile each opening, cluster archetypes, mine vocabulary lenses, survey reuse, adversarially verify. Address-driven (args = {repo_root, slice}); no frozen tables, no payload by value.',
  phases: [
    { title: 'Roster', detail: 'read the slice roster and its sample off disk' },
    { title: 'Profile', detail: 'one agent per SAMPLED opening' },
    { title: 'Taxonomy', detail: 'cluster openings into distinct archetypes' },
    { title: 'Vocabulary', detail: 'head-gesture / two-voice / rhythm / harmony / plagiarism lenses' },
    { title: 'Reuse', detail: 'minimal code delta over existing models/idioms' },
    { title: 'Verify', detail: 'adversarial check of the picks against raw notes' },
  ],
}

// ---- args: the ADDRESS of a slice, never its bytes (#0276) ----
//
// This took the whole payload by value: `args` WAS args.json, so 60KB of feature floats
// and absolute paths had to be materialised in the caller's context and re-emitted
// verbatim into the launch, twice at `grammar` depth. That is hand-transcription with no
// downstream check (dossier.py validates the RESULT, never the input), and it made every
// slice the harness was built for -- preludes 92, chorales 83, fugues 142 -- unreachable.
//
// Two keys now, and the launch is O(1) in slice size forever. The three `{id -> path}`
// maps were pure addressing over the roster and are rebuilt below; the feature rows are
// read by the AGENTS that use them, which have file tools, so nothing is copied through a
// model. `src/analysis/workflow_args.py` is the layout's one definition -- the paths spelt
// here must match `payload_path` there, and `load_args` is what proves they do.
const A = (typeof args === 'string') ? JSON.parse(args) : (args || {})
const ROOT = A.repo_root
const SLICE = A.slice || A.workset
if (!ROOT || !SLICE) throw new Error('opening.js: args is {repo_root, slice} -- the ADDRESS of a mined slice, not its payload. Check the folder first with `python tools/analysis/workflow_args_cli.py --slice-dir data/mined/<slice>`, which prints exactly this value.')
const LABEL = A.label || SLICE
const DIR = `${ROOT}/data/mined/${SLICE}`
const ARGS_JSON = `${DIR}/args.json`
const openingPath = (n) => `${DIR}/payload/opening/${n}.note`
const featsPath = (n) => `${DIR}/payload/feats/${n}.json`

const PARSE = 'A .note file is a text score: `## key value` header lines (timenum/timeden = metre, tracks) then a CSV whose columns are offset,midi,duration,track,bar,beat,pitch,lyric. All times are in WHOLE notes (0.0625=16th, 0.03125=32nd, 0.125=8th, 0.25=quarter, 0.5=half, 1=whole). Distinct `track` values are separate voices/hands; group by track to read each line. Same offset across tracks = simultaneity. A pitch recurring at successive offsets in one voice = a pedal/axis tone. The home key comes from the ANCHOR below where one is given; the header carries no reliable key of its own.'

// The mechanical features, READ by the agent rather than pasted into its prompt. The row is
// a small JSON object beside the movement's own .note file, so the script carries none of
// them and none can be mangled in transit.
const FEATS = 'Your movement\'s mechanical FEATURE ROW is a small JSON object at the path given above. It holds: `key`/`mode` and `key_auth` (the corpus authority that states them -- see the ANCHOR below); `metre`; `homo` (homorhythm 0=independent, 1=locked); `curr` (fastest currency); `run` (running share); `axis` (treble axis share) and `ped` (longest treble pedal run); `bassstep`/`bassleap` (bass interval shares); `imit` (imitation lag in whole notes, `null` where none was measured -- that is "not measured", never zero); `treb`/`bass`/`unnamed` (onset counts in the treble stream, the bass stream, and NEITHER, over this 128-note window); and the catalogue address `cat`/`num`/`ord`/`title`/`genre`/`work_genre`. It is a GUIDE, not gospel: verify every claim against the notes, and say so where they disagree.'

// The home key the CORPUS states, with the authority that states it (#0255). The condition
// used to live in the script, which meant the script needed the feature table; it is the
// agent's now, applied to the row it has just read. Empty `key_auth` -- the corpus states
// no key for that movement -- is the ONLY case where home_key/mode are the agent's own.
const ANCHOR = 'ANCHOR -- THE HOME KEY IS THE CORPUS\'S, NOT YOURS. If the feature row carries a non-empty `key_auth`, then `key` + `mode` are what the corpus STATES about this movement on that authority: report them unchanged as home_key/mode and do NOT re-derive them from the notes. If the notes disagree with them, say so in distinctive_features rather than overriding it. Only where `key_auth` is the empty string does the corpus state no key, and only there are home_key and mode your own judgement from the notes.'

const ROSTER_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['nums', 'sample', 'opening_files'],
  properties: {
    nums: { type: 'array', items: { type: 'integer' }, minItems: 1 },
    sample: { type: 'array', items: { type: 'integer' }, minItems: 1 },
    opening_files: { type: 'integer' },
  },
}
const PROFILE_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['num', 'home_key', 'mode', 'metre_feel', 'head_gesture', 'voice_relationship',
    'rhythmic_currency', 'figuration_cells', 'bass_character', 'harmonic_opening',
    'distinctive_features', 'texture_label'],
  properties: {
    num: { type: 'integer' },
    home_key: { type: 'string' },
    mode: { type: 'string', enum: ['major', 'minor'] },
    metre_feel: { type: 'string' },
    head_gesture: { type: 'string' },
    voice_relationship: { type: 'string' },
    rhythmic_currency: { type: 'string' },
    figuration_cells: { type: 'array', items: { type: 'string' }, maxItems: 5 },
    bass_character: { type: 'string' },
    harmonic_opening: { type: 'string' },
    distinctive_features: { type: 'array', items: { type: 'string' }, maxItems: 4 },
    texture_label: { type: 'string' },
  },
}
const ARCHETYPE = {
  type: 'object', additionalProperties: false,
  required: ['name', 'defining_traits', 'members', 'exemplars', 'contrast_axis'],
  properties: {
    name: { type: 'string' }, defining_traits: { type: 'array', items: { type: 'string' } },
    members: { type: 'array', items: { type: 'integer' } },
    exemplars: { type: 'array', items: { type: 'integer' }, maxItems: 2 },
    contrast_axis: { type: 'string' },
  },
}
const PICK = {
  type: 'object', additionalProperties: false,
  required: ['archetype', 'why_distinct', 'home_key', 'mode', 'metre', 'tempo', 'exemplars', 'model_hint'],
  properties: {
    archetype: { type: 'string' }, why_distinct: { type: 'string' }, home_key: { type: 'string' },
    mode: { type: 'string', enum: ['major', 'minor'] }, metre: { type: 'string' },
    tempo: { type: 'integer' }, exemplars: { type: 'array', items: { type: 'integer' }, maxItems: 3 },
    model_hint: { type: 'string' },
  },
}
const TAXONOMY_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['archetypes', 'three_picks', 'rationale'],
  properties: {
    archetypes: { type: 'array', items: ARCHETYPE },
    three_picks: { type: 'array', items: PICK, minItems: 3, maxItems: 3 },
    rationale: { type: 'string' },
  },
}
const VOCAB_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['lens', 'classes', 'summary'],
  properties: {
    lens: { type: 'string' },
    classes: { type: 'array', items: {
      type: 'object', additionalProperties: false,
      required: ['name', 'description', 'evidence', 'plagiarism_note'],
      properties: {
        name: { type: 'string' }, description: { type: 'string' },
        evidence: { type: 'array', items: { type: 'integer' } }, plagiarism_note: { type: 'string' },
      },
    } },
    summary: { type: 'string' },
  },
}
const REUSE_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['picks', 'shared_notes'],
  properties: {
    picks: { type: 'array', items: {
      type: 'object', additionalProperties: false,
      required: ['archetype', 'composition_model', 'idioms', 'reused_verbatim', 'minimal_new_code', 'sloc_estimate', 'risks'],
      properties: {
        archetype: { type: 'string' }, composition_model: { type: 'string' },
        idioms: { type: 'array', items: { type: 'string' } },
        reused_verbatim: { type: 'array', items: { type: 'string' } },
        minimal_new_code: { type: 'string' }, sloc_estimate: { type: 'integer' }, risks: { type: 'string' },
      },
    } },
    shared_notes: { type: 'string' },
  },
}
const VERDICT_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['archetype', 'verdict', 'evidence', 'correction'],
  properties: {
    archetype: { type: 'string' }, verdict: { type: 'string', enum: ['CONFIRMED', 'PARTIAL', 'REFUTED'] },
    evidence: { type: 'string' }, correction: { type: 'string' },
  },
}

// ---- Phase 0: the roster and the sample -- the ONLY things that cross into the script ----
//
// A script cannot list a directory, so the movement ids must be read for it. That is 92
// integers rather than 60KB, and they are the only values here a model copies -- so the
// roster is cross-checked against a source the agent did not read (the number of files
// actually present), and the sample against the roster. A dropped or invented id changes a
// count, and the run stops instead of quietly analysing 91 of 92 movements.
//
// `sample` is the movements the PER-MOVEMENT phase reads (#0277). It is chosen in Python,
// deterministically, to span the slice's texture space -- see `spanning_sample` in
// `src/analysis/workflow_args.py`. The script does not choose it and must not: the choice
// is a measurement over the feature table, and putting it here would either need the table
// back by value or make a model pick the sample it is about to analyse.
phase('Roster')
const roster = await agent(
  `Read the JSON file ${ARGS_JSON} and return its \`nums\` and \`sample\` arrays VERBATIM: every element of each, in the order the file holds them. Do not truncate either, do not summarise, do not re-order, do not add or remove an element. These are corpus movement ids and one wrong digit addresses different music.\n\n` +
  `Separately, LIST the directory ${DIR}/payload/opening/ and return how many \`.note\` files it holds as \`opening_files\`. Report what you actually counted -- do NOT adjust any answer to make the others agree. They are cross-checked, and a disagreement is the signal that something is wrong with the slice folder.\n\n` +
  `Return nothing else. In particular do NOT read or return the \`feats\` array: the agents that need a feature row open it themselves.`,
  { label: 'roster', phase: 'Roster', schema: ROSTER_SCHEMA },
)
if (!roster) throw new Error(`opening.js: the roster agent returned nothing, so the slice roster in ${ARGS_JSON} was never read. Nothing downstream can proceed without it.`)
const nums = roster.nums
const ascending = (a) => a.every((n, i) => Number.isInteger(n) && n > 0 && (i === 0 || n > a[i - 1]))
if (!ascending(nums)) {
  throw new Error(`opening.js: the roster read from ${ARGS_JSON} is not a strictly ascending list of positive movement ids, which is what the payload writes and what a faithful read returns: ${JSON.stringify(nums)}`)
}
if (nums.length !== roster.opening_files) {
  throw new Error(`opening.js: ${nums.length} movement ids read from ${ARGS_JSON}, but ${roster.opening_files} .note files in ${DIR}/payload/opening/. Either the read lost ids or the slice folder is incomplete -- run \`python tools/analysis/workflow_args_cli.py --slice-dir data/mined/${SLICE}\` to find out which.`)
}
const sample = roster.sample
if (!ascending(sample)) {
  throw new Error(`opening.js: the sample read from ${ARGS_JSON} is not a strictly ascending list of positive movement ids: ${JSON.stringify(sample)}`)
}
const stray = sample.filter((n) => !nums.includes(n))
if (stray.length) {
  throw new Error(`opening.js: the sample names movement(s) ${stray} the roster does not, so the two were read from different runs -- or the read mangled one. Check the folder with \`python tools/analysis/workflow_args_cli.py --slice-dir data/mined/${SLICE}\`.`)
}
const coverage = { roster: nums.length, profiled: sample.length }
log(`roster: ${nums.length} movements of ${LABEL}; profiling ${sample.length}`)

// ---- Phase 1: profile each SAMPLED opening (barrier: taxonomy needs all of them) ----
//
// The profiles stay HERE. They are consumed by the taxonomy and lens phases below and by
// nothing else -- `dossier.py` has never rendered one -- and returning them cost 70KB of
// the inventions' 154KB result, ~4.7KB per movement, through the caller's context (#0277).
phase('Profile')
const profiles = (await parallel(sample.map((n) => () =>
  agent(
    `You are analysing ONE opening from ${LABEL} (piece ${n}, first <=128 notes only -- do NOT speculate past the extract).\n\n` +
    `Read the .note file: ${openingPath(n)}\n\n${PARSE}\n\n` +
    `Read your feature row: ${featsPath(n)}\n\n${FEATS}\n\n${ANCHOR}\n\n` +
    `Produce a rigorous structural profile of the opening. Take the home key + mode from the ANCHOR rule above; determine them from the notes ONLY where the corpus states none. Describe: the head gesture (bar 1 -- contour, rhythm, texture); the two-voice relationship (imitative/fugato? homophonic melody+accompaniment? bariolage with a repeated inner axis-tone? dialogue/carrier-swap between hands? which hand leads?); the rhythmic currency and any pedal/axis-tone recurrence and its period; 2-5 figuration/motivic cells described ABSTRACTLY (contour + rhythm + function -- NEVER a literal pitch template); the bass character (walking/stepwise vs arpeggiated/leaping vs sustained-pedal vs slow harmonic); the opening harmonic motion (first progression, any sequence/Fortspinnung, tonicisation, cadence within the extract); and the 2-4 most DISTINCTIVE features. End with a concise texture label.`,
    { label: `profile:${n}`, phase: 'Profile', schema: PROFILE_SCHEMA },
  ),
))).filter(Boolean)
log(`profiled ${profiles.length}/${sample.length} sampled openings (slice holds ${nums.length})`)

// ---- Phase 2: cluster into archetypes, pick the 3 most distinct ----
phase('Taxonomy')
const taxonomy = await agent(
  `Structural profiles of ${profiles.length} openings from ${LABEL} follow. These are OPENINGS only, and they are a SAMPLE of ${nums.length} movements chosen to span the slice -- so cluster what is here and do NOT extrapolate a member list beyond the pieces you were given.\n\n` +
  `PROFILES:\n${JSON.stringify(profiles)}\n\n` +
  `The mechanical feature digest for the whole slice is the \`feats\` array in ${ARGS_JSON} -- read it, one row per movement indexed by \`n\`. ${FEATS}\n\n` +
  `Cluster the openings into 3-6 DISTINCT opening-texture archetypes -- groups whose members share a defining textural/contrapuntal manner and differ sharply from other groups. Ground every trait in the profiles/features and cite piece numbers. For each: name, 3-6 defining traits, member numbers, 1-2 exemplars, and the contrast axis.\n\n` +
  `Then SELECT the 3 archetypes MAXIMALLY distinct from one another (so three generated pieces would sound unmistakably different; aim to span a running-figuration manner, a melody+accompaniment manner, and an imitative/contrapuntal manner if the data supports them). For each of the 3 picks: archetype name, why distinct, a concrete home key + mode + metre drawn from actual members, a tempo you PROPOSE for a generated piece (the corpus states none -- E13 drops tempo entire, so this is an authoring choice and not a measurement), 1-3 exemplar numbers, and a model_hint naming the composition manner.`,
  { label: 'taxonomy', phase: 'Taxonomy', schema: TAXONOMY_SCHEMA },
)
log(`archetypes: ${taxonomy.archetypes.map((a) => a.name).join(' | ')}`)

// ---- Phase 3: vocabulary lenses (parallel) ----
const lensSpec = A.lenses || {
  head_gesture: 'the Kopfmotiv / head-gesture vocabulary: how bar 1 announces each piece. Group into head classes.',
  two_voice: 'the two-voice / texture-state grammar: the distinct ways the hands relate (imitation with interval+lag, homophonic melody+accompaniment, bariolage inner-axis, dialogue/carrier-swap, walking-bass, parallel 3rds/6ths). Each a texture-state class with its RH/LH contract.',
  rhythm_figuration: 'the rhythmic + figuration-cell vocabulary: metric palette, running currencies, recurring figuration cells (contour+rhythm+function, abstract not literal), the pedal/axis mechanism. Give figure classes.',
  harmony_tonal: 'the harmonic + tonal opening grammar: opening progressions, sequence/Fortspinnung patterns, tonicisations, cadential shapes within the extract. Give harmonic classes.',
  plagiarism_boundary: 'the dialect-vs-universal / plagiarism boundary: which elements are GENERIC baroque (safe as classes), which are DIALECT (evoke as class only), what a mechanical interval-ngram gate should forbid. Classes labelled generic / dialect / never-reproduce.',
}
phase('Vocabulary')
const vocab = (await parallel(Object.keys(lensSpec).map((L) => () =>
  agent(
    `Lens: ${L}. Analyse ${lensSpec[L]}\n\n` +
    `You have the opening profiles and may re-Read any .note file to check raw notes. They are ${DIR}/payload/opening/<n>.note, one per movement, for n in: ${nums.join(' ')}\n\n${PARSE}\n\n` +
    `PROFILES:\n${JSON.stringify(profiles)}\n\nARCHETYPES:\n${JSON.stringify(taxonomy.archetypes)}\n\n` +
    `Return named CLASSES for this lens. Each: a name, an abstract description (contour/contract/function -- never a literal pitch string), the piece numbers evidencing it, and a one-line plagiarism_note (generic baroque, dialect, or off-limits?). Read at least 3 .note files to ground the classes.`,
    { label: `vocab:${L}`, phase: 'Vocabulary', schema: VOCAB_SCHEMA },
  ),
))).filter(Boolean)

// ---- Phase 4: reuse survey (minimal code delta over existing machinery) ----
phase('Reuse')
const SRC = `${ROOT}/src`
const DATA = `${ROOT}/data`
const reuse = await agent(
  `You map this analysis onto EXISTING Serenda composition machinery to find the MINIMAL new code. Read these source files, then answer.\n\n` +
  `Composition models: ${SRC}/composition_model/base.py + imitative.py, figuration.py, periodic.py, sectional.py, variation.py, ritornello.py\n` +
  `Legality: ${DATA}/taxonomy/legality.yaml ; figuration families: list ${SRC}/figuration/\n` +
  `Example genres: ${DATA}/genres/fantasia.yaml, minuet.yaml, invention.yaml, capriccio.yaml\n\n` +
  `The 3 archetype picks: ${JSON.stringify(taxonomy.three_picks)}\n\n` +
  `For EACH pick map: archetype -> composition_model (imitative/figuration/periodic/variation/sectional/ritornello) -> idiom(s) -> machinery reused VERBATIM -> the minimal NEW code (prefer a genre YAML + a legality entry only; at most ONE small idiom render family; avoid new model code) -> a SLOC estimate -> risks. State where an existing idiom already produces the texture and where it FALLS SHORT. The three picks should use THREE DIFFERENT composition_models if the data allows. Give shared_notes on cross-cutting concerns (metre, instrument profile, plagiarism gate).`,
  { label: 'reuse', phase: 'Reuse', schema: REUSE_SCHEMA },
)

// ---- Phase 5: adversarial verification of the 3 picks ----
phase('Verify')
const verds = (await parallel(taxonomy.three_picks.map((p) => () =>
  agent(
    `Adversarially verify this archetype claim against RAW note rows. Try to REFUTE it.\n\nCLAIM: ${JSON.stringify(p)}\n\n${PARSE}\n\n` +
    `Read the exemplar .note files and check bar-by-bar: does the defining texture hold in the rows? Is the metre/key/mode right? Is it genuinely DISTINCT from the other two picks? Files:\n${(p.exemplars || []).map(openingPath).join('\n')}\n\n` +
    `Return CONFIRMED / PARTIAL / REFUTED with note-row evidence (bar numbers, pitches, durations) and any correction.`,
    { label: `verify:${p.archetype}`, phase: 'Verify', schema: VERDICT_SCHEMA },
  ),
))).filter(Boolean)

// There is no Synthesis phase. It asked an agent to write a prose dossier of the result
// that was about to be returned -- a second readable face for the one `tools/analysis/
// dossier.py` renders deterministically from the same fields, at the cost of an agent and
// ~11KB of return. Across the two slices that ever carried dossiers, the entire downstream
// consumption of that prose was five hand-authored citations in genre YAML and source
// comments, every one of them a cross-piece claim the structured result already states
// (#0277, operator ruling 2026-08-05: "the prose serves no useful purpose").
return { coverage, taxonomy, vocab, reuse, verds }
