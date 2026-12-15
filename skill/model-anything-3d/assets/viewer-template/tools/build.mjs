import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const project = path.resolve(root, '..');
const glbPath = path.join(project, 'export', 'mavic4-pro.glb');
const templatePath = path.join(root, 'src', 'index.template.html');
const cssPath = path.join(root, 'src', 'style.css');
const appOut = path.join(root, 'dist', 'app.js');
const htmlOut = path.join(root, 'mavic4-visor.html');

if (!fs.existsSync(glbPath)) {
  throw new Error('GLB not found: ' + glbPath);
}

fs.mkdirSync(path.dirname(appOut), { recursive: true });

await build({
  entryPoints: [path.join(root, 'src', 'main.js')],
  bundle: true,
  format: 'iife',
  minify: true,
  target: ['es2020'],
  legalComments: 'none',
  logLevel: 'info',
  outfile: appOut,
});

const template = fs.readFileSync(templatePath, 'utf8');
const css = fs.readFileSync(cssPath, 'utf8');
const app = fs.readFileSync(appOut, 'utf8');
const glbBase64 = fs.readFileSync(glbPath).toString('base64');
const safeApp = app.replace(/<\/script/gi, '<\\/script');

let html = template
  .replace('/*__CSS__*/', () => css)
  .replace('/*__GLB__*/', () => glbBase64)
  .replace('/*__APP__*/', () => safeApp);

fs.writeFileSync(htmlOut, html);
const size = fs.statSync(htmlOut).size;
const appSize = fs.statSync(appOut).size;
console.log('HTML', htmlOut, size, 'bytes');
console.log('APP', appOut, appSize, 'bytes');
console.log('GLB', glbPath, fs.statSync(glbPath).size, 'bytes');
