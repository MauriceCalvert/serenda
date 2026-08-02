export const meta = {
  name: 'analysis-form',
  description: 'Whole-piece FORM analysis of a work-set from full-depth digests: profile each form, cluster form taxonomy, mine section/development/cadence/reprise grammar, adversarially verify. Args-driven (analysis/run.py).',
  phases: [
    { title: 'FormProfile', detail: 'one agent per full piece' },
    { title: 'FormTaxonomy', detail: 'cluster whole-piece forms' },
    { title: 'FormVocab', detail: 'section-grammar / development / cadence-tonal / reprise' },
    { title: 'FormVerify', detail: 'adversarial check against the digests' },
    { title: 'Synthesis', detail: 'render the prose dossier' },
  ],
}

// ---- args (from analysis/run.py); no hardcoded scratchpad path, no inline NUMS ----
const A = (typeof args === 'string') ? JSON.parse(args) : (args || {})
const digests = A.form_digests
const LABEL = A.label || A.workset || 'the work-set'
if (!digests || !Object.keys(digests).length) throw new Error('form.js: args needs {form_digests}; run analysis/run.py first')
const NUMS = (A.nums && A.nums.length ? A.nums : Object.keys(digests).map(Number)).sort((a, b) => a - b)
const digestPath = (n) => digests[String(n)]
// The corpus's own tonal/formal layers, per movement (#0258). Absent from an older
// args.json, so the phases below fall back to the digest alone rather than throwing.
const tier2 = A.tier2_reports || {}
const tier2Path = (n) => tier2[String(n)]
const tier2Block = (n) => tier2Path(n) ? `Its TIER-2 REPORT: ${tier2Path(n)}

${TIER2}

` : ''
// The home key the CORPUS states, with the authority that states it (#0255). Empty for a
// movement the corpus states no key for -- 52 of 1,230 -- and there the digest says so and
// the bass path is the evidence.
//
// It used to name key_sig / meter_class / catalogue_note, three fields that exist nowhere
// in the tree: fed only key_auth it injected the literal string `undefined` into the
// prompt. It carries (key, mode, authority) and nothing else, which is what the reader
// actually produces.
const anchorOf = (n) => {
  const f = (A.feats || []).find((x) => x.n === n) || {}
  if (!f.key_auth) return ''
  return `HOME KEY, stated by the corpus on ${f.key_auth} authority: ${f.key} ${f.mode}. Read it as given -- do NOT re-derive the tonic from the bass path, and if the bass path disagrees, say so as a finding about the piece rather than correcting the key.\n\n`
}

const READ = 'A FORM DIGEST is a whole-piece structural summary read from the corpus DB (the FULL piece). It lists, per 4-bar window: the fastest currency, notes/bar, the treble:bass onset split (the HIGHEST-mean and LOWEST-mean stream of that window -- the corpus gives actuators, not hands), the homorhythm (0=independent voices, 1=locked), the register lo-hi (MIDI) and the bass pitch-class. Below the table: the TONAL PATH (bass root per window -> the modulation journey). The header states the home key ON THE AUTHORITY NAMED BESIDE IT, or says the corpus states none -- read what it says rather than assuming; the metre is only the INITIAL signature (changes are unrecorded, so infer a new section from a currency/feel/register shift + fresh texture). The digest carries NO cadence and NO thematic-return marker: those heuristics were measured uncalibrated and deleted, and the corpus states both -- read them from the TIER-2 REPORT beside it.'

const TIER2 = 'A TIER-2 REPORT is what the CORPUS states about that movement: the KEY-AREA path, the CADENCE list (bar, type, strength, is_final, key), the SECTION spans, the THEMES block (head span, per-role counts, entry offsets) and the movement CLASS. EVERY value carries its `method` and `confidence` in brackets, and you must weigh them: Tier 2 is a calibrated snapshot whose labels may move between runs, not a derivation. Two warnings are printed in the file itself and are not decoration -- the SECTION spans are a fixed exordium/body/conclusion TEMPLATE carried by 1,210 of 1,230 movements at confidence 0.4, so they show the shape of the template and not the form of this movement; and the CLASS is method `authored-heuristic`, a hypothesis to test against the notes. WHERE THIS LAYER AND ANY DIGEST HEURISTIC DISAGREE, THIS LAYER WINS -- it is what the corpus states -- but say which you used.'

const PROFILE_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['num', 'form_scheme', 'sections', 'development', 'cadence_tonal_architecture', 'thematic_returns', 'distinctive', 'one_line'],
  properties: {
    num: { type: 'integer' },
    form_scheme: { type: 'string', description: 'binary / rounded-binary / da-capo-ternary / ritornello / through-composed / fast-slow(-fast) / fugato+dance / sectional-toccata / variation' },
    sections: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['bars', 'character'], properties: { bars: { type: 'string' }, character: { type: 'string' } } } },
    development: { type: 'string' },
    cadence_tonal_architecture: { type: 'string' },
    thematic_returns: { type: 'string' },
    distinctive: { type: 'array', items: { type: 'string' }, maxItems: 4 },
    one_line: { type: 'string' },
  },
}
const FORMTYPE = {
  type: 'object', additionalProperties: false,
  required: ['name', 'traits', 'members', 'exemplars'],
  properties: { name: { type: 'string' }, traits: { type: 'array', items: { type: 'string' } }, members: { type: 'array', items: { type: 'integer' } }, exemplars: { type: 'array', items: { type: 'integer' }, maxItems: 2 } },
}
const TAXONOMY_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['form_types', 'dominant_pattern', 'section_count_stats', 'rationale'],
  properties: {
    form_types: { type: 'array', items: FORMTYPE },
    dominant_pattern: { type: 'string' },
    section_count_stats: { type: 'string' },
    rationale: { type: 'string' },
  },
}
const VOCAB_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['lens', 'classes', 'summary'],
  properties: {
    lens: { type: 'string' },
    classes: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['name', 'description', 'evidence', 'note'], properties: { name: { type: 'string' }, description: { type: 'string' }, evidence: { type: 'array', items: { type: 'integer' } }, note: { type: 'string' } } } },
    summary: { type: 'string' },
  },
}
const VERDICT_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['claim', 'verdict', 'evidence', 'correction'],
  properties: { claim: { type: 'string' }, verdict: { type: 'string', enum: ['CONFIRMED', 'PARTIAL', 'REFUTED'] }, evidence: { type: 'string' }, correction: { type: 'string' } },
}

// ---- Phase 1: profile each full piece's FORM ----
phase('FormProfile')
const profiles = (await parallel(NUMS.map((n) => () =>
  agent(
    `Analyse the WHOLE-PIECE FORM of ${LABEL} piece ${n}. Read its form digest: ${digestPath(n)}\n\n${READ}\n\n` +
    tier2Block(n) + anchorOf(n) +
    `Determine: (1) the FORM SCHEME (binary / rounded-binary / da-capo-ternary / ritornello / through-composed / fast-slow(-fast) / fugato-then-dance / sectional-toccata / variation -- pick the best fit and say why); (2) the SECTIONS as bar ranges with a one-phrase character each (texture + currency + key), reading boundaries from currency/register/homorhythm shifts + the Tier-2 cadences + fresh material; (3) the DEVELOPMENT -- how material is spun/sequenced/varied across the span; (4) the CADENCE + TONAL architecture -- read the cadences and key areas from the Tier-2 report, cite their method and confidence, and reconcile them with the digest's tonal path; (5) the THEMATIC RETURNS -- read the Tier-2 THEMES block (head span, roles, entry offsets): does the head come back? a ritornello refrain? a da capo? Say \`no return stated\` where the corpus states none rather than inferring one from the window table; (6) 2-4 DISTINCTIVE form features. Cite window bar-numbers. Note if a section recurring verbatim early is a written-out ||: :|| repeat, not a development.`,
    { label: `form:${n}`, phase: 'FormProfile', schema: PROFILE_SCHEMA },
  ),
))).filter(Boolean)
log(`profiled ${profiles.length}/${NUMS.length} full-piece forms`)

// ---- Phase 2: cluster the forms ----
phase('FormTaxonomy')
const taxonomy = await agent(
  `Whole-piece FORM profiles of all ${NUMS.length} pieces of ${LABEL} follow. Cluster them into the distinct FORM TYPES the set uses, and characterise the dominant architecture.\n\n` +
  `PROFILES:\n${JSON.stringify(profiles)}\n\n` +
  `Give: form_types (each with name, 3-6 traits, member numbers, 1-2 exemplars); the dominant_pattern (the single most common whole-piece shape, described concretely); section_count_stats (how many sections these pieces typically have, and whether metre/tempo/currency contrast between them); and a rationale citing piece numbers. Distinguish a true da-capo/ritornello RETURN from a mere ||: :|| performance repeat.`,
  { label: 'form-taxonomy', phase: 'FormTaxonomy', schema: TAXONOMY_SCHEMA },
)
log(`form types: ${taxonomy.form_types.map((t) => t.name).join(' | ')}`)

// ---- Phase 3: vocabulary lenses ----
//
// The catalogue is KEYED BY FORM-TYPE, which S5 has always specified and `form.js` has
// never done: it shipped ONE general set, so a fugue slice and a prelude slice drew the
// same four lenses and there was no prelude lens at all -- nothing asking about figuration
// type, harmonic rhythm, pedal preparation, or the relation between a prelude's figure and
// its own harmony. The taxonomy phase has just named the form types, so the selection is a
// READ of what was discovered rather than a guess made before the analysis.
//
// A form-typed lens is ADDED to the general set, never substituted for it: the general
// four are about any whole piece, and dropping them for a family would lose the comparison
// that makes a family analysis worth doing.
const FORM_LENSES = {
  prelude: {
    figuration_type: 'the FIGURATION grammar: what single cell the piece spins (broken chord / scalar run / arpeggio-with-pedal / bariolage / suspension chain / toccata flourish), how strictly it is maintained, and where it BREAKS -- a prelude is usually one figure carried across a harmonic journey, so the breaks are the form.',
    harmonic_rhythm: 'the HARMONIC RHYTHM: how many chords per bar, whether that rate is constant or accelerates into the close, and how it relates to the figure period. Cite the Tier-2 key areas and cadences with their confidences.',
    pedal_preparation: 'the PEDAL / CADENTIAL PREPARATION: whether a dominant pedal or a written-out cadenza precedes the close, how long it is as a fraction of the piece, and what the figure does over it.',
    figure_harmony_relation: 'the relation between the FIGURE and its own HARMONY: does the cell spell the chord (an arpeggiation), decorate a line (passing/neighbour), or run against it (a scale over a static bass)? This is the question a generated prelude most often gets wrong, and it is the one the corpus can answer.',
  },
  fugue: {
    subject_answer: 'the SUBJECT and ANSWER grammar: subject length, the answer interval, real vs tonal adjustment, and the entry order across the streams. Read the Tier-2 THEMES block for the head span and entry offsets.',
    episode_grammar: 'the EPISODE grammar: what material the episodes spin, the sequence models used, and how each prepares the next entry.',
    stretto_close: 'the STRETTO / CLOSE grammar: whether entries overlap, at what distance, and what precedes the final cadence.',
  },
  ritornello: {
    frame_episode: 'the FRAME / EPISODE alternation: the ritornello unit, how much of it returns each time, in what key, and what the episodes do between returns.',
  },
}
const formTypeNames = () => (taxonomy.form_types || []).map((t) => String(t.name || '').toLowerCase())
const formTyped = () => Object.assign({}, ...Object.keys(FORM_LENSES)
  .filter((k) => formTypeNames().some((n) => n.includes(k)) || String(LABEL).toLowerCase().includes(k))
  .map((k) => FORM_LENSES[k]))
const lensSpec = A.lenses || {
  section_grammar: 'the SECTION grammar: the recurring section TYPES (opening spin, development, cadential drive, contrasting lyrical/dance panel, reprise) and the rules for their ORDER and CONTRAST across the whole piece.',
  development: 'the DEVELOPMENT grammar: how opening material is spun across the body -- sequence models (falling-fifths / step-ladders), motivic fragmentation, register transfer, textural escalation, carrier-swap continuation -- and how a piece TRAVELS rather than stalls.',
  cadence_tonal: 'the CADENCE + TONAL architecture across the whole piece: where the real STRUCTURAL cadences fall (vs the openings, which flow without interior cadences), the modulation journey, and how the home key is regained. Reconcile with law D017 (continuous flow) -- do these full pieces cadence internally, and where?',
  reprise: 'the RETURN / REPRISE grammar: ritornello refrains, rounded-binary head-returns, da-capo, and written-out ||: :|| repeats -- when the head comes back, at what fraction of the form, transposed or at pitch, and how the reprise is prepared.',
}
// The general set PLUS whatever the taxonomy just discovered this family to be.
const lenses = Object.assign({}, lensSpec, A.lenses ? {} : formTyped())
phase('FormVocab')
log(`lenses: ${Object.keys(lenses).join(' | ')}`)
const vocab = (await parallel(Object.keys(lenses).map((L) => () =>
  agent(
    `Lens: ${L}. From the ${NUMS.length} whole-piece FORM profiles, mine ${lenses[L]}\n\n` +
    `You may re-Read any form digest to check window-level evidence, and the TIER-2 report beside it for what the corpus states. Digests: ${NUMS.map(digestPath).join(' ')}\nTier-2: ${NUMS.map(tier2Path).filter(Boolean).join(' ')}\n\n${READ}\n\n${TIER2}\n\n` +
    `PROFILES:\n${JSON.stringify(profiles)}\n\nFORM TAXONOMY:\n${JSON.stringify(taxonomy)}\n\n` +
    `Return named CLASSES for this lens: each a name, an abstract description (a reusable structural verb/contract, never a literal pitch string), the piece numbers evidencing it, and a one-line note (generic baroque form, dialect, or a plagiarism-sensitive signature?). Ground each class in specific pieces + window bars.`,
    { label: `formvocab:${L}`, phase: 'FormVocab', schema: VOCAB_SCHEMA },
  ),
))).filter(Boolean)

// ---- Phase 4: adversarial verification of the dominant pattern + top form types ----
phase('FormVerify')
const claims = [{ claim: taxonomy.dominant_pattern, exemplars: (taxonomy.form_types[0] || {}).exemplars || [] }]
  .concat(taxonomy.form_types.slice(0, 3).map((t) => ({ claim: `Form type "${t.name}": ${t.traits.join('; ')}`, exemplars: t.exemplars || [] })))
const verds = (await parallel(claims.map((c) => () =>
  agent(
    `Adversarially verify this whole-piece FORM claim against the digests. Try to REFUTE it.\n\nCLAIM: ${c.claim}\n\n${READ}\n\n` +
    `Read these exemplar digests (and the Tier-2 report beside each) and check the claim window-by-window -- do the section boundaries, the Tier-2 themes and cadences, and the tonal path actually support it? Files:\n${(c.exemplars || []).map(digestPath).filter(Boolean).join('\n')}\n${(c.exemplars || []).map(tier2Path).filter(Boolean).join('\n')}\n\n${TIER2}\n\n` +
    `Return CONFIRMED / PARTIAL / REFUTED with specific window bar-number evidence and any correction.`,
    { label: `formverify`, phase: 'FormVerify', schema: VERDICT_SCHEMA },
  ),
))).filter(Boolean)

// ---- Phase 5: synthesise the prose dossier (analysis/dossier.py is the fallback) ----
phase('Synthesis')
const result = { profiles, taxonomy, vocab, verds }
const dossier = await agent(
  `Write a concise whole-piece FORM dossier (markdown) for ${LABEL} from this structured analysis. Cover: the form types + the dominant architecture; the section grammar; the development/travel grammar; the cadence + tonal architecture; the reprise grammar; and the verification verdicts. Ground claims in piece numbers + window bars; prose + short lists, no code.\n\nRESULT:\n${JSON.stringify(result)}`,
  { label: 'synthesis', phase: 'Synthesis' },
)
return { ...result, dossier }
