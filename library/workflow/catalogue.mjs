import {existsSync, readdirSync} from 'node:fs'
import {resolve, dirname, basename, extname} from 'node:path'

export function output(source) {
  return resolve(dirname(source), 'diagrams', basename(source, extname(source)) + '.svg')
}

// Only a full check owns the catalogue. A single-file preview can live anywhere.
export function sources(root, check = false) {
  const files = readdirSync(root).filter(s => /\.ya?ml$/.test(s)).sort().map(s => resolve(root,s))
  const targets = new Set()
  for (const file of files) {
    const dest = output(file)
    if (targets.has(dest)) throw Error('Duplicate output ' + dest)
    targets.add(dest)
  }
  const dir = resolve(root,'diagrams')
  if (check && existsSync(dir)) {
    const orphans = readdirSync(dir).filter(s => s.endsWith('.svg') && !targets.has(resolve(dir,s)))
    if (orphans.length) throw Error('SVG without YAML source in ' + dir + ' — ' + orphans.join(', '))
  }
  if (!files.length) throw Error('No workflow definitions found')
  return files
}
