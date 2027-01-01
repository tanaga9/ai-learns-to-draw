const SingleFeedback = require('../single-feedback.js')
const PairedFeedback = require('../paired-feedback.js')
const MultiAxisFeedback = require('../multi-axis-feedback.js')
const {diagnostics, compareAxis, coverage} = require('./comparison.js')
const {ranking, detection} = require('./ranking.js')
const {verifiedMethod} = require('./manifest.js')

function singles(review, name, reply) {
  const predictions = verifiedMethod(review, 'single', name)
  const {revision, ids} = review
  const answers = SingleFeedback.create(revision, ids).decode(reply)
  const graded = predictions[0].rating !== undefined
  const rows = [], skipped = []
  answers.forEach((answer, i) => {
    if (answer === null) throw new Error('Incomplete review')
    if (answer.rating === 'skip') skipped.push(ids[i])
    else rows.push({id: ids[i], rating: answer.rating, predicted: predictions[i].rating,
      score: predictions[i].score})
  })
  const result = {rows, skipped, ranking: ranking(rows)}
  if (graded) {
    const table = Array.from({length: 5}, () => Array(5).fill(0))
    let matches = 0
    for (const {rating, predicted} of rows) {
      table[rating - 1][predicted - 1]++
      if (rating === predicted) matches++
    }
    result.grades = {table, matches, agreement: rows.length ? matches / rows.length : null,
      ...detection(rows)}
  }
  return result
}

function pairs(review, name, reply, minimums = {}) {
  const prediction = verifiedMethod(review, 'paired', name)
  const {revision, ids} = review
  const actual = PairedFeedback.create(revision, ids, 'viewer').decodeChoices(reply)
  const expected = PairedFeedback.create(revision, ids, 'prediction').decodeChoices(prediction)
  checkMinimums(minimums, false)
  return scoreChoices(ids, actual, expected, minimums.choices)
}

function checkMinimums(minimums, graded) {
  const allowed = graded ? ['choices', 'grades'] : ['choices']
  if (!minimums || typeof minimums !== 'object' || Array.isArray(minimums) ||
      Object.entries(minimums).some(([k, v]) => !allowed.includes(k) ||
        !v || typeof v !== 'object' || Array.isArray(v))) throw new Error('Invalid minimums')
}

function scoreChoices(ids, actual, expected, minimums, probabilities) {
  const matches = [], misses = [], skipped = [], abstained = []
  const rows = actual.map((choice, i) => {
    if (choice === null || expected[i] === null) throw new Error('Incomplete comparison')
    const row = {id: ids[i], choice, predicted: expected[i]}
    if (probabilities) row.probabilities = probabilities[i]
    if (expected[i] === 'skip') abstained.push(ids[i])
    if (choice === 'skip') skipped.push(ids[i])
    else if (choice === expected[i]) matches.push(ids[i])
    else misses.push(row)
    return row
  })
  const eligible = ids.length - skipped.length
  return {rows, matches, misses, skipped, abstained, eligible,
    agreement: eligible ? matches.length / eligible : null, ...diagnostics(rows, minimums)}
}

function scoreGrades(ids, actual, expected, high, minimums) {
  const rows = [], skipped = [], abstained = [], over = [], under = []
  let matches = 0, hits = 0, positives = 0
  const counts = {eligible: 0, pairs: 0, high: 0, adjacent: 0}
  ids.forEach((id, i) => {
    const start = rows.length
    actual[i].grades.forEach((rating, j) => {
      const predicted = expected[i].grades[j]
      const key = {id, side: j ? 'right' : 'left'}
      if (predicted === 'skip') abstained.push(key)
      if (rating === 'skip') return skipped.push(key)
      rows.push({...key, rating, predicted})
      counts.eligible++
      if (rating === high) counts.high++
      if (rating === high - 1) counts.adjacent++
      if (predicted === high) positives++
      if (predicted === rating) {
        matches++
        if (rating === high) hits++
      } else if (predicted !== 'skip') {
        if (predicted > rating) over.push(key)
        else under.push(key)
      }
    })
    if (rows.length > start) counts.pairs++
  })
  return {rows, skipped, abstained, over, under, matches, hits,
    agreement: rows.length ? matches / rows.length : null,
    precision: positives ? hits / positives : null, recall: counts.high ? hits / counts.high : null,
    evidence: coverage(counts, {high: 1, adjacent: 1, ...minimums})}
}

function multiAxis(review, name, reply, minimums = {}) {
  const prediction = verifiedMethod(review, 'multi-axis', name)
  const {revision, ids, schema} = review
  checkMinimums(minimums, schema.high !== undefined)
  const actual = MultiAxisFeedback.create(revision, ids, schema, 'viewer').decode(reply)
  const expected = MultiAxisFeedback.create(revision, ids, schema, 'prediction').decode(prediction)
  if (actual.includes(null)) throw new Error('Incomplete comparison')
  const axes = Object.fromEntries(schema.axes.map(axis => {
    const choice = v => v.choices[axis]
    const forecasts = expected[0].probabilities && expected.map(v => v.probabilities[axis])
    return [axis, scoreChoices(ids, actual.map(choice), expected.map(choice), minimums.choices, forecasts)]
  }))
  const result = {axes}
  if (schema.high) result.grades = scoreGrades(ids, actual, expected, schema.high, minimums.grades)
  return result
}

function compare(review, baseline, candidate, reply, minimums = {}) {
  const score = review.kind === 'paired' ? pairs : multiAxis
  const before = score(review, baseline, reply, minimums)
  const after = score(review, candidate, reply, minimums)
  if (review.kind === 'paired') return compareAxis(before, after)
  const axes = Object.fromEntries(review.schema.axes.map(axis =>
    [axis, compareAxis(before.axes[axis], after.axes[axis])]))
  const result = {axes}
  if (before.grades) result.grades = {before: before.grades, after: after.grades}
  return result
}

module.exports = {singles, pairs, multiAxis, compare}
