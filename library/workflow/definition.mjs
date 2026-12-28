import Ajv from 'ajv'
import {readFileSync} from 'node:fs'

const schema = new URL('./workflow.schema.json',import.meta.url)
const ajv = new Ajv({allErrors:true})
const validate = ajv.compile(JSON.parse(readFileSync(schema,'utf8')))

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
    for (const {agent,user,milestone,group,...step} of steps) {
      const previous = phase.steps.at(-1)
      if (group) {
        if (previous?.group === group) {
          if (previous.when !== step.when) throw Error('Conflicting conditions in group ' + group)
        } else if (groups.has(group)) throw Error('Non-contiguous group ' + group)
        groups.add(group)
      }
      step.group = group ?? null
      const {action,check,...rules} = agent
      step.action = action
      step.rules = rules
      if (check) step.check = check
      if (user?.approval) {
        if (milestone?.when) throw Error(step.id + ' cannot put an approval on an optional offer')
        step.approval = user.approval
      }
      if (user?.decision && !milestone?.when) step.choice = user.decision
      if (milestone) {
        const {goal,acceptance,reopen_if,...output} = milestone
        output.effect = goal
        output.check = acceptance.join('\n')
        output.reopen_if = reopen_if.join('\n')
        if (user?.decision && output.when) output.choice = user.decision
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
