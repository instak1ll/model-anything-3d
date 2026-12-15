# Viewer template

This is the starting point for a project's `viewer/` folder. It is the same
pattern as the Mavic 4 Pro example: Three.js, a single offline HTML file, the GLB
embedded as base64, and a build script.

1. Copy this template into `<project>/viewer/`.
2. Change `tools/build.mjs` so it reads `<project>/export/<slug>.glb`.
3. Replace the Mavic labels in `src/index.template.html` and the rig names,
   view presets and controls in `src/main.js` with the names of the new object.
4. Install dependencies with `pnpm install` and build with `pnpm run build`.
5. Test with a real Chrome/Chromium. If Playwright's browser is missing, run
   `pnpm dlx playwright install chromium` first.

The template intentionally keeps the Mavic node names. They are placeholders:
`Prop_FL`, `Gimbal_Yaw_Axis`, `INT_*` and the other rigs must be replaced with
the actual names in your `.blend` and GLB.

Do not commit `node_modules`, the intermediate `dist/` bundle, or test captures
unless the project needs them. Keep the generated HTML and the GLB.

Licences: Three.js (MIT), esbuild (MIT) and Playwright (Apache-2.0) are used by
the template. The root repository's `licenses/` folder contains the notices.
