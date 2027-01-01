const test = require('node:test')
const assert = require('node:assert/strict')
const Multi = require('../multi-axis-feedback.js')
const Session = require('../review-session.js')

const spec = {axes: ['balance', 'motion'], high: 3, neither: true}
const answer = {choices: {balance: 'tie', motion: 'neither'}, grades: [3, 'skip'],
  note: 'Same balance', viewport: [960, 720], display: [[330, 500], [410, 500]]}

test('resume and export a partial review with independent axes and side grades', () => {
  const schema = structuredClone(spec)
  const ids = ['a', 'b']
  const codec = Multi.create('v', ids, schema)
  schema.axes.reverse()
  ids.reverse()
  const session = Session.create(codec)
  session.set(0, answer)
  const saved = session.json()
  const restored = Session.create(Multi.create('v', ['a', 'b'], spec))
  restored.restore(saved)
  assert.equal(restored.next(), 1)
  assert.deepEqual(restored.answers(), [answer, null])
  const stale = JSON.parse(saved)
  stale.answers.reverse()
  assert.throws(() => restored.restore(JSON.stringify(stale)), /Unexpected pair/)
  assert.throws(() => restored.restore(JSON.stringify({...JSON.parse(saved), revision: 'w'})))
  assert.equal(restored.json(), saved)
  restored.set(1, {...answer, choices: {motion: 'skip', balance: 'left'}})
  assert.equal(restored.next(), -1)
})

test('viewer and prediction files cannot replace each other, even without forecasts', () => {
  const viewer = Multi.create('v', ['a'], spec)
  const method = Multi.create('v', ['a'], spec, 'prediction')
  assert.throws(() => Multi.create('v', ['a'], spec, 'invalid'), /role/)
  const reply = viewer.encode([answer]), prediction = method.encode([answer])
  assert.equal(reply.role, 'viewer')
  assert.equal(prediction.role, 'prediction')
  assert.throws(() => viewer.decode(prediction), /role/)
  assert.throws(() => method.decode(reply), /role/)
  assert.throws(() => viewer.decode({...reply, role: undefined}), /role/)
  const withForecast = {...answer, probabilities: {balance: [0, 1, 0, 0], motion: [0, 0, 0, 1]}}
  assert.throws(() => viewer.encode([withForecast]))
  const session = Session.create(viewer)
  session.set(0, answer)
  const saved = session.json()
  const packet = method.encode([withForecast])
  assert.throws(() => session.restore(JSON.stringify(packet)), /role/)
  assert.throws(() => session.restore(JSON.stringify({...packet, role: 'viewer'})))
  assert.equal(session.json(), saved)

  const data = new Map()
  const storage = {setItem: (k, v) => data.set(k, v), getItem: k => data.get(k) ?? null}
  session.save(storage)
  const other = Session.create(method)
  assert.equal(other.resume(storage), false)
  other.save(storage)
  assert.equal(session.resume(storage), true)
  assert.equal(session.json(), saved)
})

test('reject ambiguous or incomplete schemas and answers', () => {
  for (const axes of [[], ['x', 'x'], [null], [' '], Array(1)]) {
    assert.throws(() => Multi.create('v', ['p'], {axes}))
  }
  for (const field of [{high: 1}, {high: 6}, {neither: 1}, {other: true}]) {
    assert.throws(() => Multi.create('v', ['p'], {...spec, ...field}))
  }
  const codec = Multi.create('v', ['p'], spec)
  for (const bad of [{grades: undefined}, {grades: [4, 1]}, {grades: [1]}, {grades: Array(2)},
    {choices: {balance: 'tie'}}, {choices: {...answer.choices, other: 'tie'}},
    {choices: {...answer.choices, motion: null}}, {note: 1}, {viewport: [1, 0]},
    {display: [[1, 2], [3]]}, {id: 'other'}]) {
    assert.throws(() => codec.encode([{...answer, ...bad}]))
  }
  const plain = Multi.create('v', ['p'], {axes: ['movement']}, 'prediction')
  assert.throws(() => plain.encode([{choices: {movement: 'neither'}}]))
  assert.throws(() => plain.encode([{choices: {movement: 'left'}, grades: [1, 2]}]))
  const trial = {choices: {movement: 'left'}, probabilities: {movement: [0.5, 0.5, 0]}}
  assert.deepEqual(plain.decode(plain.encode([trial])), [trial])
})

test('validate full probability vectors against the chosen outcome', () => {
  const codec = Multi.create('v', ['p'], spec, 'prediction')
  const motion = [0, 0, 0, 1]
  for (const balance of [[0, 1, 0], Array(4), [1, 0, 0, 0], [0, 0.6, 0, 0],
    [0, 1, NaN, 0], [-1, 1, 0, 1], undefined]) {
    assert.throws(() => codec.encode([{...answer, probabilities: {balance, motion}}]))
  }
  const value = {...answer, probabilities: {balance: [0.2, 0.5, 0.2, 0.1], motion}}
  assert.deepEqual(codec.decode(codec.encode([value])), [value])
})
