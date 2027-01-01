// Descriptive measures. Only scoring.js reads predictions from a verified review.
const outcomes = ['left', 'tie', 'right', 'neither']
const side = x => x === 'left' || x === 'right'
const rate = (sum, n) => n ? sum / n : null

function loss({choice, probabilities}) {
  if (!probabilities) return null
  const actual = outcomes.indexOf(choice)
  return probabilities.reduce((s, p, i) => s + (p - Number(i === actual)) ** 2, 0)
}

// The study sets its own minimums before collecting answers.
function coverage(counts, minimums) {
  const missing = []
  for (const [key, minimum] of Object.entries(minimums)) {
    if (!Object.hasOwn(counts, key) || !Number.isSafeInteger(minimum) || minimum < 1) {
      throw new Error('Invalid evidence minimum for ' + key)
    }
    if (counts[key] < minimum) missing.push(key)
  }
  return {counts, missing, enough: missing.length === 0}
}

function diagnostics(rows, minimums = {}) {
  const counts = {eligible: 0, directional: 0, left: 0, tie: 0, right: 0, neither: 0}
  const falseDifferences = [], reversals = [], missedDifferences = []
  let ties = 0, directions = 0, error = 0, forecasts = 0
  for (const {id, choice, predicted, probabilities} of rows) {
    if (choice === 'skip') continue
    counts.eligible++
    counts[choice]++
    if (choice === 'tie') {
      if (predicted === 'tie') ties++
      if (side(predicted)) falseDifferences.push(id)
    }
    if (side(choice)) {
      counts.directional++
      if (predicted === choice) directions++
      else if (side(predicted)) reversals.push(id)
      else if (predicted === 'tie') missedDifferences.push(id)
    }
    if (probabilities) {
      error += loss({choice, probabilities})
      forecasts++
    }
  }
  const majority = Math.max(...outcomes.map(k => counts[k]))
  return {
    evidence: coverage(counts, {eligible: 1, directional: 1, tie: 1, ...minimums}),
    tieRecall: rate(ties, counts.tie), directionAccuracy: rate(directions, counts.directional),
    alwaysTie: rate(counts.tie, counts.eligible), majority: rate(majority, counts.eligible),
    falseDifferences, reversals, missedDifferences, brier: rate(error, forecasts)
  }
}

// Brier scores range from 0 to 2. Ignore rounding noise around a zero delta.
function brierDelta(total, n) {
  if (!n) return null
  const mean = total / n
  return Math.abs(mean) <= 8 * Number.EPSILON ? 0 : mean
}

// Keep net correct counts integral until after removing the omitted pair.
function compareAxis(before, after) {
  const changes = {fixed: [], lost: [], both: [], neither: []}
  const {eligible, tie, directional} = before.evidence.counts
  const forecasts = before.brier !== null && after.brier !== null
  const contributions = []
  let correct = 0, ties = 0, directions = 0, error = 0
  for (let i = 0; i < before.rows.length; i++) {
    const a = before.rows[i], b = after.rows[i]
    if (a.id !== b.id || a.choice !== b.choice) throw new Error('Unmatched comparisons')
    if (a.choice === 'skip') continue
    const was = a.predicted === a.choice, now = b.predicted === b.choice
    changes[was ? (now ? 'both' : 'lost') : (now ? 'fixed' : 'neither')].push(a.id)
    const change = Number(now) - Number(was)
    const lossChange = forecasts ? loss(b) - loss(a) : 0
    correct += change
    if (a.choice === 'tie') ties += change
    if (side(a.choice)) directions += change
    error += lossChange
    contributions.push({id: a.id, choice: a.choice, change, lossChange})
  }
  const delta = {agreement: rate(correct, eligible), tieRecall: rate(ties, tie),
    directionAccuracy: rate(directions, directional), brier: forecasts ? brierDelta(error, eligible) : null}
  const omissions = contributions.map(({id, choice, change, lossChange}) => ({
    id,
    agreement: rate(correct - change, eligible - 1),
    tieRecall: choice === 'tie' ? rate(ties - change, tie - 1) : delta.tieRecall,
    directionAccuracy: side(choice) ? rate(directions - change, directional - 1) : delta.directionAccuracy,
    brier: forecasts ? brierDelta(error - lossChange, eligible - 1) : null
  }))
  return {before, after, changes, delta, omissions}
}

module.exports = {diagnostics, compareAxis, coverage}
