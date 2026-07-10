export const meta = {
  name: 'telemann-fantaisie-analysis',
  description: 'Data-driven analysis of the 25 Telemann keyboard-fantaisie openings: profile each, cluster archetypes, mine vocabulary, survey reuse, adversarially verify',
  phases: [
    { title: 'Profile', detail: 'one agent per fantaisie opening' },
    { title: 'Taxonomy', detail: 'cluster 25 profiles into distinct archetypes' },
    { title: 'Vocabulary', detail: 'head-gesture / two-voice / rhythm / harmony / plagiarism lenses' },
    { title: 'Reuse', detail: 'minimal code delta over existing models/idioms' },
    { title: 'Verify', detail: 'adversarial check of the 3 picks against raw notes' },
  ],
}

const _T = 'D:/projects/Barok/barok/source/serenda/samples/telemann/'
const DATA_CANONICAL = {
  1: _T + '12114_36_Fantaisies_for_Harpsichord_TWV33_No_1_in_D_TWV33_1.note',
  2: _T + '12185_twv3302.note',
  3: _T + '12186_twv3303.note',
  4: _T + '12187_twv3304.note',
  5: _T + '12188_twv3305.note',
  6: _T + '12136_36_Fantaisies_for_Harpsichord_TWV33_No_6_in_F_TWV33_6.note',
  7: _T + '12190_twv3307.note',
  8: _T + '12138_36_Fantaisies_for_Harpsichord_TWV33_No_8_in_G_TWV33_8.note',
  9: _T + '12139_36_Fantaisies_for_Harpsichord_TWV33_No_9_in_A_TWV33_9.note',
  10: _T + '12116_36_Fantaisies_for_Harpsichord_TWV33_No_10_in_A_TWV33_10.note',
  11: _T + '12117_36_Fantaisies_for_Harpsichord_TWV33_No_11_in_Bb_TWV33_11.note',
  12: _T + '12118_36_Fantaisies_for_Harpsichord_TWV33_No_12_in_Eb_TWV33_12.note',
  13: _T + '12119_36_Fantaisies_for_Harpsichord_TWV33_No_13_in_C_TWV33_13.note',
  25: _T + '12121_36_Fantaisies_for_Harpsichord_TWV33_No_25_in_F_TWV33_25.note',
  26: _T + '12122_36_Fantaisies_for_Harpsichord_TWV33_No_26_in_D_TWV33_26.note',
  27: _T + '12123_36_Fantaisies_for_Harpsichord_TWV33_No_27_in_E_TWV33_27.note',
  28: _T + '12124_36_Fantaisies_for_Harpsichord_TWV33_No_28_in_G_TWV33_28.note',
  29: _T + '12125_36_Fantaisies_for_Harpsichord_TWV33_No_29_in_G_TWV33_29.note',
  30: _T + '12127_36_Fantaisies_for_Harpsichord_TWV33_No_30_in_C_TWV33_30.note',
  31: _T + '12128_36_Fantaisies_for_Harpsichord_TWV33_No_31_in_A_TWV33_31.note',
  32: _T + '12129_36_Fantaisies_for_Harpsichord_TWV33_No_32_in_A_TWV33_32.note',
  33: _T + '12130_36_Fantaisies_for_Harpsichord_TWV33_No_33_in_B_TWV33_33.note',
  34: _T + '12206_twv3334.note',
  35: _T + '12132_36_Fantaisies_for_Harpsichord_TWV33_No_35_in_Eb_TWV33_35.note',
  36: _T + '12133_36_Fantaisies_for_Harpsichord_TWV33_No_36_in_Bb_TWV33_36.note',
}
const DATA_FEATS = [
  { n: 1, key: 'D', metre: '3/8', tempo: 64, homo: 0.432, curr: '32nd', run: 0.039, axis: 0.16, ped: 1, lhstep: 0.261, lhleap: 0.717, imit: null, rho: 81, lho: 47 },
  { n: 2, key: 'D', metre: '4/2', tempo: 222, homo: 0.653, curr: '16th', run: 0.445, axis: 0.222, ped: 2, lhstep: 0.509, lhleap: 0.491, imit: 14.0, rho: 72, lho: 56 },
  { n: 3, key: 'E', metre: '2/4', tempo: 92, homo: 0.476, curr: '32nd', run: 0.641, axis: 0.22, ped: 2, lhstep: 0.422, lhleap: 0.2, imit: null, rho: 82, lho: 46 },
  { n: 4, key: 'E', metre: '12/8', tempo: 113, homo: 0.507, curr: '16th', run: 0.094, axis: 0.183, ped: 2, lhstep: 0.5, lhleap: 0.482, imit: 0.75, rho: 71, lho: 57 },
  { n: 5, key: 'F', metre: '4/4', tempo: 111, homo: 0.649, curr: '32nd', run: 0.625, axis: 0.23, ped: 3, lhstep: 0.377, lhleap: 0.623, imit: null, rho: 74, lho: 54 },
  { n: 6, key: 'F', metre: '3/8', tempo: 70, homo: 0.41, curr: '16th', run: 0.094, axis: 0.179, ped: 3, lhstep: 0.49, lhleap: 0.51, imit: null, rho: 78, lho: 50 },
  { n: 7, key: 'G', metre: '2/2', tempo: 136, homo: 0.662, curr: '16th', run: 0.367, axis: 0.197, ped: 3, lhstep: 0.536, lhleap: 0.411, imit: null, rho: 71, lho: 57 },
  { n: 8, key: 'G', metre: '3/4', tempo: 113, homo: 0.432, curr: '16th', run: 0.023, axis: 0.176, ped: 4, lhstep: 0.302, lhleap: 0.698, imit: null, rho: 74, lho: 54 },
  { n: 9, key: 'A', metre: '4/4', tempo: 113, homo: 0.513, curr: '32nd', run: 0.047, axis: 0.237, ped: 2, lhstep: 0.078, lhleap: 0.882, imit: null, rho: 76, lho: 52 },
  { n: 10, key: 'A', metre: '3/4', tempo: 75, homo: 0.577, curr: '32nd', run: 0.508, axis: 0.169, ped: 1, lhstep: 0.464, lhleap: 0.536, imit: null, rho: 71, lho: 57 },
  { n: 11, key: 'Bb', metre: '6/8', tempo: 107, homo: 0.549, curr: '32nd', run: 0.453, axis: 0.152, ped: 1, lhstep: 0.012, lhleap: 0.864, imit: null, rho: 46, lho: 82 },
  { n: 12, key: 'Eb', metre: '4/4', tempo: 92, homo: 0.415, curr: '32nd', run: 0.242, axis: 0.232, ped: 1, lhstep: 0.311, lhleap: 0.689, imit: null, rho: 82, lho: 46 },
  { n: 13, key: 'C', metre: '4/4', tempo: 98, homo: 0.41, curr: '32nd', run: 0.188, axis: 0.148, ped: 2, lhstep: 0.412, lhleap: 0.206, imit: null, rho: 61, lho: 35 },
  { n: 25, key: 'F', metre: '3/8', tempo: 106, homo: 0.576, curr: '32nd', run: 0.414, axis: 0.303, ped: 2, lhstep: 0.311, lhleap: 0.689, imit: null, rho: 66, lho: 62 },
  { n: 26, key: 'D', metre: '2/4', tempo: 87, homo: 0.608, curr: '32nd', run: 0.547, axis: 0.149, ped: 2, lhstep: 0.358, lhleap: 0.623, imit: 0.5, rho: 74, lho: 54 },
  { n: 27, key: 'E', metre: '3/8', tempo: 165, homo: 0.554, curr: '16th', run: 0.023, axis: 0.238, ped: 4, lhstep: 0.266, lhleap: 0.656, imit: null, rho: 63, lho: 65 },
  { n: 28, key: 'G', metre: '3/4', tempo: 100, homo: 0.418, curr: '32nd', run: 0.219, axis: 0.179, ped: 2, lhstep: 0.417, lhleap: 0.583, imit: null, rho: 67, lho: 61 },
  { n: 29, key: 'Bb', metre: '4/4', tempo: 73, homo: 0.486, curr: '32nd', run: 0.539, axis: 0.243, ped: 3, lhstep: 0.421, lhleap: 0.439, imit: null, rho: 70, lho: 58 },
  { n: 30, key: 'C', metre: '3/4', tempo: 57, homo: 0.629, curr: '32nd', run: 0.398, axis: 0.229, ped: 1, lhstep: 0.351, lhleap: 0.649, imit: null, rho: 70, lho: 58 },
  { n: 31, key: 'A', metre: '2/2', tempo: 105, homo: 0.515, curr: '16th', run: 0.367, axis: 0.132, ped: 5, lhstep: 0.237, lhleap: 0.729, imit: null, rho: 68, lho: 60 },
  { n: 32, key: 'F#', metre: '4/4', tempo: 90, homo: 0.414, curr: '16th', run: 0.125, axis: 0.172, ped: 2, lhstep: 0.375, lhleap: 0.625, imit: null, rho: 87, lho: 41 },
  { n: 33, key: 'B', metre: '9/8', tempo: 102, homo: 0.353, curr: '32nd', run: 0.102, axis: 0.153, ped: 1, lhstep: 0.452, lhleap: 0.548, imit: null, rho: 85, lho: 43 },
  { n: 34, key: 'D', metre: '6/8', tempo: 92, homo: 0.529, curr: '16th', run: 0.023, axis: 0.221, ped: 3, lhstep: 0.432, lhleap: 0.295, imit: null, rho: 68, lho: 45 },
  { n: 35, key: 'Eb', metre: '4/4', tempo: 94, homo: 0.271, curr: '32nd', run: 0.383, axis: 0.146, ped: 2, lhstep: 0.581, lhleap: 0.355, imit: null, rho: 96, lho: 32 },
  { n: 36, key: 'Bb', metre: '3/4', tempo: 80, homo: 0.439, curr: '32nd', run: 0.102, axis: 0.195, ped: 2, lhstep: 0.644, lhleap: 0.356, imit: null, rho: 82, lho: 46 },
]

const _A = (typeof args === 'string') ? JSON.parse(args) : (args || {})
const canonical = _A.canonical || DATA_CANONICAL
const feats = _A.feats || DATA_FEATS
const nums = Object.keys(canonical).map(Number).sort((a, b) => a - b)
const featOf = (n) => feats.find((f) => f.n === n)

const PARSE = 'A .note file is a text score: `## key value` header lines (inferpitch/infermode = a NOISY inferred key, timenum/timeden = metre, tempo, tracks) then a CSV whose columns are offset,midi,duration,track,bar,beat,pitch,lyric. All times are in WHOLE notes (0.0625=16th, 0.03125=32nd, 0.125=8th, 0.25=quarter, 0.5=half, 1=whole). Distinct `track` values are separate voices/hands; group by track to read each line. Same offset across tracks = simultaneity. A pitch recurring at successive offsets in one voice = a pedal/axis tone. Trust the notes over the inferred header key.'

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
    name: { type: 'string' },
    defining_traits: { type: 'array', items: { type: 'string' } },
    members: { type: 'array', items: { type: 'integer' } },
    exemplars: { type: 'array', items: { type: 'integer' }, maxItems: 2 },
    contrast_axis: { type: 'string' },
  },
}
const PICK = {
  type: 'object', additionalProperties: false,
  required: ['archetype', 'why_distinct', 'home_key', 'mode', 'metre', 'tempo', 'exemplars', 'model_hint'],
  properties: {
    archetype: { type: 'string' },
    why_distinct: { type: 'string' },
    home_key: { type: 'string' },
    mode: { type: 'string', enum: ['major', 'minor'] },
    metre: { type: 'string' },
    tempo: { type: 'integer' },
    exemplars: { type: 'array', items: { type: 'integer' }, maxItems: 3 },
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
    classes: {
      type: 'array',
      items: {
        type: 'object', additionalProperties: false,
        required: ['name', 'description', 'evidence', 'plagiarism_note'],
        properties: {
          name: { type: 'string' },
          description: { type: 'string' },
          evidence: { type: 'array', items: { type: 'integer' } },
          plagiarism_note: { type: 'string' },
        },
      },
    },
    summary: { type: 'string' },
  },
}

const REUSE_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['picks', 'shared_notes'],
  properties: {
    picks: {
      type: 'array',
      items: {
        type: 'object', additionalProperties: false,
        required: ['archetype', 'composition_model', 'idioms', 'reused_verbatim', 'minimal_new_code', 'sloc_estimate', 'risks'],
        properties: {
          archetype: { type: 'string' },
          composition_model: { type: 'string' },
          idioms: { type: 'array', items: { type: 'string' } },
          reused_verbatim: { type: 'array', items: { type: 'string' } },
          minimal_new_code: { type: 'string' },
          sloc_estimate: { type: 'integer' },
          risks: { type: 'string' },
        },
      },
    },
    shared_notes: { type: 'string' },
  },
}

const VERDICT_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['archetype', 'verdict', 'evidence', 'correction'],
  properties: {
    archetype: { type: 'string' },
    verdict: { type: 'string', enum: ['CONFIRMED', 'PARTIAL', 'REFUTED'] },
    evidence: { type: 'string' },
    correction: { type: 'string' },
  },
}

// ---- Phase 1: profile every opening (barrier: taxonomy needs all) ----
phase('Profile')
const profiles = (await parallel(nums.map((n) => () =>
  agent(
    `You are analysing ONE Telemann keyboard-fantaisie OPENING (Fantaisie No.${n}, TWV 33, first <=128 notes only — do NOT speculate past the extract).\n\n` +
    `Read the .note file: ${canonical[n]}\n\n${PARSE}\n\n` +
    `Mechanical features already computed (a GUIDE, not gospel; verify against the notes): ${JSON.stringify(featOf(n))}\n\n` +
    `Produce a rigorous structural profile of the opening. Determine the true home key + mode from the notes (the header key is often wrong). Describe: the head gesture (bar 1 — what announces the piece: contour, rhythm, texture); the two-voice relationship (imitative/fugato? homophonic melody+accompaniment? bariolage with a repeated inner axis-tone? dialogue with carrier-swap between hands? which hand leads?); the rhythmic currency and any pedal/axis-tone recurrence and its period; 2-5 figuration/motivic cells described ABSTRACTLY (contour + rhythm + function — NEVER a literal pitch template); the bass character (walking/stepwise vs arpeggiated/leaping vs sustained-pedal vs slow harmonic); the opening harmonic motion (first progression, any sequence/Fortspinnung, tonicisation, cadence within the extract); and the 2-4 most DISTINCTIVE features. End with a concise texture label (e.g. "moto-perpetuo bariolage", "galant cantabile", "two-voice fugato", "arpeggiated toccata", "arioso").`,
    { label: `profile:${n}`, phase: 'Profile', schema: PROFILE_SCHEMA },
  ),
))).filter(Boolean)

log(`profiled ${profiles.length}/25 openings`)

// ---- Phase 2: cluster into archetypes, pick the 3 most distinct ----
phase('Taxonomy')
const taxonomy = await agent(
  `Structural profiles of all 25 Telemann keyboard-fantaisie openings (TWV 33) follow, plus the mechanical feature digest. These are OPENINGS only.\n\n` +
  `PROFILES:\n${JSON.stringify(profiles)}\n\nFEATURES:\n${JSON.stringify(feats)}\n\n` +
  `Cluster the 25 openings into 3-6 DISTINCT opening-texture archetypes — groups whose members share a defining textural/contrapuntal manner and differ sharply from other groups. Ground every trait in the profiles/features and cite piece numbers. For each archetype give: name, 3-6 defining traits, member numbers, 1-2 clearest exemplars, and the axis on which it contrasts the others.\n\n` +
  `Then SELECT the 3 archetypes that are MAXIMALLY distinct from one another, so that three generated pieces would sound unmistakably different (aim to span: a running-figuration manner, a melody+accompaniment/singing manner, and an imitative/contrapuntal manner — if the data supports them). For each of the 3 picks give: the archetype name, why it is distinct, a concrete home key + mode + metre + tempo drawn from actual members, its 1-3 exemplar numbers, and a model_hint naming the composition manner it implies (running-figuration / melody-plus-accompaniment / imitative-counterpoint / variation / etc.).`,
  { label: 'taxonomy', phase: 'Taxonomy', schema: TAXONOMY_SCHEMA },
)
log(`archetypes: ${taxonomy.archetypes.map((a) => a.name).join(' | ')}`)
log(`3 picks: ${taxonomy.three_picks.map((p) => p.archetype).join(' | ')}`)

// ---- Phase 3: vocabulary lenses (parallel) + Phase 4 reuse (parallel) ----
const lensSpec = {
  head_gesture: 'the Kopfmotiv / head-gesture vocabulary: how bar 1 announces each piece (opening contour, rhythm profile, texture, first harmonic implication). Group into a small set of head classes.',
  two_voice: 'the two-voice / texture-state grammar: the distinct ways the two hands relate across these openings (imitation with interval+lag, homophonic melody+accompaniment, bariolage inner-axis, dialogue/carrier-swap, walking-bass support, parallel 3rds/6ths). Give each a texture-state class with its RH/LH contract.',
  rhythm_figuration: 'the rhythmic + figuration-cell vocabulary: metric palette across the set, the running currencies, the recurring figuration cells (contour+rhythm+function, abstract not literal), and the pedal/axis-tone mechanism. Give figure classes.',
  harmony_tonal: 'the harmonic + tonal opening grammar: characteristic opening progressions, sequence/Fortspinnung patterns, tonicisations and where the opening travels, and the cadential shapes visible within the extract. Give harmonic classes.',
  plagiarism_boundary: 'the dialect-vs-universal / plagiarism boundary: which elements are GENERIC baroque (safe to reuse as classes), which are Telemann-fantaisie DIALECT (evoke as class only, never as pitch string), and what a mechanical interval-ngram gate should forbid. Give the boundary as classes labelled generic / dialect / never-reproduce.',
}
phase('Vocabulary')
const vocab = (await parallel(Object.keys(lensSpec).map((L) => () =>
  agent(
    `Lens: ${L}. Analyse ${lensSpec[L]}\n\n` +
    `You have the 25 opening profiles and may re-Read any .note files to check the raw notes. Canonical file map (number -> path): ${JSON.stringify(canonical)}\n\n${PARSE}\n\n` +
    `PROFILES:\n${JSON.stringify(profiles)}\n\nARCHETYPES:\n${JSON.stringify(taxonomy.archetypes)}\n\n` +
    `Return a vocabulary of named CLASSES for this lens. Each class: a name, an abstract description (contour/contract/function — never a literal pitch string), the piece numbers that evidence it, and a one-line plagiarism_note (is this generic baroque, Telemann dialect, or off-limits?). Read at least 3 .note files to ground your classes in raw rows.`,
    { label: `vocab:${L}`, phase: 'Vocabulary', schema: VOCAB_SCHEMA },
  ),
))).filter(Boolean)

// ---- Phase 4: reuse survey (runs after taxonomy; parallel to vocab conceptually) ----
phase('Reuse')
const SRC = 'D:/projects/Barok/barok/source/serenda/src'
const DATA = 'D:/projects/Barok/barok/source/serenda/data'
const reuse = await agent(
  `You map a data-driven analysis onto EXISTING Serenda composition machinery to find the MINIMAL new code. Read these source files, then answer.\n\n` +
  `Composition models: ${SRC}/composition_model/base.py, imitative.py, figuration.py, periodic.py, sectional.py, variation.py, ritornello.py\n` +
  `Idiom taxonomy: ${SRC}/common/constants_taxonomy.py ; legality: ${DATA}/taxonomy/legality.yaml\n` +
  `Figuration render families: list ${SRC}/figuration/ and read figuration_renderer.py, figuration_chordal.py, figuration_arpeggio.py, figuration_scalar.py\n` +
  `Example genres: ${DATA}/genres/fantasia.yaml, minuet.yaml, invention.yaml, toccata.yaml, fughetta.yaml\n\n` +
  `The 3 archetype picks to realise: ${JSON.stringify(taxonomy.three_picks)}\n\n` +
  `For EACH pick, map: archetype -> composition_model (one of imitative/figuration/periodic/variation/sectional/ritornello) -> idiom(s) from the valid set -> the machinery reused VERBATIM -> the minimal NEW code (prefer: a genre YAML + a legality entry ONLY; at most ONE small new idiom render family; avoid new model code) -> a SLOC estimate -> risks. State explicitly where an existing idiom/family already produces the archetype's texture and where it FALLS SHORT (e.g. bariolage inner-axis, or a sustained cantabile melody over accompaniment — does any existing family emit these?). The three picks must use THREE DIFFERENT composition_models if the data allows, to guarantee audible distinctness. Also give shared_notes on cross-cutting concerns (metre handling, harpsichord profile, plagiarism gate).`,
  { label: 'reuse', phase: 'Reuse', schema: REUSE_SCHEMA },
)

// ---- Phase 5: adversarial verification of the 3 picks ----
phase('Verify')
const verds = (await parallel(taxonomy.three_picks.map((p) => () =>
  agent(
    `Adversarially verify this Telemann-fantaisie archetype claim against RAW note rows. Try to REFUTE it.\n\n` +
    `CLAIM: ${JSON.stringify(p)}\n\n${PARSE}\n\n` +
    `Read the exemplar .note files and check bar-by-bar: does the defining texture actually hold in the note rows? Is the stated metre/key/mode right? Is the texture genuinely DISTINCT from the other two picks, or does it overlap? Files:\n${(p.exemplars || []).map((e) => canonical[e]).filter(Boolean).join('\n')}\n\n` +
    `Return CONFIRMED / PARTIAL / REFUTED with specific note-row evidence (bar numbers, pitches, durations) and any correction to the key/metre/tempo/model_hint.`,
    { label: `verify:${p.archetype}`, phase: 'Verify', schema: VERDICT_SCHEMA },
  ),
))).filter(Boolean)

return { profiles, taxonomy, vocab, reuse, verds }
