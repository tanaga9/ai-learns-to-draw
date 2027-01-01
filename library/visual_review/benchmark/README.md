# Freeze and score a visual review

Use these Node modules in a private study. Pick the [question, controls and stopping rule](../../../docs/visual-review-benchmark.md) first. One study can have multiple methods and a separate reply per viewer. Score each viewer independently. Keep the protocol, answer key, original responses and generated files with the study.

## Before feedback

In a Node script run from the repository root, point the paths below at the study. The protocol should include the question, scale, viewing conditions, sampling and comparison plan. Build the reviewer packets and the viewer from the same ordered items. Save the seed, prompt versions, side mapping, original impressions and reviewer assignments as evidence. Keep the viewer separate from all keys and predictions.

```js
const {plan, freeze} = require('./library/visual_review/benchmark/manifest.js')
const inputs = {
  kind: 'single',
  protocol: protocolFile,
  items: [
    {id: 'a', image: firstRender},
    {id: 'b', image: secondRender},
    {id: 'c', image: thirdRender}
  ]
}
const review = plan(inputs)
// Give the viewer builder only review.ids and review.revision alongside its public inputs.
// Save this binding with each prediction when the reviewer receives the packet.
const assignments = review.renders.map(render => ({...render, revision: review.revision}))
const methods = {
  ordinary: [
    {...assignments[0], rating: 4, score: 60},
    {...assignments[1], rating: 4, score: 35},
    {...assignments[2], rating: 3, score: 10}
  ],
  flat: assignments.map(item => ({...item, score: 0}))
}
const evidence = [promptFile, rawPredictionsFile, viewerFile]
const digest = freeze(lockFile, {...review, methods}, inputs, evidence)
```

Replace the synthetic predictions with the first recorded answers. Include every planned method in `methods`. The freeze step validates each entry before and after JSON conversion and compares method names, item bindings, grades, scores and paired choices. A missing prediction such as `ordinary: undefined` or a grade lost during conversion stops the freeze before it writes the file. Store grades and scores as ordinary JSON fields.

For each single prediction retain the original `id`, `revision` and `imageHash`, including ranking-only controls. Never attach a new edition's identifiers to old answers. Freezing and verification reject missing or mismatched bindings. A higher finite score ranks a work higher. Each single method supplies a 1–5 rating for every work or omits ratings throughout for a ranking-only control. Keep reasons with the predictions or in the raw evidence.

For a [paired review](../README.md#paired-feedback), use a separate plan and each method's complete predictions in the displayed orientation. Freezing and verification require `paired-feedback/v2` packets with role `prediction`. Give the viewer its own codec with role `viewer`. Only viewer replies are eligible as targets for `pairs` and `compare`.

```js
const pairedInputs = {
  kind: 'paired',
  protocol: pairProtocolFile,
  items: [{id: 'p', left: leftRender, right: rightRender}]
}
const paired = plan(pairedInputs)
const codec = require('./library/visual_review/paired-feedback.js')
  .create(paired.revision, paired.ids, 'prediction')
const pairedRun = {...paired, methods: {ordinary: codec.encode(['neither'])}}
const pairedDigest = freeze(pairLockFile, pairedRun, pairedInputs, pairEvidence)
```

The planner rejects byte-identical left and right files, even under different names. For an intentional control, mark just that item with `identicalControl: true`. Both files must then match exactly. The control flag is recorded in the revision and stays out of the viewer. Controls count in paired agreement under the same rules as other items. Review visually similar pairs separately before asking a viewer to compare them.

[manifest.js](manifest.js) checks nonempty files for every required slot and binds the revision to the review kind, protocol bytes, ordered IDs and rendered bytes in each position. Check the actual display separately. Supporting files are hashed separately so a generated viewer may contain its revision. The manifest is written once. Save the returned digest independently before releasing the viewer. Verification detects subsequent changes against that trusted digest. The mechanism cannot prove when predictions were made or who made them.

### Several questions per pair

Use `kind: 'multi-axis'` with the same left and right items. The revision also binds the ordered axis names, grade scale and rejection option. Create separate [codecs](../README.md#multi-axis-feedback) for each role. Freezing requires `prediction` packets. Scoring requires a `viewer` reply without forecasts.

```js
const inputs = {...pairedInputs, kind: 'multi-axis',
  schema: {axes: ['balance', 'motion'], high: 3}}
const review = plan(inputs)
const codec = require('./library/visual_review/multi-axis-feedback.js')
  .create(review.revision, review.ids, review.schema, 'prediction')
const ordinary = codec.encode([{
  choices: {balance: 'tie', motion: 'right'}, grades: [2, 3],
  probabilities: {balance: [0.2, 0.6, 0.2], motion: [0.1, 0.3, 0.6]}
}])
// Freeze {ordinary, revised} together using the procedure above.
```

For each method supply forecasts on every pair and axis or omit them throughout. Use probabilities in left, tie, right order, followed by neither if enabled. Values must sum to one. A definite choice must maximise probability. An abstaining reviewer still supplies a forecast when the method uses probabilities.

## After submission

Keep the original JSON. Verify the exact file lists against the digest recorded earlier. Validate the viewer's presentation conditions, then score. Pass the immutable record returned by `verify` and a registered method name to the scorer. It reads the predictions from that record. If you restart the process, run `verify` again. A copy of the record or a separate prediction array cannot be used for scoring.

```js
const {verify} = require('./library/visual_review/benchmark/manifest.js')
const {singles, pairs, multiAxis} = require('./library/visual_review/benchmark/scoring.js')
const locked = verify(lockFile, digest, inputs, evidence)
const reply = JSON.parse(require('node:fs').readFileSync(responseFile, 'utf8'))
const score = {single: singles, paired: pairs, 'multi-axis': multiAxis}[locked.kind]
for (const name of Object.keys(locked.methods)) {
  console.log(name, score(locked, name, reply))
}
```

- [scoring.js](scoring.js) reports numeric rows, skipped IDs and rankings. Graded methods also receive exact agreement, a table with viewer grades as rows and predicted grades as columns (1 through 5), top-grade hits, misses, false positives, precision and recall. Null answers block scoring.
- Paired scoring preserves both choices in `rows`. A tie and rejection of both are distinct decisions. A viewer's `skip` enters `skipped` and leaves the agreement denominator. A reviewer prediction of `skip` enters `abstained` and counts as a miss whenever the viewer chose a definite answer. If both skipped, the ID appears in both lists and earns no credit. Agreement is matches divided by `eligible`, or `null` if every viewer answer was skipped.
- [ranking.js](ranking.js) compares actual 5s with 4s. `ranking(rows, high)` can compare another adjacent pair chosen in advance. Each pair of IDs lists the higher viewer grade first. Ties earn half. Empty denominators return `null`. Comparisons sharing a work are dependent.
- Report coverage and predeclared evidence minimums before interpreting results. Recompute on matched subsets to check sensitivity. The helpers provide descriptive counts. Decide explanation agreement from independent notes and label all post hoc analyses separately.

### Compare two methods

For paired and multi-axis studies, call `compare(locked, 'ordinary', 'revised', reply, minimums)` from [scoring.js](scoring.js). Supply the minimums recorded in the frozen protocol. The same optional argument goes last in `pairs` and `multiAxis`. The scorer cannot tell whether these values were chosen before feedback.

- `minimums.choices` accepts positive integer counts for `eligible`, `directional`, `left`, `right`, `tie` and `neither`. The defaults check for at least one eligible answer, one tie and one directional choice. Set larger minimums for a study. Each axis reports its own `evidence.counts` and unmet keys in `missing`. Passing this coverage check alone establishes no gain.
- A paired comparison returns `before`, `after`, `changes`, `delta` and `omissions`. A multi-axis report provides these under `axes[name]`. Changes list IDs correct only after (`fixed`), only before (`lost`), both times or neither time. Deltas are candidate minus baseline. Omissions repeat the deltas leaving out one eligible pair at a time. Check related families separately.
- [Diagnostics](comparison.js) count a side predicted on a viewer tie as a false difference, a tie on a viewer side as a missed difference and the opposite side as a reversal. Tie recall and direction accuracy use all viewer ties and all viewer side choices respectively. Rejections and abstentions earn no credit in either subset. `alwaysTie` and `majority` report agreement for constant answers. The latter uses the most common observed outcome.
- `brier` averages the sum of squared differences between each forecast and the observed one-hot outcome, including forecasts with abstentions. Lower is better. Missing forecasts and empty denominators yield `null`. A delta requires both scores. Comparisons use integer differences in correct counts for agreement, tie recall and direction accuracy. Brier deltas within `8 * Number.EPSILON` of zero are reported as zero, including when omitting a pair.
- With side grades, `grades.before` and `grades.after` give agreement, overestimates, underestimates and highest-grade precision and recall. Viewer skips exclude only that side. A predicted skip misses an eligible grade. `minimums.grades` accepts positive integer counts of `eligible` sides, `pairs` with any grade, `high` and `adjacent` (one below the maximum). Defaults require at least one of each of the two highest grades.

Use the [study guide](../../../docs/visual-review-benchmark.md#8-comparing-review-methods) to interpret missing groups, constant answers and unstable gains.
