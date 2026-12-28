// Technical symbols on a 24-unit grid. Each inherits its step's ink colour.
const path = d => `<path d="${d}"/>`
const plane = d => `<path d="${d}" fill="currentColor" fill-opacity=".10"/>`
const circle = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}"/>`
const box = (x,y,w,h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1.3"/>`

const document = path('M13 21H4V3H19V8')
const frame = box(2,4,20,16)
const lens = circle(10,10,7) + path('M15 15L21 21')
const check = path('M11 17L14 20L21 12')
const sheet = plane('M2 8L12 3L22 8L12 13Z')
const image = frame + circle(8,9,1.5) + plane('M3 18L9 13L12 15L17 10L22 15V19Q22 20 21 20H3Z')
const agent = path('M12 2V6M2 11V15M22 11V15M9 19V22M15 19V22') +
  plane('M5 6H19V19H5Z') + box(8,10,8,4)
const board = box(2,3,20,17) + path('M12 20V22M6 7H10V13H6ZM14 7H18M14 11H18M14 15H18')

const icons = {
  brief: document + path('M8 7H14M8 11H11') + plane('M10 20L11 16L19 8L22 11L14 19Z'),
  mood: box(2,3,9,11) + box(15,3,7,6) + box(2,18,9,3) + plane('M15 13H22V21H15Z'),
  editor: box(2,3,20,17) + path('M2 8H22M6 6H7M6 16Q9 9 12 14T18 12'),
  unavailable: circle(12,12,9) + path('M6 18L18 6'),
  stop: plane('M8 2H16L22 8V16L16 22H8L2 16V8Z') + path('M12 7V13M12 16.5V17'),
  search: lens + path('M7 10H13M10 7V13'),
  board,
  agree: path('M3 4H21V17H10L5 21V17H3Z M8 10L11 13L16 8'),
  plan: path('M6 4H3V22H21V4H18M7 11H9M13 11H17M7 16H9M13 16H17') + box(8,2,8,4),
  camera: plane('M2 7H7L9 4H15L17 7H22V20H2Z') + circle(12,13,4) + path('M18 10H19'),
  cube: path('M2.8 7L12 2L21.2 7V17L12 22L2.8 17ZM2.8 7L12 12L21.2 7') +
    plane('M12 12L21.2 7V17L12 22Z'),
  preview: box(2,3,20,15) + path('M8 22H16M12 18V22') + plane('M10 7L15.5 10.5L10 14Z'),
  share: box(9,2,6,5) + path('M12 7V16M4 16V11H20V16') +
    box(1.5,16,5,5) + box(9.5,16,5,5) + box(17.5,16,5,5),
  agent,
  average: path('M3 4H7M10 4H14M17 4H21M5 8L12 15L19 8M12 8V15') + box(7,17,10,5),
  inspect: lens + path('M7 10L9 12L13 8'),
  cleanup: path('M3 20H10M5 16C1 13 3 7 10 5') + plane('M8 16L9 12L19 2L22 5L12 15Z') +
    path('M16 5L19 8M15 20H21'),
  raster: image,
  variants: path('M2 7H9L15 17H22M18 13L22 17L18 21M2 17H8L10 14M14 9L16 7H22M18 3L22 7L18 11'),
  eye: path('M1.5 12Q12 -4 22.5 12Q12 28 1.5 12Z') + circle(12,12,3.7),
  save: plane('M3 3H17L21 7V21H3Z') + path('M7 3V9H16V3M7 21V14H17V21'),
  polish: frame + path('M12 2V22M5 15L8 11M15 15L18 9'),
  pick: path('M15 4H3V21H20V13') + path('M8 11L12 15L22 4'),
  highlight: plane('M10 3Q11 11 19 12Q11 13 10 21Q9 13 1 12Q9 11 10 3Z') +
    path('M19 2V8M16 5H22M19 17V21M17 19H21'),
  reflection: path('M2 13H22M6 17H18M9 21H15M6 10A6 6 0 0 1 18 10M12 1V2M3 4L4.5 5.5M21 4L19.5 5.5'),
  vector: path('M5 19C5 9 10 5 19 5M3 5H19') + box(2,16,6,6) +
    box(16,2,6,6) + circle(4,5,1.5),
  layers: sheet + path('M2 12L12 17L22 12M2 16L12 21L22 16'),
  composite: box(2,2,13,13) + box(9,9,13,13) + plane('M9 9H15V15H9Z'),
  adjust: path('M3 5H7M11 5H21M3 12H13M17 12H21M3 19H5M9 19H21') +
    circle(9,5,2) + circle(15,12,2) + circle(7,19,2),
  review: document + path('M8 7H14M8 11H11') + check,
  finishBoard: path('M10 19H2V4H22V9M7 4V19M12 4V10') + check,
  export: path('M3 14V21H21V14M12 16V2M7 7L12 2L17 7')
}

export function icon(id, x, y, size, ink) {
  if (!Object.hasOwn(icons, id)) throw new Error('Unknown pictogram ' + id)
  return `<g transform="translate(${x} ${y}) scale(${size/24})" color="${ink}" fill="none" stroke="${ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${icons[id]}</g>`
}
