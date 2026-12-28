import {existsSync, readdirSync} from 'node:fs'
import {resolve, dirname, basename, extname} from 'node:path'

const styleSource = /^workflow\.ya?ml$/

export function output(source, destination) {
  const dir = dirname(resolve(source))
  const style = basename(dirname(dir)) === 'styles' && styleSource.test(basename(source))
  const dest = destination ?? (style
    ? resolve(dir, 'workflow.svg')
    : resolve(dir, 'diagrams', basename(source, extname(source)) + '.svg'))
  if (/\.goals\.svg$/i.test(dest)) throw Error('Reserved goal map name ' + dest)
  return dest
}

export function goalOutput(source) {
  return output(source).replace(/\.svg$/,'.goals.svg')
}

export function guideOutput(source) {
  return output(source).replace(/\.svg$/,'.md')
}

export function overviewOutput(source) {
  return output(source).replace(/\.svg$/,'.mmd')
}

function orphan(file) {
  const type = file.endsWith('.svg') ? 'SVG' : 'Guide or overview'
  throw Error(type + ' without YAML source — ' + file)
}

// Reserve only workflow outputs. Leave other artwork alone.
export function projectSources(project, check = false) {
  const files = sources(resolve(project,'workflows'),check)
  const styles = resolve(project,'styles')
  if (!existsSync(styles)) return files
  const names = readdirSync(styles,{withFileTypes:true}).filter(d => d.isDirectory()).map(d => d.name)
  for (const name of names.sort()) {
    const dir = resolve(styles,name)
    const definitions = readdirSync(dir).filter(s => styleSource.test(s))
    const svg = resolve(dir,'workflow.svg')
    if (definitions.length > 1) throw Error('Duplicate output ' + svg)
    if (definitions.length) files.push(resolve(dir,definitions[0]))
    else if (check) {
      for (const name of ['workflow.svg','workflow.goals.svg','workflow.md','workflow.mmd']) {
        const file = resolve(dir,name)
        if (existsSync(file)) orphan(file)
      }
    }
  }
  return files
}

// Only a full check owns the catalogue. A single-file preview can live anywhere.
export function sources(root, check = false) {
  const files = readdirSync(root).filter(s => /\.ya?ml$/.test(s)).sort().map(s => resolve(root,s))
  const targets = new Set()
  for (const file of files) {
    const dest = output(file)
    if (targets.has(dest)) throw Error('Duplicate output ' + dest)
    targets.add(dest)
    targets.add(goalOutput(file))
    targets.add(guideOutput(file))
    targets.add(overviewOutput(file))
  }
  const dir = resolve(root,'diagrams')
  if (check && existsSync(dir)) {
    for (const name of readdirSync(dir)) {
      const file = resolve(dir,name)
      if (/\.(svg|md|mmd)$/.test(name) && !targets.has(file)) orphan(file)
    }
  }
  if (!files.length) throw Error('No workflow definitions found')
  return files
}
