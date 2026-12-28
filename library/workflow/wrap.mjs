// Conservative em widths keep line breaks deterministic without a font server.
// Split long identifiers and CJK text only between complete grapheme clusters.
const segments = new Intl.Segmenter('en', {granularity: 'grapheme'})
function em(c) {
  if (c === ' ') return .29
  if (/^[il.,'!:;|]$/.test(c)) return .27
  if (/^[ftjr()\[\]·/-]$/.test(c)) return .39
  if (/^[mwMW@%&]$/.test(c)) return .94
  if (/^[A-Z]$/.test(c)) return .75
  if (/^[a-z0-9]$/.test(c)) return .59
  return 1.04
}

const japanese = new Intl.Segmenter('ja', {granularity:'word'})
function tokens(paragraph) {
  const chunks = []
  for (const word of paragraph.trim().split(/\s+/)) {
    const pieces = /[\p{Script=Han}\p{Script=Katakana}\p{Script=Hiragana}]/u.test(word)
      ? [...japanese.segment(word)].map(s => s.segment) : [word]
    for (const [i,piece] of pieces.entries()) {
      if (chunks.length && /^[。、！？」』）]/u.test(piece)) {
        chunks.at(-1).text += piece
      } else {
        chunks.push({text:piece, space:i === 0})
      }
    }
  }
  return chunks.map(({text,space}) => {
    const chars = [...segments.segment(text)].map(s => s.segment)
    return {chars,space,width:chars.reduce((n,c) => n+em(c),0)}
  })
}

function fit(words,max) {
  const lines = []
  let line = '', length = 0
  for (const {chars,space,width} of words) {
    if (line && length + (space ? em(' ') : 0) + width > max) {
      lines.push(line)
      line = ''
      length = 0
    }
    if (line && space) {
      line += ' '
      length += em(' ')
    }
    for (const c of chars) {
      if (line && length + em(c) > max) {
        lines.push(line)
        line = ''
        length = 0
      }
      line += c
      length += em(c)
    }
  }
  return [...lines,line]
}

export function wrap(value, width, size, bold = false) {
  const max = width / size / (bold ? 1.06 : 1)
  return value.trim().split(/\n/).flatMap(paragraph => {
    const words = tokens(paragraph)
    let lines = fit(words,max)
    if (lines.length === 1) return lines
    // Balance short last lines without breaking words that fit at full width.
    const widest = Math.max(...words.map(w => w.width))
    for (let n = 19; n >= 10 && max*n/20 >= widest; n--) {
      const candidate = fit(words,max*n/20)
      if (candidate.length > lines.length) break
      lines = candidate
    }
    return lines
  })
}
