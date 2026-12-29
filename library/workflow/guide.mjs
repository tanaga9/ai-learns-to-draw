import {escape,goalLabel} from './workflow.mjs'
import {blocks} from './model.mjs'

function outputs(data) {
  if (!data.phases) throw Error('A guide or overview needs a version 2 definition')
  return new Map(data.goals?.flatMap(g => g.outputs.map(o => [o.id,o])))
}

function range(steps) {
  const first = steps[0].stage.split('–')[0]
  const last = steps.at(-1).stage.split('–').at(-1)
  return first === last ? first : first+'–'+last
}

// Mermaid quoted labels use decimal entities. Only the renderer supplies markup.
function label(text) {
  return text.replace(/["#&<>`%\\]/gu,c => '#'+c.codePointAt(0)+';')
}

export function renderOverview(data) {
  const goals = outputs(data)
  const lines = ['---','config:','  flowchart:','    wrappingWidth: 500','    rankSpacing: 32','---','flowchart TB']
  const owners = new Map()
  const transfers = new Map()
  for (const phase of data.phases) {
    const {steps} = phase
    const optional = steps.every(s => s.when)
    const singleCondition = optional && blocks(steps).length === 1
    const rows = [range(steps)+' · '+phase.title]
    if (singleCondition) rows.push('Run when '+steps[0].when)
    else if (optional) rows.push('Choose only the steps needed')
    for (const step of steps) {
      owners.set(step.id,phase)
      for (const b of step.branches ?? []) owners.set(b.id,phase)
      const goal = goals.get(step.goals?.[0])
      const separateStep = optional && !singleCondition && !step.approval
      if (separateStep || (step.type === 'parallel' && !goal && !step.approval)) {
        rows.push(step.stage+' · '+step.title)
      }
      if (separateStep) rows.push('Run when '+step.when)
      if (goal || step.approval) {
        let row = goal ? goalLabel(goal)+' · '+goal.title : step.title
        if (step.approval && (!step.when || singleCondition)) row += ' — approval required'
        rows.push(row)
      }
      if (step.approval && step.when && !singleCondition) rows.push('Approval required when '+step.when)
      else if (step.when && !optional && (goal || step.branches)) rows.push('Run when '+step.when)
      if (goal?.when) rows.push('Offer when '+goal.when)
      if (step.type === 'parallel') rows.push('In parallel · '+step.branches.map(b => b.title).join(' / '))
      if (step.type === 'choice' && !step.branches.some(b => b.stop)) {
        rows.push('Choose one · '+step.branches.map(b => b.title).join(' / '))
      }
    }
    const style = optional ? 'optional' : steps.some(s => s.approval) ? 'approval' : 'standard'
    lines.push('  p_'+phase.id+'["'+rows.map(label).join('<br/>')+'"]:::'+style)
    for (const step of steps) {
      for (const branch of step.branches ?? []) {
        if (branch.to) transfers.set(branch.id,branch)
        if (branch.stop) lines.push('  p_'+phase.id+' --> stop_'+branch.id+'(["'+label(branch.title)+' · END"])')
      }
    }
  }
  // Collapse the validated graph, retaining paths around optional phases.
  for (const [i,phase] of data.phases.entries()) {
    const incoming = new Set()
    for (const id of phase.steps.flatMap(s => s.inputs)) {
      const from = owners.get(id)
      const branch = transfers.get(id)
      if (branch) lines.push('  p_'+from.id+' -->|"'+label(branch.title)+'"| p_'+phase.id)
      else incoming.add(from)
    }
    incoming.delete(phase)
    for (const from of incoming) {
      const last = from.steps.at(-1)
      const exits = last.type === 'choice' && last.branches.some(b => b.stop || b.to)
      const onward = exits && last.branches.filter(b => !b.stop && !b.to).map(b => label(b.title)).join(' / ')
      let edge = from === data.phases[i-1] ? ' --> ' : ' -. skip .-> '
      if (onward && from === data.phases[i-1]) edge = ' -->|"'+onward+'"| '
      lines.push('  p_'+from.id+edge+'p_'+phase.id)
    }
  }
  return [...lines,
    '  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46',
    '  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608',
    '  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4',
    ''
  ].join('\n')
}

function md(text) {
  return escape(text).replace(/[\\`*_\[\]~|]/g,'\\$&')
}

export function renderGuide(data) {
  const goals = outputs(data)
  const lines = [
    '<!-- Generated from workflow YAML. Edit the definition and rebuild. -->','',
    '# '+md(data.title)+(data.title.endsWith('?') ? '' : ' workflow'),'',
    'Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.','',
    '```mermaid',renderOverview(data).trimEnd(),'```','',
    'Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.',''
  ]
  const retries = []
  for (const {title,steps} of data.phases) {
    lines.push('## '+range(steps)+' · '+md(title),'')
    for (const step of steps) {
      const goal = goals.get(step.goals?.[0])
      lines.push('### '+step.stage+' · '+md(step.title)+' (`'+step.id+'`)','')
      if (step.when) lines.push('**Run when** '+md(step.when)+(step.group ? ' (group `'+step.group+'`)' : ''),'')
      if (step.requires_approval) lines.push('**Requires approval at** `'+step.requires_approval+'`','')
      if (step.gate) lines.push('**Project State gate** `'+step.gate+'`','')
      lines.push('**Agent** '+md(step.action),'')
      for (const key of ['must','must_not','should','may']) {
        for (const rule of step.rules[key] ?? []) {
          lines.push('- **'+key.replace('_',' ').toUpperCase()+'** '+md(rule))
        }
      }
      if (lines.at(-1)) lines.push('')
      if (step.branches) {
        lines.push(step.type === 'parallel' ? '**In parallel**' : '**Choose one**','')
        for (const b of step.branches) {
          const target = b.to && data.steps.find(s => s.id === b.to)
          const next = target ? ' Go to **'+target.stage+' · '+md(target.title)+'**.' : ''
          lines.push('- **'+md(b.title)+'** '+md(b.action)+(b.stop ? ' Stop here.' : next))
        }
        lines.push('')
      }
      if (step.check) lines.push('**Agent check** '+md(step.check),'')
      if (goal) {
        lines.push('**'+goalLabel(goal)+' · '+md(goal.title)+'** (`'+goal.id+'`)','','**Outcome** '+md(goal.outcome),'')
        if (goal.when) lines.push('**Offer when** '+md(goal.when),'')
        lines.push('**Criteria**','',...goal.criteria.map(line => '- '+md(line)),'')
        lines.push('**Reopen if**','',...goal.reopen_if.map(line => '- '+md(line)),'')
        if (goal.choice) lines.push('**User choice for this offer** '+md(goal.choice),'')
      }
      if (step.choice) lines.push('**User choice** '+md(step.choice),'')
      if (step.approval) lines.push('**User approval required** '+md(step.approval),'')
      lines.push('**Done when** '+md(step.done_when),'')
      if (step.resume_at) {
        const target = data.steps.find(s => s.id === step.resume_at)
        retries.push('- **'+step.stage+' · '+md(step.title)+'** If the agent check fails, resume at **'+target.stage+' · '+md(target.title)+'** (`'+target.id+'`).')
      }
    }
  }
  if (retries.length) lines.push('## Where to resume','',...retries,'')
  return lines.join('\n')
}
