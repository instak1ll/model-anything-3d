# QA: DJI Mavic 4 Pro reference implementation

Verdict: **PASS with documented caveats.** The example is a reconstruction for
visualization and interaction, not an engineering replacement.

Date: 2026-12-15. Sunset: 2027-03-15.

## Checks

- **Blender re-import of the GLB:** 216 objects, 209 meshes, 7 empties,
  73,580 triangles, 25 materials. Required rigs and named parts:
  `REQUIRED_MISSING []`. `VALIDATION_OK`.
  Bounds with propellers: 0.6046 x 0.5275 x 0.1437 m.
  See `glb-validation.txt`.
- **Dimensions:** with propellers removed, the body measures 392.0 mm wide,
  329.5 mm long and 135.4 mm high. DJI lists 390.5 x 328.7 x 135.2 mm for the
  unfolded drone without propellers. Differences are 1.5 mm, 0.8 mm and 0.2 mm.
  With the propellers extended, the bounds are 604.6 x 527.5 x 143.7 mm. See
  `measurements.txt` and the note about length/width order.
- **Viewer test:** real Chrome, Playwright, `file://`, 1600 x 900, GPU ANGLE on
  an NVIDIA RTX 5060 Ti. 217 nodes, 209 meshes, 73,580 triangles, 25 materials,
  53 interior parts, 92 fade targets and 5 explode groups. No page errors. All
  six camera presets, X-ray, 100% explode, gimbal yaw/pitch/roll, propeller
  spin, reset and turntable were visited. The only warnings were shader
  compiler notes about floating-point precision. See `viewer-test.json` and the
  screenshots in `viewer/capturas/`.
- **Offline viewer:** the HTML contains the application bundle and the GLB
  embedded as base64. The captured session made no external requests.
- **Sources and provenance:** `sources/SOURCES.md` separates official values,
  values derived from photographs and design assumptions. The included
  reference photograph is CC BY 4.0 and attributed.

## Visual review

Strengths: the overall silhouette, triple-camera gimbal, four legs, hinged
arms, orange motor rings, 267 mm propellers and front sensors read as a
Mavic 4 Pro. The X-ray and explode states expose a battery, main board, fan,
motor stators and gimbal coils.

Weak points, stated honestly: the hull surfaces are smoother than the
reference, the gimbal is more block-like, the body colours are a little flat,
and some top-cover details are approximate. There is no photogrammetry, real
texture set or wear. The solid Blender render of the bottom view has strong
camera reflections, while the viewer's bottom view uses a softer light.

## Known limits

- No photogrammetry, no scanned textures, no wear.
- The interior is simplified and is not official CAD. Do not use it for repair
  guidance or for printing load-bearing parts, propellers or structural parts.
- The arms do not have a folding articulation. The validated dimensions are
  the unfolded drone.
- The viewer has no gas model, flight physics, cross-section plan, per-system
  isolation or the automatic tour from the earlier simulator. The gimbal can
  visually cross its supports at extreme roll. It is a demonstration, not a
  collision simulation.
- The viewer was not tested in Safari, on a real phone or without a GPU.
- The reference photograph was included under CC BY 4.0. Other reference
  photographs, manufacturing PDFs and manuals are not redistributed.

## Reproduce

From the repository root on Windows:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python examples\mavic-4-pro\blender\validate_glb.py
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b examples\mavic-4-pro\blender\mavic4-pro.blend --python examples\mavic-4-pro\blender\measure_model.py

cd examples\mavic-4-pro\viewer
pnpm install
pnpm test
```

The viewer test reads `CHROME_PATH` or common Chrome paths, then falls back to
Playwright's Chromium if it is installed. Use `pnpm dlx playwright install chromium`
if the browser is missing.

The six-view sheet can be rebuilt with `python blender\make_views_sheet.py`.
The original development build is `blender\build_v0.py`; the saved `.blend` and
`.glb` are the verified artifacts.
