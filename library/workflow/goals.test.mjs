import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {parse} from 'yaml'
import {goalOutput, sources} from './catalogue.mjs'
import {readWorkflow} from './model.mjs'
import {renderWorkflow} from './workflow.mjs'
import {renderGoalMap} from './goals.mjs'

const source = fileURLToPath(new URL('../../styles/refined-anime/workflow.yaml', import.meta.url))
const yaml = readFileSync(source,'utf8')
const data = readWorkflow(yaml)
const steps = parse(yaml).phases.flatMap(p => p.steps)
const goals = steps.flatMap(s => s.goal ?? [])

function normalize(text) {
  return text.trim().replace(/\s+/g,' ')
}

// Read text elements first so escaped angle brackets remain visible content.
function visibleText(svg) {
  return normalize(Array.from(svg.matchAll(/<text\b[^>]*>([^<]*)<\/text>/g),m => m[1])
    .join(' '))
    .replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&')
}

function checkMapCards(map,steps) {
  const cards = map.split('<g id="goal-').slice(1)
  assert.deepEqual(cards.map(card => card.split('"')[0]),steps.filter(s => s.goal).map(s => s.goal.id))
  for (const step of steps.filter(s => s.goal)) {
    const card = cards.find(c => c.startsWith(step.goal.id+'"'))
    const text = visibleText(card)
    assert.ok(text.includes('GOAL '+String(step.goal.number).padStart(2,'0')+' '+normalize(step.goal.title)),step.id)
    assert.ok(text.includes('STAGE '+step.stage),step.id)
    assert.ok(text.includes('OUTCOME AND CRITERIA'),step.id)
    const role = step.user?.approval ? 'USER APPROVAL' : step.user?.choice ? 'USER CHOICE' : 'USER'
    assert.ok(card.includes('>'+role+'</text>'),step.id)
    if (!step.user) assert.match(text,/No choice or approval needed/)
  }
  assert.doesNotMatch(map,/No project record|undefined|NaN/)
}

test('the map shares stage and user roles with the workflow', () => {
  const map = renderGoalMap(data)
  assert.equal(map,readFileSync(goalOutput(source),'utf8'))
  checkMapCards(map,steps)
})

test('extra whitespace in a goal title survives comparison with wrapped SVG text', () => {
  const raw = parse(yaml)
  const changed = raw.phases.flatMap(p => p.steps)
  changed.find(s => s.goal).goal.title = '  Selectable  references  '
  const workflow = readWorkflow(JSON.stringify(raw))
  checkMapCards(renderGoalMap(workflow),changed)
  checkGoalDescriptions(workflow)
})

test('one cleanup still gets reviewed and the viewer is offered only for comparisons at 07', () => {
  const cleanup = data.steps.find(s => s.id === 'cleanup')
  const review = data.steps.find(s => s.id === 'compare')
  const viewer = data.goals.flatMap(g => g.outputs).find(o => o.id === 'comparison')
  assert.deepEqual(data.steps.filter(s => s.goals?.includes(viewer.id)).map(s => s.stage),['07'])
  for (const step of [cleanup,review]) {
    assert.equal(step.when,undefined)
    assert.equal(step.choice,undefined)
  }
  assert.ok(review.check)
  assert.ok(data.steps.find(s => s.id === 'review').inputs.includes(review.id))
  assert.ok(viewer.when)
  assert.ok(viewer.choice)
  for (const svg of [renderWorkflow(data),renderGoalMap(data)]) {
    const text = visibleText(svg)
    assert.ok(text.includes('Offer when '+normalize(viewer.when)))
    assert.equal(text.split(normalize(viewer.choice)).length,2)
  }
})

function checkGoalDescriptions(data) {
  const cards = renderWorkflow(data).split('<g data-goal="').slice(1)
  const outputs = data.goals.flatMap(g => g.outputs)
  assert.deepEqual(cards.map(card => card.split('"')[0]),data.steps.flatMap(s => s.goals ?? []))
  for (const card of cards) {
    const goal = outputs.find(o => card.startsWith(o.id+'"'))
    const text = visibleText(card.split('</g>')[0])
    const offer = goal.when ? ' Offer when '+goal.when : ''
    assert.ok(text.includes(normalize(goal.title+' '+goal.outcome+offer)),goal.id)
  }
}

test('every workflow goal shows its outcome below the title and before any offer', () => {
  checkGoalDescriptions(data)
})

test('goal text preserves XML characters and decodes entities only once', () => {
  const special = structuredClone(data)
  const goal = special.goals[0].outputs[0]
  goal.outcome = 'Compare hair & clothing.\nUse <A> &amp; <B>.'
  checkGoalDescriptions(special)
  for (const svg of [renderWorkflow(special),renderGoalMap(special)]) {
    assert.match(svg,/&lt;A&gt; &amp;amp; &lt;B&gt;/)
    assert.ok(visibleText(svg).includes('Compare hair & clothing. Use <A> &amp; <B>.'))
  }
})

// Exercise the original many-to-many goal syntax independently of the style.
function legacy(change = () => {}) {
  const output = (id, number) => ({id,number,title:id,effect:'Visible',check:'Check',reopen_if:'Changed'})
  const outputs = [output('rough',1),output('comparison',2)]
  const steps = [
    {id:'draw',stage:'03',title:'Draw',action:'Draw.',goals:['rough']},
    {id:'compare',stage:'07',title:'Compare',action:'Compare.',goals:['comparison']}
  ]
  change(steps,outputs)
  return readWorkflow(JSON.stringify({title:'Demo',goals:[{aim:'Compare',outputs}],steps}))
}

test('unversioned goals use the same outcome and lists in both views', () => {
  const goal = legacy().goals[0].outputs[0]
  assert.equal(goal.outcome,'Visible')
  assert.deepEqual(goal.criteria,['Check'])
  assert.deepEqual(goal.reopen_if,['Changed'])
})

test('multiple outputs per stage, no global goal or approval needed', () => {
  const shared = legacy((steps,outputs) => {
    steps[0].goals.push('comparison')
    outputs[0].title = 'A & B <C>'
  })
  assert.match(renderGoalMap(shared),/STAGES 03 \/ 07/)
  for (const draw of [renderWorkflow,renderGoalMap]) assert.match(draw(shared),/A &amp; B &lt;C&gt;/)
  assert.throws(() => renderGoalMap(readWorkflow('title: T\nsteps: [{id: a, title: A, action: B}]')),/No goals/)
})

for (const [change,pattern] of [
  [s => s[0].goals = ['other'],/unknown goal/],
  [s => s[0].goals.push('rough'),/distinct goal/],
  [s => s[0].goals = ['comparison'],/No stage/],
  [s => s[0].goal = 4,/numeric badge/],
  [(_,o) => o[1].number = 1,/duplicate goal number/],
  [(_,o) => o[1].id = 'rough',/duplicate goal id/],
  [(_,o) => o[0].unknown = true,/unknown field/],
  [(_,o) => o[0].when = false,/when must/],
  [(_,o) => o[0].choice = [],/choice must/],
  [s => delete s[0].stage,/needs a stage/],
  [(_,o) => delete o[0].check,/check must/]
]) test('reject malformed goal definition '+pattern, () => {
  assert.throws(() => legacy(change),pattern)
})

test('progress preserves separate reviews and repeated outputs', () => {
  const map = renderGoalMap(data,{revision:7,records:[
    {id:'controls_a',goal:'controls',scope:'local',state:'keep',reviews:{agent:'revise',human:'keep'}},
    {id:'controls_b',goal:'controls',scope:'local',state:'needs_review',reviews:{automated:'keep'}}
  ]})
  assert.match(map,/controls_a.*agent revise.*human keep/)
  assert.match(map,/controls_b.*human —.*automated keep/)
  assert.equal(map.match(/No project record/g)?.length ?? 0,goals.length-1)
})

test('limited approval stays outside the production brief card', () => {
  const record = {id:'direction',goal:'direction',scope:'global',state:'keep',reviews:{human:'keep'}}
  const preview = renderGoalMap(data,{revision:2,approval_scope:'exploration',records:[],other_reviews:[record]})
  const header = preview.slice(0,preview.indexOf('<g id="goal-'))
  const cards = preview.slice(header.length)
  assert.match(header,/Exploration reviews only.*production approval pending/)
  assert.match(header,/human keep/)
  assert.doesNotMatch(cards,/human keep/)
  assert.match(cards,/No production review for this goal/)
  const full = renderGoalMap(data,{revision:4,approval_scope:'production',records:[record],other_reviews:[]})
  assert.match(full,/id="goal-direction"[\s\S]*human keep/)
  assert.doesNotMatch(full,/Exploration reviews only/)
})

test('assembly and refinement checks still apply without the optional controls', () => {
  const flow = renderWorkflow(data)
  const map = renderGoalMap(data)
  for (const [stepId,goalId] of [['assemble','regions'],['refine','controls']]) {
    const {when,goal:{when:offer}} = steps.find(s => s.id === stepId)
    assert.ok(when && offer)
    const step = data.steps.find(s => s.id === stepId)
    assert.deepEqual(step.goals,[goalId])
    const output = data.goals.flatMap(g => g.outputs).find(o => o.id === goalId)
    assert.equal(step.when,when)
    assert.ok(step.check)
    assert.equal(step.choice,undefined)
    assert.equal(output.when,offer)
    assert.ok(output.choice)
    for (const svg of [flow,map]) {
      const text = visibleText(svg)
      for (const line of ['When '+when,'Offer when '+offer,output.choice]) assert.ok(text.includes(normalize(line)),line)
    }
  }
})

test('workflow output cannot overwrite a reserved map in batch or single-file mode', t => {
  const cwd = mkdtempSync(join(tmpdir(),'reserved-map-'))
  t.after(() => rmSync(cwd,{recursive:true,force:true}))
  const cli = fileURLToPath(new URL('./render.mjs',import.meta.url))
  const run = (...args) => spawnSync(process.execPath,[cli,...args],{cwd,encoding:'utf8'})
  writeFileSync(join(cwd,'demo.yaml'),yaml)
  assert.equal(run('demo.yaml').status,0)
  const map = goalOutput(join(cwd,'demo.yaml'))
  const before = readFileSync(map)
  writeFileSync(join(cwd,'demo.goals.yaml'),yaml)
  assert.throws(() => sources(cwd),/Reserved goal map name/)
  for (const args of [['demo.goals.yaml'],['--check','demo.goals.yaml'],['demo.yaml',map],
                      ['demo.yaml','demo.GOALS.svg']]) {
    const result = run(...args)
    assert.equal(result.status,1)
    assert.match(result.stderr,/Reserved goal map name/)
    assert.deepEqual(readFileSync(map),before)
  }
  assert.equal(run('demo.goals.yaml','preview.svg').status,0)
  assert.equal(run('--check','--goals','demo.yaml',map).status,0)
})

test('build and check cover missing, retired and stale goal maps', t => {
  const cwd = mkdtempSync(join(tmpdir(),'goal-map-'))
  t.after(() => rmSync(cwd,{recursive:true,force:true}))
  const cli = fileURLToPath(new URL('./render.mjs',import.meta.url))
  const run = (...args) => spawnSync(process.execPath,[cli,...args,'in.yml'],{cwd,encoding:'utf8'})
  const input = join(cwd,'in.yml')
  const map = goalOutput(input)
  writeFileSync(input,yaml)
  assert.equal(run().status,0)
  assert.equal(run('--check').status,0)
  rmSync(map)
  assert.equal(run('--check').status,1)
  assert.equal(run('--goals').status,0)
  writeFileSync(map,'edited')
  assert.equal(run('--check','--goals').status,1)
  assert.equal(readFileSync(map,'utf8'),'edited')
  writeFileSync(input,'title: T\nsteps: [{id: a, title: A, action: B}]')
  assert.match(run('--check').stderr,/Map without goals/)
})
