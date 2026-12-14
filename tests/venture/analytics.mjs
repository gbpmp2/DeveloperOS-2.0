import {record} from '../../template/factory/analytics.mjs'
import assert from 'node:assert/strict'
const calls=[]
const client={capture:(...data)=>calls.push(data)}
assert.equal(record(client,false,'visit','trial','a'),false)
assert.throws(()=>record(client,true,'email','trial','a'))
assert.throws(()=>record(client,true,'signup','person@example.org','a'))
assert.equal(record(client,true,'activated','trial','a'),true)
assert.deepEqual(calls,[['activated',{experiment:'trial',variant:'a'}]])
