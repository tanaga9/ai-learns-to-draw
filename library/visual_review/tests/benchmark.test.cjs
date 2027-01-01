const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {tmpdir} = require('node:os')
const {join} = require('node:path')
const Single = require('../single-feedback.js')
const Paired = require('../paired-feedback.js')
const Multi = require('../multi-axis-feedback.js')
const {plan, freeze, verify} = require('../benchmark/manifest.js')
const {singles, pairs, multiAxis, compare} = require('../benchmark/scoring.js')

const ids = ['dawn', 'dusk', 'noon', 'night', 'fog', 'snow']
function predict(review) {
  return review.renders.map((render, i) => ({...render, revision: review.revision,
    rating: [4, 5, 4, 4, 5, 5][i], score: [9, 6, 6, 8, 10, 4][i]}))
}
const ratings = [5, 5, 4, 4, 2, 'skip'].map(rating => ({rating}))

function round(t, kind) {
  const {path, inputs, evidence} = fixture(t)
  if (kind === 'paired') {
    inputs.kind = kind
    inputs.items = inputs.items.map(({id, image}, i, items) =>
      ({id, left: image, right: items[(i + 1) % items.length].image}))
  }
  const spec = plan(inputs)
  const codec = (kind === 'paired' ? Paired : Single).create(spec.revision, ids)
  function lock(methods) {
    const digest = freeze(path, {...spec, methods}, inputs, evidence)
    return verify(path, digest, inputs, evidence)
  }
  const predictor = kind === 'paired' ? Paired.create(spec.revision, ids, 'prediction') : null
  return {spec, codec, predictor, lock}
}

test('ranking includes ties, excludes lower grades and stays separate from grades', t => {
  const {spec, codec, lock} = round(t, 'single')
  const saved = lock({ordinary: predict(spec),
    flat: spec.renders.map(r => ({...r, revision: spec.revision, score: 1}))})
  const reply = codec.encode(ratings)
  const {ranking, grades, skipped} = singles(saved, 'ordinary', reply)
  assert.deepEqual(skipped, ['snow'])
  assert.equal(ranking.pairs, 4)
  assert.equal(ranking.auc, 0.625)
  assert.deepEqual(ranking.ties, [['dusk', 'noon']])
  assert.deepEqual(ranking.losses, [['dusk', 'night']])
  assert.equal(grades.agreement, 3 / 5)
  assert.equal(grades.table[1][4], 1)
  assert.deepEqual(grades.missed, ['dawn'])
  assert.deepEqual(grades.falsePositives, ['fog'])
  assert.equal(grades.recall, 0.5)
  assert.equal(grades.precision, 0.5)
  const flat = singles(saved, 'flat', reply)
  assert.equal(flat.ranking.auc, 0.5)
  assert.equal(flat.grades, undefined)
})

test('empty denominators, no predicted positives and malformed assignments', t => {
  const {spec, codec, lock} = round(t, 'single')
  const predictions = predict(spec)
  for (const bad of [predictions.slice(1), predictions.slice().reverse(),
    predictions.map((p, i) => i ? p : {...p, score: NaN}),
    predictions.map((p, i) => i ? p : {...p, rating: undefined})]) {
    assert.throws(() => lock({bad}))
  }
  const saved = lock({ordinary: predictions, noTop: predictions.map(p => ({...p, rating: 4}))})
  const empty = singles(saved, 'ordinary', codec.encode(ids.map(() => ({rating: 'skip'}))))
  assert.equal(empty.grades.recall, null)
  assert.equal(empty.grades.agreement, null)
  assert.equal(empty.ranking.auc, null)
  const noTop = singles(saved, 'noTop', codec.encode(ratings))
  assert.equal(noTop.grades.precision, null)
  assert.equal(noTop.grades.recall, 0)
  assert.throws(() => singles(saved, 'ordinary', codec.encode(ids.map(() => null))), /Incomplete/)
})

test('paired agreement keeps ties, rejects missing votes and a changed edition', t => {
  const {codec: paired, predictor, lock} = round(t, 'paired')
  const votes = paired.encode(ids.map(() => 'tie'))
  const agent = predictor.encode(ids.map((_, i) => i ? 'tie' : 'left'))
  assert.throws(() => lock({agent: {...agent, revision: 'stale'}}), /revision/)
  assert.throws(() => lock({agent: predictor.encode(ids.map(() => null))}), /Incomplete/)
  const saved = lock({agent})
  assert.equal(pairs(saved, 'agent', votes).agreement, 5 / 6)
  assert.throws(() => pairs(saved, 'agent', {...votes, revision: 'stale'}), /revision/)
})

test('paired methods cannot supply viewer answers or accept them as predictions', t => {
  const {codec, predictor, lock} = round(t, 'paired')
  const choices = ['tie', 'left', 'right', 'tie', 'neither', 'skip']
  const reply = codec.encode(choices)
  const prediction = predictor.encode(choices)
  const legacy = {format: 'paired-feedback/v1', revision: reply.revision, answers: reply.answers}
  assert.throws(() => lock({a: reply}), /role/)
  assert.throws(() => lock({a: legacy}), /role/)
  const review = lock({a: prediction, b: predictor.encode(ids.map(() => 'tie'))})
  for (const invalid of [legacy, JSON.parse(JSON.stringify(prediction)), review.methods.b]) {
    assert.throws(() => pairs(review, 'a', invalid), /role/)
    assert.throws(() => compare(review, 'a', 'b', invalid), /role/)
  }
  assert.equal(compare(review, 'a', 'b', reply).before.agreement, 1)
})

test('viewer skips have no target, reviewer skips cannot inflate agreement', t => {
  const {codec: paired, predictor, lock} = round(t, 'paired')
  const votes = paired.encode(['neither', 'tie', 'neither', 'skip', 'left', 'skip'])
  const agent = predictor.encode(['neither', 'tie', 'tie', 'skip', 'skip', 'right'])
  const skips = ids.map(() => 'skip')
  const review = lock({agent, skips: predictor.encode(skips)})
  const result = pairs(review, 'agent', votes)
  assert.equal(result.eligible, 4)
  assert.equal(result.agreement, 0.5)
  assert.deepEqual(result.matches, ['dawn', 'dusk'])
  assert.deepEqual(result.skipped, ['night', 'snow'])
  assert.deepEqual(result.abstained, ['night', 'fog'])
  assert.deepEqual(result.misses, [
    {id: 'noon', choice: 'neither', predicted: 'tie'},
    {id: 'fog', choice: 'left', predicted: 'skip'},
  ])
  assert.equal(pairs(review, 'agent', paired.encode(skips)).agreement, null)
  assert.equal(pairs(review, 'skips', votes).agreement, 0)
  votes.answers[3].choice = null
  assert.throws(() => pairs(review, 'skips', votes), /Incomplete/)
})

function fixture(t) {
  const dir = fs.mkdtempSync(join(tmpdir(), 'visual-review-'))
  t.after(() => fs.rmSync(dir, {recursive: true, force: true}))
  const file = (name, data) => {
    const path = join(dir, name)
    fs.writeFileSync(path, data)
    return path
  }
  const protocol = file('protocol', 'question')
  const items = ids.map(id => ({id, image: file(id, 'pixels-' + id)}))
  const inputs = {kind: 'single', protocol, items}
  const paired = {kind: 'paired', protocol,
    items: [{id: 'pair', left: items[0].image, right: items[1].image}]}
  const evidence = [file('observations', 'first reading')]
  const path = join(dir, 'locked.json')
  return {dir, file, path, inputs, paired, evidence}
}

test('lock the release and first predictions, verify before scoring', t => {
  const {dir, file, path, inputs, evidence} = fixture(t)
  const reviewPlan = plan(inputs)
  const run = {...reviewPlan, methods: {baseline: predict(reviewPlan)}}
  const digest = freeze(path, run, inputs, evidence)
  assert.throws(() => freeze(path, run, inputs, evidence), /EEXIST/)
  const saved = verify(path, digest, inputs, evidence)
  const review = Single.create(run.revision, ids).encode(ratings)
  assert.equal(singles(saved, 'baseline', review).grades.matches, 3)
  assert.throws(() => verify(path, digest, {...inputs, items: inputs.items.slice().reverse()}, evidence))
  assert.throws(() => verify(path, digest, inputs, [file('other', 'different reading')]))
  fs.appendFileSync(path, ' ')
  assert.throws(() => verify(path, digest, inputs, evidence))
  fs.writeFileSync(inputs.items[1].image, 'changed pixels')
  assert.throws(() => freeze(join(dir, 'new'), run, inputs, evidence))
})

test('same IDs cannot transfer old predictions to changed images or a revised protocol', t => {
  const {path, inputs, evidence} = fixture(t)
  const original = plan(inputs)
  const votes = predict(original)
  const {items, protocol} = inputs
  const swapped = {...inputs, items: items.map((item, i) =>
    i < 2 ? {...item, image: items[1 - i].image} : item)}
  function reject(source, stale) {
    const current = plan(source)
    const run = {...current, methods: {ordinary: predict(current), other: stale}}
    const feedback = Single.create(current.revision, ids).encode(ratings)
    assert.throws(() => freeze(path, run, source, evidence), /revision or image mismatch/)
    assert.equal(fs.existsSync(path), false)
    assert.throws(() => singles(run, 'other', feedback), /verified/)
  }
  reject(swapped, votes)
  const swappedPlan = plan(swapped)
  reject(swapped, votes.map(v => ({...v, revision: swappedPlan.revision})))
  reject(inputs, votes.map(({revision, ...v}) => v))
  reject(inputs, votes.map(({imageHash, ...v}) => v))
  fs.writeFileSync(protocol, 'different question')
  reject(inputs, votes)
})

test('each slot requires its own labelled render before planning, freezing and verification', t => {
  const {inputs, paired, path, evidence, file} = fixture(t)
  const [single] = inputs.items, [pair] = paired.items
  assert.throws(() => plan({...inputs, items: []}))
  assert.throws(() => plan({...inputs, items: [single, single]}))
  assert.throws(() => plan({...inputs, protocol: ''}), /Missing protocol/)
  assert.throws(() => plan({...inputs, items: [{id: 'one'}]}), /Missing image/)
  assert.throws(() => plan({...inputs, items: [{id: 'one', image: file('empty', '')}]}), /Empty image/)
  assert.throws(() => plan({...paired, items: [single]}))
  const current = plan(paired)
  const method = Paired.create(current.revision, current.ids, 'prediction').encode(['neither'])
  const run = {...current, methods: {method}}
  for (const side of ['left', 'right']) {
    const missing = {...paired, items: [{...pair, [side]: undefined}]}
    assert.throws(() => plan(missing), /Missing/)
    assert.throws(() => freeze(path, run, missing, evidence), /Missing/)
    assert.equal(fs.existsSync(path), false)
  }
  const digest = freeze(path, run, paired, evidence)
  assert.throws(() => verify(path, digest, {...paired, items: [{...pair, right: ''}]}, evidence))
  fs.writeFileSync(pair.left, 'different image')
  assert.throws(() => verify(path, digest, paired, evidence), /inputs changed/)
})

test('a paired lock requires complete choices in the planned orientation', t => {
  const {path, paired: inputs, evidence} = fixture(t)
  const planA = plan(inputs)
  const codecA = Paired.create(planA.revision, planA.ids, 'prediction')
  const run = {...planA, kind: 'paired', methods: {test: codecA.encode([null])}}
  assert.throws(() => freeze(path, run, inputs, evidence), /Incomplete/)
  run.methods.test = codecA.encode(['right'])
  const digest = freeze(path, run, inputs, evidence)
  const saved = verify(path, digest, inputs, evidence)
  const [{id, left, right}] = inputs.items
  const swapped = {...inputs, items: [{id, left: right, right: left}]}
  assert.throws(() => verify(path, digest, swapped, evidence), /inputs changed/)
  const reversed = plan(swapped)
  const other = Paired.create(reversed.revision, reversed.ids).encode(['left'])
  assert.throws(() => pairs(saved, 'test', other), /revision/)
})

for (const kind of ['single', 'paired']) {
  test(kind + ' scoring requires the original verified record and a registered method', t => {
    const {spec, codec, predictor, lock} = round(t, kind)
    const single = kind === 'single'
    const score = single ? singles : pairs
    const reply = codec.encode(ids.map(() => single ? {rating: 5} : 'right'))
    const predictAll = hit => single
      ? predict(spec).map(p => ({...p, rating: hit ? 5 : 1}))
      : predictor.encode(ids.map(() => hit ? 'right' : 'left'))
    const saved = lock({baseline: predictAll(false)})
    const substitute = predictAll(true)
    const copy = {...saved, methods: {baseline: substitute}}
    assert.throws(() => score(saved, substitute, reply), /method name/)
    assert.throws(() => score(saved, 'unknown', reply), /method name/)
    assert.throws(() => score(saved, 'toString', reply), /method name/)
    assert.throws(() => score(copy, 'baseline', reply), /verified/)
    assert.throws(() => score(JSON.parse(JSON.stringify(saved)), 'baseline', reply), /verified/)
    assert.equal(Reflect.set(saved.methods, 'baseline', substitute), false)
    const baseline = saved.methods.baseline
    assert.equal(single ? Reflect.set(baseline[0], 'rating', 5)
      : Reflect.set(baseline.answers[0], 'choice', 'right'), false)
    const result = score(saved, 'baseline', reply)
    assert.equal(single ? result.grades.agreement : result.agreement, 0)
  })

  test(kind + ' freeze rejects missing methods and changes during JSON serialization', t => {
    const {spec, predictor, lock} = round(t, kind)
    const improved = kind === 'single' ? predict(spec) : predictor.encode(ids.map(() => 'tie'))
    assert.throws(() => lock({ordinary: undefined, improved}), /Missing predictions for ordinary/)
    const methods = {ordinary: improved, improved}
    Object.defineProperty(methods, 'toJSON', {value: () => ({improved})})
    assert.throws(() => lock(methods), /methods changed/)
    assert.deepEqual(Object.keys(lock({ordinary: improved, improved}).methods), ['ordinary', 'improved'])
  })
}

test('freeze detects lost grades and rewritten scores before writing a lock', t => {
  const {spec, lock} = round(t, 'single')
  class Prediction {
    get rating() { return 5 }
  }
  const implicit = spec.renders.map(r =>
    Object.assign(new Prediction(), r, {revision: spec.revision, score: 12}))
  assert.throws(() => lock({ordinary: implicit}), /methods changed/)
  for (const change of [{rating: 1}, {score: 42}]) {
    const ordinary = predict(spec)
    const original = ordinary[0]
    ordinary[0] = {...original, toJSON: () => ({...original, ...change})}
    assert.throws(() => lock({ordinary}), /methods changed/)
  }
  assert.deepEqual(lock({ordinary: predict(spec)}).methods.ordinary, predict(spec))
})

test('paired freeze checks choices and scoring compares decisions across display sizes', t => {
  const {codec, predictor, lock} = round(t, 'paired')
  const votes = predictor.encode(ids.map(() => ({choice: 'left', display: [[300, 400], [350, 400]]})))
  const changed = {...votes, toJSON: () => predictor.encode(ids.map(() => 'right'))}
  assert.throws(() => lock({changed}), /methods changed/)
  const saved = lock({ordinary: votes})
  const reply = codec.encode(ids.map((_, i) => i
    ? {choice: 'left', viewport: [900, 700], display: [[330, 440], [385, 440]]}
    : {choice: 'skip', viewport: [900, 700]}))
  const result = pairs(saved, 'ordinary', reply)
  assert.equal(result.agreement, 1)
  assert.deepEqual(result.skipped, [ids[0]])
  assert.equal(result.rows[1].choice, 'left')
  assert.equal(pairs(saved, 'ordinary', codec.encode(ids.map(() => 'left'))).agreement, 1)
})

test('byte-identical pairs require an explicit control for each matching item', t => {
  const {paired, file, path, evidence} = fixture(t)
  const [pair] = paired.items
  const duplicate = {...pair, right: file('copy', fs.readFileSync(pair.left))}
  const control = {...duplicate, identicalControl: true}
  const inputs = {...paired, items: [control]}
  for (const right of [pair.left, duplicate.right]) {
    assert.throws(() => plan({...paired, items: [{...pair, right}]}), /Identical/)
  }
  assert.throws(() => plan({...paired, items: [{...duplicate, identicalControl: 'true'}]}), /Identical/)
  assert.throws(() => plan({...paired, items: [{...pair, identicalControl: true}]}), /control/)
  assert.throws(() => plan({...paired, items: [control, {...duplicate, id: 'other'}]}), /Identical/)
  const spec = plan(inputs)
  const method = Paired.create(spec.revision, spec.ids, 'prediction').encode(['tie'])
  const run = {...spec, methods: {method}}
  const unmarked = {...paired, items: [duplicate]}
  assert.throws(() => freeze(path, run, unmarked, evidence), /Identical/)
  const digest = freeze(path, run, inputs, evidence)
  assert.throws(() => verify(path, digest, unmarked, evidence), /Identical/)
  const saved = verify(path, digest, inputs, evidence)
  assert.equal(saved.renders[0].identicalControl, true)
  const reply = Paired.create(spec.revision, spec.ids).encode(['tie'])
  assert.equal(pairs(saved, 'method', reply).agreement, 1)
})

test('compare frozen paired methods on the same eligible decisions', t => {
  const {codec, predictor, lock} = round(t, 'paired')
  const reply = codec.encode(['tie', 'left', 'right', 'tie', 'neither', 'skip'])
  const review = lock({
    ordinary: predictor.encode(['left', 'right', 'tie', 'tie', 'neither', 'right']),
    revised: predictor.encode(['tie', 'left', 'skip', 'right', 'neither', 'left'])
  })
  const report = compare(review, 'ordinary', 'revised', reply, {choices: {directional: 3}})
  const {before, after, delta, changes, omissions} = report
  assert.deepEqual(before.evidence.missing, ['directional'])
  assert.deepEqual(before.falseDifferences, ['dawn'])
  assert.deepEqual(before.reversals, ['dusk'])
  assert.deepEqual(before.missedDifferences, ['noon'])
  assert.deepEqual(after.falseDifferences, ['night'])
  assert.deepEqual(after.abstained, ['noon'])
  assert.equal(before.majority, 2 / 5)
  assert.equal(after.alwaysTie, 2 / 5)
  assert.deepEqual(changes, {fixed: ['dawn', 'dusk'], lost: ['night'], both: ['fog'], neither: ['noon']})
  assert.equal(delta.directionAccuracy, 0.5)
  assert.equal(delta.tieRecall, 0)
  assert.equal(delta.brier, null)
  assert.ok(Math.abs(delta.agreement - 0.2) < 1e-12)
  assert.equal(omissions.length, 5)
  assert.equal(omissions[1].directionAccuracy, 0)
  assert.equal(omissions[3].tieRecall, 1)
  assert.throws(() => compare(review, 'ordinary', 'revised', reply, {choices: {ties: 3}}))
  assert.throws(() => compare(review, 'ordinary', 'revised', reply, {choices: {directional: 0}}))
  assert.throws(() => compare(review, 'ordinary', 'revised', reply, {grades: {high: 1}}))
})

test('empty subsets leave no apparent advantage or evidence of discrimination', t => {
  const {codec, predictor, lock} = round(t, 'paired')
  const ties = predictor.encode(ids.map(() => 'tie'))
  const skips = codec.encode(ids.map(() => 'skip'))
  const left = ids.map(() => 'left')
  const review = lock({ties, left: predictor.encode(left)})
  const empty = compare(review, 'ties', 'left', skips)
  assert.equal(empty.delta.agreement, null)
  assert.equal(empty.before.majority, null)
  assert.equal(empty.after.evidence.enough, false)
  assert.deepEqual(empty.omissions, [])
  const allSides = compare(review, 'ties', 'left', codec.encode(left))
  assert.equal(allSides.after.agreement, 1)
  assert.equal(allSides.after.majority, 1)
  assert.equal(allSides.after.tieRecall, null)
  assert.deepEqual(allSides.after.evidence.missing, ['tie'])
})

test('omitting the only correction or regression leaves exactly zero change', t => {
  const {codec, predictor, lock} = round(t, 'paired')
  const a = predictor.encode(['tie', 'left', 'left', 'right', 'right', 'skip'])
  const b = predictor.encode(['tie', 'left', 'left', 'left', 'right', 'skip'])
  const reply = codec.encode(['tie', 'left', 'left', 'left', 'left', 'skip'])
  const review = lock({a, b})
  for (const [before, after] of [['a', 'b'], ['b', 'a']]) {
    const {delta, omissions} = compare(review, before, after, reply)
    assert.equal(Math.abs(delta.agreement), 1 / 5)
    assert.deepEqual(omissions[3], {id: 'night', agreement: 0, tieRecall: 0,
      directionAccuracy: 0, brier: null})
  }
})

test('negative zero in a forecast survives freezing as ordinary zero', t => {
  const {path, paired, evidence} = fixture(t)
  const inputs = {...paired, kind: 'multi-axis', schema: {axes: ['motion']}}
  const spec = plan(inputs)
  const predictor = Multi.create(spec.revision, spec.ids, spec.schema, 'prediction')
  const viewer = Multi.create(spec.revision, spec.ids, spec.schema)
  const choices = {motion: 'tie'}
  const method = predictor.encode([{choices, probabilities: {motion: [-0, 1, -0]}}])
  assert.deepEqual(method.answers[0].value.probabilities.motion, [0, 1, 0])
  // A packet from an external writer can still contain -0 before validation.
  method.answers[0].value.probabilities.motion[0] = -0
  const digest = freeze(path, {...spec, methods: {method}}, inputs, evidence)
  const saved = verify(path, digest, inputs, evidence)
  assert.deepEqual(saved.methods.method.answers[0].value.probabilities.motion, [0, 1, 0])
  assert.equal(multiAxis(saved, 'method', viewer.encode([{choices}])).axes.motion.brier, 0)
})

test('Brier deltas ignore roundoff after cancellation but retain small real changes', t => {
  const {path, inputs, evidence} = fixture(t)
  inputs.kind = 'multi-axis'
  inputs.schema = {axes: ['motion']}
  inputs.items = inputs.items.slice(0, 3).map(({id, image}, i) =>
    ({id, left: image, right: inputs.items[i + 3].image}))
  const spec = plan(inputs)
  const method = Multi.create(spec.revision, spec.ids, spec.schema, 'prediction')
  const viewer = Multi.create(spec.revision, spec.ids, spec.schema)
  const reply = viewer.encode(spec.ids.map(() => ({choices: {motion: 'tie'}})))
  const predict = ps => method.encode(ps.map(p => ({
    choices: {motion: 'tie'}, probabilities: {motion: [p, 1 - p, 0]}
  })))
  const methods = {a: predict([0, 0, 0.1]), b: predict([0.1, 0.2, 0]),
    c: predict([0.1, 0.2, 0.000001])}
  const digest = freeze(path, {...spec, methods}, inputs, evidence)
  const review = verify(path, digest, inputs, evidence)
  const result = name => compare(review, 'a', name, reply).axes.motion
  assert.equal(result('b').omissions[1].brier, 0)
  assert.ok(result('c').omissions[1].brier > 0)
})

test('multi-axis lock binds the scale, axes, forecasts and ordered responses', t => {
  const {path, inputs, evidence} = fixture(t)
  const schema = {axes: ['balance', 'motion'], high: 3}
  inputs.kind = 'multi-axis'
  inputs.schema = schema
  inputs.items = inputs.items.slice(0, 2).map(({id, image}, i) =>
    ({id, left: image, right: inputs.items[i + 2].image}))
  const spec = plan(inputs)
  const codec = Multi.create(spec.revision, spec.ids, schema, 'prediction')
  const viewer = Multi.create(spec.revision, spec.ids, schema)
  const a = {choices: {balance: 'left', motion: 'tie'}, grades: [3, 2],
    probabilities: {balance: [1, 0, 0], motion: [0, 1, 0]}}
  const b = {choices: {balance: 'tie', motion: 'right'}, grades: [1, 'skip'],
    probabilities: {balance: [0, 1, 0], motion: [0, 0.5, 0.5]}}
  const ordinary = codec.encode([a, b]), revised = codec.encode([b, a])
  const lock = methods => freeze(path, {...spec, methods}, inputs, evidence)
  const reply = viewer.encode([
    {choices: {balance: 'tie', motion: 'skip'}, grades: [2, 'skip']},
    {choices: {balance: 'tie', motion: 'tie'}, grades: [3, 2]}
  ])
  assert.throws(() => lock({bad: reply}), /role/)
  assert.throws(() => lock({bad: codec.encode([a, null])}), /Incomplete/)
  assert.throws(() => lock({bad: codec.encode([a, {...b, probabilities: undefined}])}), /forecasts/)
  assert.throws(() => multiAxis(spec, 'ordinary', ordinary), /verified/)
  const digest = lock({ordinary, revised})
  for (const change of [{axes: ['motion', 'balance']}, {high: 4}, {neither: true}]) {
    assert.throws(() => verify(path, digest, {...inputs, schema: {...schema, ...change}}, evidence),
      /inputs changed/)
  }
  const review = verify(path, digest, inputs, evidence)
  assert.throws(() => multiAxis(review, 'ordinary', ordinary), /role/)
  assert.throws(() => compare(review, 'ordinary', 'revised', revised), /role/)
  assert.throws(() => multiAxis(review, 'ordinary', viewer.encode([null, null])), /Incomplete/)
  const {axes, grades} = compare(review, 'ordinary', 'revised', reply, {grades: {high: 2}})
  assert.equal(axes.balance.before.brier, 1)
  assert.equal(axes.balance.delta.brier, 0)
  assert.equal(axes.balance.omissions[0].brier, 2)
  assert.equal(axes.motion.before.brier, 0.5)
  assert.equal(axes.motion.delta.brier, -0.5)
  assert.equal(axes.motion.omissions[0].brier, null)
  assert.equal(axes.motion.after.agreement, 1)
  assert.equal(axes.motion.after.alwaysTie, 1)
  assert.equal(axes.motion.after.directionAccuracy, null)
  assert.equal(axes.motion.delta.directionAccuracy, null)
  assert.deepEqual(axes.motion.after.evidence.missing, ['directional'])
  assert.deepEqual(grades.before.evidence.missing, ['high'])
  assert.deepEqual(grades.before.over, [{id: 'dawn', side: 'left'}])
  assert.deepEqual(grades.before.under, [{id: 'dusk', side: 'left'}])
  assert.equal(grades.before.precision, 0)
  assert.equal(grades.before.recall, 0)
  assert.equal(grades.before.agreement, 0)
  assert.equal(grades.after.precision, 1)
  assert.equal(grades.after.recall, 1)
  assert.equal(grades.after.agreement, 2 / 3)
})
