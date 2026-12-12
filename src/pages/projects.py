# Project pages: overview + design breakdown sections.
# media item: (kind, src, title, desc)  kind: v=video, i=image, w=image on white, y=youtube id
E = H.escape

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location('cf_scenes', HERE + 'components/header-scene/scenes.py')
SCENES = _ilu.module_from_spec(_spec); _spec.loader.exec_module(SCENES)

# Project pages are content: one JSON file per project in content/projects/, edited by hand
# or in Pages CMS (.pages.yml). The loader turns each file into the dict the page generator uses.
import json as _json, glob as _glob
CONTENT = OUT + 'content/'
_KIND = {'video': 'v', 'image': 'i', 'image-white': 'w', 'youtube': 'y'}

def _path(s):   # Pages CMS writes media as /assets/…; pages link relative to the site root
    return (s or '').strip().lstrip('/')

def _media(m):
    k = _KIND.get(m.get('type') or 'image', 'i')
    return (k, (m.get('youtube') or '').strip() if k == 'y' else _path(m.get('file')), m.get('title') or '', m.get('caption') or '')

def _project(d):
    h, t = d.get('header') or {}, d.get('trailer') or {}
    p = dict(slug=d['slug'], title=d.get('title') or '', meta=d.get('meta') or '', years=d.get('years') or '',
             role=d.get('role') or '', studio=d.get('studio') or '', platform=d.get('platform') or '', engine=d.get('engine') or '',
             hero=_path(h.get('image')) or None, scene=h.get('scene') or None, still=h.get('still') or 0,
             tagline=d.get('tagline') or '', intro=d.get('intro') or '', note=d.get('note') or '',
             stats=[(s.get('value') or '', s.get('label') or '') for s in d.get('stats') or []],
             bullets=[b for b in d.get('bullets') or [] if b],
             sections=[dict(label=s.get('label') or '', title=s.get('title') or '', text=s.get('text') or '',
                            media=[_media(m) for m in s.get('media') or []],
                            table=[(r.get('name') or '', str(r.get('laps') or ''), r.get('focus') or '') for r in s.get('table') or []])
                       for s in d.get('sections') or []])
    if h.get('gradient'): p['hero_bg'] = h['gradient']
    if t.get('type') in ('youtube', 'video'):
        p['trailer'] = ('y', t.get('youtube', '').strip(), t.get('title') or '') if t['type'] == 'youtube' else ('v', _path(t.get('file')), t.get('title') or '')
    return p

PROJECTS = [_project(d) for d in sorted((_json.load(open(f, encoding='utf-8')) for f in _glob.glob(CONTENT + 'projects/*.json')),
                                        key=lambda d: (d.get('order') or 999, d['slug'])) if not d.get('hidden')]


def media_html(m):
    kind, src, title, desc = m
    if kind == 'v':
        el = f'<video src="{src}" muted loop playsinline data-cf-autoplay preload="metadata" style="width:100%;display:block;aspect-ratio:16/9;object-fit:cover;background:var(--cf-black)"></video>'
    elif kind == 'y':
        el = f'<iframe src="https://www.youtube-nocookie.com/embed/{src}" title="{E(title)}" loading="lazy" allowfullscreen style="width:100%;aspect-ratio:16/9;border:0;display:block"></iframe>'
    elif kind == 'w':
        el = f'<img src="{src}" alt="{E(title)}" loading="lazy" style="width:100%;display:block;aspect-ratio:16/9;object-fit:contain;background:var(--cf-white)">'
    else:
        el = f'<img src="{src}" alt="{E(title)}" loading="lazy" style="width:100%;display:block;background:var(--cf-media-bg)">'
    d = f'<div style="color:var(--cf-text-3);font-size:14px;line-height:1.5;margin-top:4px">{E(desc)}</div>' if desc else ''
    return f'<figure style="margin:0;background:var(--cf-surface);border:1px solid var(--cf-border);border-radius:12px;overflow:hidden">{el}<figcaption style="padding:14px 16px"><div style="font-weight:800;font-size:16px">{E(title)}</div>{d}</figcaption></figure>'


def trailer_html(t):
    """Featured trailer: centred under the facts bar, no heading, no caption, no grid."""
    kind, src, title = t
    if kind == 'y':
        el = f'<iframe src="https://www.youtube-nocookie.com/embed/{src}" title="{E(title)}" loading="lazy" allowfullscreen style="width:100%;aspect-ratio:16/9;border:0;display:block"></iframe>'
    else:
        el = f'<video src="{src}" controls playsinline preload="metadata" style="width:100%;display:block;aspect-ratio:16/9;background:var(--cf-black)"></video>'
    return (f'<section class="cf-trailer" style="padding:64px 5vw 0;background:var(--cf-bg)">'
            f'<div style="max-width:1120px;margin:0 auto;border:1px solid var(--cf-border);border-radius:12px;overflow:hidden;background:var(--cf-black)">{el}</div>'
            f'</section>\n')


def section_html(k, sec):
    bg = var('surface-alt') if k % 2 == 0 else var('bg')
    media = sec['media']
    cols = 'minmax(420px,1fr)' if len(media) in (1, 2, 4) else 'minmax(320px,1fr)'
    grid = f'<div class="mgrid" style="display:grid;grid-template-columns:repeat(auto-fill,{cols});gap:20px;margin-top:28px">{"".join(media_html(m) for m in media)}</div>' if media else ''
    if len(media) == 1:
        grid = f'<div style="margin-top:28px;max-width:960px">{media_html(media[0])}</div>'
    table = ''
    if sec.get('table'):
        rows = ''.join(f'<tr><td style="padding:10px 14px;font-weight:700">{E(a)}</td><td style="padding:10px 14px;text-align:center;color:var(--cf-accent);font-weight:800">{E(b)}</td><td style="padding:10px 14px;color:var(--cf-text-2)">{E(c)}</td></tr>' for a, b, c in sec['table'])
        table = f'''<details style="margin-top:24px;background:var(--cf-surface);border:1px solid var(--cf-border);border-radius:12px;padding:6px 10px"><summary style="cursor:pointer;padding:10px 6px;font-weight:800">All featured races ({len(sec['table'])})</summary>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:15px"><thead><tr style="color:var(--cf-muted);font-size:12px;letter-spacing:2px;text-align:left"><th style="padding:10px 14px">RACE</th><th style="padding:10px 14px;text-align:center">LAPS</th><th style="padding:10px 14px">POINT OF INTEREST</th></tr></thead><tbody>{rows}</tbody></table></div></details>'''
    return f'''<section class="gridbg" style="padding:64px 5vw;background-color:{bg};border-top:1px solid var(--cf-grid)">
<div style="color:var(--cf-gold);font-size:14px;letter-spacing:3px;font-weight:700">◆ {sec['label']}</div>
<h2 style="font-size:36px;margin:6px 0 14px;font-weight:900">{E(sec['title'])}</h2>
<p style="font-size:18px;line-height:1.65;color:var(--cf-text-2);margin:0;max-width:820px">{E(sec['text'])}</p>
{grid}{table}
</section>'''


def project_page(i, p):
    prev_p = PROJECTS[i - 1]; next_p = PROJECTS[(i + 1) % len(PROJECTS)]
    hero_bg = (f"background:url({p['hero']}) center/cover" if p['hero'] and not p.get('scene') else
               "background:" + p.get('hero_bg', 'linear-gradient(135deg,#2a2f22,#4a5a3a 45%,#c9a35a)'))
    stats = ''.join(f'<div style="flex:1 1 180px;background:var(--cf-surface);border:1px solid var(--cf-border);border-radius:12px;padding:18px 20px"><div style="font-size:32px;font-weight:900;color:var(--cf-accent)">{E(n)}</div><div style="color:var(--cf-text-3);font-size:14px;margin-top:4px">{E(t)}</div></div>' for n, t in p['stats'])
    facts = ''.join(f'<div style="flex:1 1 160px"><div style="font-size:12px;letter-spacing:2px;color:var(--cf-muted);font-weight:700">{k}</div><div style="font-size:17px;font-weight:800;margin-top:6px">{E(v)}</div></div>' for k, v in (('ROLE', p['role']), ('STUDIO', p['studio']), ('YEARS', p['years']), ('PLATFORM', p['platform']), ('TOOLS', p['engine'])) if v)
    bullets = ''.join(f'<li style="margin-bottom:10px">{E(b)}</li>' for b in p['bullets'])
    bullets = f'<ul style="margin:0;padding-left:20px;font-size:17px;line-height:1.6;color:var(--cf-text)">{bullets}</ul>' if bullets else ''
    note = (f'<div style="margin-top:28px;background:var(--cf-surface-3);border-left:3px solid var(--cf-accent);padding:16px 18px;border-radius:6px;font-size:16px;color:var(--cf-text)">{E(p["note"])}</div>' if p['note'] else '')
    sections = ''.join(section_html(k, s) for k, s in enumerate(p['sections']))
    # facts and results are optional: a project under NDA shows only what is public
    facts_bar = (f'<section style="padding:28px 5vw;display:flex;flex-wrap:wrap;gap:20px;background:var(--cf-surface-alt);border-bottom:1px solid var(--cf-grid-strong)">{facts}</section>\n' if facts else '')
    results = (f'<div style="flex:1 1 300px;min-width:0;display:flex;flex-direction:column;gap:14px">\n'
               f'<div style="color:var(--cf-gold);font-size:14px;letter-spacing:3px;font-weight:700">◆ RESULTS</div>\n'
               f'<div style="display:flex;flex-wrap:wrap;gap:14px">{stats}</div>\n</div>\n' if stats else '')
    trailer = trailer_html(p['trailer']) if p.get('trailer') else ''
    # Results float over the header, right-anchored, like the d20 panel on the home page
    head_results = ''
    if stats:
        tiles = ''.join(f'<div style="flex:1 1 130px;background:var(--cf-surface);border:1px solid var(--cf-line);border-radius:14px;padding:18px 20px"><div style="font-size:32px;font-weight:900;color:var(--cf-accent);line-height:1">{E(n)}</div><div style="color:var(--cf-text-3);font-size:14px;margin-top:6px;line-height:1.35">{E(t)}</div></div>' for n, t in p['stats'])
        head_results = (f'<aside class="cf-panel" style="position:relative;z-index:var(--cf-z-panel);flex:0 1 {len(p["stats"]) * 210 + 20}px;margin-left:auto">'
                        f'<div style="color:var(--cf-gold);font-size:12px;letter-spacing:3px;font-weight:800">◆ RESULTS</div>'
                        f'<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:12px">{tiles}</div></aside>')
        results = ''
    if p.get('scene'):   # CF.HeaderScene: gradient > grid > back art > shade > over art > text
        back, over = SCENES.header_scene(p['scene'])
        header_open = (f'<header class="cf-hs" data-still="{p.get("still", 0)}" style="{hero_bg}">\n<div class="cf-hs__grid"></div>\n{back}\n'
                       f'<div class="cf-hs__shade"></div>\n{over}\n<div class="cf-hs__content" style="padding:0 5vw 64px;width:100%;box-sizing:border-box">')
        scene_css = cf_css(['components/header-scene/header-scene.css'])
        scene_js = cf_js(['components/header-scene/header-scene.js'])
    else:
        header_open = (f'<header style="position:relative;min-height:460px;display:flex;align-items:flex-end;{hero_bg}">\n'
                       '<div style="position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,var(--cf-bg) 13%,transparent) 0%,color-mix(in srgb,var(--cf-bg) 80%,transparent) 60%,var(--cf-bg) 100%)"></div>\n'
                       '<div style="position:relative;padding:0 5vw 44px;width:100%;box-sizing:border-box">')
        scene_css = scene_js = ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p['title'])} – Charles Fortin</title>
<meta name="description" content="{E(p['tagline'])}">
<meta property="og:title" content="{E(p['title'])} – Charles Fortin">
<meta property="og:description" content="{E(p['tagline'])}">
<meta property="og:image" content="https://charlesfortin320.github.io/{p['hero'] or 'assets/img/og.jpg'}">
<link rel="icon" href="assets/favicon.svg">
{HELMET}
{cf_css(['core/tokens.css'])}{scene_css}<style>{NAV_CSS}details summary::marker{{color:var(--cf-accent)}}@media (max-width:640px){{nav>div:last-child{{gap:16px!important;font-size:14px!important}}.mgrid{{grid-template-columns:1fr!important}}}}</style>
</head>
<body>
<div style="font-family:Inter,sans-serif;color:var(--cf-text);background:var(--cf-bg);min-height:100vh">
<nav style="display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:center;padding:20px 5vw;border-bottom:1px solid var(--cf-border)">
<a href="index.html" style="display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.5px;color:var(--cf-text);text-decoration:none"><div class="hex" style="width:34px;height:34px;background:var(--cf-accent);display:grid;place-items:center;color:var(--cf-bg);font-size:13px;font-weight:900">20</div>CHARLES FORTIN</a>
<div style="display:flex;flex-wrap:wrap;gap:28px;font-size:15px">
{nav('Projects')}</div>
</nav>
{header_open}
{'<div style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:32px 48px"><div style="flex:1 1 520px;min-width:0">' if head_results else ''}<a href="index.html#quests" style="font-size:14px;text-decoration:none;font-weight:700">← All projects</a>
<div style="color:var(--cf-gold);font-size:14px;letter-spacing:3px;font-weight:700;margin-top:20px">◆ {E(p['meta'])}</div>
<h1 style="font-size:clamp(46px,6vw,76px);line-height:1;margin:12px 0 14px;font-weight:900;letter-spacing:-2px">{E(p['title'])}</h1>
<p style="font-size:20px;color:var(--cf-text-2);max-width:760px;line-height:1.5;margin:0">{E(p['tagline'])}</p>
{('</div>' + head_results + '</div>') if head_results else ''}</div>
</header>
{facts_bar}{trailer}<section style="padding:64px 5vw;display:flex;flex-wrap:wrap;gap:48px">
<div style="flex:1.4 1 520px;min-width:0">
<h2 style="font-size:40px;margin:6px 0 18px;font-weight:900">My role</h2>
<p style="font-size:18px;line-height:1.65;color:var(--cf-text-2);margin:0 0 20px">{E(p['intro'])}</p>
{bullets}
{note}
</div>
{results}</section>
{sections}
<section style="padding:48px 5vw;display:flex;flex-wrap:wrap;gap:18px;justify-content:space-between;border-top:1px solid var(--cf-grid)">
<a href="{prev_p['slug']}.html" style="flex:1 1 320px;background:var(--cf-surface);border:1px solid var(--cf-border);border-radius:12px;padding:22px 24px;text-decoration:none;color:var(--cf-text)"><div style="font-size:12px;letter-spacing:2px;color:var(--cf-muted);font-weight:700">← PREVIOUS PROJECT</div><div style="font-size:20px;font-weight:800;margin-top:4px">{E(prev_p['title'])}</div></a>
<a href="{next_p['slug']}.html" style="flex:1 1 320px;background:var(--cf-surface);border:1px solid var(--cf-border);border-radius:12px;padding:22px 24px;text-decoration:none;color:var(--cf-text);text-align:right"><div style="font-size:12px;letter-spacing:2px;color:var(--cf-muted);font-weight:700">NEXT PROJECT →</div><div style="font-size:20px;font-weight:800;margin-top:4px">{E(next_p['title'])}</div></a>
</section>
<footer style="padding:40px 5vw;border-top:1px solid var(--cf-border);display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;color:var(--cf-dim);font-size:14px">
<span>Charles Fortin · Lead Level &amp; Quest Designer · Montréal</span>
<span><a href="mailto:charles.fortin320@gmail.com">Email</a> · <a href="https://www.linkedin.com/in/charles-fortin-762724114/">LinkedIn</a></span>
</footer>
</div>
{scene_js}{cf_js(['components/media/media.js']) if '<video' in sections else ''}</body>
</html>
'''

for i, p in enumerate(PROJECTS):
    open(OUT + p['slug'] + '.html', 'w').write(project_page(i, p))
print('projects built')
