// Rank a viewer's highest grade against the adjacent grade only.
function ranking(rows, high = 5) {
  if (!Number.isInteger(high) || high < 2 || high > 5) throw new RangeError('Invalid high grade')
  const upper = rows.filter(x => x.rating === high)
  const lower = rows.filter(x => x.rating === high - 1)
  const wins = [], ties = [], losses = []
  for (const a of upper) {
    for (const b of lower) {
      if (!Number.isFinite(a.score) || !Number.isFinite(b.score)) throw new Error('Missing score')
      const group = a.score > b.score ? wins : a.score < b.score ? losses : ties
      group.push([a.id, b.id])
    }
  }
  const pairs = upper.length * lower.length
  return {wins, ties, losses, pairs, auc: pairs ? (wins.length + ties.length / 2) / pairs : null}
}

function detection(rows) {
  const actual = rows.filter(x => x.rating === 5)
  const predicted = rows.filter(x => x.predicted === 5)
  const hits = predicted.filter(x => x.rating === 5).map(x => x.id)
  return {
    hits,
    missed: actual.filter(x => x.predicted !== 5).map(x => x.id),
    falsePositives: predicted.filter(x => x.rating !== 5).map(x => x.id),
    precision: predicted.length ? hits.length / predicted.length : null,
    recall: actual.length ? hits.length / actual.length : null,
  }
}

module.exports = {ranking, detection}
