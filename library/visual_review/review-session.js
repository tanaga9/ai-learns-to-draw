// Keep browser storage optional. Import and export only through the assigned codec.
const ReviewSession = (() => {
  function create(codec) {
    const key = codec.format + '/' + (codec.role ? codec.role + '/' : '') + codec.revision
    let values = Array(codec.size).fill(null)
    let manualField

    function clearManualCopy() {
      if (!manualField) return
      manualField.value = ''
      manualField.hidden = true
      manualField = undefined
    }

    function set(index, answer) {
      if (!Number.isInteger(index) || index < 0 || index >= codec.size) {
        throw new RangeError('Unknown review slot')
      }
      const next = values.slice()
      next[index] = answer
      values = codec.decode(codec.encode(next))
      clearManualCopy()
    }
    function restore(text) {
      values = codec.decode(JSON.parse(text))
      clearManualCopy()
    }
    function json() {
      return JSON.stringify(codec.encode(values))
    }
    function save(storage = window.localStorage) {
      storage.setItem(key, json())
    }
    function resume(storage = window.localStorage) {
      const text = storage.getItem(key)
      if (text === null) return false
      restore(text)
      return true
    }
    function download(filename = 'feedback.json') {
      const link = document.createElement('a')
      link.href = URL.createObjectURL(new Blob([json()], {type: 'application/json'}))
      link.download = filename
      document.body.append(link)
      link.click()
      link.remove()
      setTimeout(() => URL.revokeObjectURL(link.href), 30000)
    }
    // Supply a read-only textarea for file URLs and browsers without clipboard access.
    async function copy(fallback) {
      const text = json()
      clearManualCopy()
      fallback.hidden = true
      fallback.value = ''
      try {
        await navigator.clipboard.writeText(text)
        return true
      } catch {
        // A clipboard permission prompt may have stayed open across an edit.
        clearManualCopy()
        manualField = fallback
        fallback.value = json()
        fallback.hidden = false
        fallback.select()
        return false
      }
    }
    return {set, restore, json, save, resume, download, copy,
      answers: () => codec.decode(codec.encode(values)),
      next: () => values.indexOf(null)}
  }
  return {create}
})()
if (typeof module !== 'undefined') module.exports = ReviewSession
