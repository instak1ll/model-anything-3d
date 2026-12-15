---
name: model-anything-3d
description: Build a real-reference 3D model of a physical object with Blender via MCP, from a request such as "I want an iPhone 18", "make a 3D model of a ...", or "recreate this machine in 3D". Installs Blender, Blender MCP and the deep-research reference stack on first use, then delivers a .blend, .glb, final renders, a comparison, a Three.js viewer and a short delivery card. Use for any released or unreleased physical product.
---

# Model Anything in 3D

You are turning a request like "I want an iPhone 18" or "build a 3D model of
this coffee machine" into a deliverable 3D package backed by real references.
The result is not a text mesh. It is a tested Blender project, a GLB, final
renders, a viewer when it makes sense, and an honest report of what is known
and what is assumed.

## 0. First run: bootstrap

The skill folder contains `scripts/`. From the folder that contains this
`SKILL.md`:

- Windows: run `scripts/bootstrap.ps1`.
- macOS/Linux: run `scripts/bootstrap.sh`.

The bootstrap checks for and installs:

1. Blender (official build).
2. MCP for Blender (`ahujasid/mcp-for-blender`) and its Blender add-on.
3. The deep-research reference stack, with GPT-Researcher as the installed
   engine. Your host's native web tools may be used for the research phase.
4. Python, uv, Node and pnpm for the bridge and the Three.js viewer.
5. A browser for page capture and viewer tests when one is available. If
   Chrome or Chromium is missing, install Playwright's browser with
   `pnpm dlx playwright install chromium`.

The bootstrap is safe to rerun. It prints exactly what it found, what it
installed, and what still needs the user. If it asks for a system password, tell
the user why and let them type it. Do not hide installation errors.

Then verify the bridge:

```powershell
python scripts/blender_bridge.py ping
```

Use `python3` instead of `python` on macOS and Linux. The bridge starts Blender
with the MCP add-on if it is not already open. The first start can take a few
seconds. Do not use `blender -b` for MCP, because the add-on socket exists only
in the live Blender GUI.

If the host harness has no web search tool, use the installed GPT-Researcher.
Its provider keys live in `~/.model-anything-3d/.env`. The wrapper is
`scripts/deep_research.py`. Never claim a research task succeeded if its sources
are missing.

## 1. Understand the request

Extract from the user's message:

- Object and exact variant. "iPhone 18" is not enough on its own: is it the
  base model, Pro, a concept, or a leaked render?
- Desired scope: exterior only, exterior plus interior, printable parts, or a
  full mechanism.
- Output directory. Use a new `projects/<slug>/` under the current workspace,
  or the directory the user gives. Do not hardcode a machine-specific path.

Create:

```
projects/<slug>/
  sources/       SOURCES.md, reference photos and documents
  blender/       build.py, .blend, render and export scripts
  renders/       preview and final renders
  export/        .glb
  viewer/        optional Three.js viewer
  qa/            validation and review notes
```

If the request is ambiguous in a way that changes the result, ask one short
question. For a future or unannounced object, use section 2's unreleased-object
rules instead of asking the user to invent specifications.

## 2. Deep research

Do a real research pass. Ten to twenty sources is the target. Prefer primary
sources in this order:

1. Official specifications and support pages.
2. The official user manual or technical documentation.
3. The manufacturer's product gallery and official store.
4. Regulatory filings such as FCC (fccid.io) or equivalent regional databases.
   These often contain external and internal photographs with rulers.
5. Reputable teardowns, service documentation, or specialist press.
6. Patents, filings, or credible leaks for future objects.

Save every useful source in `sources/SOURCES.md` with the URL, title, date and
what it contributed. Download reference photographs into `sources/` once.
Respect their rights. Do not redistribute copyrighted reference images in a
public repository unless the license explicitly permits it.

Build a small dimensions table in the research notes. Mark every value as:

- `official` (source exists),
- `derived-from-photo` (measured from a known reference), or
- `assumed` (needs confirmation).

Never present an assumed value as an official number.

For electronics, search the model number and FCC ID. For vehicles, games,
furniture or appliances, use the same principle: find the closest official
diagrams, photos from several angles, and one independent teardown or service
source. Save local copies of pages and images so the work does not depend on a
link staying alive.

### Unreleased or future objects

An object like "iPhone 18" may have no official specifications. Do not invent
them. Research leaks, patents, renders, regulatory sightings and credible
reporting. Mark the model clearly as speculative or concept-level. In the final
delivery card, state which parts are official and which are extrapolated. If
the available material is too thin for a responsible result, ask the user for a
reference photo or offer to model the latest officially released generation.

Your host's web-search tools are the default. If they are unavailable, run the
installed GPT-Researcher through the wrapper:

```powershell
python scripts/deep_research.py "object name specifications" --out sources/DEEP-RESEARCH.md
```

The bootstrap's research environment uses `~/.model-anything-3d/research/.venv`.
The helper re-executes itself with that Python. Provider keys go in
`~/.model-anything-3d/.env`; copy `.env.example` to `.env` inside that folder.

## 3. Build in Blender through MCP

Use the bridge:

```powershell
# execute a Python file against the live Blender scene
python scripts/blender_bridge.py file blender/build.py

# inspect the scene, or run one-liners for quick checks
python scripts/blender_bridge.py scene
python scripts/blender_bridge.py code "import bpy; print(len(bpy.data.objects))"
python scripts/blender_bridge.py screenshot renders/check.png 1400
```

The bridge talks to the MCP for Blender add-on. Do not edit the `.blend` by hand
outside scripts. Keep one `build.py` that clears the scene and rebuilds
everything so the result is reproducible.

Coordinate system: X lateral, +Y front, +Z up, metres. Start from the real
dimensions. Build in this order:

1. Silhouette and major volumes: hull, nose, arms, legs, camera module, or the
   equivalent for the object.
2. Characteristic parts. For a phone: body, camera island, lenses, buttons,
   frame, speaker grilles, glass. For a drone: arms, hinges, motors, props,
   gimbal, sensors. For any object: study the photos first.
3. Panels, seams, screws, vents, ports, labels and insets.
4. Interior components if the object has visible mechanisms and the user wants
   X-ray or teardown. Batteries, boards, fans, motors and coils should be
   simplified but placed from the real photos.
5. Materials with realistic base colours, metalness and roughness. Dark bodies
   are rarely pure black.
6. Rigs: empties at the real pivots for moving parts. Stable names such as
   `Gimbal_Yaw_Axis`, `Prop_FL`, etc. are essential for the viewer.

Model in layers of detail. Render the six views and compare them to the photos
after the silhouette stage, after the major parts, and at the end. Fix the big
shape before adding small screws. The comparison sheet is the truth.

Blender traps to avoid:

- Call `bpy.context.view_layer.update()` before reading `matrix_world` after
  reparenting. Otherwise parts jump.
- Parent while preserving the world matrix. Do not leave stale parent inverses.
- Cycles exposure is easy to burn. Use AgX, exposure 0 and modest lights.
- A panel wrapped around a curved hull can extend beyond it. Clamp panel width
  to the hull at each Y.
- Hide the interior collection from exterior renders but include it in the GLB
  for X-ray mode.
- Test the real rendered images, not only the scene graph.

## 4. Export and validate

1. Save `blender/<slug>.blend`.
2. Export the object collection to `export/<slug>.glb` with only the object's
   meshes and rigs. Apply modifiers. Omit the studio floor, lights and cameras.
3. Re-import the GLB in a fresh headless Blender process and report:
   object count, mesh count, triangle count, bounds, materials and the presence
   of each rig empty.
4. Check the bounds against the official dimensions and record the difference.

Do not say "model ready" until the re-import script passes. A GLB that Blender
re-imports and a browser cannot open is not finished.

## 5. Final renders

Render at least:

- a 3/4 hero,
- front, rear, side, top and bottom views.

Use a white studio. A practical recipe is film-transparent renders with a
shadow catcher floor and compositing over white. The 3/4 may keep a soft
contact shadow. Technical views are cleaner with the floor hidden. When the
object has a mechanism, include an X-ray or exploded render.

Build a comparison sheet against the real reference photos. Look at it. State
the strongest and weakest visual matches in the QA report. Do not hide the weak
points.

## 6. Viewer

Use the bundled Three.js viewer pattern in `assets/viewer-template/` when the
object has moving parts, layers, or a useful X-ray/explode story. It is the same
pattern as the worked example: adapt the node names, controls and copy while
keeping the orbit, X-ray and explode logic. Use `pnpm` for any Node work, never
`npm` or `npx`. The viewer must be a single offline HTML with the GLB embedded.
Provide:

- orbit, six camera presets;
- X-ray or cutaway, with interior visible;
- exploded view and reassembly;
- controls for the real moving parts;
- a reset and a turntable;
- a visible note when the model is a reconstruction, not an official CAD.

Name nodes deliberately. The viewer code should be data-driven by those names.
Clone materials before making them transparent so a mesh does not accidentally
turn a whole shared material translucent. Use a real Chrome/Chromium test and
check the console for errors.

## 7. QA and delivery

Check and write to `qa/`:

- sources and dimensions, with provenance labels;
- GLB re-import report;
- viewer test report with screenshots of the key states;
- final visual review, including limitations.

The final message to the user is a **30-second card**:

- what was requested;
- what was produced;
- what to open or look at first;
- the strongest evidence (tests, dimensions, renders);
- what is not done, approximate, or unverified.

If the user asked for an unreleased object, repeat that it is speculative. If
the result is rejected on visual grounds, fix the silhouette and major parts
first, then rerun the comparison. Do not hide behind a long list of features.

## 8. Quality gate

- [ ] Real sources for every important dimension, or labelled as assumed.
- [ ] Build is reproducible from a script.
- [ ] Blender reopens cleanly and the GLB re-imports.
- [ ] Six renders exist and have been compared to references.
- [ ] Rigs and names are stable.
- [ ] Viewer opens offline and its controls have been tested.
- [ ] Licences of installed tools and reference material are respected.
- [ ] The delivery card says what is not finished.

## 9. Worked example

`examples/mavic-4-pro` is the reference implementation: a DJI Mavic 4 Pro built
from public specifications, the manual and FCC photographs. It includes the
Blender build, a rigged GLB, final renders, a browser viewer and a QA folder.
Use it as a pattern, not as a fixed list of parts. Every new object needs its
own research.
