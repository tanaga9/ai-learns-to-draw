const SingleFeedback = require('../single-feedback.js')
const PairedFeedback = require('../paired-feedback.js')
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

function pairs(review, name, reply) {
  const prediction = verifiedMethod(review, 'paired', name)
  const {revision, ids} = review
  const codec = PairedFeedback.create(revision, ids)
  const actual = codec.decodeChoices(reply), expected = codec.decodeChoices(prediction)
  const matches = [], misses = [], skipped = [], abstained = []
  const rows = actual.map((choice, i) => {
    if (choice === null || expected[i] === null) throw new Error('Incomplete comparison')
    const row = {id: ids[i], choice, predicted: expected[i]}
    if (expected[i] === 'skip') abstained.push(ids[i])
    if (choice === 'skip') skipped.push(ids[i])
    else if (choice === expected[i]) matches.push(ids[i])
    else misses.push(row)
    return row
  })
  const eligible = ids.length - skipped.length
  return {rows, matches, misses, skipped, abstained, eligible,
    agreement: eligible ? matches.length / eligible : null}
}

module.exports = {singles, pairs}
