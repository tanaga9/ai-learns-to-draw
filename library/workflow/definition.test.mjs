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
import {mandatoryRules,offerText} from './definition.mjs'
import {renderGuide,renderOverview} from './guide.mjs'
import {escape,renderWorkflow} from './workflow.mjs'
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

// Collect every role in order, including stray rows on steps with no user role.
function checkUserRoles(steps,body) {
  const expected = []
  for (const {id,user,goal} of steps) {
    if (user?.approval) expected.push([id,'approval required',user.approval])
    if (user?.choice) expected.push([id,goal?.when ? 'choice for this offer' : 'choice',user.choice])
  }
  const actual = []
  let id
  for (const line of body.split('\n')) {
    const heading = line.match(/^### .* \(`([a-z][a-z0-9-]*)`\)$/)
    if (heading) id = heading[1]
    const role = line.match(/^\*\*User (.+?)\*\*(?: (.*))?$/)
    if (role) actual.push([id,role[1],role[2]])
  }
  assert.deepEqual(actual,expected,'User roles must match their steps')
}

function checkContent(raw,guide,diagram) {
  const overview = overviewText(diagram)
  const body = guideText(guide)
  const steps = raw.phases.flatMap(p => p.steps)
  checkUserRoles(steps,body)
  const retries = body.split('## Where to resume')[1]?.split('\n') ?? []
  for (const phase of raw.phases) {
    assert.ok(overview.includes(phase.title),phase.title)
    for (const step of phase.steps) {
      const {agent,goal,done_when,branches,resume_at} = step
      for (const item of [done_when,...Object.values(agent).flat(),...(branches ?? []).map(b => b.action)]) {
        const text = typeof item === 'string' ? item : mandatoryRules[item.rule]
        assert.ok(body.includes(text),text)
      }
      if (resume_at) {
        const target = steps.find(s => s.id === resume_at)
        const from = '- **'+step.stage+' · '+step.title+'**'
        const to = '**'+target.stage+' · '+target.title+'** (`'+target.id+'`)'
        assert.ok(retries.some(row => row.startsWith(from) && row.includes(to)),step.id)
      }
      if (step.type === 'parallel' || (step.type === 'choice' && !branches.some(b => b.stop))) {
        const label = step.type === 'parallel' ? 'In parallel' : 'Choose one'
        assert.ok(overview.includes(label+' · '+branches.map(b => b.title).join(' / ')),step.id)
      }
      if (!goal) continue
      if (goal.when) {
        const offer = offerText(goal.when)
        assert.ok(overview.includes(goal.title+'<br/>Offer when '+offer),goal.id)
        assert.ok(body.includes('**Offer when** '+offer),goal.id)
      }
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
    assert.deepEqual(Array.from(map.matchAll(/<g id="goal-([^"]+)">/g),m => m[1]),goals.map(g => g.id))
    const approvals = workflow.steps.filter(s => s.approval)
    const approvalCards = map.split('<g id="goal-').slice(1).filter(card => card.includes('>USER APPROVAL</text>'))
    assert.deepEqual(approvalCards.map(card => card.split('"')[0]),approvals.flatMap(s => s.goals ?? []))
    for (const step of approvals) {
      if (step.gate === 'direction') assert.deepEqual(step.goals,['direction'])
      if (step.gate === 'layout') assert.deepEqual(step.goals,['layout-approval'])
    }
    assert.doesNotMatch(map,/No project record|Project revision/)
  })
}

function sharedWorkflow(name) {
  return readWorkflow(readFileSync(join(shared,name+'.yaml'),'utf8'))
}

for (const [name,start] of [['common','brief'],['conceptual-illustration','message']]) {
  test(name+' can end after comparison or bypass it for a settled brief', () => {
    const workflow = sharedWorkflow(name)
    const phase = workflow.phases.find(p => p.id === 'explore')
    const diagram = overviewText(renderOverview(workflow))
    const row = diagram.split('\n').find(line => line.startsWith('  p_explore['))
    assert.ok(phase.steps[0].when)
    assert.equal(row.split('Run when '+phase.steps[0].when).length,2)
    assert.doesNotMatch(row,/Choose only the steps needed/)
    const branches = phase.steps.at(-1).branches
    const stop = branches.find(b => b.id === 'study')
    const onward = branches.find(b => b.id === 'develop')
    assert.ok(stop.stop && !onward.stop)
    assert.ok(diagram.includes('p_'+start+' -. skip .-> p_direction'))
    assert.ok(diagram.includes('p_explore --> stop_study(["'+stop.title+' · END"])'))
    assert.ok(diagram.includes('p_explore -->|"'+onward.title+'"| p_direction'))
    assert.doesNotMatch(diagram,/stop_study -->/)
  })
}

test('parallel lanes remain visible without a goal or approval after renaming', () => {
  const changed = edited(s => {
    s.inspect.title = 'Inspect the guide'
    s.inspect.branches[0].title = 'Eyes & gaze'
    delete s.inspect.goal
  })
  const step = changed.steps.find(s => s.id === 'inspect')
  const labels = step.branches.map(b => b.title).join(' / ')
  assert.ok(overviewText(renderOverview(changed)).includes(step.stage+' · '+step.title+'<br/>In parallel · '+labels))
  const study = parse(readFileSync(join(shared,'study.yaml'),'utf8'))
  const trial = study.phases.flatMap(p => p.steps).find(s => s.id === 'experiment')
  delete trial.goal
  const diagram = overviewText(renderOverview(readWorkflow(stringify(study))))
  assert.ok(diagram.includes('In parallel · '+trial.branches.map(b => b.title).join(' / ')))
  assert.ok(diagram.includes(trial.stage+' · '+trial.title+'<br/>In parallel'))
})

test('only the interactive rule test can be bypassed', () => {
  const workflow = sharedWorkflow('information-graphics')
  const diagram = overviewText(renderOverview(workflow))
  const interaction = workflow.steps.find(s => s.id === 'test')
  assert.ok(interaction.when && diagram.includes('Run when '+interaction.when))
  assert.ok(diagram.includes('p_encoding --> p_representation'))
  assert.ok(diagram.includes('p_representation --> p_interaction'))
  assert.ok(diagram.includes('p_representation -. skip .-> p_verification'))
  assert.doesNotMatch(diagram,/p_encoding -\. skip/)
})

test('published routes preserve parallel work and the choice of finish', () => {
  for (const [name,id,type] of [
    ['common','roughs','parallel'], ['common','finish','choice'],
    ['information-graphics','test','parallel'], ['study','experiment','parallel']
  ]) {
    const step = sharedWorkflow(name).steps.find(s => s.id === id)
    assert.equal(step.type,type,id)
    assert.ok(step.branches.every(b => !b.stop),id)
  }
  const common = sharedWorkflow('common')
  const review = common.steps.find(s => s.id === 'select')
  assert.ok(review.check && !review.when)
  const comparison = common.goals.flatMap(g => g.outputs).find(g => g.id === 'comparison')
  assert.ok(comparison.when && comparison.choice)
})

test('one definition supplies every phase, goal and user role in the guide', () => {
  const guide = renderGuide(data)
  const diagram = renderOverview(data)
  assert.equal(guide,readFileSync(guideOutput(source),'utf8'))
  assert.equal(diagram,readFileSync(overviewOutput(source),'utf8'))
  assert.ok(guide.includes('```mermaid\n'+diagram+'```'))
  assert.match(diagram,/p_cleanup -\. skip \.-> p_delivery/)
  const camera = data.steps.find(s => s.gate === 'layout')
  assert.ok(camera.approval && camera.when)
  assert.ok(overviewText(diagram).includes('Approval required when '+camera.when))
  assert.equal(data.steps.find(s => s.id === 'mean').resume_at,'roughs')
  assert.equal(data.steps.find(s => s.id === 'compare').resume_at,'cleanup')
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

test('a guide rejects extra, missing, misplaced and incorrectly scoped roles', () => {
  const steps = [
    {id:'a',user:{choice:'Pick.'},goal:{when:'needed'}},
    {id:'b',user:{approval:'Agree.'}},
    {id:'c'}
  ]
  const body = '### 00 · Start (`a`)\n**User choice for this offer** Pick.\n' +
    '### 01 · Confirm (`b`)\n**User approval required** Agree.\n### 02 · Work (`c`)'
  checkUserRoles(steps,body)
  for (const bad of [
    body+'\n**User approval required** Agree.',
    body+'\n**User approval required**',
    body.replace('**User approval required** Agree.',''),
    body.replace('(`b`)','(`a`)'),
    body.replace(' for this offer','')
  ]) assert.throws(() => checkUserRoles(steps,bad),/User roles/)
})

for (const [path,guideId,reviewId] of [
  [source,'guide','compare'],
  [join(shared,'common.yaml'),'guide','select'],
  [join(shared,'figure-illustration.yaml'),'roughs']
]) {
  const raw = readFileSync(path,'utf8')
  const workflow = readWorkflow(raw)
  const steps = parse(raw).phases.flatMap(p => p.steps)
  const mixerId = guideId === 'roughs' ? 'roughs' : 'mean'
  test(workflow.title+' lets the user choose a guide before cleanup', () => {
    const ids = steps.map(s => s.id)
    const mixer = steps.find(s => s.id === mixerId)
    assert.ok(ids.indexOf('roughs') <= ids.indexOf(mixerId))
    assert.ok(ids.indexOf(mixerId) <= ids.indexOf(guideId))
    assert.ok(ids.indexOf(guideId) < ids.indexOf('cleanup'))
    assert.match(mixer.title, /Rough Mixer/)
    assert.match(mixer.user.choice, /equal mean.*mix/)
    assert.equal(mixer.when, undefined)
  })
  for (const [id,key] of [
    [steps.find(s => s.gate === 'direction').id,'recommend-route'],
    [reviewId ?? 'cleanup','separate-verdicts'],
    [reviewId ? 'review' : 'finish','separate-verdicts'],
    [path === source ? 'redraw' : reviewId ? 'finish' : 'cleanup','review-redraw'],
    ...(path === source ? [['early-txt2img','separate-verdicts']] : []),
    [steps.find(s => s.id === 'rough-brief').inputs[0],'choose-layout'],
    ['rough-brief','finalize-rough-brief'],
    ['rough-brief','transfer-layout'],
    ['structure','review-structure'],
    ['roughs','check-colour'],
    ['roughs','revise-independent-roughs'],
    [mixerId,'open-rough-mixer'],
    [guideId,'repair-mean-on-copy'],
    [guideId,'use-selected-guide']
  ]) {
    test(workflow.title+' requires '+key+' at '+id, () => {
      const step = steps.find(s => s.id === id)
      assert.ok(step.agent.must?.some(item => item.rule === key),id+' requires '+key)
      const rule = mandatoryRules[key]
      assert.ok(rule)
      const section = guideText(renderGuide(workflow)).split('(`'+id+'`)')[1].split('\n### ')[0]
      const card = renderWorkflow(workflow).split('<g id="'+id+'"')[1].split('</desc>')[0]
      assert.ok(section.includes('**MUST** '+rule))
      assert.ok(card.includes('MUST '+escape(rule)))
    })
  }
  if (!reviewId) continue
  test(workflow.title+' reviews one cleanup and offers comparison starting at two', () => {
    const step = steps.find(s => s.id === reviewId)
    assert.equal(step.goal.id,'comparison')
    assert.equal(step.stage,'07')
    assert.equal(step.when,undefined)
    assert.ok(step.agent.check && step.user.choice)
    assert.deepEqual(step.goal.when,{min_cleanup_candidates:2})
    const comparison = workflow.goals.flatMap(g => g.outputs).find(g => g.id === step.goal.id)
    assert.equal(comparison.when,offerText(step.goal.when))
    assert.match(comparison.when,/^(two|2)\b/i)
  })
}

test('the comparison label follows its numeric threshold in every view', () => {
  const changed = edited(s => s.compare.goal.when = {min_cleanup_candidates:3})
  for (const render of [renderGuide,renderOverview,renderWorkflow,renderGoalMap]) {
    assert.match(render(changed),/Offer when 3 or more/)
  }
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
  [s => s.guide.agent.must = [{rule:'unknown'}],/rule must be equal/],
  [s => s.guide.agent.should = [{rule:'repair-mean-on-copy'}],/should\/0 must be string/],
  [s => s.compare.goal.when = {min_cleanup_candidates:1},/min_cleanup_candidates must be >= 2/],
  [s => s.compare.goal.when = {min_cleanup_candidates:2.5},/min_cleanup_candidates must be integer/],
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


test('00a can deliver, enter redraw directly or leave the full route intact', () => {
  const early = data.steps.find(s => s.id === 'early-txt2img')
  assert.equal(early.requires_approval,'direction')
  assert.equal(early.type,'choice')
  assert.deepEqual(early.inputs,['direction'])
  assert.ok(early.when && early.approval)
  assert.deepEqual(data.steps.find(s => s.id === 'emphasis').inputs,['direction','early-plan'])
  assert.deepEqual(data.steps.find(s => s.id === 'redraw').inputs,['compare','early-edit'])
  const overview = renderOverview(data)
  for (const edge of ['p_brief -. skip .-> p_composition',
    'p_early -->|"Plan layout"| p_composition','p_early -->|"Redraw"| p_finish',
    'p_early -->|"Deliver original"| p_delivery']) assert.ok(overview.includes(edge))
  for (const stage of ['08','11']) {
    assert.ok(renderWorkflow(data).includes('>GO TO '+stage+'</text>'))
    assert.ok(renderGuide(data).includes('Go to **'+stage))
  }
  for (const change of [{to:'direction'},{to:'absent'},{to:'refine'},{stop:true}]) {
    assert.throws(() => edited(s => Object.assign(s['early-txt2img'].branches[0],change)),
      /must route a choice/)
  }
  assert.throws(() => edited(s => {
    s.emphasis.user = {approval:'Approve the plan.'}
    s.redraw.requires_approval = 'emphasis'
  }), /earlier unconditional approval/)
})
