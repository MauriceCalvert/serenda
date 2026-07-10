export const meta = {
  name: 'telemann-fantaisie-form',
  description: 'Whole-piece FORM analysis of the 25 Telemann fantaisies from full-depth digests: profile each form, cluster form taxonomy, mine section/development/cadence grammar, verify',
  phases: [
    { title: 'FormProfile', detail: 'one agent per full piece' },
    { title: 'FormTaxonomy', detail: 'cluster whole-piece forms' },
    { title: 'FormVocab', detail: 'section-grammar / development / cadence-tonal / reprise' },
    { title: 'FormVerify', detail: 'adversarial check against the digests' },
  ],
}

const FD = 'C:/Users/Momo/AppData/Local/Temp/claude/D--projects-Barok-barok-source-serenda/77b8f3c2-c842-4b44-b1aa-72649cf3e545/scratchpad/form_digests'
const NUMS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
const pad = (n) => (n < 10 ? '0' + n : '' + n)
const digestPath = (n) => `${FD}/fantaisie_${pad(n)}.txt`

const READ = 'A FORM DIGEST is a whole-piece structural summary read from the corpus DB (the FULL piece, 60-340 bars). It lists, per 4-bar window: the fastest currency, notes/bar, the RH:LH onset split, the homorhythm (0=independent voices, 1=locked), the register lo-hi (MIDI), the bass pitch-class, and a `~bX` marker when that window RECURS earlier material (`~b1(OPENING)` = the head returns = a ritornello/da-capo). Below the table: the TONAL PATH (bass root per window -> the modulation journey), the CADENCE/ARREST windows (a long note or a sparse texture = a phrase/section close), and a RETURNS summary. The inferred key is noise -- read the tonic from the bass path; the metre is only the INITIAL signature (changes are unrecorded, so infer a new section from a currency/feel/register shift + a cadence + a fresh texture).'

const PROFILE_SCHEMA = {
  type: 'object', additionalProperties: false,
  required: ['num', 'form_scheme', 'sections', 'development', 'cadence_tonal_architecture', 'thematic_returns', 'distinctive', 'one_line'],
  properties: {
    num: { type: 'integer' },
    form_scheme: { type: 'string', description: 'e.g. binary, rounded-binary, da-capo/ternary, ritornello, through-composed, fast-slow(-fast), fugato+dance, sectional-toccata' },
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
    `Analyse the WHOLE-PIECE FORM of Telemann keyboard Fantaisie No.${n} (TWV 33). Read its form digest: ${digestPath(n)}\n\n${READ}\n\n` +
    `Determine: (1) the FORM SCHEME (binary / rounded-binary / da-capo-ternary / ritornello / through-composed / fast-slow(-fast) / fugato-then-dance / sectional-toccata / variation -- pick the best fit and say why); (2) the SECTIONS as bar ranges with a one-phrase character each (texture + currency + key), reading section boundaries from currency/register/homorhythm shifts + cadence windows + fresh material; (3) the DEVELOPMENT -- how the material is spun/sequenced/varied across the span (Fortspinnung sequences, motivic work, textural transformation); (4) the CADENCE + TONAL architecture -- where the real structural cadences fall (the TONAL PATH's key arrivals) and the overall modulation journey and home-key return; (5) the THEMATIC RETURNS (the ~bX / ~b1(OPENING) markers -- does the head come back? a ritornello refrain? a da capo?); (6) 2-4 DISTINCTIVE form features. Be concrete: cite window bar-numbers. Note if the length suggests written-out repeats (a section recurring verbatim early = a ||: :|| repeat, not a development).`,
    { label: `form:${n}`, phase: 'FormProfile', schema: PROFILE_SCHEMA },
  ),
))).filter(Boolean)
log(`profiled ${profiles.length}/25 full-piece forms`)

// ---- Phase 2: cluster the forms ----
phase('FormTaxonomy')
const taxonomy = await agent(
  `Whole-piece FORM profiles of all 25 Telemann keyboard fantaisies (TWV 33) follow. Cluster them into the distinct FORM TYPES the set uses, and characterise the dominant architecture.\n\n` +
  `PROFILES:\n${JSON.stringify(profiles)}\n\n` +
  `Give: form_types (each with name, 3-6 traits, member numbers, 1-2 exemplars); the dominant_pattern (the single most common whole-piece shape, described concretely -- e.g. "a bipartite fast toccata: a first strain that modulates to the dominant/relative and a second strain that develops and returns home, the head recurring near the 0.6 mark; often with written-out repeats"); section_count_stats (how many sections these pieces typically have, and whether metre/tempo/currency contrast between them); and a rationale citing piece numbers. Distinguish a true da-capo/ritornello RETURN from a mere ||: :|| performance repeat.`,
  { label: 'form-taxonomy', phase: 'FormTaxonomy', schema: TAXONOMY_SCHEMA },
)
log(`form types: ${taxonomy.form_types.map((t) => t.name).join(' | ')}`)

// ---- Phase 3: vocabulary lenses ----
const lensSpec = {
  section_grammar: 'the SECTION grammar: the recurring section TYPES (opening toccata-spin, Fortspinnung development, cadential drive, contrasting lyrical/dance panel, reprise) and the rules for their ORDER and CONTRAST across the whole piece.',
  development: 'the DEVELOPMENT grammar: how the opening material is spun out across the body -- sequence models (falling-fifths / step-ladders), motivic fragmentation, register transfer, textural escalation, carrier-swap continuation -- and how a Telemann fantaisie TRAVELS rather than stalls.',
  cadence_tonal: 'the CADENCE + TONAL architecture across the whole piece: where the real STRUCTURAL cadences fall (contrast with the openings, which flow without interior cadences), the modulation journey (home -> where -> home), and how the home key is regained. Reconcile with law D017 (interior cadences only where idiomatic; continuous flow) -- do these full pieces actually cadence internally, and where?',
  reprise: 'the RETURN / REPRISE grammar: ritornello refrains, rounded-binary head-returns, da-capo, and written-out ||: :|| repeats -- when the head comes back, at what point in the form (fraction), transposed or at pitch, and how the reprise is prepared.',
}
phase('FormVocab')
const vocab = (await parallel(Object.keys(lensSpec).map((L) => () =>
  agent(
    `Lens: ${L}. From the 25 whole-piece FORM profiles, mine ${lensSpec[L]}\n\n` +
    `You may re-Read any form digest to check window-level evidence. Digests: ${NUMS.map(digestPath).join(' ')}\n\n${READ}\n\n` +
    `PROFILES:\n${JSON.stringify(profiles)}\n\nFORM TAXONOMY:\n${JSON.stringify(taxonomy)}\n\n` +
    `Return named CLASSES for this lens: each a name, an abstract description (a reusable structural verb/contract, never a literal pitch string), the piece numbers evidencing it, and a one-line note (is it generic baroque form, Telemann-fantaisie dialect, or a plagiarism-sensitive signature?). Ground each class in specific pieces + window bars.`,
    { label: `formvocab:${L}`, phase: 'FormVocab', schema: VOCAB_SCHEMA },
  ),
))).filter(Boolean)

// ---- Phase 4: adversarial verification of the dominant pattern + each form type ----
phase('FormVerify')
const claims = [{ claim: taxonomy.dominant_pattern, exemplars: (taxonomy.form_types[0] || {}).exemplars || [] }]
  .concat(taxonomy.form_types.slice(0, 3).map((t) => ({ claim: `Form type "${t.name}": ${t.traits.join('; ')}`, exemplars: t.exemplars || [] })))
const verds = (await parallel(claims.map((c) => () =>
  agent(
    `Adversarially verify this whole-piece FORM claim against the digests. Try to REFUTE it.\n\nCLAIM: ${c.claim}\n\n${READ}\n\n` +
    `Read these exemplar digests and check the claim window-by-window -- do the section boundaries, the returns (~bX markers), the tonal path and the cadence windows actually support it? Files:\n${(c.exemplars || []).map(digestPath).join('\n')}\n\n` +
    `Return CONFIRMED / PARTIAL / REFUTED with specific window bar-number evidence and any correction.`,
    { label: `formverify`, phase: 'FormVerify', schema: VERDICT_SCHEMA },
  ),
))).filter(Boolean)

return { profiles, taxonomy, vocab, verds }
