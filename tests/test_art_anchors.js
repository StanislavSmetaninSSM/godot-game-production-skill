const assert = require('node:assert/strict')
const api = require('../godot-game-production/scripts/anchor_math.js')
const pair = {name:'Клюв', a:[.4,.5], b:[.5,.25]}
const frame = {w:1280, h:720, hash:'a'.repeat(64)}
const other = {...frame, hash:'b'.repeat(64)}
const saved = api.record([pair,{...pair,name:'Глаз'}], frame, other)
assert.deepEqual(api.load(JSON.stringify(saved),frame,other), saved.points)
assert.throws(()=>api.load(JSON.stringify(saved),other,frame))
assert.throws(()=>api.record([pair,pair],frame,other))
assert.throws(()=>api.record([{...pair,b:[-1,1]}],frame,other))
assert.throws(()=>api.record([pair],frame,{...other,h:721}))
assert.throws(()=>api.record([{...pair,a:[false,.4]}],frame,other))
assert.throws(()=>api.record([],frame,other))
assert.equal(saved.points[0].delta[3], -180)
console.log("Named anchors verified")
