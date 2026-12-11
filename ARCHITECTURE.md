# Site architecture

Static site on GitHub Pages. Source lives in `src/`, the build writes the published pages at the repo root and the component library under `assets/cf/`.

Same idea as a base-module setup in Unreal (Lyra, Common UI): one set of base tokens and native components, and every page or variant is composed from them. A change is made once, in the base, and every page picks it up.

```
src/
  core/         tokens.css (colours, fonts, layers, motion), dc.js (template runtime)
                tokens.py: build-time reader of tokens.css (Python uses the same values)
  components/   one folder per reusable component: its .js and .css, nothing page specific
    flowmap/    CF.FlowMap: animated level-flow map (hero carousel, later case-study maps)
    d20/        d20 widget (roll for a fact) + d20-3d.js (3D die renderer, prototype)
    media/      CF.Media: project-page clips play only while on screen, never with reduced motion
    header-scene/  CF.HeaderScene: animated project headers. scenes.py builds the SVG at build time
                (one function per game, set with scene='…' in pages/projects.py); the SVG is never
                scaled and shares its x origin with the grid, so the art stays on the 32 px grid
  data/         content the components read: hero-paths.json, d20-facts.js
  pages/        page wiring (home.js) and page generators (projects.py)
  mockups/      page layouts exported from the design canvas
  build.py      builds every page, publishes src/{core,components,data,pages} to assets/cf/
```

## Rules

1. **Tokens first.** Components and page generators use `var(--cf-…)` from `core/tokens.css`, never a hard-coded colour, font or z-index. Python reads the same file through `core/tokens.py` (`var('accent')`, `TOKENS['accent']`). A colour that is not in the tokens yet gets a token first. Two exceptions: SVG presentation attributes in the header-scene art (var() does not work there; brand colours still come from `TOKENS`), and per-project hero gradients, which are data in `pages/projects.py`.
2. **Components are data-driven.** A component takes its content as data (rooms and paths, facts), so the same code serves several pages.
3. **One component, one folder.** Its JS exposes a single entry point on `window.CF` (for example `CF.FlowMap.mount(host, data)`), and its CSS only styles its own classes (`cf-flow__…`, `d20…`).
4. **Layers are named.** `--cf-z-back` < `--cf-z-content` < `--cf-z-front` < `--cf-z-panel` < `--cf-z-nav`. Art can go over text (`front`), never over a panel.
5. **Motion respects the visitor.** Every animated component handles `prefers-reduced-motion`, and nothing flashes on load.
6. **Data is edited in one place.** The d20 facts live only in `data/d20-facts.js`; the hero paths live only in `data/hero-paths.json`.

## Build

```
python3 src/build.py
```

The build is deterministic: asset URLs carry a hash of the file's content (`?v=…`), so a rebuild with no change leaves the repo untouched.

Legacy: the bodies of index, about and resume still come from the canvas mockups with inline styles. When they are converted, `legacy_palette()` in `build.py` maps the old orange onto palette C1 and turns every colour that matches a token into `var(--cf-…)`. Only those three pages go through it; they will move to token-based page components step by step.
