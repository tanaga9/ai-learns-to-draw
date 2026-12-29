import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdirSync, mkdtempSync, renameSync, rmSync, readFileSync, writeFileSync, readdirSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {basename, join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {parse,stringify} from 'yaml'
import {readWorkflow} from './model.mjs'
import {renderWorkflow} from './workflow.mjs'
import {sources, output, projectSources} from './catalogue.mjs'
import {wrap} from './wrap.mjs'

const sample = `title: "Plans & <drafts>"
steps:
  - id: brief
    title: Agree
    action: "A & B <案>"
    approval: Confirm both.
    stage: "00"
    goal: 2
  - id: rough
    requires_approval: brief
    title: Sketch
    action: Use one composition.
    type: parallel
    branches:
      - {id: a, title: A, action: One}
      - {id: b, title: B, action: Two}
  - id: mean
    title: Combine
    action: Average both.
    inputs: [a, b]
    check: Are both present?
    on_failure: rough
`
test('derive edges and escape visible text', () => {
  const data = readWorkflow(sample)
  assert.deepEqual(data.steps.map(s => s.inputs), [[],['brief'],['a','b']])
  const svg = renderWorkflow(data)
  assert.equal(renderWorkflow(data),svg)
  assert.match(svg, /Plans &amp; &lt;drafts&gt;/)
  assert.match(svg, /A &amp; B &lt;案&gt;/)
  assert.match(svg, /GOAL 02/)
  assert.match(svg, /00  ·  Agree|00 · Agree/)
  assert.match(svg, /id="mean" data-type="step" data-inputs="a b"/)
  assert.equal(data.steps.at(-1).resume_at,'rough')
  assert.match(svg, /resume at rough/)
})

test('an ending lane does not feed the join', () => {
  const data = readWorkflow(sample.replace('parallel','choice')
    .replace('action: One','action: One, stop: true').replace('[a, b]','[b]'))
  assert.deepEqual(data.steps[2].inputs,['b'])
  const svg = renderWorkflow(data)
  assert.match(svg, /CHOOSE ONE/)
  assert.match(svg, />END</)
  assert.match(svg, /M540 [0-9]+H804/)
})

for (const [description,from,to,error] of [
  ['duplicate key','title: Agree','title: A\n    title: B',/unique/],
  ['duplicate id','id: b,','id: a,',/Duplicate id/],
  ['unsafe id','id: mean','id: mean"bad',/Invalid id/],
  ['typo','action: One','acton: One',/unknown field/],
  ['unknown icon','goal: 2','icon: xxy',/pictogram/],
  ['unquoted stage','"00"','00',/text/],
  ['missing input','[a, b]','[a]',/expected inputs/],
  ['lost approval','approval: Confirm','choice: Confirm',/earlier unconditional/],
  ['conditional approval','goal: 2','when: a trial',/earlier unconditional/],
  ['bad recovery','on_failure: rough','on_failure: later',/earlier step/],
  ['no continuing lanes',/action: (One|Two)/g,'action: $1, stop: true',/unreachable/],
  ['single lane','      - {id: b, title: B, action: Two}', '',/2 to 4/],
  ['untrusted tag','title: Agree','title: !custom Agree',/tag/]
]) {
  test('reject '+description, () => assert.throws(() => readWorkflow(sample.replace(from,to)),error))
}

test('wrap across scripts and preserve explicit breaks and graphemes', () => {
  assert.deepEqual(wrap('制作工程\nOK',45,20),['制作','工程','OK'])
  assert.deepEqual(wrap('👩‍🎨👩‍🎨',25,20),['👩‍🎨','👩‍🎨'])
  const data = readWorkflow(sample)
  const height = () => Number(renderWorkflow(data).match(/height="(\d+)"/)[1])
  const before = height()
  data.steps[1].branches[0].action = 'Longer text '.repeat(25)
  assert.ok(height() > before)
})

test('a Japanese title shares the first line with its stage number', () => {
  const rows = wrap('00 · 比較する条件と作業範囲を決める',643,44,true)
  assert.equal(rows.length,2)
  assert.match(rows[0],/^00 · 比較/)
  assert.equal(rows.join(''),'00 · 比較する条件と作業範囲を決める')
})

const dir = fileURLToPath(new URL('../../workflows/',import.meta.url))
const definition = name => readWorkflow(readFileSync(join(dir,name+'.yaml'),'utf8'))

function changeStep(name,id,change) {
  const raw = parse(readFileSync(join(dir,name+'.yaml'),'utf8'))
  const step = raw.phases.flatMap(p => p.steps).find(s => s.id === id)
  change(step)
  return readWorkflow(stringify(raw,{lineWidth:0}))
}

test('a conditional step contributes a direct route around the card', () => {
  const data = definition('common')
  const step = id => data.steps.find(s => s.id === id)
  assert.deepEqual(step('rough-brief').inputs,['layout','board-review'])
  assert.deepEqual(step('direction').inputs,['intent','mood','develop'])
  assert.equal(step('concepts').type,'choice')
  assert.deepEqual(step('concepts').branches.filter(b => b.stop).map(b => b.id),['study'])
  assert.equal(step('plan').requires_approval,'direction')
  const svg = renderWorkflow(data)
  assert.match(svg, /data-skip="concepts" data-resume="direction"/)
  assert.match(svg, />END</)
  assert.match(svg, /data-skip="render" data-resume="rough-brief"/)
  assert.match(svg, /id="roughs" data-type="parallel" data-inputs="structure"/)
  assert.throws(() => changeStep('common','roughs',s => s.inputs = ['render']),/expected inputs/)
})

test('static and interactive graphics both test the representation before assembly', () => {
  const data = definition('information-graphics')
  const step = id => data.steps.find(s => s.id === id)
  const proof = step('readback')
  assert.equal(proof.stage,'01–05')
  assert.equal(proof.when,undefined)
  assert.equal(proof.requires_approval,'design')
  assert.deepEqual(proof.inputs,['design'])
  assert.ok(proof.check)
  assert.equal(proof.resume_at,'design')
  assert.deepEqual(step('test').inputs,['readback'])
  assert.deepEqual(step('verify').inputs,['readback','allow','deny'])
  assert.match(renderWorkflow(data),/data-skip="test" data-resume="verify"/)
})

test('optional parallel lanes and choices keep their skip route and exclude stopped lanes', () => {
  const concept = definition('conceptual-illustration')
  const step = id => concept.steps.find(s => s.id === id)
  assert.deepEqual(step('sketches').inputs,['scope'])
  assert.deepEqual(step('test').inputs,['literal','metaphor'])
  assert.deepEqual(step('direction').inputs,['reading','develop'])
  const svg = renderWorkflow(concept)
  assert.match(svg, /data-skip="scope" data-resume="direction"/)
  assert.equal(svg.match(/data-skip=/g).length,1)
  assert.throws(() => changeStep('conceptual-illustration','scope',s => {
    s.user = {choice:s.user.approval}
  }),/sketches requires an earlier unconditional approval/)
})

test('a conditional fork can terminate every lane and still allow a bypass', () => {
  const data = readWorkflow(sample.replace('type: parallel','type: parallel\n    when: testing')
    .replace(/action: (One|Two)/g,'action: $1, stop: true').replace('[a, b]','[brief]'))
  assert.deepEqual(data.steps.at(-1).inputs,['brief'])
  const svg = renderWorkflow(data)
  assert.match(svg,/data-skip="rough" data-resume="mean"/)
  assert.doesNotMatch(svg,/undefined|NaN|Infinity/)
})

test('a leading or trailing condition can skip to the next entry or end', () => {
  const data = readWorkflow(sample.replace('    requires_approval: brief','')
    .replace('goal: 2','when: drafting').replace('title: Combine','title: Combine\n    when: averaging'))
  assert.deepEqual(data.steps.map(s => s.entry),[true,true,false])
  assert.match(renderWorkflow(data), /data-skip="mean" data-resume=""/)
})

test('an unchanged caption has different output for approval, choice and agent review', () => {
  const render = role => renderWorkflow(changeStep('common','mood',s => {
    const text = s.user.choice
    if (role === 'check') {
      delete s.user
      s.agent.check = text
    } else s.user = {[role]:text}
  }))
  const svg = render('approval')
  assert.notEqual(svg,render('choice'))
  assert.notEqual(svg,render('check'))
  assert.notEqual(render('choice'),render('check'))
  for (const label of ['APPROVAL REQUIRED','USER CHOICE','AGENT CHECK']) {
    assert.ok(svg.includes('>'+label+'</text>'))
  }
})

test('published definitions retain their user approvals and stage order', () => {
  const expected = {
    common:['concepts','direction','render'],
    'conceptual-illustration':['scope','direction'],
    'figure-illustration':['identity','blockout'],
    'information-graphics':['design'],
    study:[]
  }
  for (const [name,ids] of Object.entries(expected)) {
    assert.deepEqual(definition(name).steps.filter(s => s.approval).map(s => s.id),ids,name)
  }
  const {steps} = definition('common')
  assert.deepEqual([...new Set(steps.map(s => s.stage))],
    ['00','01','02','03','04','05','06','07','08–10','11','12'])
  assert.deepEqual(steps.filter(s => s.gate).map(s => s.gate),
    ['concepts','direction','layout','rough','cleanup'])
  assert.deepEqual(steps.find(s => s.id === 'mean').inputs,['rough-a','rough-b','rough-c'])
})

test('2D and approved 3D converge on one rough brief without another approval', () => {
  const style = readWorkflow(readFileSync(join(dir,'..','styles','refined-anime','workflow.yaml'),'utf8'))
  for (const workflow of [definition('common'),definition('figure-illustration'),style]) {
    const {steps} = workflow
    const board = steps.find(s => s.goals?.includes('references'))
    const camera = steps.find(s => s.gate === 'layout')
    const review = steps.find(s => s.id === 'board-review')
    assert.equal(board.stage,'00')
    assert.match(board.when,/3D is planned/)
    assert.equal(review.stage,'02')
    assert.ok(camera.group && camera.approval)
    assert.equal(review.group,camera.group)
    assert.equal(review.requires_approval,camera.id)
    assert.deepEqual(review.inputs,[camera.id])
    assert.ok(review.choice)
    assert.ok(review.rules.must.some(rule => rule.includes('same Visual Development Board')))
    const roughs = steps.find(s => s.id === 'roughs')
    const brief = steps.find(s => s.id === 'rough-brief')
    assert.equal(brief.when,undefined)
    assert.equal(brief.approval,undefined)
    assert.deepEqual(brief.inputs,[...camera.inputs,review.id])
    const structure = steps.find(s => s.id === 'structure')
    assert.deepEqual(structure.inputs,[brief.id])
    assert.equal(structure.gate,'rough')
    assert.equal(structure.approval,undefined)
    assert.deepEqual(structure.goals,['structure'])
    assert.deepEqual(roughs.inputs,[structure.id])
    assert.equal(steps.indexOf(brief),steps.indexOf(structure)-1)
    assert.equal(steps.indexOf(structure),steps.indexOf(roughs)-1)
    assert.match(camera.when,/spatial question/)
    const svg = renderWorkflow(workflow)
    assert.match(svg,new RegExp('data-skip="'+camera.id+'" data-resume="rough-brief"'))
    assert.doesNotMatch(svg,/data-skip="board-review"/)
  }
})

test('Refined Anime follows the shared stages and approvals', () => {
  const source = join(dir,'..','styles','refined-anime','workflow.yaml')
  assert.ok(projectSources(join(dir,'..'),true).includes(source))
  assert.equal(output(source), join(dir,'..','styles','refined-anime','workflow.svg'))
  const {steps} = readWorkflow(readFileSync(source,'utf8'))
  assert.deepEqual([...new Set(steps.map(s => s.stage))],
    ['00','00a',...Array.from({length:12},(_,i) => String(i+1).padStart(2,'0'))])
  assert.deepEqual(steps.filter(s => s.approval).map(s => [s.gate,Boolean(s.when)]),
    [['direction',false],['early-txt2img',true],['layout',true]])
  const start = steps.filter(s => s.stage === '00')
  assert.deepEqual(start.map(s => s.id),['board','direction'])
  assert.ok(start[0].when)
  assert.deepEqual(start[1].inputs,['board'])
  assert.ok(start[1].rules.may.some(rule => /composition sketches only on explicit user request/.test(rule)))
  const layout = steps.find(s => s.gate === 'layout')
  const roughs = steps.find(s => s.gate === 'rough')
  assert.ok(layout.rules.must.some(rule => /If .*selected.*3D artist/.test(rule)))
  assert.deepEqual(roughs.inputs,['rough-brief'])
  assert.match(roughs.action,/all three artists.*same brief/)
  assert.ok(roughs.rules.must.some(rule => rule.includes('image ID and revision')))
  assert.deepEqual(steps.find(s => s.stage === '11').inputs,['compare','redraw','assemble','refine','early-original'])
})

test('style discovery checks only the reserved workflow pair', t => {
  const root = mkdtempSync(join(tmpdir(),'diagram-styles-'))
  t.after(() => rmSync(root,{recursive:true,force:true}))
  const style = join(root,'styles','ink')
  mkdirSync(style,{recursive:true})
  mkdirSync(join(root,'workflows','diagrams'),{recursive:true})
  const main = join(root,'workflows','common.yaml')
  writeFileSync(main,sample)
  writeFileSync(output(main),renderWorkflow(readWorkflow(sample)))
  writeFileSync(join(style,'palette.yaml'),'')
  writeFileSync(join(style,'example.svg'),'')
  assert.deepEqual(projectSources(root,true),[main])
  const source = join(style,'workflow.yml')
  const svg = join(style,'workflow.svg')
  writeFileSync(source,sample)
  assert.deepEqual(projectSources(root),[main,source])
  assert.equal(output(source),svg)
  writeFileSync(svg,renderWorkflow(readWorkflow(sample)))
  writeFileSync(join(style,'workflow.yaml'),sample)
  assert.throws(() => projectSources(root),/Duplicate output/)
  renameSync(source,join(style,'backup.yml'))
  renameSync(join(style,'workflow.yaml'),join(style,'backup.yaml'))
  assert.throws(() => projectSources(root,true),/SVG without YAML.*workflow.svg/)
})

test('all YAML and SVG files correspond in both directions', () => {
  for (const file of projectSources(join(dir,'..'),true)) {
    const data = readWorkflow(readFileSync(file,'utf8'))
    assert.equal(renderWorkflow(data),readFileSync(output(file),'utf8'),'Rebuild '+basename(file))
  }
})

test('batch check detects a removed source and leaves the orphan intact', t => {
  const cwd = mkdtempSync(join(tmpdir(),'diagram-catalogue-'))
  t.after(() => rmSync(cwd,{recursive:true,force:true}))
  mkdirSync(join(cwd,'diagrams'))
  for (const name of ['common.yaml','other.yml']) {
    const file = join(cwd,name)
    writeFileSync(file,sample)
    writeFileSync(output(file),renderWorkflow(readWorkflow(sample)))
  }
  assert.equal(sources(cwd,true).length,2)
  renameSync(join(cwd,'common.yaml'),join(cwd,'common.bak'))
  assert.throws(() => sources(cwd,true),/SVG without YAML.*common.svg/)
  assert.equal(readdirSync(join(cwd,'diagrams')).length,2)
  assert.equal(sources(cwd).length,1)
  writeFileSync(join(cwd,'other.yaml'),sample)
  assert.throws(() => sources(cwd,true),/Duplicate output/)
})

test('CLI check detects changed or missing output without writing', t => {
  const cwd = mkdtempSync(join(tmpdir(),'diagram-test-'))
  t.after(() => rmSync(cwd,{recursive:true,force:true}))
  const cli = fileURLToPath(new URL('./render.mjs',import.meta.url))
  const run = (...args) => spawnSync(process.execPath,[cli,...args,'in.yml','out.svg'],{cwd}).status
  writeFileSync(join(cwd,'in.yml'),sample)
  assert.equal(run('--check'),1)
  assert.deepEqual(readdirSync(cwd),['in.yml'])
  assert.equal(run(),0)
  assert.equal(run('--check'),0)
  writeFileSync(join(cwd,'out.svg'),'edited')
  assert.equal(run('--check'),1)
  assert.equal(readFileSync(join(cwd,'out.svg'),'utf8'),'edited')
})
