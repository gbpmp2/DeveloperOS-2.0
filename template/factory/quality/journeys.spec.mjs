import {test, expect} from '@playwright/test'
import {AxeBuilder} from '@axe-core/playwright'
import fs from 'node:fs'
const {journeys, maxLoadMs, design} = JSON.parse(fs.readFileSync('factory/product.json','utf8'))
if (!journeys?.length || !Number.isFinite(maxLoadMs) || maxLoadMs<=0) throw Error('Missing journeys or load budget')
if (!Array.isArray(design) || !design.length) throw Error('Define design checks from DESIGN.md')
for (const [device,width,height] of [['mobile',390,844],['tablet',820,1180],['desktop',1440,960]]) {
  for (const journey of journeys) {
    if (!/^[a-z0-9-]+$/.test(journey.id) || !journey.path.startsWith('/') || !journey.visible)
      throw Error('Invalid journey')
    test(device+' '+journey.id, async ({page,baseURL},info) => {
      await page.setViewportSize({width,height})
      const errors=[]
      page.on('pageerror', error=>errors.push(error.message))
      await page.context().route('**/*', route => {
        const dest=new URL(route.request().url())
        return dest.origin===baseURL ? route.continue() : route.abort()
      })
      try {
        const target=new URL(journey.path,baseURL)
        expect(target.origin).toBe(baseURL)
        const response=await page.goto(target.href)
        expect(response.ok()).toBeTruthy()
        await page.evaluate(()=>document.fonts.ready)
        const load=await page.evaluate(()=>performance.getEntriesByType('navigation')[0].loadEventEnd)
        expect(load).toBeGreaterThan(0)
        expect(load).toBeLessThanOrEqual(maxLoadMs)
        if(journey.keyboardTarget) {
          await page.keyboard.press('Tab')
          await expect(page.locator(journey.keyboardTarget)).toBeFocused()
          await page.keyboard.press('Enter')
        }
        await expect(page.locator(journey.visible)).toBeVisible()
        expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true)
        for (const rule of design) {
          await expect(page.locator(rule.selector)).toHaveCSS(rule.property, rule.value)
        }
        const issues=(await new AxeBuilder({page}).analyze()).violations
        expect(issues.map(v=>[v.id,v.impact,v.nodes.length])).toEqual([])
        expect(errors).toEqual([])
        await expect(page).toHaveScreenshot(device+'-'+journey.id+'.png',
          {fullPage:true, animations:'disabled', maxDiffPixels:0})
      } finally {
        await page.screenshot({path:info.outputPath('evidence.png'),fullPage:true})
      }
    })
  }
}
