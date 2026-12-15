import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const html = path.join(root, 'mavic4-visor.html');

const browser = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  args: ['--use-angle=d3d11', '--force_high_performance_gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-webgl', '--hide-scrollbars'],
});
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
page.on('console', (m) => console.log('[console]', m.type(), m.text()));
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
page.on('requestfailed', (r) => console.log('[requestfailed]', r.url(), r.failure()?.errorText));
await page.goto(pathToFileURL(html).href, { waitUntil: 'load' });
await page.waitForTimeout(6000);
const info = await page.evaluate(() => {
  const gl = document.createElement('canvas').getContext('webgl2');
  const gl1 = document.createElement('canvas').getContext('webgl');
  const err = document.querySelector('#error');
  const loading = document.querySelector('#loading');
  return {
    ready: window.__M4_READY__,
    hasApi: !!window.__M4__,
    gl2: !!gl,
    gl1: !!gl1,
    errorHidden: err ? err.hidden : null,
    errorText: err ? err.textContent : null,
    loadingClass: loading ? loading.className : null,
    scriptTags: document.querySelectorAll('script').length,
    title: document.title,
  };
});
console.log(JSON.stringify(info, null, 2));
try {
  await page.screenshot({ path: path.join(root, 'capturas', 'debug.png') });
  console.log('screenshot debug.png');
} catch (e) {
  console.log('screenshot failed', e.message);
}
await browser.close();
