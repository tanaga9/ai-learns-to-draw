// Keep local reviews outside the public build and write only to stdout.
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {readWorkflow} from './model.mjs'
import {renderGoalMap} from './goals.mjs'

try {
  const [source,project] = process.argv.slice(2)
  if (process.argv.length !== 4) throw Error('Usage: node progress.mjs workflow.yaml PROJECT_ROOT')
  const data = readWorkflow(readFileSync(source,'utf8'))
  if (!data.goals) throw Error('No goals defined')
  const ids = data.goals.flatMap(group => group.outputs.map(o => o.id))
  const json = execFileSync('uv',['run','--locked','python','-B','-m','library.workflow.progress',resolve(project)],{
    cwd:new URL('../../',import.meta.url), input:JSON.stringify(ids), encoding:'utf8'
  })
  process.stdout.write(renderGoalMap(data,JSON.parse(json)))
} catch (error) {
  console.error(error.message)
  process.exitCode = 1
}
