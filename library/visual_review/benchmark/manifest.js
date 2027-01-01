// Node only. Pass explicit local files so replay never follows paths supplied by a reply.
const {createHash} = require('node:crypto')
const {readFileSync, writeFileSync} = require('node:fs')
const {isDeepStrictEqual} = require('node:util')
const PairedFeedback = require('../paired-feedback.js')
const MultiAxisFeedback = require('../multi-axis-feedback.js')

const hash = bytes => createHash('sha256').update(bytes).digest('hex')

function fileHash(path, label) {
  if (typeof path !== 'string' || !path.trim()) throw new Error('Missing ' + label)
  const bytes = readFileSync(path)
  if (!bytes.length) throw new Error('Empty ' + label)
  return hash(bytes)
}

function evidenceHashes(paths) {
  if (!Array.isArray(paths) || !paths.length) throw new Error('Missing review evidence')
  return Array.from(paths, path => fileHash(path, 'evidence file'))
}

// Bind the actual display bytes to their item and, for comparisons, their side.
function plan({kind, protocol, items, schema}) {
  if (!['single', 'paired', 'multi-axis'].includes(kind) || !Array.isArray(items) || !items.length) {
    throw new Error('Expected a review kind and ordered items')
  }
  if (kind !== 'multi-axis' && schema !== undefined) throw new Error('Unexpected schema')
  const extra = kind === 'multi-axis' ? {schema: MultiAxisFeedback.schema(schema)} : {}
  const ids = Array.from(items, item => item?.id)
  if (ids.some(id => typeof id !== 'string' || !id.trim()) || new Set(ids).size !== ids.length) {
    throw new Error('Expected unique item IDs')
  }
  const protocolHash = fileHash(protocol, 'protocol')
  const renders = items.map(({id, image, left, right, identicalControl}) => {
    if (kind === 'single') {
      if (left !== undefined || right !== undefined || identicalControl !== undefined) {
        throw new Error('Unexpected pair at ' + id)
      }
      return {id, imageHash: fileHash(image, 'image for ' + id)}
    }
    if (image !== undefined) throw new Error('Unexpected single image at ' + id)
    const render = {id, leftHash: fileHash(left, 'left image for ' + id),
      rightHash: fileHash(right, 'right image for ' + id)}
    if (render.leftHash === render.rightHash) {
      if (identicalControl !== true) throw new Error('Identical left and right images at ' + id)
      render.identicalControl = true
    } else if (identicalControl !== undefined && identicalControl !== false) {
      throw new Error('Expected identical control images at ' + id)
    }
    return render
  })
  const revision = hash(JSON.stringify({kind, protocolHash, renders, ...extra}))
  return {kind, revision, ids, renders, ...extra}
}

function checkPlan({kind, revision, ids, renders, schema}, inputs) {
  const current = plan(inputs)
  const actual = {kind, revision, ids, renders}
  if (schema !== undefined) actual.schema = schema
  if (!isDeepStrictEqual(actual, current)) {
    throw new Error('Review inputs changed')
  }
  return current
}

// A method gives every item a ranking score. A ranking-only control omits grades.
function validatePredictions({revision, ids, renders}, predictions) {
  if (!Array.isArray(predictions) || predictions.length !== ids.length) {
    throw new Error('Expected one prediction per item')
  }
  let graded
  return ids.map((id, i) => {
    const p = predictions[i] ?? {}
    const {revision: edition, imageHash, score, rating} = p
    if (edition !== revision || renders[i]?.id !== id || !renders[i].imageHash ||
        imageHash !== renders[i].imageHash) {
      throw new Error('Prediction revision or image mismatch for ' + id)
    }
    if (i === 0) graded = rating !== undefined
    if (p.id !== id || !Number.isFinite(score) ||
        (graded ? ![1, 2, 3, 4, 5].includes(rating) : rating !== undefined)) {
      throw new Error('Invalid or out-of-order prediction for ' + id)
    }
    return {id, revision, imageHash, score: score === 0 ? 0 : score, rating}
  })
}

function validate(record) {
  const {kind, revision, ids, methods} = record
  if (!['single', 'paired', 'multi-axis'].includes(kind) || !methods || typeof methods !== 'object' ||
      Array.isArray(methods) || !Object.keys(methods).length) throw new Error('Invalid review methods')
  const codec = kind === 'multi-axis'
    ? MultiAxisFeedback.create(revision, ids, record.schema, 'prediction')
    : kind === 'paired' ? PairedFeedback.create(revision, ids, 'prediction') : null
  return Object.entries(methods).map(([name, predictions]) => {
    if (!name.trim()) throw new Error('Empty method name')
    if (predictions == null) throw new Error('Missing predictions for ' + name)
    if (kind === 'single') return [name, validatePredictions(record, predictions)]
    const answers = codec.decode(predictions)
    if (answers.includes(null)) throw new Error('Incomplete comparison')
    if (kind === 'multi-axis') {
      const probabilistic = answers[0].probabilities !== undefined
      if (answers.some(a => (a.probabilities !== undefined) !== probabilistic)) {
        throw new Error('Incomplete probability forecasts')
      }
    }
    return [name, answers]
  })
}

// Keep the returned digest separately before releasing the viewer.
function freeze(path, run, inputs, evidence) {
  const current = checkPlan(run, inputs)
  const record = {...current, methods: run.methods, evidence: evidenceHashes(evidence)}
  // Snapshot values before JSON can omit getters or invoke custom serializers.
  const before = validate(record)
  const text = JSON.stringify(record, null, 2) + '\n'
  const saved = JSON.parse(text)
  if (!isDeepStrictEqual(before, validate(saved))) {
    throw new Error('Review methods changed during serialization (names or predictions)')
  }
  writeFileSync(path, text, {flag: 'wx', mode: 0o600})
  return hash(text)
}

// Only the immutable record returned by verify can supply predictions to a scorer.
const verified = new WeakSet()

function freezeTree(value) {
  if (value === null || typeof value !== 'object') return
  for (const child of Object.values(value)) freezeTree(child)
  Object.freeze(value)
}

function verifiedMethod(record, kind, name) {
  if (!verified.has(record) || record.kind !== kind) {
    throw new Error('Expected a verified ' + kind + ' review')
  }
  if (typeof name !== 'string' || !Object.hasOwn(record.methods, name)) {
    throw new Error('Expected a registered method name')
  }
  return record.methods[name]
}

function verify(path, digest, inputs, evidence) {
  const bytes = readFileSync(path)
  if (hash(bytes) !== digest) throw new Error('Prediction manifest changed')
  const record = JSON.parse(bytes)
  checkPlan(record, inputs)
  if (!isDeepStrictEqual(evidenceHashes(evidence), record.evidence)) {
    throw new Error('Review evidence changed')
  }
  validate(record)
  freezeTree(record)
  verified.add(record)
  return record
}

module.exports = {plan, freeze, verify, verifiedMethod}
