import {wrap} from './wrap.mjs'
import {escape, goalLabel} from './workflow.mjs'
import {icon} from './pictograms.mjs'

const navy = '#192e46', blue = '#174f8b', teal = '#086354', grey = '#485f77'

function linkedIcon(group,steps) {
  return steps.find(s => s.goals?.includes(group.outputs[0].id)).icon ?? 'plan'
}

function reviewLine(r) {
  const decisions = ['agent','human','automated'].map(k => k+' '+(r.reviews[k] ?? '—'))
  const state = r.state.replaceAll('_',' ') + (r.rejection ? ' (open rejection)' : '')
  return r.id+' ('+r.scope+')   /   '+state+'   ·   '+decisions.join('   ·   ')
}

export function renderGoalMap({title,goals,steps}, snapshot) {
  if (!goals) throw Error('No goals defined')
  const parts = []
  const add = s => parts.push(s)
  function box(x,y,w,h,fill,r=0) {
    add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}"/>`)
  }
  function label(x,y,value,size,fg=navy,weight=700) {
    add(`<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fg}">${escape(value)}</text>`)
  }
  function paragraph(x,y,rows,size,fg,weight=400) {
    for (const row of rows) {
      label(x,y+size,row,size,fg,weight)
      y += size+7
    }
    return y
  }
  const heading = title + (snapshot ? '  /  Goal progress' : '  /  Goal map')
  let y = paragraph(28,18,wrap(heading,1020,45,true),45,navy,700)+12
  if (snapshot) {
    const scope = {production:'Production brief',exploration:'Exploration only',unregistered:'No production brief'}
    const summary = ['Project revision '+snapshot.revision,scope[snapshot.approval_scope],'Check gates separately']
    y = paragraph(28,y,wrap(summary.filter(Boolean).join('   ·   '),1020,23,true),23,grey,700)+14
    if (snapshot.other_reviews?.length) {
      const heading = snapshot.approval_scope === 'exploration' ? 'Exploration reviews only' : 'Unregistered reviews'
      const rows = wrap([heading+' — production approval pending',...snapshot.other_reviews.map(reviewLine)].join('\n'),970,23,true)
      box(24,y,1032,rows.length*30+28,'#fff0c7',12)
      y = paragraph(48,y+12,rows,23,'#784309',700)+30
    }
  }
  for (const group of goals) {
    const aim = wrap(group.aim,905,32,true)
    box(24,y,1032,aim.length*39+28,navy,14)
    add(icon(linkedIcon(group,steps),49,y+13,40,'#a8d6ff'))
    y = paragraph(119,y+12,aim,32,'white',700)+16
    for (const goal of group.outputs) {
      const linked = steps.filter(step => step.goals?.includes(goal.id))
      const stages = [...new Set(linked.map(s => s.stage))]
      const shared = linked.every(s => s.when === linked[0].when)
      const role = goal.choice ? [goal.choice] : []
      for (const step of linked) {
        if (!step.approval && !step.choice) continue
        const condition = !shared && step.when ? 'When '+step.when+' — ' : ''
        role.push(condition + (step.approval ? 'Approval required. '+step.approval : step.choice))
      }
      const stage = 'STAGE' + (stages.length > 1 ? 'S ' : ' ') + stages.join(' / ')
      const stageInfo = shared ? stage + (linked[0].when ? '   ·   When '+linked[0].when : '')
        : linked.map(s => 'STAGE '+s.stage+(s.when ? '   ·   When '+s.when : '')).join('\n')
      const meta = goal.when ? stageInfo+'\nOffer when '+goal.when : stageInfo
      const outcome = wrap(goal.outcome,575,27,true)
      const criteria = wrap(goal.criteria.join('\n'),575,24)
      const approval = linked.some(s => s.approval)
      const choice = goal.choice || linked.some(s => s.choice)
      const userLabel = approval && !choice ? 'USER APPROVAL' : choice && !approval ? 'USER CHOICE' : 'USER'
      const user = wrap(role.join('\n') || 'No choice or approval needed.',348,26)
      const reopen = wrap(goal.reopen_if.join('\n'),792,23)
      y += 10
      add(`<g id="goal-${goal.id}">`)
      const background = parts.length
      box(48,y+18,164,45,'#ffda85',12)
      label(70,y+50,goalLabel(goal),26)
      let top = paragraph(232,y+20,wrap(goal.title,785,32,true),32,navy,700)+8
      top = paragraph(50,top,wrap(meta,977,22,true),22,grey,700)+16
      const height = Math.max(56+outcome.length*34+criteria.length*31,64+user.length*33)
      box(44,top,607,height,'#edf4fd',12)
      box(661,top,375,height,'#e1f5ef',12)
      add(icon('inspect',60,top+11,26,blue))
      label(95,top+32,'OUTCOME AND CRITERIA',21,blue)
      add(icon('pick',677,top+11,26,teal))
      label(711,top+32,userLabel,21,teal)
      const end = paragraph(60,top+40,outcome,27,navy,700)
      paragraph(60,end+4,criteria,24,blue)
      paragraph(677,top+40,user,26,teal)
      let bottom = top+height+12
      label(50,bottom+23,'REOPEN IF',21,grey)
      bottom = paragraph(209,bottom,reopen,23,grey)+16
      if (snapshot) {
        const records = snapshot.records.filter(r => r.goal === goal.id)
        const separate = snapshot.other_reviews?.some(r => r.goal === goal.id)
        const empty = separate ? 'No production review for this goal' : 'No project record'
        const rows = wrap(records.map(reviewLine).join('\n') || empty,953,22,true)
        box(44,bottom,992,rows.length*29+20,'#f2ecfa',10)
        bottom = paragraph(60,bottom+9,rows,22,'#57367d',700)+26
      }
      parts.splice(background,0,`<rect x="24" y="${y}" width="1032" height="${bottom-y}" rx="14" fill="white"/>`)
      add('</g>')
      y = bottom
    }
    y += 24
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="${y}" viewBox="0 0 1080 ${y}" font-family="Arial, Hiragino Sans, sans-serif" role="img">
<title>${escape(heading)}</title>
<rect width="100%" height="100%" fill="#e8eef5"/>
${parts.join('\n')}
</svg>\n`
}
