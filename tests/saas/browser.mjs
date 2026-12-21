import {createRequire} from 'node:module'
import {spawn} from 'node:child_process'
import {createInterface} from 'node:readline'
import assert from 'node:assert/strict'
import {mkdir,writeFile} from 'node:fs/promises'
const require = createRequire(new URL('../../template/factory/quality/package.json', import.meta.url))
const {chromium} = require('@playwright/test')
const {AxeBuilder} = require('@axe-core/playwright')
const child = spawn('python3', ['-B','tests/saas/ledger.py'], {stdio:['ignore','pipe','inherit']})
let browser
try {
  const lines = createInterface({input: child.stdout})
  const {url, keys} = JSON.parse((await lines[Symbol.asyncIterator]().next()).value)
  browser = await chromium.launch()
  const results = 'template/factory/quality/results/pilot'
  await mkdir(results, {recursive:true})
  for (const width of [390,1280]) {
    const context = await browser.newContext({viewport:{width,height:900}})
    const page = await context.newPage()
    const errors = []
    page.setDefaultTimeout(5000)
    page.on('pageerror', e => errors.push(e.message))
    const t = Date.now()
    await page.goto(url)
    const load = Date.now()-t
    async function audit(stage) {
      const {violations} = await new AxeBuilder({page}).analyze()
      console.log(JSON.stringify({width,stage,violations:violations.map(v=>v.id)}))
      assert.equal(violations.length,0)
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    }
    for (const [text,cents] of [['-0.01',-1],['0.29',29],['-1000000',-100000000],['1000000',100000000]]) {
      assert.equal(await page.evaluate(t=>window.usdCents(t),text),cents)
    }
    for (const text of ['-1.005','0','1000000.01','-1000000.01']) {
      await assert.rejects(page.evaluate(t=>window.usdCents(t),text),/Use dollars|Enter a nonzero/)
    }
    await audit('login')
    const login = async key => {
      await page.getByLabel('Workspace key').fill(key)
      await page.keyboard.press('Enter')
      await page.getByText('No entries yet').waitFor()
    }
    const authStart = Date.now()
    await login(keys[width===390 ? 0 : 1])
    const openMs = Date.now()-authStart
    const add = async (ref,amount) => {
      await page.getByLabel('Invoice reference').fill(ref)
      await page.getByLabel('Amount (USD)').fill(amount)
      await page.keyboard.press('Enter')
    }
    await add('Rejected','0')
    await page.getByRole('alert').waitFor()
    // Lose a successful response, then retry through the actual UI.
    const before = Date.now()
    await page.route('**/entries', async route => {
      const result = await route.fetch()
      assert.ok(result.ok())
      await route.abort()
    }, {times:1})
    await add('Design retainer','80')
    await page.getByRole('alert').waitFor()
    const read = async key => (await context.request.get(url+'/entries',
      {headers:{Authorization:'Bearer '+key}})).json()
    const key = keys[width===390 ? 0 : 1]
    assert.equal((await read(key)).balance,8000)
    if (width===390) assert.deepEqual((await read(keys[1])).entries,[])
    await add('Design retainer','80')
    await page.getByText('$80.00',{exact:true}).first().waitFor()
    assert.deepEqual((await read(key)).entries,[['Design retainer',8000]])
    console.log(JSON.stringify({width,retry_ms:Date.now()-before,commits:1}))
    await page.getByText('Design retainer').waitFor()
    await add('Credit issued','-20')
    await page.getByText('$60.00',{exact:true}).waitFor()
    await audit('ledger')
    await page.screenshot({path:results+'/'+width+'.png',fullPage:true})
    await add('W'.repeat(80),'1')
    await page.getByText('$61.00',{exact:true}).waitFor()
    await audit('long-reference')
    await page.reload()
    await page.getByLabel('Workspace key').fill(keys[width===390 ? 0 : 1])
    await page.keyboard.press('Enter')
    await page.getByText('$61.00',{exact:true}).waitFor()
    const renders = []
    for (let i=0;i<5;i++) {
      const start = Date.now()
      await page.reload()
      await page.getByLabel('Workspace key').fill(key)
      await page.keyboard.press('Enter')
      await page.getByText('$61.00',{exact:true}).waitFor()
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)))))
      renders.push(Date.now()-start)
    }
    const timing = {width,open_ms:openMs,authenticated_ms:renders,
      median_ms:[...renders].sort((a,b)=>a-b)[2]}
    console.log(JSON.stringify(timing))
    await writeFile(results+'/'+width+'-timing.json',JSON.stringify(timing))
    assert.ok(timing.median_ms < 5000,'Authenticated journey exceeded five seconds')
    await page.getByRole('button',{name:'Sign out'}).click()
    await page.getByLabel('Workspace key').waitFor()
    assert.equal(await page.getByLabel('Workspace key').inputValue(),'')
    const revoked = await context.request.get(url+'/entries',{headers:{Authorization:'Bearer '+keys[width===390 ? 0 : 1]}})
    assert.equal(revoked.status(),401)
    assert.deepEqual(errors,[])
    console.log(JSON.stringify({width,load_ms:load,errors:errors.length,entries:3}))
    await context.close()
  }
} finally {
  child.kill()
  await browser?.close()
}
