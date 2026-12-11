// Node 24, with the product's locked dependencies installed. Synthetic records only.
import assert from 'node:assert/strict'
import { getTestAttempts, removeMistakenFormula, saveTestAttempt } from '../products/formetofy/src/lib/storage.ts'

const history = 'trig-attempts'
const prefix = 'trig-attempts-recovery:'
const stats = 'trig-stats'
const values = new Map()
let failWrite = () => false
let misread = () => false
globalThis.localStorage = {
  get length() { return values.size },
  key: index => [...values.keys()][index] ?? null,
  getItem: key => misread(key) ? null : (values.get(key) ?? null),
  setItem(key, value) {
    if (failWrite(key)) throw new Error('Simulated quota failure')
    values.set(key, value)
  },
}
const settings = { categories: [], questionCount: 1, shuffle: false, reverseMode: false }
const old = { id: 'old', date: 10, score: 0, total: 1, accuracy: 0, timeTaken: 2, settings,
  mistakes: [{ question: 'q', userAnswer: '0', correctAnswer: '1' }], legacyField: 'preserve' }
const fresh = { ...old, id: 'new', mistakes: [] }
const raw = JSON.stringify([old, { malformed: true }], null, 2)
const total = JSON.stringify({ totalTests: 95, totalQuestions: 100, correctAnswers: 80, averageAccuracy: 80 })
function reset(value) {
  values.clear()
  if (value !== null) values.set(history, value)
  values.set(stats, total)
  values.set('englishify-flashcards-v1', 'untouched')
  failWrite = () => false
  misread = () => false
}
const backups = () => [...values].filter(([k]) => k.startsWith(prefix)).map(([,v]) => v)

reset(raw)
assert.deepEqual(getTestAttempts(), [old])
assert.equal(values.get(history), raw)
assert.deepEqual(backups(), [])
assert.equal(saveTestAttempt(fresh), true)
assert.deepEqual(getTestAttempts(), [fresh,old])
assert.deepEqual(backups(), [raw])
assert.equal(JSON.parse(values.get(stats)).totalTests, 96)
assert.equal(values.get('englishify-flashcards-v1'), 'untouched')
assert.equal(saveTestAttempt({ ...fresh, id: 'second' }), true)
assert.deepEqual(backups(), [raw])
console.log('PASS read-only recovery, exact backup, order, legacy fields, lifetime totals and repeat save')

for (const broken of [' [ invalid', '', 'null', '{"shape":"unexpected"}']) {
  reset(broken)
  assert.equal(saveTestAttempt(fresh), true)
  assert.deepEqual(backups(), [broken])
  assert.deepEqual(getTestAttempts(), [fresh])
}
for (const failure of ['backup', 'verify', 'primary']) {
  reset(raw)
  failWrite = key => failure === 'backup' ? key.startsWith(prefix) : failure === 'primary' && key === history
  misread = key => failure === 'verify' && key.startsWith(prefix)
  assert.equal(saveTestAttempt(fresh), false)
  assert.equal(values.get(history), raw)
  assert.equal(values.get(stats), total)
  failWrite = () => false
  misread = () => false
  assert.equal(saveTestAttempt(fresh), true)
  assert.deepEqual(backups(), [raw])
  assert.deepEqual(getTestAttempts(), [fresh,old])
  assert.equal(JSON.parse(values.get(stats)).totalTests, 96)
}
console.log('PASS unreadable JSON, unexpected shapes, quota failure, verification failure and safe retry')

reset(raw)
assert.equal(removeMistakenFormula('q'), true)
assert.deepEqual(backups(), [raw])
assert.deepEqual(getTestAttempts(), [{ ...old, mistakes: [] }])
assert.equal(values.get(stats), total)
values.set(history, '[different damaged payload')
assert.equal(saveTestAttempt(fresh), true)
assert.deepEqual(backups(), [raw,'[different damaged payload'])
reset(JSON.stringify(Array.from({ length: 50 }, (_,i) => ({ ...old, id:String(i) }))))
assert.equal(saveTestAttempt(fresh), true)
assert.equal(getTestAttempts().length, 50)
assert.equal(getTestAttempts().at(-1).id, '48')
assert.deepEqual(backups(), [])
console.log('PASS mistake review, distinct immutable backups and normal 50-attempt retention')
