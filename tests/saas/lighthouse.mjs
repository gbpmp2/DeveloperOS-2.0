import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {spawn} from 'node:child_process'
import {createInterface} from 'node:readline'
import {writeFile} from 'node:fs/promises'
const require = createRequire(new URL('../../template/factory/quality/package.json', import.meta.url))
const {chromium} = require('@playwright/test')
const {default:lighthouse} = await import(pathToFileURL(require.resolve('lighthouse')))
const server = spawn('python3',['-B','tests/saas/ledger.py'],{stdio:['ignore','pipe','inherit']})
let browser
try {
  const lines = createInterface({input:server.stdout})
  const {url} = JSON.parse((await lines[Symbol.asyncIterator]().next()).value)
  browser = await chromium.launch({args:['--remote-debugging-port=9224','--remote-debugging-address=127.0.0.1']})
  const {lhr} = await lighthouse(url,{port:9224,logLevel:'error',
    onlyCategories:['performance','accessibility']})
  const scores = Object.fromEntries(['performance','accessibility'].map(k=>[k,lhr.categories[k].score*100]))
  console.log(JSON.stringify(scores))
  await writeFile('template/factory/quality/results/pilot/scores.json', JSON.stringify(scores))
  if (!(scores.performance>=90 && scores.accessibility>=95)) throw Error('Below pilot thresholds')
} finally {
  await browser?.close()
  server.kill()
}
