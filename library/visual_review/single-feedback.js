// One slot per work, including unfinished reviews. Usable in offline pages and Node.
const SingleFeedback = (() => {
  const format = 'single-feedback/v1'

  function clean(id, value) {
    if (value === null) return null
    if (typeof value === 'object' && 'id' in value && value.id !== id) {
      throw new Error('Unexpected item at ' + id)
    }
    const rating = value?.rating
    if (![1, 2, 3, 4, 5, 'skip'].includes(rating)) throw new Error('Invalid rating')
    const answer = {rating}
    if (value.note !== undefined) {
      if (typeof value.note !== 'string') throw new Error('Invalid note')
      answer.note = value.note
    }
    for (const field of ['viewport', 'display']) {
      const size = value[field]
      if (size === undefined) continue
      if (!Array.isArray(size) || size.length !== 2 ||
          !Array.from(size).every(n => Number.isSafeInteger(n) && n > 0)) {
        throw new Error('Invalid ' + field)
      }
      answer[field] = size.slice()
    }
    return answer
  }

  function create(revision, ids) {
    const valid = s => typeof s === 'string' && s.trim().length > 0
    if (!valid(revision) || !Array.isArray(ids) || !ids.length ||
        !Array.from(ids).every(valid) || new Set(ids).size !== ids.length) {
      throw new Error('Expected a revision and unique item IDs')
    }
    const order = ids.slice()
    function encode(values) {
      if (!Array.isArray(values) || values.length !== order.length) {
        throw new Error('Expected one answer slot per item')
      }
      return {format, revision, answers: order.map((id, i) => ({id, value: clean(id, values[i])}))}
    }
    function decode(reply) {
      if (reply?.format !== format || reply.revision !== revision ||
          !Array.isArray(reply.answers) || reply.answers.length !== order.length) {
        throw new Error('Wrong review revision, format or number of items')
      }
      return order.map((id, i) => {
        if (reply.answers[i]?.id !== id) throw new Error('Unexpected item at ' + id)
        return clean(id, reply.answers[i].value)
      })
    }
    return {format, revision, size: order.length, encode, decode}
  }
  return {create}
})()
if (typeof module !== 'undefined') module.exports = SingleFeedback
