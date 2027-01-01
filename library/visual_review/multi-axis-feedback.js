// One complete answer per pair. Use as a classic script or in Node.
const MultiAxisFeedback = (() => {
  const format = 'multi-axis-feedback/v1'
  function check(ok, message) {
    if (!ok) throw new Error(message)
  }

  function names(list) {
    check(Array.isArray(list) && list.length &&
      Array.from(list).every(x => typeof x === 'string' && x.trim()) &&
      new Set(list).size === list.length, 'Expected distinct nonempty names')
    return list.slice()
  }

  function object(value, fields, required = []) {
    check(value && typeof value === 'object' && !Array.isArray(value) &&
      Object.keys(value).every(k => fields.includes(k)) &&
      required.every(k => Object.hasOwn(value, k)), 'Unexpected or missing fields')
  }

  function schema(spec) {
    object(spec, ['axes', 'high', 'neither'], ['axes'])
    const {axes, high, neither = false} = spec
    check(typeof neither === 'boolean', 'Invalid neither setting')
    const result = {axes: names(axes), neither}
    if (high !== undefined) {
      check(Number.isSafeInteger(high) && high >= 2 && high <= 5, 'Invalid grade scale')
      result.high = high
    }
    return result
  }

  function two(values, clean) {
    check(Array.isArray(values) && values.length === 2, 'Expected two entries')
    return Array.from(values, clean)
  }

  function size(values) {
    return two(values, n => {
      check(Number.isSafeInteger(n) && n > 0, 'Invalid display size')
      return n
    })
  }

  function create(revision, ids, spec, role = 'viewer') {
    check(typeof revision === 'string' && revision.trim(), 'Missing revision')
    check(role === 'viewer' || role === 'prediction', 'Invalid review role')
    const order = names(ids)
    const {axes, high, neither} = schema(spec)
    const outcomes = ['left', 'tie', 'right']
    if (neither) outcomes.push('neither')
    const fields = ['choices', 'grades', 'note', 'viewport', 'display']
    if (role === 'prediction') fields.push('probabilities')

    function byAxis(values, clean) {
      object(values, axes, axes)
      return Object.fromEntries(axes.map(axis => [axis, clean(values[axis], axis)]))
    }

    function clean(value) {
      if (value === null) return null
      object(value, fields, ['choices'])
      const choices = byAxis(value.choices, choice => {
        check(outcomes.includes(choice) || choice === 'skip', 'Invalid choice')
        return choice
      })
      const answer = {choices}
      if (high !== undefined) {
        answer.grades = two(value.grades, grade => {
          check(grade === 'skip' || (Number.isInteger(grade) && grade >= 1 && grade <= high),
            'Invalid grade')
          return grade
        })
      } else check(value.grades === undefined, 'Unexpected grades')

      if (role === 'prediction' && value.probabilities !== undefined) {
        answer.probabilities = byAxis(value.probabilities, (vector, axis) => {
          check(Array.isArray(vector) && vector.length === outcomes.length, 'Wrong vector length')
          // JSON serializes negative zero as zero. Normalize before freezing a forecast.
          const p = Array.from(vector, x => x === 0 ? 0 : x)
          check(p.every(x => Number.isFinite(x) && x >= 0 && x <= 1) &&
            Math.abs(p.reduce((a, b) => a + b, 0) - 1) < 1e-9, 'Invalid probabilities')
          check(choices[axis] === 'skip' || p[outcomes.indexOf(choices[axis])] === Math.max(...p),
            'Choice must have maximum probability')
          return p
        })
      }
      if (value.note !== undefined) {
        check(typeof value.note === 'string', 'Invalid note')
        answer.note = value.note
      }
      if (value.viewport !== undefined) answer.viewport = size(value.viewport)
      if (value.display !== undefined) answer.display = two(value.display, size)
      return answer
    }

    function encode(values) {
      check(Array.isArray(values) && values.length === order.length, 'Wrong number of pairs')
      return {format, role, revision, answers: order.map((id, i) => ({id, value: clean(values[i])}))}
    }

    function decode(reply) {
      check(reply?.role === role, 'Expected review role ' + role)
      object(reply, ['format', 'role', 'revision', 'answers'])
      check(reply?.format === format && reply.revision === revision &&
        Array.isArray(reply.answers) && reply.answers.length === order.length,
        'Wrong review revision, format or number of pairs')
      return order.map((id, i) => {
        const entry = reply.answers[i]
        object(entry, ['id', 'value'])
        check(entry?.id === id, 'Unexpected pair at ' + id)
        return clean(entry.value)
      })
    }
    return {format, role, revision, size: order.length, encode, decode}
  }
  return {create, schema}
})()
if (typeof module !== 'undefined') module.exports = MultiAxisFeedback
