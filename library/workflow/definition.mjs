import Ajv from 'ajv'
import {readFileSync} from 'node:fs'

const schema = new URL('./workflow.schema.json',import.meta.url)
const ajv = new Ajv({allErrors:true})
const validate = ajv.compile(JSON.parse(readFileSync(schema,'utf8')))

// Shared safeguards have one description across the guide and all diagrams.
export const mandatoryRules = {
  'repair-mean-on-copy': 'If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.'
}

export function offerText(when) {
  if (typeof when === 'string') return when
  const count = when.min_cleanup_candidates
  return (count === 2 ? 'two' : count)+' or more cleanups need comparison'
}

// Keep one graph for validation, diagrams and progress. The procedure and
// overview use the same step objects, grouped by the author's phase boundaries.
export function compileDefinition(source) {
  if (!validate(source)) {
    throw Error(validate.errors.map(e => {
      const problem = e.keyword === 'additionalProperties' ? 'unknown field '+e.params.additionalProperty : e.message
      return 'workflow'+e.instancePath+' '+problem
    }).join('\n'))
  }
  const phases = [], goals = []
  const groups = new Set()
  for (const {id,title,steps} of source.phases) {
    if (phases.some(phase => phase.id === id)) throw Error('Duplicate phase ' + id)
    const phase = {id,title,steps:[]}
    phases.push(phase)
    const outputs = []
    for (const {agent,user,goal,group,...step} of steps) {
      const previous = phase.steps.at(-1)
      if (group) {
        if (previous?.group === group) {
          if (previous.when !== step.when) throw Error('Conflicting conditions in group ' + group)
        } else if (groups.has(group)) throw Error('Non-contiguous group ' + group)
        groups.add(group)
      }
      step.group = group ?? null
      const {action,check,...rules} = agent
      if (rules.must) rules.must = rules.must.map(item =>
        typeof item === 'string' ? item : mandatoryRules[item.rule])
      step.action = action
      step.rules = rules
      if (check) step.check = check
      if (user?.approval) {
        if (goal?.when) throw Error(step.id + ' cannot put an approval on an optional offer')
        step.approval = user.approval
      }
      if (user?.choice && !goal?.when) step.choice = user.choice
      if (goal) {
        const output = {...goal}
        if (goal.when) output.when = offerText(goal.when)
        if (user?.choice && output.when) output.choice = user.choice
        outputs.push(output)
        step.goals = [output.id]
      }
      phase.steps.push(step)
    }
    if (outputs.length) goals.push({aim:title,outputs})
  }
  return {version:2,title:source.title,phases,steps:phases.flatMap(p => p.steps),
    goals:goals.length ? goals : undefined}
}
