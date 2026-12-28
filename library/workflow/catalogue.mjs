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

// A style owns just its workflow and goal map. Leave other artwork alone.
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
      for (const file of [svg,resolve(dir,'workflow.goals.svg')]) {
        if (existsSync(file)) throw Error('SVG without YAML source — ' + file)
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
  }
  const dir = resolve(root,'diagrams')
  if (check && existsSync(dir)) {
    const orphans = readdirSync(dir).filter(s => s.endsWith('.svg') && !targets.has(resolve(dir,s)))
    if (orphans.length) throw Error('SVG without YAML source in ' + dir + ' — ' + orphans.join(', '))
  }
  if (!files.length) throw Error('No workflow definitions found')
  return files
}
