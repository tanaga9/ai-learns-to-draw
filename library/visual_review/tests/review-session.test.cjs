const test = require('node:test')
const assert = require('node:assert/strict')
const Single = require('../single-feedback.js')
const Paired = require('../paired-feedback.js')
const Session = require('../review-session.js')

const ids = ['oak', 'elm', 'ash']
const codec = Single.create('edition', ids)
const sample = {rating: 4, note: '光', display: [320, 450], viewport: [900, 700]}

for (const [kind, round, first, second] of [
  ['single', codec, sample, {rating: 1}],
  ['paired', Paired.create('edition', ids), {choice: 'left', display: [[320, 450], [310, 450]]},
    {choice: 'right'}],
]) {
  test(kind + ' rejects conflicting IDs before encoding or replacing an answer', () => {
    const a = {...first, id: ids[0]}, b = {...second, id: ids[1]}
    const expected = round.encode([first, second, null])
    assert.deepEqual(round.encode([a, b, null]), expected)
    assert.throws(() => round.encode([b, a, null]), /Unexpected/)
    for (const id of [ids[0], null, undefined, 1, '']) {
      assert.throws(() => round.encode([a, {...b, id}, null]), /Unexpected/)
    }
    const session = Session.create(round)
    session.set(0, a)
    session.set(1, b)
    assert.throws(() => session.set(0, b), /Unexpected/)
    assert.deepEqual(JSON.parse(session.json()), expected)
  })
}

test('a nested single answer cannot contradict its outer item ID on import', () => {
  const reply = codec.encode([sample, null, null])
  reply.answers[0].value.id = ids[1]
  assert.throws(() => codec.decode(reply), /Unexpected item/)
})

test('single ratings preserve skips, notes and display size without exporting the key', () => {
  const reply = codec.encode([{...sample, source: 'hidden'}, null, {rating: 'skip'}])
  assert.deepEqual(codec.decode(JSON.parse(JSON.stringify(reply))), [sample, null, {rating: 'skip'}])
  assert.ok(!JSON.stringify(reply).includes('hidden'))
  assert.throws(() => Single.create(' ', ids))
  assert.throws(() => Single.create('v', ['item', 'item']))
  assert.throws(() => codec.encode(Array(3)))
  for (const invalid of [{rating: 0}, {rating: 2.5}, {rating: '5'}, {...sample, note: 3},
    {...sample, display: [2]}, {...sample, viewport: [0, 1]}]) {
    assert.throws(() => codec.encode([null, invalid, null]))
  }
})

test('restore validates every slot before replacing any local choice', () => {
  const session = Session.create(codec)
  session.set(0, sample)
  session.set(1, {rating: 'skip'})
  assert.equal(session.next(), 2)
  const text = session.json()
  session.answers()[0].display[0] = 1
  for (const mutate of [r => r.revision = 'old', r => r.format = 'other',
    r => r.answers.reverse(), r => r.answers.pop(), r => r.answers[2].id = 'oak',
    r => r.answers[0].value.rating = 'tie']) {
    const bad = JSON.parse(text)
    mutate(bad)
    assert.throws(() => session.restore(JSON.stringify(bad)))
  }
  assert.throws(() => session.restore('{'))
  assert.throws(() => session.set(3, null))
  assert.throws(() => session.set(0, {rating: -1}))
  assert.throws(() => session.save({setItem() { throw new Error('blocked') }}))
  assert.equal(session.json(), text)
  session.set(2, {rating: 1})
  assert.equal(session.next(), -1)
  session.set(0, null)
  assert.equal(session.next(), 0)
})

test('storage is isolated by revision and format, ties resume as answers', () => {
  const data = new Map()
  const storage = {setItem: (k, v) => data.set(k, v), getItem: k => data.get(k) ?? null}
  const paired = Paired.create('edition', ids)
  const original = Session.create(paired)
  original.set(0, 'tie')
  original.set(1, 'neither')
  original.save(storage)
  assert.equal(Session.create(codec).resume(storage), false)
  assert.equal(Session.create(Paired.create('v2', ids)).resume(storage), false)
  const next = Session.create(paired)
  assert.equal(next.resume(storage), true)
  assert.equal(next.next(), 2)
  assert.equal(next.json(), original.json())
  next.set(2, 'skip')
  assert.equal(next.next(), -1)
  const imported = Session.create(paired)
  imported.restore(next.json())
  assert.deepEqual(imported.answers(), ['tie', 'neither', 'skip'])
  imported.set(1, null)
  assert.equal(imported.next(), 1)
})

test('manual copy fallback exposes the exact transferable JSON', async () => {
  const session = Session.create(codec)
  const field = {hidden: true, select() { this.selected = true }}
  assert.equal(await session.copy(field), false)
  assert.equal(field.value, session.json())
  assert.ok(field.selected && !field.hidden)
})

test('answer changes, import and resume clear old manual exports and preserve pair sizes', async () => {
  const session = Session.create(Paired.create('edition', ids))
  const field = {select() {}}
  const measured = {choice: 'left', display: [[300, 400], [310, 400]], viewport: [800, 600]}
  session.set(0, measured)
  const saved = session.json()
  const storage = {getItem: () => saved}
  for (const change of [() => session.set(0, 'right'), () => session.restore(saved),
    () => session.set(0, null), () => session.resume(storage)]) {
    assert.equal(await session.copy(field), false)
    assert.equal(field.value, session.json())
    assert.throws(() => session.restore('bad JSON'))
    assert.equal(field.value, session.json())
    change()
    assert.equal(field.hidden, true)
    assert.equal(field.value, '')
  }
  assert.equal(session.json(), saved)
  assert.deepEqual(session.answers()[0], measured)
  assert.equal(session.next(), 1)
})

test('a pending clipboard failure uses the latest answer for manual copy', async t => {
  const original = Object.getOwnPropertyDescriptor(globalThis, 'navigator')
  t.after(() => {
    if (original) Object.defineProperty(globalThis, 'navigator', original)
    else delete globalThis.navigator
  })
  let fail
  const clipboard = {writeText: () => new Promise((_, reject) => { fail = reject })}
  Object.defineProperty(globalThis, 'navigator', {configurable: true, value: {clipboard}})
  const session = Session.create(codec)
  const field = {select() {}}
  const pending = session.copy(field)
  session.set(0, sample)
  fail(new Error('permission denied'))
  assert.equal(await pending, false)
  assert.equal(field.value, session.json())
})
