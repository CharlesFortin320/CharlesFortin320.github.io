# Site architecture

Static site on GitHub Pages. Source lives in `src/`, the build writes the published pages at the repo root and the component library under `assets/cf/`.

Same idea as a base-module setup in Unreal (Lyra, Common UI): one set of base tokens and native components, and every page or variant is composed from them. A change is made once, in the base, and every page picks it up.

```
content/        the text and media paths of the site, as JSON, editable in Pages CMS (.pages.yml)
  projects/     one file per project page (order, texts, results, trailer, sections, header)
  home/         selected-work.json (Selected Work cards), d20-facts.json (the d20 lines)
  resume.json   resume page: key figures, jobs, skills, details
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
  data/         data the components read: hero-paths.json, d20-facts.js (generated from content/)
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
6. **Content is edited in one place: `content/`.** Project pages, Selected Work cards, d20 facts and the resume read their text from `content/*.json`, never from the code. `src/data/d20-facts.js` is generated from `content/home/d20-facts.json`. The hero paths (level geometry) stay in `data/hero-paths.json`.

## Editing content (Pages CMS)

The site is set up for [Pages CMS](https://app.pagescms.org): `.pages.yml` lists what can be edited (project pages, Selected Work, d20 facts, resume) and the media libraries (`assets/p`, `assets/img`, `assets/video`, `assets/cv`). Pages CMS commits straight to `main`; media paths are saved with a leading `/` (`/assets/p/...`), which the build strips.

After each push that touches `content/` or `src/`, the **Build site** GitHub Action (`.github/workflows/build.yml`) runs `src/build.py` and commits the rebuilt pages. Anyone editing by hand (Claude included) pulls `main` first, edits `content/*.json` for text, runs the build and commits sources and output together.

## Build

```
python3 src/build.py
```

The build is deterministic: asset URLs carry a hash of the file's content (`?v=…`), so a rebuild with no change leaves the repo untouched.

Legacy: the bodies of index, about and resume still come from the canvas mockups with inline styles. When they are converted, `legacy_palette()` in `build.py` maps the old orange onto palette C1 and turns every colour that matches a token into `var(--cf-…)`. Only those three pages go through it; they will move to token-based page components step by step.
