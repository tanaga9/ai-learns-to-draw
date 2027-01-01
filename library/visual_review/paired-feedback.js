// Works as a classic script in a standalone HTML review and in Node for analysis.
const PairedFeedback = (() => {
  const format = 'paired-feedback/v2'
  const allowedChoices = new Set(['left', 'right', 'tie', 'neither', 'skip', null])
  function size(value, field) {
    if (!Array.isArray(value) || value.length !== 2 ||
        !Array.from(value).every(n => Number.isSafeInteger(n) && n > 0)) {
      throw new Error('Invalid ' + field)
    }
    return [value[0], value[1]]
  }
  function clean(id, value) {
    const answer = value !== null && typeof value === 'object' ? value : {choice: value}
    if ('id' in answer && answer.id !== id) throw new Error('Unexpected pair at ' + id)
    const {choice, viewport, display} = answer
    if (!allowedChoices.has(choice)) throw new Error('Unexpected choice at ' + id)
    const result = {choice}
    if (viewport !== undefined) result.viewport = size(viewport, 'viewport')
    if (display !== undefined) {
      if (!Array.isArray(display) || display.length !== 2) throw new Error('Invalid display')
      result.display = [size(display[0], 'left display'), size(display[1], 'right display')]
    }
    if (choice === null && (viewport !== undefined || display !== undefined)) {
      throw new Error('Unexpected dimensions for an unanswered pair at ' + id)
    }
    return result
  }
  function create(revision, ids, role = 'viewer') {
    if (role !== 'viewer' && role !== 'prediction') throw new Error('Invalid review role')
    const valid = s => typeof s === 'string' && s.trim().length > 0
    if (!valid(revision) || !Array.isArray(ids) || !ids.length ||
        !Array.from(ids).every(valid) || new Set(ids).size !== ids.length) {
      throw new Error('Expected a revision and unique pair IDs')
    }
    const order = ids.slice()
    function decode(reply) {
      if (reply?.role !== role) throw new Error('Expected review role ' + role)
      if (reply?.format !== format || reply.revision !== revision ||
          !Array.isArray(reply.answers) || reply.answers.length !== order.length) {
        throw new Error('Wrong review revision, format or number of pairs')
      }
      return order.map((id, i) => {
        const answer = reply.answers[i]
        if (answer?.id !== id) throw new Error('Unexpected pair at ' + id)
        const value = clean(id, answer)
        return value.viewport || value.display ? value : value.choice
      })
    }
    function decodeChoices(reply) {
      return decode(reply).map(value => value?.choice ?? value)
    }
    function encode(choices) {
      if (!Array.isArray(choices) || choices.length !== order.length) {
        throw new Error('Expected one answer slot per pair')
      }
      const answers = order.map((id, i) => ({id, ...clean(id, choices[i])}))
      return {format, role, revision, answers}
    }
    return {format, role, revision, size: order.length, encode, decode, decodeChoices}
  }
  function download(reply, filename = 'feedback.json') {
    const blob = new Blob([JSON.stringify(reply, null, 2)], {type: 'application/json'})
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = filename
    document.body.append(link)
    link.click()
    link.remove()
    setTimeout(() => URL.revokeObjectURL(link.href), 30000)
  }
  return {create, download}
})()
if (typeof module !== 'undefined') module.exports = PairedFeedback
