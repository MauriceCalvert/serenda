"""Exercise the real form script with a deterministic agent and file-backed profiles."""
from pathlib import Path
import shutil
import subprocess

import pytest


_ROOT = Path(__file__).resolve().parents[2]
_NODE = shutil.which("node")
_PROFILE = r"""
const profile = {
  num: 7, form_scheme: 'illustrative form',
  sections: [{ bars: 'b1-4', character: 'illustrative section' }],
  development: 'development', cadence_tonal_architecture: 'tonal architecture',
  thematic_returns: 'returns', distinctive: ['distinctive'], one_line: 'summary',
}
"""
_TEST = r"""
import assert from 'node:assert/strict'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { runWorkflow } from './src/analysis/workflows/local_runtime.mjs'
import { attachEvidence } from './src/analysis/workflows/workflow_evidence.mjs'

const dir = process.argv[1]
const roster = { nums: [7, 8], sample: [7] }
await writeFile(join(dir, 'args.json'), JSON.stringify(roster))
for (const kind of ['form', 'tier2', 'feats']) {
  const folder = join(dir, 'payload', kind)
  await mkdir(folder, { recursive: true })
  for (const n of roster.nums) {
    if (kind === 'feats') {
      await writeFile(join(folder, n + '.json'), JSON.stringify({ cat: 'BWV', num: String(n), ord: 1 }))
    } else {
      await writeFile(join(folder, n + '.txt'), kind + ' evidence for ' + n)
    }
  }
}
const source = await readFile('src/analysis/workflows/form.js', 'utf8')
const args = { repo_root: '.', slice: 'fixture', slice_dir: dir.replaceAll('\\', '/') }
const options = { source, args, dir, kind: 'form', workerCount: 2, resume: true,
  model: 'fixture', log: () => {} }
let profiles = 0
const agent = async (prompt, task) => {
  if (task.phase === 'FormProfile') {
    ++profiles
    const supplied = await attachEvidence(prompt, task, { root: '.', dir, roster })
    assert(supplied.includes('form evidence for 7'))
    assert(supplied.includes('tier2 evidence for 7'))
    assert(!supplied.includes('form evidence for 8'))
    return profile
  }
  if (task.phase === 'FormTaxonomy') {
    return { form_types: [{ name: 'illustrative', traits: [], members: [7], exemplars: [7] }],
      dominant_pattern: 'illustrative', section_count_stats: 'one', rationale: 'example' }
  }
  if (task.phase === 'FormVocab') return { lens: task.label.split(':')[1], classes: [], summary: '' }
  if (task.phase === 'FormVerify') {
    const supplied = await attachEvidence(prompt, task, { root: '.', dir, roster })
    assert(supplied.includes('form evidence for 7'))
    assert(!supplied.includes('form evidence for 8'))
    return { claim: 'illustrative', verdict: 'CONFIRMED', evidence: 'window', correction: '' }
  }
  throw new Error('unexpected phase ' + task.phase)
}
const first = await runWorkflow({ ...options, agent })
assert.deepEqual(first.coverage, { roster: 2, profiled: 1 })
assert(!Object.hasOwn(first, 'profiles'))
const recordPath = join(dir, 'profiles', 'form', '7.json')
const record = JSON.parse(await readFile(recordPath, 'utf8'))
assert.deepEqual(record.movement, { id: 7, catalog: 'BWV', number: '7', ordinal: 1 })
assert.deepEqual(record.profile, profile)
await runWorkflow({ ...options, agent })
assert.equal(profiles, 1)
await writeFile(join(dir, 'payload', 'form', '7.txt'), 'revised form evidence for 7')
await runWorkflow({ ...options, agent })
assert.equal(profiles, 2)
const revised = JSON.parse(await readFile(recordPath, 'utf8'))
assert.notEqual(record.input_sha256, revised.input_sha256)
const badAgent = async (prompt, task) => task.phase === 'FormProfile'
  ? { ...profile, sections: [] } : agent(prompt, task)
await assert.rejects(runWorkflow({ ...options, resume: false, agent: badAgent }), /wrong number of items/)
assert.deepEqual(JSON.parse(await readFile(recordPath, 'utf8')), revised)
"""


@pytest.mark.skipif(_NODE is None, reason="Node is required to execute workflow JavaScript")
def check_workflow_keeps_valid_profiles_and_rechecks_changed_evidence(tmp_path: Path) -> None:
    assert _NODE is not None
    script = _PROFILE + _TEST
    result = subprocess.run(
        [_NODE, "--input-type=module", "--eval", script, str(tmp_path)],
        cwd=_ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
