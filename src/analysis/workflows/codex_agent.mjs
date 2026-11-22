/** Run one read-only Codex session with the workflow's structured-output schema. */
import { spawn } from 'node:child_process'
import { mkdtemp, readFile, rm, rmdir, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

function runAgent(argv, { cwd, prompt, label }) {
  return new Promise((resolve, reject) => {
    const child = spawn('codex', argv, { cwd, windowsHide: true, stdio: ['pipe', 'ignore', 'pipe'] })
    let errorText = ''
    child.stderr.setEncoding('utf8')
    child.stderr.on('data', data => { errorText = (errorText + data).slice(-3000) })
    child.once('error', reject)
    child.stdin.once('error', reject)
    child.once('close', (code, signal) => {
      if (code === 0) resolve()
      else reject(new Error(`${label} agent failed (${code ?? signal})\n${errorText}`))
    })
    child.stdin.end(prompt)
  })
}

export async function codexAgent(prompt, { label, schema }, { model }) {
  const temp = await mkdtemp(join(tmpdir(), 'serenda-form-agent-'))
  const schemaFile = join(temp, 'schema.json')
  const answerFile = join(temp, 'answer.json')
  try {
    await writeFile(schemaFile, JSON.stringify(schema), { flag: 'wx' })
    const argv = ['--ask-for-approval', 'never', '-c', 'model_reasoning_effort="low"',
      'exec', '--ephemeral', '--sandbox', 'read-only', '--skip-git-repo-check',
      '--ignore-user-config', '--ignore-rules', '--color', 'never', '--output-schema', schemaFile,
      '--output-last-message', answerFile]
    if (model) argv.push('--model', model)
    argv.push('-')
    await runAgent(argv, { cwd: temp, label, prompt })
    return JSON.parse(await readFile(answerFile, 'utf8'))
  } finally {
    await rm(answerFile, { force: true })
    await rm(schemaFile, { force: true })
    await rmdir(temp)
  }
}
