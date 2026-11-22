/** Run the published workflows with a file-backed host and a structured agent. */
import assert from 'node:assert/strict'
import { createHash, randomUUID } from 'node:crypto'
import { mkdir, readFile, readdir, rename, rm, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'

const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const profilePhase = { opening: 'Profile', form: 'FormProfile' }
const payloadKinds = { opening: ['opening', 'feats'], form: ['form', 'tier2', 'feats'] }
const suffix = { opening: '.note', form: '.txt', tier2: '.txt', feats: '.json' }

function validate(value, schema, path) {
  if (schema.type === 'object') {
    assert(value && typeof value === 'object' && !Array.isArray(value), `${path} must be an object`)
    for (const key of schema.required || []) {
      assert(Object.hasOwn(value, key), `${path} is missing ${key}`)
    }
    for (const [key, field] of Object.entries(value)) {
      const property = schema.properties?.[key]
      assert(property || schema.additionalProperties !== false, `${path} has unexpected field ${key}`)
      if (property) validate(field, property, `${path}.${key}`)
    }
  } else if (schema.type === 'array') {
    assert(Array.isArray(value), `${path} must be an array`)
    assert(value.length >= (schema.minItems ?? 0) && value.length <= (schema.maxItems ?? Infinity),
      `${path} has the wrong number of items`)
    value.forEach((item, i) => validate(item, schema.items, `${path}[${i}]`))
  } else {
    const matches = schema.type === 'integer' ? Number.isInteger(value) : typeof value === schema.type
    assert(matches, `${path} must be ${schema.type}`)
  }
  assert(!schema.enum || schema.enum.includes(value), `${path} has an unsupported value`)
  return value
}

async function readJson(path) {
  return JSON.parse(await readFile(path, 'utf8'))
}

export async function writeJson(path, data) {
  await mkdir(dirname(path), { recursive: true })
  const temp = `${path}.${randomUUID()}.tmp`
  try {
    await writeFile(temp, JSON.stringify(data, null, 2) + '\n', { flag: 'wx' })
    await rename(temp, path)
  } finally {
    await rm(temp, { force: true })
  }
}

async function orderedParallel(tasks, workers) {
  const results = []
  for (let start = 0; start < tasks.length; start += workers) {
    results.push(...await Promise.all(tasks.slice(start, start + workers).map(task => task())))
  }
  return results
}

async function rosterResult(dir, kind, { nums, sample }) {
  const files = await readdir(join(dir, 'payload', kind), { withFileTypes: true })
  return {
    nums,
    sample,
    [`${kind}_files`]: files.filter(file => file.isFile() && file.name.endsWith(suffix[kind])).length,
  }
}

async function captureProfile(options, prompt, task) {
  const { label, schema } = task
  const n = Number(label.split(':').at(-1))
  assert(options.roster.sample.includes(n), `profile ${label} is outside the sample`)
  const path = join(options.dir, 'profiles', options.kind, `${n}.json`)
  const inputs = await Promise.all(payloadKinds[options.kind].map(kind =>
    readFile(join(options.dir, 'payload', kind, `${n}${suffix[kind]}`), 'utf8')))
  const input_sha256 = createHash('sha256')
    .update(JSON.stringify([options.model, prompt, schema, inputs])).digest('hex')
  const files = options.resume ? await readdir(dirname(path)) : []
  const prior = files.includes(`${n}.json`) ? await readJson(path) : null
  if (prior?.input_sha256 === input_sha256) {
    assert(prior.profile.num === n, `${path} names the wrong movement`)
    options.log(`reused ${label}`)
    return validate(prior.profile, schema, label)
  }
  const profile = validate(await options.agent(prompt, task), schema, label)
  assert(profile.num === n, `${label} returned movement ${profile.num} instead of ${n}`)
  const { cat, num, ord } = JSON.parse(inputs.at(-1))
  await writeJson(path, { movement: { id: n, catalog: cat, number: num, ordinal: ord }, input_sha256, profile })
  return profile
}

export async function runWorkflow({ source, args, kind, dir, workerCount, resume, model, agent, log }) {
  const roster = await readJson(join(dir, 'args.json'))
  await mkdir(join(dir, 'profiles', kind), { recursive: true })
  const options = { roster, kind, dir, resume, model, agent, log }
  const dispatch = async (prompt, task) => {
    const { label, phase, schema } = task
    if (phase === 'Roster') return validate(await rosterResult(dir, kind, roster), schema, label)
    if (phase === profilePhase[kind]) return captureProfile(options, prompt, task)
    return validate(await agent(prompt, task), schema, label)
  }
  assert(source.startsWith('export const meta ='), 'workflow must begin with its exported metadata')
  const run = new AsyncFunction('args', 'agent', 'parallel', 'phase', 'log',
    source.replace('export const meta =', 'const meta ='))
  const result = await run(args, dispatch, tasks => orderedParallel(tasks, workerCount),
    phase => log(`phase ${phase}`), log)
  assert.equal(result.coverage.roster, roster.nums.length, 'workflow roster coverage differs')
  assert.equal(result.coverage.profiled, roster.sample.length, 'workflow sample coverage differs')
  return result
}
