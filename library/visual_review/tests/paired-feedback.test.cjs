const test = require('node:test')
const assert = require('node:assert/strict')
const {create} = require('../paired-feedback.js')
const Session = require('../review-session.js')

const round = create('v1', ['01', '02', '03', '04'])
test('partial and complete replies preserve sides, ties, rejection, skips and omissions', () => {
  for (const last of [null, 'right', 'neither', 'skip']) {
    const answers = ['tie', 'right', 'left', last]
    const reply = JSON.parse(JSON.stringify(round.encode(answers)))
    assert.deepEqual(round.decode(reply), answers)
  }
})

test('reject malformed choices, reordered or missing answers and stale revisions', () => {
  assert.throws(() => create('v1', ['01', '01']))
  assert.throws(() => round.encode(Array(4)))
  assert.throws(() => round.encode(['left']))
  const reply = round.encode(['left', null, 'tie', 'right'])
  for (const update of [{revision:'v2'}, {format:'unknown'}, {answers:reply.answers.slice(1)},
                        {answers:reply.answers.slice().reverse()}]) {
    assert.throws(() => round.decode({...reply, ...update}))
  }
  reply.answers[0].choice = 'unknown'
  assert.throws(() => round.decode(reply))
})

test('paired files and saved sessions keep predictions separate from viewer answers', () => {
  const ids = ['a', 'b']
  const viewer = create('edition', ids)
  const predictor = create('edition', ids, 'prediction')
  assert.throws(() => create('edition', ids, 'other'), /role/)
  const reply = viewer.encode(['tie', null])
  const method = predictor.encode(['left', 'right'])
  assert.equal(reply.format, 'paired-feedback/v2')
  assert.equal(reply.role, 'viewer')
  assert.equal(method.role, 'prediction')
  assert.throws(() => predictor.decode(reply), /role/)
  assert.throws(() => viewer.decodeChoices(method), /role/)
  assert.throws(() => viewer.decode({...reply, role: undefined}), /role/)
  assert.throws(() => viewer.decode({...reply, format: 'paired-feedback/v1'}), /format/)
  const data = new Map()
  const storage = {setItem: (k, v) => data.set(k, v), getItem: k => data.get(k) ?? null}
  const session = Session.create(viewer)
  session.restore(JSON.stringify(reply))
  session.save(storage)
  const other = Session.create(predictor)
  assert.equal(other.resume(storage), false)
  other.restore(JSON.stringify(method))
  other.save(storage)
  assert.throws(() => session.restore(other.json()), /role/)
  assert.equal(session.next(), 1)
  assert.equal(session.resume(storage), true)
  assert.equal(session.json(), JSON.stringify(reply))
})

test('paired dimensions survive mixed plain and measured answers in left-right order', () => {
  const values = [{choice: 'right', viewport: [960, 720], display: [[320, 500], [410, 500]]},
    'tie', {choice: 'skip', viewport: [900, 700]}, null]
  const reply = round.encode([{...values[0], source: 'secret'}, ...values.slice(1)])
  assert.deepEqual(reply.answers[0], {id: '01', ...values[0]})
  assert.deepEqual(reply.answers[1], {id: '02', choice: 'tie'})
  const parsed = JSON.parse(JSON.stringify(reply))
  const restored = round.decode(parsed)
  assert.deepEqual(restored, values)
  assert.deepEqual(round.encode(restored), reply)
  assert.deepEqual(round.decodeChoices(parsed), ['right', 'tie', 'skip', null])
  values[0].display[0][0] = 1
  restored[0].display[1][0] = 1
  assert.deepEqual(reply.answers[0].display, [[320, 500], [410, 500]])
  assert.deepEqual(parsed, reply)
})

test('paired dimensions are positive integer pairs and require an answer', () => {
  for (const bad of [{display: [100, 200]}, {display: [[20, 30]]},
    {display: [[100, 0], [110, 130]]}, {display: [[2, 3], [1.5, 2]]},
    {viewport: ['10', 20]}, {viewport: [10, 20], choice: null}]) {
    const first = {choice: 'tie', ...bad}
    assert.throws(() => round.encode([first, null, null, null]))
    const reply = round.encode(['tie', null, null, null])
    Object.assign(reply.answers[0], first)
    assert.throws(() => round.decode(reply))
  }
})
