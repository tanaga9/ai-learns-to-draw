import {mkdirSync, readFileSync, writeFileSync, existsSync} from 'node:fs'
import {dirname} from 'node:path'
import {output, sources} from './catalogue.mjs'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {renderWorkflow} from './workflow.mjs'
import {readWorkflow} from './model.mjs'

const root = fileURLToPath(new URL('../../workflows/', import.meta.url))
const args = process.argv.slice(2)
const check = args[0] === '--check'
if (check) args.shift()

function run() {
  if (args.length > 2 || (args.length && !/\.ya?ml$/i.test(args[0])) ||
      (args[1] && !/\.(svg|png)$/.test(args[1]))) {
    throw Error('Usage: node render.mjs [--check] [input.yaml [output.svg|output.png]]')
  }
  const files = args.length ? [args[0]] : sources(root,check)
  const builds = files.map(source => {
    const dest = args[1] ?? output(source)
    try {
      const data = readWorkflow(readFileSync(source,'utf8'))
      const svg = renderWorkflow(data)
      const bytes = dest.endsWith('.png')
        ? execFileSync('rsvg-convert', [], {input:svg, maxBuffer:64*1024*1024})
        : Buffer.from(svg)
      return {dest,bytes}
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
