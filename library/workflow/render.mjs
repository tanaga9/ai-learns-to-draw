import {mkdirSync, readFileSync, writeFileSync, existsSync} from 'node:fs'
import {dirname} from 'node:path'
import {output, goalOutput, guideOutput, overviewOutput, projectSources} from './catalogue.mjs'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {renderWorkflow} from './workflow.mjs'
import {renderGoalMap} from './goals.mjs'
import {renderGuide, renderOverview} from './guide.mjs'
import {readWorkflow} from './model.mjs'

const root = fileURLToPath(new URL('../../', import.meta.url))
const args = process.argv.slice(2)
const check = args[0] === '--check'
if (check) args.shift()

const views = [
  {flag:'--goals', path:goalOutput, render:renderGoalMap, enabled:data => data.goals, suffix:/\.(svg|png)$/, error:'Map without goals'},
  {flag:'--guide', path:guideOutput, render:renderGuide, enabled:data => data.phases, suffix:/\.md$/, error:'Guide without phases'},
  {flag:'--overview', path:overviewOutput, render:renderOverview, enabled:data => data.phases, suffix:/\.mmd$/, error:'Overview without phases'}
]
const only = views.find(v => v.flag === args[0])
if (only) args.shift()

function build(dest,content) {
  const bytes = dest.endsWith('.png')
    ? execFileSync('rsvg-convert', [], {input:content, maxBuffer:64*1024*1024})
    : Buffer.from(content)
  return {dest,bytes}
}

function run() {
  if ((only && !args.length) || args.length > 2 || (args.length && !/\.ya?ml$/i.test(args[0])) ||
      (args[1] && !(only?.suffix ?? /\.(svg|png)$/).test(args[1]))) {
    throw Error('Usage: node render.mjs [--check] [--goals|--guide|--overview] [input.yaml [output.svg|.png|.md|.mmd]]')
  }
  const files = args.length ? [args[0]] : projectSources(root,check)
  const builds = files.flatMap(source => {
    try {
      const data = readWorkflow(readFileSync(source,'utf8'))
      if (only) return [build(args[1] ?? only.path(source),only.render(data))]
      const result = [build(output(source,args[1]),renderWorkflow(data))]
      if (!args[1]) {
        for (const view of views) {
          const dest = view.path(source)
          if (view.enabled(data)) result.push(build(dest,view.render(data)))
          else if (check && existsSync(dest)) throw Error(view.error+' — '+dest)
        }
      }
      return result
    } catch (err) {
      throw Error(source + ' — ' + err.message)
    }
  })
  for (const {dest,bytes} of builds) {
    if (existsSync(dest) && readFileSync(dest).equals(bytes)) {
      console.log('Current',dest)
    } else if (check) {
      console.error('Missing or stale',dest)
      process.exitCode = 1
    } else {
      mkdirSync(dirname(dest), {recursive:true})
      writeFileSync(dest,bytes)
      console.log('Wrote',dest)
    }
  }
}
try { run() } catch (error) {
  console.error(error.message)
  process.exitCode = 1
}
