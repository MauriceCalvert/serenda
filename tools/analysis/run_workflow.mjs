#!/usr/bin/env node
/** Run the original banalyser workflow using the installed Codex CLI. */
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFile } from 'node:fs/promises'
import { join, resolve, basename } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { codexAgent } from '../../src/analysis/workflows/codex_agent.mjs'
import { runWorkflow, writeJson } from '../../src/analysis/workflows/local_runtime.mjs'
import { attachEvidence } from '../../src/analysis/workflows/workflow_evidence.mjs'

const root = resolve(fileURLToPath(new URL('../../', import.meta.url)))
const python = process.platform === 'win32'
  ? join(root, '.venv', 'Scripts', 'python.exe') : join(root, '.venv', 'bin', 'python')
const posix = path => path.replaceAll('\\', '/')

async function main() {
  const { values } = parseArgs({ options: {
    kind: { type: 'string' }, 'slice-dir': { type: 'string' }, workers: { type: 'string', default: '1' },
    model: { type: 'string' }, resume: { type: 'boolean' }, help: { type: 'boolean' },
  } })
  if (values.help) {
    console.log('node tools/analysis/run_workflow.mjs --kind form|opening --slice-dir <path> [--workers N] [--model name] [--resume]')
    return
  }
  const kind = values.kind
  assert(kind === 'form' || kind === 'opening', '--kind must be form or opening')
  assert(values['slice-dir'], '--slice-dir is required')
  const dir = resolve(values['slice-dir'])
  const workerCount = Number(values.workers)
  assert(Number.isSafeInteger(workerCount) && workerCount > 0, '--workers must be a positive integer')
  const pythonOptions = { cwd: root, stdio: 'inherit', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } }
  execFileSync(python, [join(root, 'tools', 'analysis', 'workflow_args_cli.py'), '--slice-dir', dir], pythonOptions)
  const source = await readFile(join(root, 'src', 'analysis', 'workflows', `${kind}.js`), 'utf8')
  const roster = JSON.parse(await readFile(join(dir, 'args.json'), 'utf8'))
  const result = await runWorkflow({
    source, args: { repo_root: posix(root), slice: basename(dir), slice_dir: posix(dir) }, dir, kind,
    workerCount, resume: values.resume, model: ['codex-inline-low', values.model],
    agent: async (prompt, task) => {
      const withEvidence = await attachEvidence(prompt, task, { root, dir, roster })
      return codexAgent(withEvidence, task, { model: values.model })
    },
    log: message => console.error(message),
  })
  const resultFile = join(dir, `${kind}_result.json`)
  await writeJson(resultFile, result)
  execFileSync(python, [join(root, 'tools', 'analysis', 'dossier.py'), '--kind', kind, '--result', resultFile,
    '--out', join(dir, `${kind}_dossier.md`)], pythonOptions)
  console.log(`saved ${result.coverage.profiled} ${kind} profiles in ${join(dir, 'profiles', kind)}`)
}

main().catch(error => {
  console.error(error.message)
  process.exitCode = 1
})
