# Using model-anything-3d

This tutorial walks from a fresh clone to a delivered 3D model, then shows how to
inspect and improve it. The [README](../README.md) has the overview and
credits.

![Viewer with X-ray enabled](../examples/mavic-4-pro/viewer/capturas/visor-07-xray.png)

## 1. Install

You need Windows 10/11 or macOS/Linux, Git, internet access and permission to
install software.

### Windows

```powershell
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
powershell -ExecutionPolicy Bypass -File install.ps1
```

The installer copies the English skill to the skill folders it finds and runs
the dependency bootstrap. Add `-Spanish` to install both skills.

If PowerShell blocks the script, use the launch form shown above instead of
changing the machine-wide execution policy. The bootstrap installs Python, uv,
Blender, Node.js, pnpm, MCP for Blender and GPT-Researcher when they are missing.
Windows may ask for permission through UAC or App Installer.

### macOS and Linux

```bash
git clone https://github.com/instak1ll/model-anything-3d.git
cd model-anything-3d
chmod +x install.sh
./install.sh
```

Add `--spanish` to install both skills. The shell scripts are syntax-checked but
were not executed in this release. If a package manager is unavailable, install
the missing tool from its official site and rerun the bootstrap.

### Finish installation

Restart your agent app. The new skill should appear as `model-anything-3d`. On
DSH, for example, test it with:

> I want an iPhone 18.

If the app requires a manual step, copy `skill/model-anything-3d/` into its
skills folder and run `scripts/bootstrap.ps1` or `scripts/bootstrap.sh` from the
installed copy.

## 2. Verify the tools

From the skill folder (or its installed copy):

```powershell
python scripts\blender_bridge.py ping
```

Use `python3` on macOS/Linux. A working install prints a small JSON response.
The bridge starts Blender with the MCP add-on when no live instance is running.
The first start can take several seconds.

Do not start Blender with `blender -b` when you expect MCP to work. The socket
exists only in the live Blender GUI. If a stale Blender window is open on port
9876, close it and rerun the bridge.

The deep-research environment is at `~/.model-anything-3d/research/.venv`.
Check it with:

```powershell
& "$HOME\.model-anything-3d\research\.venv\Scripts\python.exe" -c "import gpt_researcher; print('ok')"
```

On macOS/Linux use the matching `.venv/bin/python`. API keys are optional for
the normal host-search workflow. To add them, copy
`~/.model-anything-3d/.env.example` to `~/.model-anything-3d/.env` and fill in the
provider you use.

## 3. Make your first request

Write the object the way you would say it to a person:

- "I want an iPhone 18."
- "Build a 3D model of my coffee machine from these photos."
- "Recreate this game controller in 3D, outside and inside."
- "Model a 1967 Ford Mustang interior, dashboard only."

The skill asks one short question only if the answer changes the deliverable:
which variant, whether you want the inside, or whether a concept is acceptable.
If you ask for an unreleased object, the research phase may find only leaks and
patents. The skill must label the result speculative and must not invent official
numbers.

For an unreleased object, useful answers are:

- "Concept level is fine. Use the latest credible leaks and mark anything
  uncertain."
- "Use the latest released generation instead."
- "Here are five reference photos I trust."

## 4. What the skill will do

1. Create `projects/<slug>/` under the workspace.
2. Research official specifications, the manual, product photos, regulatory
   filings and teardowns. Save the links and notes in `sources/SOURCES.md`.
3. Label every dimension as official, derived from a photo, or assumed.
4. Build the object in Blender through MCP. One `build.py` clears the scene and
   rebuilds it.
5. Save `blender/<slug>.blend`, export `export/<slug>.glb`, then re-import the
   GLB in a clean Blender process.
6. Render the 3/4 and five technical views.
7. Add an offline Three.js viewer when the object has moving parts or an
   interesting X-ray or teardown view.
8. Write `qa/`, then return a 30-second delivery card.

A typical card looks like this:

> **Requested:** iPhone 18 concept, exterior, latest leaks.
> **Produced:** `projects/iphone-18/` with a speculative `.blend`, `.glb`, six
> renders, a viewer and a source list.
> **Open first:** `renders/final_3q_white.png` and `viewer/iphone-18.html`.
> **Evidence:** GLB re-import passed. 18 sources. Camera module dimensions marked
> assumed.
> **Not done:** no official CAD. The camera layout is extrapolated. The side
> buttons are simplified.

## 5. Inspect the result

Use the file list from the delivery card. Usually:

- `renders/final_3q_white.png`: show this first.
- `blender/<slug>.blend`: open in Blender to edit.
- `export/<slug>.glb`: import into other tools.
- `viewer/<slug>.html`: open in Chrome or Chromium. It is offline and contains
  the GLB.
- `qa/`: validation evidence and known limitations.
- `sources/SOURCES.md`: where every fact came from.

The Mavic example is the reference implementation:

- [Example README](../examples/mavic-4-pro/README.md)
- [Offline viewer](../examples/mavic-4-pro/viewer/mavic4-visor.html)
- [QA](../examples/mavic-4-pro/qa/README.md)

## 6. Iterate on the model

The fastest feedback loop is visual:

1. Compare the 3/4 render with a real photo.
2. Fix the silhouette and large volumes first.
3. Then fix a characteristic part such as a camera island, hinge or grille.
4. Add surface details and only then interior detail.

Useful follow-up prompts:

- "The camera island is too large. Reduce it and rebuild the renders."
- "The arms sit too low. Compare again with the reference and retry."
- "Make the body graphite, not pure black, and add softer highlights."
- "The viewer is enough for now. Do not add more interior parts."

Ask the skill to rerun the GLB validation after any geometry change. A saved
`.blend` alone is not a finished delivery.

## 7. Deep research details

The skill uses your host's web-search tools by default. It can also run the
installed GPT-Researcher:

```powershell
python scripts\deep_research.py "DJI Mavic 4 Pro specifications" --out sources\DEEP-RESEARCH.md
```

The wrapper re-executes itself with the managed research environment. Without
provider keys it prints a clear message and stops, so it cannot silently fail.
For API-driven research, populate `~/.model-anything-3d/.env`.

The three deep-research projects credited by this release are
[gpt-researcher](https://github.com/assafelovic/gpt-researcher),
[local-deep-researcher](https://github.com/langchain-ai/local-deep-researcher)
and [open_deep_research](https://github.com/langchain-ai/open_deep_research).
Only GPT-Researcher is installed by this bootstrap. The other two are credited
reference implementations. Blender and
[MCP for Blender](https://github.com/ahujasid/mcp-for-blender) are also
third-party tools installed from upstream.

## 8. Troubleshooting

### The skill does not appear after installation

- Restart the agent app.
- Check that the folder contains `SKILL.md` and that the folder name matches the
  skill name.
- Some harnesses keep skills in a different folder. Copy
  `skill/model-anything-3d/` into that folder manually.

### The bridge cannot reach Blender

- Run `python scripts\blender_bridge.py ping` and read the error.
- Run `python scripts\blender_bridge.py start` to launch Blender.
- In Blender, open Preferences, Add-ons and check that "MCP for Blender" is
  enabled. Toggle it off and on if the upstream installer asks for a restart.
- Start the MCP server from the add-on panel if it is not already running.
- Make sure port 9876 is free. The add-on uses it.
- Never use `blender -b` for MCP.

### MCP for Blender fails to install

- Run the bootstrap again. It is safe to rerun and reports already-installed
  pieces.
- Check the output for a permission problem or a missing Blender path.
- On Windows, `winget` comes from App Installer. If winget is missing, install
  it from the Microsoft Store, or install Blender and uv manually and rerun the
  bootstrap.

### The viewer does not load or WebGL fails

- Open the HTML in a current Chrome or Chromium.
- Check that the GLB was built into the HTML. `pnpm run build` should report the
  GLB path and the HTML size.
- Run `pnpm test` and read `capturas/visor-test.json`.
- If Chrome is missing, run `pnpm dlx playwright install chromium` and retry.

### "I want an iPhone 18" returns a speculative model

That is expected for an unreleased object. The report should state which values
are official and which are inferred. If you want the latest released model, ask
for that instead. If the result is too uncertain, give the skill photos or an
official reference.

### macOS or Linux bootstrap stops

- Make sure Git, Homebrew (macOS) or your system package manager (Linux) is
  available.
- Some distributions ship an old Blender. Install the current official Blender
  build and rerun the bootstrap. The bridge uses `BLENDER_EXE` if you set it.
- Open a new terminal after uv, Node or pnpm is installed so PATH is refreshed.

## 9. Quality checklist

Before accepting a delivery, the final card should answer:

- Which values are official, derived and assumed?
- Did the GLB re-import pass?
- Do the six renders exist?
- Does the viewer open offline, and were its controls tested?
- What is simplified, missing or unverified?

For the visual quality bar used by the Mavic example, see
[its QA](../examples/mavic-4-pro/qa/README.md). The Mavic is a fan
reconstruction, not official CAD. The same rule applies to every new object: a
faithful, honest approximation, never an invented scan.

## 10. Removing the skill

Delete the installed `model-anything-3d` skill folder from your agent's skills
directory. If you want to remove the managed environment, delete
`~/.model-anything-3d`. Blender, Node and Python remain installed as normal
system software. The generated project files are yours.

## 11. Licences and credits

The repository's code and docs are MIT. Our original models, renders and media
are CC BY 4.0. Third-party tools remain under their own licences. The included
reference photograph is CC BY 4.0 and attributed. See
[CREDITS.md](../CREDITS.md) and
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
