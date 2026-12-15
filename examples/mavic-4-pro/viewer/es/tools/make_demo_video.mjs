// Records a clean 3D teardown segment with the viewer UI hidden.
// Output: media/_work/teardown.webm (assembled into the 12s demo with ffmpeg).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const viewerHtml = path.resolve(here, '..', 'mavic4-visor.html');
const repoRoot = path.resolve(here, '..', '..', '..', '..');
const work = path.join(repoRoot, 'media', '_work');
fs.mkdirSync(work, { recursive: true });
const videoDir = path.join(work, 'raw');
fs.rmSync(videoDir, { recursive: true, force: true });
fs.mkdirSync(videoDir, { recursive: true });

const chromePath = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const args = ['--hide-scrollbars', '--ignore-gpu-blocklist', '--enable-webgl'];
if (process.platform === 'win32') args.push('--use-angle=d3d11', '--force_high_performance_gpu');

const browser = await chromium.launch({ executablePath: chromePath, headless: true, args });
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  deviceScaleFactor: 1,
  recordVideo: { dir: videoDir, size: { width: 1920, height: 1080 } },
});
const page = await context.newPage();
const problems = [];
page.on('pageerror', (e) => problems.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error') problems.push('console: ' + m.text()); });

// Hide all UI before the first paint so the recording contains only the 3D scene.
await context.addInitScript(() => {
  const addStyle = () => {
    const style = document.createElement('style');
    style.textContent = '#panel,#hint,#loading{display:none!important}';
    document.head.appendChild(style);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addStyle);
  else addStyle();
});

const t0 = Date.now();
await page.goto(pathToFileURL(viewerHtml).href, { waitUntil: 'load' });
await page.waitForFunction(() => window.__M4__ && window.__M4__.ready === true, null, { timeout: 90000 });
const tReady = Date.now();
await page.waitForTimeout(900);
await page.evaluate(() => {
  window.__M4__.setXray(false);
  window.__M4__.setExplode(0);
  window.__M4__.setPropSpeed(0);
  window.__M4__.setView('3q', false);
});
await page.waitForTimeout(650);
// Pull the camera in so the demo fills the frame; the explode mode zooms back out a little.
await page.mouse.move(960, 540);
await page.mouse.wheel(0, -240);
await page.waitForTimeout(600);
const zoomDistance = await page.evaluate(() => window.__M4__.getState().camera.distance);
await page.evaluate(() => window.__M4__.setTurntable(true));
await page.waitForTimeout(1300);

await page.evaluate(() => window.__M4__.setXray(true));
await page.waitForTimeout(1100);

// Smoothly pull the drone apart. The camera opens up automatically as well.
await page.evaluate(async () => {
  const duration = 3200;
  const start = performance.now();
  await new Promise((resolve) => {
    function step(now) {
      const k = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - k, 2.2);
      window.__M4__.setExplode(Math.round(eased * 100));
      if (k < 1) requestAnimationFrame(step);
      else resolve();
    }
    requestAnimationFrame(step);
  });
});
await page.waitForTimeout(1400);
await page.evaluate(() => window.__M4__.setXray(false));
await page.waitForTimeout(1400);

const video = page.video();
await page.close();
// Playwright finalizes the video file when the browser context closes.
await context.close();
const out = path.join(work, 'teardown.webm');
await video.saveAs(out);
await browser.close();

const report = {
  out,
  bytes: fs.statSync(out).size,
  viewerHtml,
  loadMs: tReady - t0,
  totalMs: Date.now() - t0,
  zoomDistance,
  problems,
};
fs.writeFileSync(path.join(work, 'teardown-video.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
