# Third-party notices

`model-anything-3d` is MIT-licensed. The assets, tools and services it uses
keep their own licenses. This file lists them and where to read their terms.
Copies of the license texts shipped with this repository are in `licenses/`.

## Tools installed by the bootstrap

| Project | License | Where |
|---|---|---|
| Blender | GPL-2.0-or-later (source; official binary may include compatible later-GPL components) | https://www.blender.org/about/license/ |
| MCP for Blender (formerly blender-mcp), Siddharth Ahuja | GPL-3.0-or-later from 2.4.0. MIT up to 2.3.4. | https://github.com/ahujasid/mcp-for-blender |
| MCP for Blender terms and privacy policy | Terms of use | https://github.com/ahujasid/mcp-for-blender/blob/main/TERMS_AND_CONDITIONS.md |
| GPT-Researcher | Apache-2.0 | https://github.com/assafelovic/gpt-researcher |
| Local Deep Researcher | MIT | https://github.com/langchain-ai/local-deep-researcher |
| Open Deep Research | MIT | https://github.com/langchain-ai/open_deep_research |

Blender is not bundled. The bootstrapper downloads and installs the official
build. MCP for Blender is not bundled either. The bootstrapper installs the
upstream add-on and server so the user gets the original project and its
updates. MCP for Blender has optional telemetry. The skill's bridge sets
`DISABLE_TELEMETRY=true` when it launches Blender with the add-on. Read its terms
before use.

The three deep-research repositories are credited because they are the
reference stack for the research phase. GPT-Researcher is the engine installed
by the bootstrapper. The other two are referenced and credited, not silently
copied.

## Bundled in the example viewer

The Mavic viewer is one HTML file built with:

| Project | Version | License | Copyright |
|---|---|---|---|
| Three.js | 0.186.1 | MIT | Three.js authors |
| esbuild | 0.28.1 | MIT | Evan Wallace and contributors |

Playwright is used for tests and is not shipped in the viewer. It is
Apache-2.0.

Full texts copied into this repository:

- `licenses/three.js-MIT.txt`
- `licenses/esbuild-MIT.txt`
- `licenses/playwright-Apache-2.0.txt`
- `licenses/gpt-researcher-Apache-2.0.txt`
- `licenses/local-deep-researcher-MIT.txt`
- `licenses/open-deep-research-MIT.txt`
- `licenses/mcp-for-blender-GPL-3.0.txt`
- `licenses/mcp-for-blender-MIT.txt`
- `licenses/mcp-for-blender-TERMS.md`
- `licenses/CC-BY-4.0-reference-photo.txt` (attribution notice and license link)

## Third-party images and trademarks

The example was built from public documentation and photographs. One reference
photograph is included with attribution:

- "DJI Mavic 4 Pro Drone in Flight Napeague New York" by Hayden Soloviev,
  CC BY 4.0, via Wikimedia Commons.
  `examples/mavic-4-pro/sources/reference-photo-hayden.jpg`.
  See `licenses/CC-BY-4.0-reference-photo.txt`.

The other reference files are linked from the source list and are not
redistributed in this repository. Every product name, trademark, and design
right remains with its owner. The Mavic 4 Pro example is a fan reconstruction,
not an official DJI asset. See `CREDITS.md` and
`examples/mavic-4-pro/sources/SOURCES.md`.

If you use this repository to model a branded object, make sure your use of
the name, logos, trade dress and reference images is permitted in your
jurisdiction.
