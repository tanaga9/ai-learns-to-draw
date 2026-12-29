import {parseDocument} from 'yaml'
import {compileDefinition} from './definition.mjs'
import {icon} from './pictograms.mjs'

function assert(ok, message) {
  if (!ok) throw new Error(message)
}

function fields(obj, names, required, at) {
  assert(obj && typeof obj === 'object' && !Array.isArray(obj), at + ' must be a mapping')
  for (const key of Object.keys(obj)) {
    assert(names.includes(key), at + ' has unknown field ' + key)
  }
  for (const key of required) {
    const s = obj[key]
    assert(typeof s === 'string' && s.trim() && !/[\x00-\x08\x0B-\x1F\uFFFE\uFFFF]/u.test(s),
      at + '.' + key + ' must be nonempty text')
  }
}

const common = ['id', 'title', 'action']
const labels = ['stage', 'icon', 'when', 'approval', 'choice', 'gate', 'check', 'requires_approval']

// V2 joins only explicitly grouped cards. Legacy definitions group by prose.
export function blocks(steps) {
  const result = []
  for (const step of steps) {
    const previous = result.at(-1)
    const separate = step.group === null || step.group !== previous?.steps[0].group
    if (!step.when || previous?.when !== step.when || separate) {
      result.push({when:step.when, steps:[]})
    }
    result.at(-1).steps.push(step)
  }
  return result
}

export function readWorkflow(source) {
  const doc = parseDocument(source, {version: '1.2'})
  if (doc.errors.length || doc.warnings.length) throw doc.errors[0] ?? doc.warnings[0]
  const raw = doc.toJS({maxAliasCount: 0})
  const versioned = raw?.version !== undefined
  const data = versioned ? compileDefinition(raw) : raw
  if (!versioned) fields(data, ['title','steps','goals'], ['title'], 'workflow')
  const textKeys = [...labels, versioned ? 'resume_at' : 'on_failure']
  const allowed = [...common, ...textKeys, 'goal', 'goals', 'type', 'kind', 'inputs', 'branches']
  if (versioned) allowed.push('group','rules','done_when')
  assert(Array.isArray(data.steps) && data.steps.length, 'Expected a nonempty steps list')
  const ids = new Set()
  const resumable = new Set()
  function register(id) {
    assert(/^[a-z][a-z0-9-]*$/.test(id), 'Invalid id ' + id)
    assert(!ids.has(id), 'Duplicate id ' + id)
    ids.add(id)
  }
  for (const [index, step] of data.steps.entries()) {
    fields(step, allowed, common, 'steps[' + index + ']')
    const {id, branches, goal, stage} = step
    register(id)
    fields(step, allowed, textKeys.filter(k => Object.hasOwn(step,k)), id)
    if (!versioned && step.on_failure) {
      step.resume_at = step.on_failure
      delete step.on_failure
    }
    assert(!stage || /^\d\d[a-z]?(?:–\d\d)?$/.test(stage), id + ' needs a quoted stage like "00"')
    assert(goal === undefined || (Number.isInteger(goal) && goal >= 1 && goal <= 99),
      id + ' needs an integer goal from 1 to 99')
    assert(!step.approval || !step.choice, id + ' cannot have both approval and choice')
    assert(!step.gate || /^[a-z][a-z0-9-]*$/.test(step.gate), id + ' needs a gate name')
    assert(!step.resume_at || step.check, id + ' needs a check for its recovery rule')
    assert(!step.resume_at || resumable.has(step.resume_at),
      id + ' must resume at an earlier step')
    resumable.add(id)
    if (step.type === undefined) step.type = 'step'
    if (step.kind === undefined) step.kind = goal ? 'dark' : 'main'
    assert(['main','dark','keep','ref'].includes(step.kind), id + ' has unknown kind')
    icon(step.icon ?? 'plan', 0, 0, 1, 'black')
    if (step.type === 'step') {
      assert(branches === undefined, id + ' needs type parallel or choice for branches')
      continue
    }
    assert(['parallel','choice'].includes(step.type), id + ' has unknown type')
    assert(Array.isArray(branches) && branches.length >= 2 && branches.length <= 4,
      id + ' needs 2 to 4 branches')
    for (const b of branches) {
      fields(b, versioned ? [...common, 'stop', 'to'] : [...common, 'stop'], common, id + '.branches')
      if (b.to) {
        const from = data.phases.findIndex(p => p.steps.at(-1) === step)
        const to = data.phases.findIndex(p => p.steps[0].id === b.to)
        assert(step.type === 'choice' && !b.stop && from >= 0 && to > from,
          b.id + ' must route a choice at phase end to the start of a later phase')
      }
      register(b.id)
      assert(b.stop === undefined || typeof b.stop === 'boolean', b.id + '.stop must be boolean')
    }
  }
  linkGoals(data)
  connect(data.steps)
  return data
}

function connect(steps) {
  const approvals = new Set()
  const transfers = new Map()
  let entry = true
  let incoming = []
  for (const block of blocks(steps)) {
    const skipped = block.when ? incoming : []
    const skipFromStart = entry && Boolean(block.when)
    const available = block.when ? new Set(approvals) : approvals
    for (const step of block.steps) {
      const {id, inputs, branches, requires_approval} = step
      // A direct entry executes the target even when the normal route can skip it.
      for (const lane of transfers.get(id) ?? []) {
        incoming = [...incoming, lane.id]
        for (const key of available) if (!lane.approvals.has(key)) available.delete(key)
        for (const key of approvals) if (!lane.approvals.has(key)) approvals.delete(key)
      }
      assert(!requires_approval || available.has(requires_approval),
        id + ' requires an earlier unconditional approval or one in this block at ' + requires_approval)
      if (step.approval) available.add(id)
      if (inputs !== undefined) {
        assert(Array.isArray(inputs) && inputs.length === incoming.length &&
          incoming.every(key => inputs.includes(key)), id + ' expected inputs [' + incoming.join(', ') + ']')
      }
      step.inputs = incoming
      step.entry = entry
      entry = false
      for (const b of branches ?? []) {
        if (!b.to) continue
        if (!transfers.has(b.to)) transfers.set(b.to, [])
        transfers.get(b.to).push({id:b.id, approvals:new Set(available)})
      }
      incoming = branches ? branches.filter(b => !b.stop && !b.to).map(b => b.id) : [id]
      assert(incoming.length || step === steps.at(-1) || (block.when && step === block.steps.at(-1)),
        id + ' makes later steps unreachable')
    }
    incoming = [...skipped, ...incoming]
    entry = skipFromStart
  }
}

// The tree expresses purpose. The ordered steps alone define execution.
function linkGoals({version,goals,steps}) {
  const byId = new Map()
  const numbers = new Set()
  if (goals !== undefined) {
    assert(Array.isArray(goals) && goals.length, 'Expected a nonempty goals list')
    for (const group of goals) {
      fields(group,['aim','outputs'],['aim'],'goal group')
      assert(Array.isArray(group.outputs) && group.outputs.length, 'Expected outputs for ' + group.aim)
      for (const goal of group.outputs) {
        if (version === undefined) {
          const required = ['id','title','effect','check','reopen_if']
          const optional = ['when','choice']
          fields(goal,[...required,'number',...optional],
            [...required,...optional.filter(k => Object.hasOwn(goal,k))],'goal')
          goal.outcome = goal.effect
          goal.criteria = [goal.check]
          goal.reopen_if = [goal.reopen_if]
          delete goal.effect
          delete goal.check
        }
        const {id,number} = goal
        assert(/^[a-z][a-z0-9-]{0,79}$/.test(id) && !byId.has(id),'Invalid or duplicate goal id ' + id)
        assert(Number.isInteger(number) && number >= 1 && number <= 99 && !numbers.has(number),
          'Invalid or duplicate goal number for ' + id)
        byId.set(id,goal)
        numbers.add(number)
      }
    }
  }
  const used = new Set()
  for (const step of steps) {
    assert(!goals || !step.goal, 'Use goals instead of a numeric badge at ' + step.id)
    if (step.goals === undefined) continue
    assert(step.stage && Array.isArray(step.goals) && step.goals.length &&
      new Set(step.goals).size === step.goals.length, step.id + ' needs a stage and distinct goal IDs')
    for (const key of step.goals) {
      assert(byId.has(key), step.id + ' references unknown goal ' + key)
      used.add(key)
    }
  }
  for (const key of byId.keys()) assert(used.has(key), 'No stage for goal ' + key)
}
