import re, shutil, os, hashlib
import importlib.util as _ilu
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'

# design tokens, read from core/tokens.css (see core/tokens.py)
_spec = _ilu.spec_from_file_location('cf_tokens', HERE + 'core/tokens.py')
TOK = _ilu.module_from_spec(_spec); _spec.loader.exec_module(TOK)
var, TOKENS = TOK.var, TOK.TOKENS

# cache busting: the version is a hash of the file's content, so a rebuild
# with no change leaves every URL (and the git diff) untouched
def ver(f):
    return hashlib.md5(open(HERE + f, 'rb').read()).hexdigest()[:8]
cf_css = lambda files: ''.join(f'<link rel="stylesheet" href="assets/cf/{f}?v={ver(f)}">\n' for f in files)
cf_js = lambda files: ''.join(f'<script src="assets/cf/{f}?v={ver(f)}"></script>\n' for f in files)

# Legacy pages (index, about, resume) still come from the canvas mockups, which
# were drawn in the old orange palette. They are mapped here, at conversion time,
# onto palette C1; then every colour that matches a token becomes var(--cf-…).
# Nothing else is recoloured after the build: other pages use tokens directly.
LEGACY_PALETTE = [('font-size:26px;color:#f97316', 'font-size:26px;color:' + TOKENS['gold']),
                  ('#fb923c', TOKENS['accent-hi']), ('#7c2d12', TOKENS['accent-deep']),
                  ('#c2410c', TOKENS['accent-mid']), ('#2a2118', TOKENS['accent'] + '1f'),
                  ('#f97316', TOKENS['accent'])]

def legacy_palette(s):
    for a_, b_ in LEGACY_PALETTE:
        s = re.sub(re.escape(a_), b_, s, flags=re.I)
    return TOK.tokenize_styles(s)

NAV_CSS = ('html{scroll-behavior:smooth}'
           f'nav{{position:sticky;top:0;z-index:var(--cf-z-nav);background:color-mix(in srgb,{var("bg")} 88%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}}'
           '[id]{scroll-margin-top:84px}')
SRC = HERE + 'mockups/'          # page layouts exported from the design canvas
OUT = os.path.dirname(HERE.rstrip('/')) + '/'   # repo root = published site

BLOBS = {'b84fc1bab9186fa840484e9343982b84': 'assets/img/hwu.jpg',
         '7173061099b69bb4d7090d6f0d9613e4': 'assets/img/storm.jpg',
         '7b64705543c07f8c0f882723be7c6a5f': 'assets/img/pprw.jpg'}

def convert(src_file, out_name, title, desc, edits):
    s = open(SRC + src_file).read()
    for a, b in edits:
        assert s.count(a) >= 1, (src_file, a[:70])
        s = s.replace(a, b)
    for k, v in BLOBS.items():
        s = s.replace('/_blob/' + k, v)
    helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'</helmet>(.*?)</x-dc>', s, re.S).group(1)
    logic = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://charlesfortin320.github.io/assets/img/og.jpg">
<link rel="icon" href="assets/favicon.svg">
{helmet.strip()}
{cf_css(['core/tokens.css'])}<style>{NAV_CSS}img,video{{max-width:100%}}@media (max-width:640px){{nav>div:last-child{{gap:16px!important;font-size:14px!important}}}}</style>
</head>
<body>
<div id="app"></div>
<template id="dc">{body}</template>
<script type="text/x-dc" id="dc-logic">{logic}</script>
<script src="assets/cf/core/dc.js"></script>
<script>
// card preview clips: play on hover or keyboard focus, never with reduced motion.
// Delegated on document: dc.js renders before this script runs and re-renders on every
// state change, so listeners bound to the cards themselves would be missed or lost.
(() => {{
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const clip = (e) => {{ const c = e.target.closest && e.target.closest('.qcard'); return c && c.querySelector('video.qvid') ? c : null; }};
  const play = (c) => {{ if (!still.matches) c.querySelector('video.qvid').play().catch(() => {{}}); }};
  const stop = (c) => {{ const v = c.querySelector('video.qvid'); v.pause(); v.currentTime = 0; }};
  const leaving = (e, c) => !(e.relatedTarget && c.contains(e.relatedTarget));
  document.addEventListener('mouseover', e => {{ const c = clip(e); if (c && leaving(e, c)) play(c); }});
  document.addEventListener('mouseout', e => {{ const c = clip(e); if (c && leaving(e, c)) stop(c); }});
  document.addEventListener('focusin', e => {{ const c = clip(e); if (c) play(c); }});
  document.addEventListener('focusout', e => {{ const c = clip(e); if (c) stop(c); }});
}})();
</script>
</body>
</html>
'''
    open(OUT + out_name, 'w').write(legacy_palette(html))

NAV_SUB = [
    ('<a href="#" style="color:{c};text-decoration:none;font-weight:{w}">Projects</a>', 'index.html#quests'),
]

def fix_sub_nav(edits):
    # nav links on generated pages all point to "#": map by label
    m = {'Projects': 'index.html#quests', 'About': 'about.html', 'Resume': 'resume.html', 'Contact': 'resume.html#contact'}
    out = []
    for lab, url in m.items():
        for col, w in (('#f97316', '700'), ('#9aa3b2', '500')):
            out.append((f'<a href="#" style="color:{col};text-decoration:none;font-weight:{w}">{lab}</a>',
                        f'<a href="{url}" style="color:{col};text-decoration:none;font-weight:{w}">{lab}</a>'))
    return out

def safe(edits, s_file):
    s = open(SRC + s_file).read()
    return [(a, b) for a, b in edits if a in s]

LOGO_HOME = ('<div style="display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.5px">\n<div class="hex"',
             '<a href="index.html" style="display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.5px;color:#eef1f6;text-decoration:none">\n<div class="hex"')
LOGO_END = ('font-weight:900">20</div>CHARLES FORTIN</div>', 'font-weight:900">20</div>CHARLES FORTIN</a>')

home_edits = [
    LOGO_HOME, LOGO_END,
    ('<a href="#" style="color:#9aa3b2;text-decoration:none">About</a>', '<a href="about.html" style="color:#9aa3b2;text-decoration:none">About</a>\n<a href="resume.html" style="color:#9aa3b2;text-decoration:none">Resume</a>'),
    ('<a href="#contact" style="border:2px solid #ffffff38;color:#eef1f6;padding:14px 26px;font-weight:700;text-decoration:none;border-radius:6px">Download Resume</a>',
     '<a href="resume.html" style="border:2px solid #ffffff38;color:#eef1f6;padding:14px 26px;font-weight:700;text-decoration:none;border-radius:6px">Resume</a>'),
    ('.qcard:hover .loop{opacity:1}', '.qcard:hover .loop{opacity:1}\n.qvid{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .25s;pointer-events:none}.qcard:hover .qvid,.qcard:focus-visible .qvid{opacity:1}'),
    ('<div class="loop">▶ 4 S LOOP · MP4</div>', '<sc-if value="{{ q.hasVideo }}" hint-placeholder-val="{{ false }}"><video class="qvid" src="{{ q.video }}" muted loop playsinline preload="none" aria-hidden="true"></video></sc-if>'),
    # Lv601 card: no public assets yet
    ("{ cat:'aaa', kind:'map', meta:'ACTION-ADVENTURE', badge:'LV. 601', title:'The Spaceship Factory',",
     "{ cat:'aaa', kind:'seal', url:'the-spaceship-factory.html', seal:'CASE\\nSTUDY\\nSOON', meta:'ACTION-ADVENTURE · AA', badge:'LV. 601', title:'The Spaceship Factory',"),
    ("{ cat:'mobile', kind:'img', img:'img-hwu',", "{ cat:'mobile', kind:'img', img:'img-hwu', video:'assets/video/hwu_loop.mp4', url:'hot-wheels-unlimited.html',"),
    ('style="height:190px"', 'style="aspect-ratio:16/9"'),
    ('class="mv" style="height:190px;', 'class="mv" style="aspect-ratio:16/9;'),
    ('class="gridbg mv" style="height:190px;', 'class="gridbg mv" style="aspect-ratio:16/9;'),
    ('<article class="qcard" style="', '<a href="{{ q.url }}" class="qcard" style="text-decoration:none;color:inherit;'),
    ('</article>', '</a>'),
    ('<p style="color:#aab2bf;font-size:15px;line-height:1.5;margin:0">{{ q.text }}</p>', '<p style="color:#aab2bf;font-size:15px;line-height:1.5;margin:0">{{ q.text }}</p>\n<sc-if value="{{ q.hasPage }}" hint-placeholder-val="{{ true }}"><span style="color:#f97316;font-weight:800;font-size:14px;margin-top:4px">View project →</span></sc-if>'),
    ("{ cat:'aaa', kind:'trailer', bg:'linear-gradient(135deg,#141012", "{ cat:'aaa', kind:'img', img:'img-blight', url:'blight-survival.html', bg:'linear-gradient(135deg,#141012"),
    ("{ cat:'aaa', kind:'trailer', bg:'linear-gradient(135deg,#2a2f22", "{ cat:'aaa', kind:'img', img:'img-fable', url:'fable.html', bg:'linear-gradient(135deg,#2a2f22"),
    # Selected Work key art (16:9, 800x450). Hover clips: add video:'assets/video/<name>_loop.mp4' to a card
    ('.img-pprw{background:url(/_blob/7b64705543c07f8c0f882723be7c6a5f) center/cover}',
     '.img-pprw{background:url(/_blob/7b64705543c07f8c0f882723be7c6a5f) center/cover}\n.img-blight{background:url(assets/img/blight.jpg) center/cover}\n.img-fable{background:url(assets/img/fable.jpg) center/cover}'),
    ("{ cat:'mobile', kind:'img', img:'img-pprw',", "{ cat:'mobile', kind:'img', img:'img-pprw', video:'assets/video/pprw_loop.mp4', url:'paw-patrol-rescue-world.html',"),
    ("{ cat:'arcade', kind:'img', img:'img-storm',", "{ cat:'arcade', kind:'img', img:'img-storm', url:'storm.html',"),
    ("{ cat:'side', kind:'seal', seal:'TABLE\\nTOP',", "{ cat:'side', kind:'seal', url:'dnd-campaign.html', seal:'TABLE\\nTOP',"),

    ("isSeal: q.kind === 'seal',", "isSeal: q.kind === 'seal', hasVideo: !!q.video, hasPage: !!q.url, url: q.url || 'about.html',"),
    ('<a href="#quests" style="color:#eef1f6;text-decoration:none">Projects</a>\n<a href="#sheet" style="color:#9aa3b2;text-decoration:none">Skills</a>\n<a href="#party" style="color:#9aa3b2;text-decoration:none">Leadership</a>\n',
     '<a href="#quests" style="color:#f97316;text-decoration:none;font-weight:700">Projects</a>\n'),
    ('<a href="#contact" style="color:#9aa3b2;text-decoration:none">Contact</a>', '<a href="resume.html#contact" style="color:#9aa3b2;text-decoration:none">Contact</a>'),
]
_m = open(SRC + 'Main.dc.html').read()
_a = _m.index('<div style="flex:1 1 380px;min-width:0;background:#1b2130'); _b = _m.index('</header>')
home_edits.append((_m[_a:_b], '<div id="d20-slot" class="cf-panel" style="flex:1 1 420px;min-width:0"></div>\n'))
os.makedirs(OUT + 'assets/img', exist_ok=True)
os.makedirs(OUT + 'assets/video', exist_ok=True)
os.makedirs(OUT + 'assets/cv', exist_ok=True)

convert('Main.dc.html', 'index.html', 'Charles Fortin – Lead Level & Quest Designer',
        'Portfolio of Charles Fortin, Lead Level and Quest Designer in Montréal. AAA, mobile and VR arcade.', home_edits)

_ix = open(OUT + 'index.html').read()
_ix = _ix.replace('<header class="gridbg"', '<header class="gridbg cf-hero"', 1)
_ix = _ix.replace('</head>', cf_css(['components/d20/d20.css', 'components/flowmap/flowmap.css']) + '</head>', 1)
_ix = _ix.replace('<script src="assets/cf/core/dc.js"></script>', cf_js(['core/dc.js', 'data/d20-facts.js', 'components/d20/d20.js', 'components/flowmap/flowmap.js', 'pages/home.js']), 1)
open(OUT + 'index.html', 'w').write(_ix)
sub_common_about = safe(fix_sub_nav([]), 'About.dc.html') + [LOGO_HOME, LOGO_END]
sub_common_resume = safe(fix_sub_nav([]), 'Resume.dc.html') + [LOGO_HOME, LOGO_END]

about_edits = sub_common_about + [
    ('<div class="hex" style="flex:none;width:260px;height:290px;background:linear-gradient(135deg,#242b39,#1b2130);display:grid;place-items:center;color:#6b7487;font-weight:700;letter-spacing:2px;font-size:13px;text-align:center">[ PORTRAIT<br>OR AVATAR ]</div>',
     '<div class="hex" style="flex:none;width:260px;height:290px;background:linear-gradient(135deg,#f97316,#7c2d12);display:grid;place-items:center;color:#fff;font-weight:900;font-size:64px">CF</div>'),
    ("        { tag: '[ YOUR TAG ]', t: '[ Another side quest ]', d: '[ A hobby or project that says something about how you design. ]' }\n", ''),
    ("{ tag: 'TEACHING', t: 'Guest speaker', d: 'Level design talks at NAD-UQAC and Cégep de Bois-de-Boulogne.' },", "{ tag: 'TEACHING', t: 'Guest speaker', d: 'Level design talks at NAD-UQAC and Cégep de Bois-de-Boulogne.' }"),
    ("games: [{ name: 'Blight: Survival', store: 'Steam', url: '#' }]", "games: []"),
    ("games: [{ name: 'Hot Wheels Unlimited', store: 'App Store', url: '#' }, { name: 'PAW Patrol Rescue World', store: 'App Store', url: '#' }]", "games: []"),
    ("games: [{ name: 'Fable', store: 'Xbox', url: '#' }]", "games: []"),
    ("studios: [0, 1, 3, 4, 5].map(", "studios: [0, 1, 4, 5].map("),
]
convert('About.dc.html', 'about.html', 'About – Charles Fortin', 'Career path, education and side projects of Charles Fortin, Lead Level and Quest Designer.', about_edits)

resume_edits = sub_common_resume + [
    ('◆ 8 YEARS · 6 STUDIOS', '◆ 8 YEARS IN GAMES'),
    ('<a href="#" class="cut" style="background:#f97316;color:#12161f;padding:16px 34px;font-weight:800;text-decoration:none">{{ dl }}</a>',
     '<a href="{{ dlUrl }}" download class="cut" style="background:#f97316;color:#12161f;padding:16px 34px;font-weight:800;text-decoration:none">{{ dl }}</a>'),
    ("      dl: l === 'en'", "      dlUrl: l === 'en' ? 'assets/cv/CV_CharlesFortin_EN.pdf' : 'assets/cv/CV_CharlesFortin_FR.pdf',\n      dl: l === 'en'"),
]
convert('Resume.dc.html', 'resume.html', 'Resume – Charles Fortin', 'Resume of Charles Fortin, Lead Level and Quest Designer: experience, skills and contact.', resume_edits)

# assets
# publish the component library: src/{core,components,data,pages} -> assets/cf/
if os.path.isdir(OUT + 'assets/cf'): shutil.rmtree(OUT + 'assets/cf')
for d in ['core', 'components', 'data', 'pages']:
    shutil.copytree(HERE + d, OUT + 'assets/cf/' + d, ignore=shutil.ignore_patterns('*.py', '__pycache__'))
for f in ['d20.js', 'd20.css', 'd20_3d.js', 'dc.js']:   # old flat files, replaced by assets/cf/
    if os.path.exists(OUT + 'assets/' + f): os.remove(OUT + 'assets/' + f)
open(OUT + 'assets/favicon.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 112"><polygon points="50,2 96,29 96,83 50,110 4,83 4,29" fill="{TOKENS["accent"]}"/><text x="50" y="72" font-family="Arial" font-weight="900" font-size="40" text-anchor="middle" fill="{TOKENS["accent-ink"]}">20</text></svg>')
open(OUT + '.nojekyll', 'w').write('')
print('built')

# ---------------- project pages ----------------
import html as H
main_src = open(SRC + 'Main.dc.html').read()
HELMET = re.search(r'<helmet>(.*?)</helmet>', main_src, re.S).group(1).strip()
for k, v in BLOBS.items():
    HELMET = HELMET.replace('/_blob/' + k, v)
HELMET = legacy_palette(HELMET)   # shared base styles, still from the Main mockup

def nav(active):
    items = [('Projects', 'index.html#quests'), ('About', 'about.html'), ('Resume', 'resume.html'), ('Contact', 'resume.html#contact')]
    return ''.join(f'<a href="{u}" style="color:{var("accent") if l == active else var("muted")};text-decoration:none;font-weight:{"700" if l == active else "500"}">{l}</a>\n' for l, u in items)

exec(open(HERE + 'pages/projects.py').read())
