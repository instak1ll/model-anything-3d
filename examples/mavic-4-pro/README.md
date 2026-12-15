# DJI Mavic 4 Pro: reference implementation

A fan reconstruction built with Blender from public specifications, the official
manual, FCC filing photographs and product photography. It is the finished
example for this repository's 3D pipeline.

![Mavic 4 Pro final render](renders/final_3q_white.png)

## Open and inspect

- **3D viewer (English):** `viewer/mavic4-visor.html`, a single offline HTML file.
  Open it in Chrome or Chromium after cloning. **Live:**
  [viewer on GitHub Pages](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html).
  **Spanish:** `viewer/es/mavic4-visor.html`, also
  [live](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/es/mavic4-visor.html).
- **Blender scene:** `blender/mavic4-pro.blend` (601,424 bytes, Blender 5.2.3 LTS).
- **GLB export:** `export/mavic4-pro.glb` (2,079,440 bytes).
- **Final renders:** `renders/final_*` and the six-view sheet
  `renders/final-six-views.jpg`.
- **Video:** [12.4 s demo](../../media/mavic4-demo.mp4) and
  [GIF preview](../../media/mavic4-demo.gif).
- **QA:** `qa/README.md`, `qa/glb-validation.txt`, `qa/measurements.txt` and
  `qa/viewer-test.json`.
- **Sources:** `sources/SOURCES.md` (English) and `sources/SOURCES.es.md`.
- **Original delivery:** [the original request and files](original/README.md),
  including `LEEME.md`, `FUENTES.md` and the copy `mavic4-simulador.html`.
- **Viewer notes:** `viewer/README.md`. **Rebuild:** `blender/build_v0.py`,
  `blender/export_glb.py`, `blender/render_final.py` and `viewer/tools/build.mjs`.

## Evidence

- Re-importing the GLB gives 216 objects, 209 meshes, 7 empties, 73,580
  triangles and 25 materials. The required rigs and named parts are present.
  GLB bounds with propellers: 604.6 x 527.5 x 143.7 mm.
- The body without propellers measures 392.0 x 329.5 x 135.4 mm (X width, Y
  length, Z height). DJI lists 390.5 x 328.7 x 135.2 mm for the unfolded drone
  without propellers. The differences are 1.5, 0.8 and 0.2 mm. The model is not
  an official CAD file and the interior is simplified.
- The browser test on the offline file loaded 217 nodes, 209 meshes, 73,580
  triangles, 25 materials, 53 interior parts, 92 fade targets and 5 explode
  groups with zero page errors. See `qa/` for the full evidence.

## Viewer highlights

The viewer offers six camera views, X-ray, a smooth explode to 100%, controls
for the gimbal axes and propellers, a reset button and a turntable. It runs from
`file://` with no network. The viewer is the same object, not a prerecorded
animation.

The demo video uses a CC BY 4.0 reference photograph by Hayden Soloviev before
the live teardown. See `sources/SOURCES.md` and the repository `CREDITS.md`.

## Rebuild checks

From this folder on Windows:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python blender\validate_glb.py
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b blender\mavic4-pro.blend --python blender\measure_model.py
python blender\make_views_sheet.py

cd viewer
pnpm install
pnpm test
```

The build script expects Blender to be open with the MCP add-on, or headless
Blender for the validation scripts. The skill's `scripts/blender_bridge.py` is
the supported way to drive the live Blender GUI.

## Limits and rights

- Not a photogrammetry scan. No real textures, wear or fabric detail.
- Interior parts are simplified. Not for repair guidance or load-bearing prints.
- No folding-arm articulation. The validated dimensions are for the unfolded
  drone as described in the source notes.
- The viewer has no flight physics, gas model or collision handling.
- This is an independent fan study, not affiliated with or endorsed by DJI.
  DJI, Mavic, Hasselblad and the product design belong to their owners. The
  model includes the marks as part of the reconstruction. Remove them before
  any commercial use or obtain permission.
- The included reference photograph is CC BY 4.0 with attribution. The other
  reference images and manuals are not redistributed. See
  `sources/SOURCES.md` and the root `THIRD_PARTY_NOTICES.md`.
- Full limits and test commands are in `qa/`. The Spanish source list is
  `sources/SOURCES.es.md`. The Spanish viewer is `viewer/es/mavic4-visor.html`.

Spanish version: [README.es.md](README.es.md).

This example was built before the public `model-anything-3d` skill was packaged.
It is the reference implementation and the regression target for the pipeline.
