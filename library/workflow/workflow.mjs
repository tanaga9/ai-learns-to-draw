// Adapted from the Zenn workflow drawing helpers. All layout lives here.
import {wrap} from './wrap.mjs'
import {icon} from './pictograms.mjs'
import {blocks} from './model.mjs'

const navy='#192e46', ink='#20374f', line='#536c86', paper='#f0f4f8'
const teal='#086354', blue='#174f8b', plum='#684395', gold='#ffda85'
const palette={
  main:[ink,'#ffffff','#afc1d2'],
  keep:[blue,'#dcecff','#78a8db'],
  ref:[plum,'#f3eefb','#ae97cf'],
  dark:['white',navy,navy]
}
const W=1080, left=24
const bands = {
  approval: ['APPROVAL REQUIRED', '#fff0c7', '#784309', 'agree'],
  choice: ['USER CHOICE', '#d5f1e9', teal, 'pick'],
  check: ['AGENT CHECK', '#e2ecfa', blue, 'inspect']
}

export const escape = value => value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')

export const goalLabel = goal => 'GOAL ' + String(goal.number).padStart(2,'0')

export function renderWorkflow({title,steps,goals = []}) {
  const outputs = new Map(goals.flatMap(g => g.outputs.map(o => [o.id,o])))
  const groups = blocks(steps)
  const full = W-2*left-(groups.some(group => group.when) ? 92 : 0)
  const mid = left+full/2
  const parts=[]
  const add=s=>parts.push(s)
  function text(x,y,s,size,fill=ink,weight=600,anchor='start') {
    const label=escape(s)
    add(`<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-weight="${weight}" fill="${fill}">${label}</text>`)
  }
  const centre=(x,y,s,size,fg,weight)=>text(x,y,s,size,fg,weight,'middle')
  function rect(x,y,w,h,r,fill,stroke=fill) {
    add(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="3"/>`)
  }
  function path(d,c=line,dash=false) {
    add(`<path d="${d}" stroke="${c}" stroke-width="5" fill="none" stroke-linejoin="round" ${dash?'stroke-dasharray="13 10"':''}/>`)
  }
  function arrow(x,y,c=line,side=false) {
    add(`<path transform="translate(${x} ${y}) rotate(${side?90:0})" d="M0 0L-13 -22H13Z" fill="${c}"/>`)
  }
  function down(x,y,end,c=line,dash=false) {
    path(`M${x} ${y}V${end-14}`,c,dash)
    arrow(x,end,c)
  }
  function split(x,y,targets) {
    path(`M${x} ${y}v30 M${targets[0]} ${y+30}H${targets.at(-1)}`)
    for(const t of targets)down(t,y+30,y+76)
  }
  function merge(y,xs) {
    for(const x of xs)path(`M${x} ${y}v32`)
    path(`M${Math.min(mid,xs[0])} ${y+32}H${Math.max(mid,xs.at(-1))}`)
  }
  function lines(rows, x, y, size, fill, weight, gap) {
    for (const row of rows) {
      text(x, y, row, size, fill, weight)
      y += gap
    }
  }
  function badge(x,y,label) {
    rect(x,y,214,58,29,gold)
    add(`<path transform="translate(${x+22} ${y+12})" d="M0 34V0H29L22 10L29 20H1" stroke="${navy}" fill="${navy}" stroke-width="4" stroke-linejoin="round"/>`)
    text(x+64,y+40,label,31,navy,700)
  }
  function band(y, {type,rows,height}) {
    const [label,bg,fg,key] = bands[type]
    add(`<g data-role="${type}">`)
    rect(left+4,y,full-8,height-4,15,bg)
    add(icon(key,left+26,y+22,55,fg))
    text(left+104,y+39,label,29,fg,700)
    lines(rows,left+104,y+82,35,fg,500,44)
    add('</g>')
  }
  function card(y,step,condition) {
    const [fg,bg,border] = palette[step.kind]
    const dark = step.kind === 'dark'
    const tag = step.goal ? 'GOAL '+String(step.goal).padStart(2,'0') : null
    const title = (step.stage ? step.stage+'  ·  ' : '') + step.title
    const titles = wrap(title,full-164-(tag ? 225 : 0),44,true)
    const action = wrap(step.action,full-164,35)
    function note(type,value) {
      const rows = wrap(value,full-134,35)
      return {type,rows,height:rows.length*44+66}
    }
    const notesToShow = Object.keys(bands).filter(type => step[type]).map(type => note(type,step[type]))
    const info = []
    if (condition) info.push('When '+condition)
    if (step.type === 'parallel') info.push('IN PARALLEL')
    if (step.type === 'choice') info.push('CHOOSE ONE')
    const hints = info.length ? wrap(info.join('   /   '),full-164,28,true) : []
    const top = y+24+hints.length*36
    const body = top+titles.length*53+6
    const targets = (step.goals ?? []).map(id => {
      const goal = outputs.get(id)
      const rows = wrap(goal.title,full-285,32,true)
      const description = wrap(goal.outcome,full-285,29)
      const condition = goal.when ? wrap('Offer when '+goal.when,full-285,27,true) : []
      const choice = goal.choice && note('choice',goal.choice)
      const labelHeight = rows.length*40+description.length*36+condition.length*34+38
      return {goal,rows,description,condition,choice,labelHeight,height:labelHeight+(choice?.height ?? 0)}
    })
    const end = body+action.length*44+19
    const bottom = end+targets.reduce((sum,t) => sum+t.height,0)+notesToShow.reduce((sum,n) => sum+n.height,0)
    const entry = step.entry ? ' data-entry="true"' : ''
    add(`<g id="${step.id}" data-type="${step.type}" data-inputs="${step.inputs.join(' ')}"${entry}>`)
    const notes = [
      step.gate && 'Gate ' + step.gate,
      step.requires_approval && 'Requires approval at ' + step.requires_approval,
      step.check,
      step.resume_at && 'If this check fails, resume at ' + step.resume_at
    ].filter(Boolean)
    if (step.done_when) {
      for (const [key,rules] of Object.entries(step.rules)) {
        for (const rule of rules) notes.push(key.toUpperCase().replace('_',' ')+' '+rule)
      }
      notes.push('Done when '+step.done_when)
    }
    if (notes.length) add('<desc>' + escape(notes.join(step.done_when ? '\n' : '. ')) + '</desc>')
    rect(left,y,full,bottom-y,20,bg,border)
    add(icon(step.icon ?? 'plan',left+26,top+8,76,dark ? '#b9e0fa' : fg))
    lines(hints,left+132,y+44,28,dark ? '#b9e0fa' : blue,700,36)
    lines(titles,left+132,top+37,44,fg,700,53)
    if (tag) badge(left+full-235,top-5,tag)
    lines(action,left+132,body+30,35,dark ? '#d9e7f3' : fg,400,44)
    let topOfBand = end
    for (const {goal,rows,description,condition,choice,labelHeight,height} of targets) {
      add(`<g data-goal="${goal.id}">`)
      rect(left+4,topOfBand,full-8,labelHeight-4,15,'#fff6dc')
      badge(left+16,topOfBand+labelHeight/2-31,goalLabel(goal))
      lines(rows,left+254,topOfBand+47,32,navy,700,40)
      const descriptionY = topOfBand+rows.length*40+43
      lines(description,left+254,descriptionY,29,ink,400,36)
      lines(condition,left+254,descriptionY+description.length*36,27,'#784309',700,34)
      if (choice) band(topOfBand+labelHeight,choice)
      add('</g>')
      topOfBand += height
    }
    for (const note of notesToShow) {
      band(topOfBand,note)
      topOfBand += note.height
    }
    add('</g>')
    return bottom
  }

  // A common baseline keeps joins level even when one label wraps.
  function fork(y, branches, hasNext) {
    const gap = 24
    const w = (full+gap)/branches.length-gap
    const items = branches.map((b,i) => ({
      ...b, x:left+w/2+i*(w+gap),
      exit:b.stop ? 'END' : b.to ? 'GO TO '+steps.find(s => s.id === b.to).stage : '',
      heading:wrap(b.title,w-38,38,true),
      body:wrap(b.action,w-38,33)
    }))
    split(mid,y,items.map(b => b.x))
    y += 76
    const h = Math.max(...items.map(b => 42+b.heading.length*46+b.body.length*41+(b.exit ? 45 : 0)))
    for (const b of items) {
      const [fg,bg,border] = palette[b.exit ? 'ref' : 'keep']
      add(`<g id="${b.id}">`)
      rect(b.x-w/2,y,w,h,18,bg,border)
      const start = y + (h-46*b.heading.length-41*b.body.length-(b.exit ? 45 : 0))/2
      b.heading.forEach((s,i) => centre(b.x,start+34+i*46,s,38,fg,700))
      const bodyY = start+b.heading.length*46+33
      b.body.forEach((s,i) => centre(b.x,bodyY+i*41,s,33,fg,400))
      if (b.exit) centre(b.x,bodyY+b.body.length*41+4,b.exit,27,plum,700)
      add('</g>')
    }
    y += h
    if (!hasNext) return y
    const xs = items.filter(b => !b.exit).map(b => b.x)
    // The exit may be off centre if some lanes end here.
    if (xs.length) merge(y,xs)
    return y+32
  }
  function bypass(first, next, top, bottom) {
    const rail = W-56
    const labelY = (top+bottom)/2
    add(`<g data-skip="${first.id}" data-resume="${next?.id ?? ''}">`)
    path(`M${mid} ${top}H${rail}V${bottom}H${mid}`,plum,true)
    rect(rail-49,labelY-22,98,44,12,'#ede5fb')
    centre(rail,labelY+10,'SKIP',29,plum,700)
    arrow(rail,labelY+56,plum)
    add('</g>')
  }

  const heading = wrap(title,W-2*left-8,54,true)
  lines(heading,left+4,72,54,navy,700,64)
  let y = 40+heading.length*64
  for (const [index,group] of groups.entries()) {
    const next = groups[index+1]?.steps[0]
    const start = y+32
    if (group.when) {
      if (index > 0) path(`M${mid} ${y}V${start}`)
      else add(`<circle cx="${mid}" cy="${start}" r="10" fill="${navy}"/>`)
      y = start
    }
    for (const [i,step] of group.steps.entries()) {
      if (index || i || group.when) {
        const gap = group.when && !i ? 44 : 54
        down(mid,y,y+gap)
        y += gap
      }
      y = card(y,step,i ? undefined : group.when)
      const more = step !== steps.at(-1) || Boolean(group.when)
      if (step.branches) y = fork(y,step.branches,more)
    }
    if (group.when) {
      const exits = group.steps.at(-1).branches
      if (!exits || exits.some(b => !b.stop && !b.to)) path(`M${mid} ${y}v32`)
      y += 32
      bypass(group.steps[0],next,start,y)
      if (!next) {
        down(mid,y,y+44)
        centre(mid,y+83,'END',29,navy,700)
        y += 92
      }
    }
  }
  const height = y+24
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${height}" viewBox="0 0 ${W} ${height}" font-family="Arial, Hiragino Sans, sans-serif" role="img">
<title>${escape(title)}</title>
<rect width="100%" height="100%" fill="${paper}"/>
${parts.join('\n')}
</svg>\n`
}
