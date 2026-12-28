import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {parse,stringify} from 'yaml'
import {goalOutput,guideOutput,overviewOutput,projectSources,sources} from './catalogue.mjs'
import {blocks,readWorkflow} from './model.mjs'
import {renderGuide,renderOverview} from './guide.mjs'
import {renderWorkflow} from './workflow.mjs'
import {renderGoalMap} from './goals.mjs'

const source = fileURLToPath(new URL('../../styles/refined-anime/workflow.yaml',import.meta.url))
const yaml = readFileSync(source,'utf8')
const data = readWorkflow(yaml)

test('the authoring guide uses current goal fields and valid unversioned examples', () => {
  const docs = readFileSync(new URL('./README.md',import.meta.url),'utf8')
  const examples = Array.from(docs.matchAll(/`{3}yaml\n([\s\S]+?)\n`{3}/g),m => readWorkflow(m[1]))
  assert.equal(examples[0].version,2)
  assert.ok(examples[0].goals[0].outputs[0].criteria.length)
  assert.ok(examples.some(w => !w.version && w.steps.some(step => step.resume_at)))
  assert.ok(examples.some(w => !w.version && w.goals))
})

function edited(change) {
  const raw = parse(yaml)
  const steps = Object.fromEntries(raw.phases.flatMap(p => p.steps.map(s => [s.id,s])))
  change(steps,raw)
  return readWorkflow(stringify(raw,{lineWidth:0}))
}

// Read literal content once per format. Exclude the embedded overview so a
// matching Mermaid label cannot conceal missing instructions in the guide.
function overviewText(diagram) {
  return diagram.replace(/#(\d+);/g,(_,n) => String.fromCodePoint(Number(n)))
}

function guideText(guide) {
  return guide.split('\n```\n')[1]
    .replace(/\\([\\`*_\[\]~|])/g,'$1')
    .replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&')
}

function checkContent(raw,guide,diagram) {
  const overview = overviewText(diagram)
  const body = guideText(guide)
  for (const phase of raw.phases) {
    assert.ok(overview.includes(phase.title),phase.title)
    for (const {agent,user,goal,done_when,branches} of phase.steps) {
      for (const text of [done_when,...Object.values(agent).flat(),...Object.values(user ?? {}),
          ...(branches ?? []).map(b => b.action)]) assert.ok(body.includes(text),text)
      if (!goal) continue
      assert.ok(overview.includes(goal.title),goal.title)
      for (const line of [goal.title,goal.outcome,...goal.criteria,...goal.reopen_if]) {
        assert.ok(body.includes(line),line)
      }
    }
  }
}

const shared = fileURLToPath(new URL('../../workflows/',import.meta.url))
for (const path of sources(shared)) {
  const raw = readFileSync(path,'utf8')
  const workflow = readWorkflow(raw)
  test(workflow.title+' has a complete v2 guide, overview and goal map', () => {
    assert.equal(workflow.version,2)
    const guide = renderGuide(workflow)
    const diagram = renderOverview(workflow)
    const map = renderGoalMap(workflow)
    assert.equal(guide,readFileSync(guideOutput(path),'utf8'))
    assert.equal(diagram,readFileSync(overviewOutput(path),'utf8'))
    assert.equal(map,readFileSync(goalOutput(path),'utf8'))
    assert.ok(guide.includes('```mermaid\n'+diagram+'```'))
    checkContent(parse(raw),guide,diagram)
    const goals = workflow.goals.flatMap(g => g.outputs)
    assert.deepEqual(goals.map(g => g.number),goals.map((_,i) => i+1))
    for (const goal of goals) assert.ok(map.includes('id="goal-'+goal.id+'"'))
    const approvals = workflow.steps.filter(s => s.approval)
    assert.equal(map.match(/Approval required/g)?.length ?? 0,approvals.length)
    for (const step of approvals) {
      if (step.gate === 'direction') assert.deepEqual(step.goals,['direction'])
      if (step.gate === 'layout') assert.deepEqual(step.goals,['layout-approval'])
    }
    assert.doesNotMatch(map,/No project record|Project revision/)
  })
}

function overview(name) {
  return renderOverview(readWorkflow(readFileSync(join(shared,name+'.yaml'),'utf8')))
}

for (const [name,start] of [['common','brief'],['conceptual-illustration','message']]) {
  test(name+' can end after comparison or bypass it for a settled brief', () => {
    const diagram = overview(name)
    assert.equal(diagram.match(/Run when the explanation is open/g).length,1)
    assert.doesNotMatch(diagram,/Choose only the steps needed/)
    assert.ok(diagram.includes('p_'+start+' -. skip .-> p_direction'))
    assert.ok(diagram.includes('p_explore --> stop_study(["Comparison only · END"])'))
    assert.ok(diagram.includes('p_explore -->|"Production"| p_direction'))
    assert.doesNotMatch(diagram,/stop_study -->/)
  })
}

test('parallel lanes remain visible without a goal or approval', () => {
  assert.ok(renderOverview(data).includes('05 · Check the guide<br/>In parallel · Eyes and face / Hair and cloth'))
  const study = parse(readFileSync(join(shared,'study.yaml'),'utf8'))
  const trial = study.phases.flatMap(p => p.steps).find(s => s.id === 'experiment')
  delete trial.goal
  const diagram = renderOverview(readWorkflow(stringify(study)))
  assert.match(diagram,/In parallel · Baseline \/ Variant/)
  assert.doesNotMatch(diagram,/Matched examples/)
})

test('only the interactive rule test can be bypassed', () => {
  const diagram = overview('information-graphics')
  assert.ok(diagram.includes('p_encoding --> p_representation'))
  assert.ok(diagram.includes('p_representation --> p_interaction'))
  assert.ok(diagram.includes('p_representation -. skip .-> p_verification'))
  assert.doesNotMatch(diagram,/p_encoding -\. skip/)
})

test('overview distinguishes parallel checks from a choice of finish', () => {
  const common = overview('common')
  assert.match(common,/In parallel · Rough A \/ Rough B \/ Rough C/)
  assert.match(common,/Choose one · Raster \/ Editable/)
  assert.match(common,/Offer when two or more cleanups need comparison/)
  const info = overview('information-graphics')
  assert.match(info,/Run when testing an interactive rule/)
  assert.match(info,/In parallel · Allowed change \/ Forbidden action/)
  assert.match(overview('study'),/In parallel · Baseline \/ Variant/)
})

test('one definition supplies every phase, goal and user role in the guide', () => {
  const guide = renderGuide(data)
  const diagram = renderOverview(data)
  assert.equal(guide,readFileSync(guideOutput(source),'utf8'))
  assert.equal(diagram,readFileSync(overviewOutput(source),'utf8'))
  assert.ok(guide.includes('```mermaid\n'+diagram+'```'))
  assert.match(diagram,/p_cleanup -\. skip \.-> p_delivery/)
  assert.match(diagram,/Approval required when using a 3D blockout/)
  assert.equal(guide.match(/User approval required/g).length,2)
  assert.equal(guide.match(/User choice for this offer/g).length,3)
  assert.match(guide,/Where to resume[\s\S]*04 · Compare the mean.*03 · Direct[\s\S]*07 · Inspect.*06 · Direct/)
  assert.doesNotMatch(guide,/undefined|No project record|Project revision/)
  checkContent(parse(yaml),guide,diagram)
})

test('goal criteria, agent check and step completion stay separate', () => {
  const workflow = edited(s => {
    s.compare.goal.criteria = ['First criterion.','Second criterion.']
    s.compare.goal.reopen_if = ['Crop changes.','ID changes.']
  })
  const goal = workflow.goals.flatMap(g => g.outputs).find(g => g.id === 'comparison')
  assert.deepEqual(goal.criteria,['First criterion.','Second criterion.'])
  assert.deepEqual(goal.reopen_if,['Crop changes.','ID changes.'])
  const step = workflow.steps.find(s => s.id === 'compare')
  assert.equal(step.resume_at,'cleanup')
  const guide = guideText(renderGuide(workflow))
  assert.ok(guide.includes('**Outcome** '+goal.outcome))
  assert.ok(guide.includes('**Criteria**\n\n- First criterion.\n- Second criterion.'))
  assert.ok(guide.includes('**Reopen if**\n\n- Crop changes.\n- ID changes.'))
  assert.ok(guide.includes('**Agent check** '+step.check))
  assert.ok(guide.includes('**Done when** '+step.done_when))
})

test('05 requires testing a repair on a copy when the mean hides a required cue', () => {
  const step = data.steps.find(s => s.id === 'guide')
  const repair = step.rules.must?.find(rule => rule.includes('local repair on a copy'))
  assert.match(repair ?? '',/if the mean obscures a required cue/i)
  assert.ok(guideText(renderGuide(data)).includes('**MUST** '+repair))
  assert.match(renderWorkflow(data),/MUST [^<]*local repair on a copy/)
})

test('overview preserves offer conditions independently of stage and phase bypasses', () => {
  const diagram = overviewText(renderOverview(data))
  for (const id of ['compare','assemble','refine']) {
    const step = data.steps.find(s => s.id === id)
    const goal = data.goals.flatMap(g => g.outputs).find(g => g.id === step.goals[0])
    const offer = '<br/>Offer when '+goal.when
    if (step.when) assert.ok(diagram.includes(step.title+'<br/>Run when '+step.when),id)
    assert.ok(diagram.includes(goal.title+offer),id)
    const withoutOffer = edited(s => delete s[id].goal.when)
    assert.equal(overviewText(renderOverview(withoutOffer)),diagram.replace(offer,''))
  }
})

for (const [change,issue] of [
  [(_,raw) => raw.version = 3,/version must be equal/],
  [(_,raw) => raw.phases[1].id = raw.phases[0].id,/Duplicate phase/],
  [s => s.board.agent.mustnot = ['No'],/agent unknown field mustnot/],
  [s => s.compare.milestone = structuredClone(s.compare.goal),/unknown field milestone/],
  [s => s.compare.goal.goal = 'Visible',/goal unknown field goal/],
  [s => s.compare.goal.acceptance = ['OK'],/goal unknown field acceptance/],
  [s => s.compare.user = {decision:'Pick'},/user unknown field decision/],
  [s => s.compare.on_failure = 'cleanup',/unknown field on_failure/],
  [s => delete s.compare.agent.check,/needs a check/],
  [s => s.compare.goal.criteria = [],/criteria must NOT have fewer/],
  [s => s.compare.goal.reopen_if = [' '],/reopen_if\/0 must match/],
  [s => s.compare.goal.number = s.direction.goal.number,/duplicate goal number/],
  [s => s.compare.goal.id = s.direction.goal.id,/duplicate goal id/],
  [s => delete s.guide.done_when,/required property 'done_when'/],
  [s => s.board.user.approval = 'Approve',/user must NOT have more/],
  [s => s.compare.user = {approval:'Approve'},/approval on an optional offer/],
  [s => s.direction.group = 'joined',/property when/],
  [s => s.roughs.requires_approval = 'blockout',/earlier unconditional approval/],
  [s => s.roughs.inputs = ['blockout'],/expected inputs/],
  [s => s.compare.resume_at = 'review',/earlier step/]
]) test('v2 rejects '+issue, () => assert.throws(() => edited(change),issue))

test('equal prose does not bind independent optional steps or share their approvals', () => {
  function sequence(group,requires_approval) {
    const steps = ['a','b','c'].map(id => ({
      id,stage:'00',title:id,agent:{action:'Do it.'},done_when:'Checked.'
    }))
    Object.assign(steps[0],{when:'needed',group,user:{approval:'Approve.'}})
    Object.assign(steps[1],{when:'needed',group,requires_approval})
    return readWorkflow(stringify({version:2,title:'Group',phases:[{id:'test',title:'Test',steps}]}))
  }
  const apart = sequence()
  assert.equal(blocks(apart.steps).length,3)
  assert.deepEqual(apart.steps[2].inputs,['a','b'])
  assert.throws(() => sequence(undefined,'a'),/earlier unconditional approval/)
  const together = sequence('pair','a')
  assert.equal(blocks(together.steps).length,2)
  assert.deepEqual(together.steps[2].inputs,['b'])
  assert.match(renderGuide(together),/group `pair`/)
  assert.throws(() => edited(s => s.redraw.group = s.assemble.group = 'pair'),/Conflicting conditions/)
  assert.throws(() => edited(s => s.redraw.group = s.refine.group = 'pair'),/Non-contiguous group/)
})

test('literal punctuation stays inside generated labels', () => {
  let definition
  const changed = edited((s,raw) => {
    definition = raw
    raw.phases[0].title = 'A "quote" <tag> & B'
    s.board.goal.title = 'Mark #1 & #2'
    s.board.agent.must = ['Use <this> and [that](link).','Compare A & B with * and &amp;.']
  })
  checkContent(definition,renderGuide(changed),renderOverview(changed))
  assert.match(renderOverview(changed),/A #34;quote#34; #60;tag#62; #38; B/)
  assert.ok(renderGuide(changed).includes('Use &lt;this&gt; and \\[that\\](link).'))
  assert.match(renderWorkflow(changed),/MUST Use &lt;this&gt;/)
})

test('check covers missing, stale and retired guides and overviews without writing', t => {
  const root = mkdtempSync(join(tmpdir(),'workflow-guide-'))
  t.after(() => rmSync(root,{recursive:true,force:true}))
  const cli = fileURLToPath(new URL('./render.mjs',import.meta.url))
  const run = (...args) => spawnSync(process.execPath,[cli,...args,'in.yml'],{cwd:root,encoding:'utf8'})
  const input = join(root,'in.yml')
  writeFileSync(input,yaml)
  assert.equal(run().status,0)
  assert.equal(run('--check').status,0)
  for (const [flag,file] of [['--overview',overviewOutput(input)],['--guide',guideOutput(input)]]) {
    rmSync(file)
    assert.equal(run('--check').status,1)
    assert.equal(run(flag).status,0)
    writeFileSync(file,'edited')
    assert.equal(run('--check',flag).status,1)
    assert.equal(readFileSync(file,'utf8'),'edited')
    assert.equal(run(flag).status,0)
  }
  writeFileSync(input,'title: T\nsteps: [{id: a, title: A, action: B}]')
  rmSync(join(root,'diagrams','in.goals.svg'))
  assert.match(run('--check').stderr,/Guide without phases/)
  rmSync(guideOutput(input))
  assert.match(run('--check').stderr,/Overview without phases/)
  assert.match(run('--guide').stderr,/version 2/)
})

test('full checks find orphaned v2 style views without claiming unrelated notes', t => {
  const root = mkdtempSync(join(tmpdir(),'workflow-retired-'))
  t.after(() => rmSync(root,{recursive:true,force:true}))
  const style = join(root,'styles','test')
  mkdirSync(style,{recursive:true})
  mkdirSync(join(root,'workflows'))
  writeFileSync(join(root,'workflows','demo.yaml'),yaml)
  writeFileSync(join(style,'README.md'),'')
  assert.equal(projectSources(root,true).length,1)
  for (const name of ['workflow.md','workflow.mmd']) {
    writeFileSync(join(style,name),'')
    assert.throws(() => projectSources(root,true),/without YAML source/)
    rmSync(join(style,name))
  }
})
