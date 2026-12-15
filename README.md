# model-anything-3d

**Turn a plain-language request into a real-reference 3D package.**

![3D teardown demo](media/mavic4-demo.gif)

**Live showcase (HTML viewer):** [mavic4-visor.html](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html)

[Watch the 12.4 s demo with the reference photograph](media/mavic4-demo.mp4) ·
[Mavic 4 Pro example](examples/mavic-4-pro/README.md) ·
[Tutorial](docs/tutorial.md) ·
[Español](README.es.md)

Ask your agent for an object. For example:

> I want an iPhone 18.

The skill installs the tools if needed, researches the object, builds it in
Blender through MCP, validates the GLB, renders a final set, makes an offline
Three.js viewer when the object has a useful X-ray or teardown story, and gives
you a short honest delivery card. You get a real `.blend` and `.glb`, not a
picture or a text mesh.

The worked example is a DJI Mavic 4 Pro, reconstructed from public photographs,
the manual and FCC filings. It has a triple-camera gimbal, movable propeller
rigs, X-ray, exploded view and measured dimensions.

## The request behind this repository

I asked the skill for a 3D model of the DJI Mavic 4 Pro. This skill gave me the
complete original delivery:

- `mavic4-visor.html`: the offline 3D viewer, live
  [here](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html)
- `mavic4-simulador.html`: the second copy in the original simulator project,
  archived in
  [original/mavic4-simulador.html](examples/mavic-4-pro/original/mavic4-simulador.html)
- `mavic4-pro.blend`: the Blender model
- `mavic4-pro.glb`: the GLB export
- `final-six-views.jpg`: the six-view sheet
- `LEEME.md`: the full original summary, archived in
  [original/LEEME.md](examples/mavic-4-pro/original/LEEME.md)
- `FUENTES.md`: the original sources, archived in
  [original/FUENTES.md](examples/mavic-4-pro/original/FUENTES.md)

These are the files the skill produced for that request. The original Spanish
copies are in the [original delivery folder](examples/mavic-4-pro/original/README.md).
The documentation, viewer and skill in this repository are the updated English
version, with the Spanish mirror next to them.

## Reference photo → 3D reconstruction

![Reference photograph beside the 3D reconstruction](media/reference-vs-model.jpg)

Reference photograph: "DJI Mavic 4 Pro Drone in Flight Napeague New York" by
Hayden Soloviev, CC BY 4.0, via
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:DJI_Mavic_4_Pro_Drone_in_Flight_Napeague_New_York.jpg).
The 3D model is our own reconstruction. No affiliation with DJI is claimed.

## What you get

- **Research:** an object-specific source list with official dimensions,
  derived measurements and assumed values labelled separately.
- **Blender project:** a reproducible build script and a saved `.blend`.
- **GLB export:** validated by re-import, with rigs, materials and bounds
  reported.
- **Final renders:** 3/4, front, rear, side, top and bottom.
- **Comparison:** the renders checked against real references. A comparison
  sheet is built when licensed reference images are supplied.
- **Viewer:** optional, single offline HTML with X-ray, explode, camera presets
  and controls for the moving parts.
- **QA and delivery card:** what was requested, what exists, the evidence, and
  what is approximate or unverified.
- **Safety for unreleased objects:** a future product such as "iPhone 18" is
  labelled speculative. No official specification is invented.

## Quick start

### Requirements

- Windows 10/11, or macOS/Linux.
- Internet access, Git, and permission to install software.
- A Chrome or Chromium binary is needed only for browser tests of the viewer.
  If it is missing, install Playwright's build with
  `pnpm dlx playwright install chromium`.

The installer handles Python, uv, Blender, Node.js, pnpm, MCP for Blender and
GPT-Researcher. Blender and MCP for Blender are downloaded from their official
upstream sources, not bundled in this repository.

### Windows

```powershell
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
powershell -ExecutionPolicy Bypass -File install.ps1
```

Add `-Spanish` to install the Spanish skill as well. The installer copies the
skill to every skill folder it detects (`.dsh`, `.claude`, `.codex`, `.opencode`,
`.config\opencode`) and then runs `scripts\bootstrap.ps1`.

### macOS and Linux

```bash
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
chmod +x install.sh
./install.sh
```

Add `--spanish` to also install the Spanish skill. The installer detects the
same common agent skill folders and calls `scripts/bootstrap.sh`.

### Then

1. Restart your agent app so it discovers the new skill.
2. Ask **"I want an iPhone 18."** or any other object.
3. If the object is ambiguous, answer one short clarifying question.
4. Look first at the generated `renders/final_*` files and the viewer. The `.blend`
   and `.glb` are the source of truth.

The skill name is `model-anything-3d`. It also triggers on requests such as
"make a 3D model of this coffee machine" or "recreate this machine in 3D".

### Manual install

Copy `skill/model-anything-3d/` into your agent's skill folder. Then run the
bootstrap from the installed folder:

- Windows: `powershell -ExecutionPolicy Bypass -File scripts\bootstrap.ps1`
- macOS/Linux: `bash scripts/bootstrap.sh`

To use the skill in another harness, point that harness at the generated
`SKILL.md` and run the bridge with the Python interpreter the harness provides.

## How a request is handled

1. **Understand the object.** The skill asks for the variant and scope if it
   matters. "iPhone 18" could be a base model, a Pro, a concept or a leak.
2. **Research.** It searches official specifications, the manual, product
   photography, regulatory filings, teardowns and, for future objects, patents
   and credible leaks. It saves a source list and labels every dimension.
3. **Model in Blender.** Through MCP it builds the silhouette, major parts,
   details, materials, interior parts and rigs.
4. **Export and validate.** It saves the `.blend`, exports a `.glb`, re-imports
   it in a clean Blender process and checks bounds and required nodes.
5. **Render.** It produces the six final views on a white studio background.
6. **Viewer.** If useful, it packages a single HTML viewer with the GLB embedded.
7. **QA.** It writes the evidence, compares the result to the photos and states
   the weak points.
8. **Deliver.** The agent sends a 30-second card with what to inspect and what is
   not done.

The skill never claims a source that is not in the research notes and never
presents an assumed dimension as official.

### Unreleased or future objects

A request for "iPhone 18" may have no official specifications. The skill uses
patents, leaks, regulatory sightings and credible reporting, labels the result
as a speculative concept, and states which parts are official and which are
extrapolated. If the available material is too thin, it asks for a reference
photo or offers the latest released generation. It does not invent camera
numbers or dimensions.

## Deep research

GPT-Researcher is installed into a managed Python 3.12 environment at
`~/.model-anything-3d/research/.venv`. The skill uses the host's web-search
tools by default. A standalone research report can be produced with:

```powershell
python scripts\deep_research.py "DJI Mavic 4 Pro specifications" --out sources\DEEP-RESEARCH.md
```

Provider keys are optional for the host-based workflow. To use GPT-Researcher
with an API provider, copy `~/.model-anything-3d/.env.example` to
`~/.model-anything-3d/.env` and fill in the keys. Never commit that file.

The research phase credits the three deep-research projects selected for this
release:

- [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) —
  Apache-2.0. Installed as the research engine.
- [langchain-ai/local-deep-researcher](https://github.com/langchain-ai/local-deep-researcher)
  — MIT. Credited reference implementation.
- [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research)
  — MIT. Credited reference implementation.

Blender and [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) are
also installed from upstream and credited. Full notices are in
[CREDITS.md](CREDITS.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and
[`licenses/`](licenses/).

## Worked example: DJI Mavic 4 Pro

![Mavic 4 Pro render](examples/mavic-4-pro/renders/final_3q_white.png)

- 209 meshes, 73,580 triangles, 25 materials and 5 explode groups.
- Body without propellers: 392.0 x 329.5 x 135.4 mm, compared with DJI's
  390.5 x 328.7 x 135.2 mm. The differences are 1.5, 0.8 and 0.2 mm.
- Browser test: 217 nodes, 53 interior parts, 92 fade targets, zero page
  errors. Tested with Chrome on an NVIDIA RTX 5060 Ti.
- The viewer runs offline from `file://` and has no server component.

Links: [example README](examples/mavic-4-pro/README.md) ·
[offline viewer](examples/mavic-4-pro/viewer/mavic4-visor.html) ·
[live English viewer](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/mavic4-visor.html) ·
[Spanish viewer](examples/mavic-4-pro/viewer/es/mavic4-visor.html) ·
[live Spanish viewer](https://instak1ll.github.io/model-anything-3d/examples/mavic-4-pro/viewer/es/mavic4-visor.html) ·
[QA](examples/mavic-4-pro/qa/README.md) ·
[source list](examples/mavic-4-pro/sources/SOURCES.md) ·
[Blender file](examples/mavic-4-pro/blender/mavic4-pro.blend) ·
[GLB](examples/mavic-4-pro/export/mavic4-pro.glb).

## Tested, and not tested

Tested in this build:

- Windows installer and dependency bootstrap under Windows PowerShell 5.1,
  including a full `-Spanish` install. The dependency bootstrap also ran under
  PowerShell 7.
- Blender 5.2.3 LTS, MCP for Blender add-on and socket bridge auto-start.
- Python 3.14.2, Node.js 24.13.0, pnpm 10.33.0, uv 0.12.24.
- GPT-Researcher installation and import.
- English and Spanish skills installed and listed by the DSH skill catalog.
- GLB re-import with `VALIDATION_OK`.
- English and Spanish viewers built and tested with zero page errors.
- Viewer screenshots, the 12.4 s demo, and its Spanish version.
- GitHub Pages site built, with the English viewer as the site root and the
  Spanish viewer underneath.

Not tested or not done:

- The macOS/Linux shell scripts are syntax-checked with Git Bash but were not
  executed in this build. Expect to install a missing system package manually on
  some distributions.
- The full end-to-end generation was exercised on the Mavic 4 Pro. A second
  object such as an iPhone 18 has not been generated in this release. The
  skill's rules for unreleased objects are written and enforced in its prompt.
- Blender arm folding, photogrammetry, scanned textures and a repair-grade
  interior are not included.
- The viewer was not tested in Safari, on a physical phone or without a GPU.
- The demo has no voiceover. It has a silent audio track.

If something fails, the [tutorial](docs/tutorial.md) has the exact checks and
recovery steps.

## Install details

The bootstrap writes:

- `~/.model-anything-3d/config.json`
- `~/.model-anything-3d/.env.example`
- `~/.model-anything-3d/research/.venv/` (GPT-Researcher)

It installs Blender and MCP for Blender through their official distribution
paths. The bridge sets `DISABLE_TELEMETRY=true` when it starts Blender with the
add-on. The viewer itself makes no network requests.

The top-level installer copies only the skill. It does not modify your existing
skills. If a folder named `model-anything-3d` already exists, it replaces that
folder. The Spanish skill is copied only when you pass the Spanish switch.

## Repository layout

```
skill/model-anything-3d/          English skill, scripts, viewer template
skill/es/modelar-cualquier-cosa-3d/   Spanish skill
examples/mavic-4-pro/             worked example, renders, viewer, QA
media/                            demo video, GIF, comparison
docs/                             tutorial (English and Spanish)
licenses/                         third-party license texts
install.ps1, install.sh           top-level installers
index.html, .nojekyll             GitHub Pages showcase
README.es.md                      Spanish README
```

## License

Our code and documentation are under the [MIT License](LICENSE). Our original
3D models, renders and media are under [CC BY 4.0](LICENSE-MEDIA.md), with the
credits listed in [CREDITS.md](CREDITS.md). The included reference photograph is
also CC BY 4.0 and is attributed. Blender, MCP for Blender and the deep-research
projects are third-party tools with their own licences and are not relicensed by
this repository. No trademark rights are granted. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Spanish

Everything a Spanish speaker needs is separate from the English defaults:

- [README.es.md](README.es.md)
- [docs/es/tutorial.md](docs/es/tutorial.md)
- [skill/es/modelar-cualquier-cosa-3d/SKILL.md](skill/es/modelar-cualquier-cosa-3d/SKILL.md)
- [Spanish Mavic example](examples/mavic-4-pro/README.es.md)
- [Spanish demo video](media/mavic4-demo.es.mp4)
- [Spanish Mavic viewer](examples/mavic-4-pro/viewer/es/mavic4-visor.html)

## Credits

The three deep-research projects above, Blender, MCP for Blender, the Three.js,
esbuild and Playwright teams, and the photographers and public filings that made
the Mavic research possible. See [CREDITS.md](CREDITS.md).

Built by [instak1ll](https://github.com/instak1ll). Feedback and corrections are
welcome.
