// Visual test of the viewer in real Chrome. Captures key states and fails on page errors.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const html = path.join(root, 'mavic4-visor.html');
const outDir = path.resolve(root, 'capturas');
fs.mkdirSync(outDir, { recursive: true });

const candidatePaths = [
  process.env.CHROME_PATH,
  process.platform === 'win32' ? 'C:/Program Files/Google/Chrome/Application/chrome.exe' : null,
  process.platform === 'win32' ? 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe' : null,
  process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : null,
  process.platform === 'linux' ? '/usr/bin/google-chrome' : null,
  process.platform === 'linux' ? '/usr/bin/chromium' : null,
].filter(Boolean);
const executablePath = candidatePaths.find((candidate) => fs.existsSync(candidate));
const args = ['--ignore-gpu-blocklist', '--enable-webgl', '--hide-scrollbars'];
if (process.platform === 'win32') args.push('--use-angle=d3d11', '--force_high_performance_gpu', '--enable-gpu-rasterization');

const browser = await chromium.launch({ ...(executablePath ? { executablePath } : {}), args });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const errors = [];
const warnings = [];
page.on('console', (m) => {
  if (m.type() === 'error') errors.push(m.text());
  if (m.type() === 'warning') warnings.push(m.text());
});
page.on('pageerror', (e) => errors.push('PAGEERROR ' + e.message));

await page.goto(pathToFileURL(html).href, { waitUntil: 'load' });
await page.waitForFunction(() => window.__M4__ && window.__M4__.ready === true, null, { timeout: 90000 });
await page.waitForTimeout(700);

const info = await page.evaluate(() => {
  const gl = document.createElement('canvas').getContext('webgl2');
  const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
  return {
    gpu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'n/a',
    stats: window.__M4__.stats,
    state: window.__M4__.getState(),
    render: window.__M4__.stats,
    hasDom: !!document.querySelector('#xray'),
  };
});

const cameraStates = {};
const shot = async (name, wait = 900) => {
  await page.waitForTimeout(wait);
  cameraStates[name] = await page.evaluate(() => window.__M4__.getState().camera);
  await page.screenshot({ path: path.join(outDir, name + '.png') });
  console.log('shot', name);
};

await shot('visor-01-3q');

await page.click('#views [data-view="front"]');
await shot('visor-02-front');
await page.click('#views [data-view="side"]');
await shot('visor-03-side');
await page.click('#views [data-view="rear"]');
await shot('visor-04-rear');
await page.click('#views [data-view="top"]');
await shot('visor-05-top');
await page.click('#views [data-view="bottom"]');
await shot('visor-06-bottom');

await page.click('#views [data-view="3q"]');
await page.click('#xray');
await shot('visor-07-xray');
const xrayState = await page.evaluate(() => ({ state: window.__M4__.getState(), active: document.querySelector('#xray').classList.contains('active') }));

await page.evaluate(() => {
  const el = document.getElementById('explode');
  el.value = '100';
  el.dispatchEvent(new Event('input', { bubbles: true }));
});
await shot('visor-08-xray-explode');
const explodeState = await page.evaluate(() => window.__M4__.getState());

await page.click('#xray');
await page.click('#reset');
await page.evaluate(() => {
  const set = (id, v) => {
    const el = document.getElementById(id);
    el.value = String(v);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  };
  set('yaw', 20);
  set('pitch', 15);
  set('roll', 30);
});
await shot('visor-09-gimbal');

await page.evaluate(() => {
  const set = (id, v) => {
    const el = document.getElementById(id);
    el.value = String(v);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  };
  set('pitch', -80);
  set('roll', 0);
});
await shot('visor-11-gimbal-down');

await page.evaluate(() => {
  const el = document.getElementById('propspin');
  el.value = '65';
  el.dispatchEvent(new Event('input', { bubbles: true }));
});
await page.click('#views [data-view="top"]');
await shot('visor-10-spin', 1200);

await page.click('#views [data-view="3q"]');
await page.waitForTimeout(900);
await page.click('#turntable');
await shot('visor-12-turntable', 2200);
const turntableState = await page.evaluate(() => ({ state: window.__M4__.getState(), active: document.querySelector('#turntable').classList.contains('active') }));
await page.click('#turntable');
const finalState = await page.evaluate(() => window.__M4__.getState());

await browser.close();

const report = {
  html,
  size: fs.statSync(html).size,
  info,
  xrayState,
  explodeState,
  finalState,
  turntableState,
  cameraStates,
  errors,
  warnings: warnings.slice(0, 20),
};
fs.writeFileSync(path.join(outDir, 'visor-test.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
if (errors.length) {
  console.error('FAILED: page errors', errors);
  process.exitCode = 1;
}
