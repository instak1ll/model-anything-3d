# DJI Mavic 4 Pro viewer

Open `mavic4-visor.html`. It is one self-contained HTML file. The drone GLB is
embedded as base64 and Three.js 0.186.1 is bundled with esbuild. No server or
internet connection is needed.

## Controls

- Drag to orbit, scroll to zoom, and right-drag or two-finger drag to pan.
- Views: 3/4, Front, Side, Rear, Top and Bottom. Transitions are smooth.
- X-ray: makes the hull, covers, camera and motors translucent and reveals the
  interior collection. The interior is a simplified reconstruction from FCC
  photos and the EE Times teardown, not official CAD.
- Explode: separates the top cover, propellers, battery, gimbal and bottom
  plate. The camera opens up a little so the set stays in frame.
- Propellers: a visual speed control. They spin in alternating directions.
- Gimbal: yaw -22 to 22 degrees, pitch -90 to 70, roll -40 to 400. These are the
  controllable ranges in the official specification. The sliders move the
  `Gimbal_Yaw_Axis`, `Gimbal_Pitch_Axis` and `Gimbal_Roll_Axis` rigs in the GLB.
- Turntable: camera orbit.
- Reset view and controls: returns to 3/4 with everything at zero.

## Test

Automated test with real Chrome and Playwright:

```powershell
cd examples/mavic-4-pro/viewer
pnpm install
pnpm test
```

Latest result: `capturas/visor-test.json`, zero page errors. The test loaded
217 nodes, 209 meshes, 73,580 triangles and 25 materials. GPU: ANGLE on an NVIDIA
RTX 5060 Ti. The test visited all six views, X-ray, 100% explode, the gimbal,
propeller spin and the turntable. Screenshots run from `capturas/visor-01-3q.png`
to `visor-12-turntable.png`.

## Rebuild the HTML

```powershell
cd examples/mavic-4-pro/viewer
pnpm install --ignore-scripts
pnpm run build
```

The build reads `../export/mavic4-pro.glb`, bundles `src/main.js` with esbuild
and writes `mavic4-visor.html`. Re-export the GLB with the same name, then run
`pnpm run build` again.

## Files

- `src/main.js`: scene, cameras, lights, interactions and X-ray.
- `src/style.css`: panel, typography and mobile adaptation.
- `src/index.template.html`: HTML structure.
- `tools/build.mjs`: bundles Three.js, the GLB and the CSS into one HTML.
- `tools/test_visor.mjs`: visual and functional test.
- `tools/debug_visor.mjs`: load diagnostics.
- `capturas/visor-test.json`: test report.

## Limits

- The viewer is not a scan. The exterior is a 3D reconstruction that follows the
  parts and proportions, with stylized surfaces.
- The interior is not official. Battery, board, fan and coil positions are
  approximate.
- Propeller spin is visual. There is no flight physics or lift calculation.
- At 400 degrees of roll the camera can visually cross its supports. This is a
  demonstration of the mechanical range, not a collision simulation.
- The DJI and HASSELBLAD marks are present as references to the real object.
  This project is a personal study and is not affiliated with DJI.

## Spanish

The Spanish UI is in `es/mavic4-visor.html`. See `es/README.md`.
