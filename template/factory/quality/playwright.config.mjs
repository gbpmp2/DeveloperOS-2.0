import {defineConfig} from '@playwright/test'
import fs from 'node:fs'
const config = JSON.parse(fs.readFileSync('factory/product.json','utf8'))
const url = new URL(config.url)
if (url.protocol !== 'http:' || !['localhost','127.0.0.1'].includes(url.hostname) || url.username || url.password)
  throw Error('Use a local test server with synthetic data')
export default defineConfig({
  testMatch: 'journeys.spec.mjs', workers: 1, retries: 0, forbidOnly: true,
  snapshotPathTemplate: '{testDir}/baselines/{arg}{ext}',
  outputDir: 'factory/quality/results', updateSnapshots: 'none',
  use: {serviceWorkers:'block',baseURL:url.origin, reducedMotion:'reduce', locale:'en-US', timezoneId:'UTC'},
  webServer: {command: 'bash factory/start-ui.sh', cwd:process.cwd(), url:url.href, reuseExistingServer:false}
})
