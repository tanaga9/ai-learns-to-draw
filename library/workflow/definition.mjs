import Ajv from 'ajv'
import {readFileSync} from 'node:fs'

const schema = new URL('./workflow.schema.json',import.meta.url)
const ajv = new Ajv({allErrors:true})
const validate = ajv.compile(JSON.parse(readFileSync(schema,'utf8')))

// Shared safeguards have one description across the guide and all diagrams.
export const mandatoryRules = {
  'recommend-route': 'Propose the least complex route that can preserve the fixed cues. Name the unresolved spatial question, editing needs, permissions, reason and fallback. A recommendation grants no approval.',
  'separate-verdicts': 'Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.',
  'review-redraw': 'Keep the original. Compare each edit at matching bounds and in context. Restore weaker or neutral changes, show uncertain alternatives and test the improved parts together. Review the new whole before selection.',
  'choose-layout': 'Use the agreed 2D layout when it resolves perspective, foreshortening, overlap and support. Use 3D when required or when it can resolve a remaining spatial question. Model only the necessary parts. Arrange the board before building.',
  'finalize-rough-brief': 'Carry forward settled choices without asking again. Specify crop, pose, contacts, hair flow, clothing, gaze, expression, palette and light where relevant. Identify the controlling source for each feature. Separate fixed cues, adaptations, artist choices and exclusions. Resolve conflicts before assignment.',
  'transfer-layout': 'For 3D, bind the approved render and saved view to projected landmarks, depth order, contact details and relevant masks or lighting guides. Label hidden joints and estimates. Keep guides out of blends and model inputs.',
  'review-structure': 'Save each structural rough separately. Compare the whole and matched crops with the layout, then inspect without overlays. Check each change against the brief. Return broken or uncertain supports to the same artist before colour.',
  'check-colour': 'Fit design and lighting to each checked structure. Compare against the layout again at the same scale, including grayscale. Reopen the structure if contacts, weight or depth order drift.',
  'revise-independent-roughs': 'Return each rough to its original artist for independent revisions. Preserve earlier versions. Rebuild the unblurred equal-weight mean from the three current passes and review all four.',
  'open-rough-mixer': 'As soon as all three current roughs are registered, save their unblurred equal mean and open Rough Mixer. Repeat after revisions. Let the user adjust weights and lighting or keep the mean.',
  'use-selected-guide': 'Review the selected full-resolution PNG against the three roughs and mean. Record its revision and settings. For Stage 1 use that guide or verify and document the smaller frame or layer guides derived from it.',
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
