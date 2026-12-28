import {parseDocument} from 'yaml'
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
const labels = ['stage', 'icon', 'when', 'approval', 'choice', 'gate', 'on_failure', 'check', 'requires_approval']
const stepKeys = [...common, ...labels, 'goal', 'type', 'kind', 'inputs', 'branches']

// Consecutive cards with the same condition form one optional unit. The
// bypass rejoins after the last card, never halfway through the unit.
export function blocks(steps) {
  const result = []
  for (const step of steps) {
    if (!step.when || result.at(-1)?.when !== step.when) {
      result.push({when:step.when, steps:[]})
    }
    result.at(-1).steps.push(step)
  }
  return result
}

export function readWorkflow(source) {
  const doc = parseDocument(source, {version: '1.2'})
  if (doc.errors.length || doc.warnings.length) throw doc.errors[0] ?? doc.warnings[0]
  const data = doc.toJS({maxAliasCount: 0})
  fields(data, ['title','steps'], ['title'], 'workflow')
  assert(Array.isArray(data.steps) && data.steps.length, 'Expected a nonempty steps list')
  const ids = new Set()
  const resumable = new Set()
  function register(id) {
    assert(/^[a-z][a-z0-9-]*$/.test(id), 'Invalid id ' + id)
    assert(!ids.has(id), 'Duplicate id ' + id)
    ids.add(id)
  }
  for (const [index, step] of data.steps.entries()) {
    fields(step, stepKeys, common, 'steps[' + index + ']')
    const {id, branches, goal, stage} = step
    register(id)
    fields(step, stepKeys, labels.filter(k => Object.hasOwn(step,k)), id)
    assert(!stage || /^\d\d[a-z]?(?:–\d\d)?$/.test(stage), id + ' needs a quoted stage like "00"')
    assert(goal === undefined || (Number.isInteger(goal) && goal >= 1 && goal <= 99),
      id + ' needs an integer goal from 1 to 99')
    assert(!step.approval || !step.choice, id + ' cannot have both approval and choice')
    assert(!step.gate || /^[a-z][a-z0-9-]*$/.test(step.gate), id + ' needs a gate name')
    assert(!step.on_failure || step.check, id + ' needs a check for its recovery rule')
    assert(!step.on_failure || resumable.has(step.on_failure),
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
      fields(b, [...common, 'stop'], common, id + '.branches')
      register(b.id)
      assert(b.stop === undefined || typeof b.stop === 'boolean', b.id + '.stop must be boolean')
    }
  }
  connect(data.steps)
  return data
}

function connect(steps) {
  const approvals = new Set()
  let entry = true
  let incoming = []
  for (const block of blocks(steps)) {
    const skipped = block.when ? incoming : []
    const skipFromStart = entry && Boolean(block.when)
    const available = block.when ? new Set(approvals) : approvals
    for (const step of block.steps) {
      const {id, inputs, branches, requires_approval} = step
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
      incoming = branches ? branches.filter(b => !b.stop).map(b => b.id) : [id]
      assert(incoming.length || step === steps.at(-1) || (block.when && step === block.steps.at(-1)),
        id + ' makes later steps unreachable')
    }
    incoming = [...skipped, ...incoming]
    entry = skipFromStart
  }
}
