# Project pages: overview + design breakdown sections.
# media item: (kind, src, title, desc)  kind: v=video, i=image, w=image on white, y=youtube id
E = H.escape

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location('cf_scenes', HERE + 'components/header-scene/scenes.py')
SCENES = _ilu.module_from_spec(_spec); _spec.loader.exec_module(SCENES)

PROJECTS = [
  dict(slug='blight-survival', title='Blight: Survival', meta='AAA · BEHAVIOUR INTERACTIVE', years='2026 – now', role='Senior Level Designer',
       studio='Behaviour Interactive', platform='PC', engine='Unreal Engine 5', hero=None, hero_bg='linear-gradient(135deg,#141012,#3a1c19 45%,#8f3424)', scene='blight', still=2.5,
       tagline='A co-op medieval action-horror game: knights, a plague and a lot of very angry dead.',
       intro='More info coming soon.',
       stats=[('#5', 'most wishlisted game on Steam'), ('1.5M+', 'Steam wishlists')],
       bullets=[],
       note='',
       # trailer: only a real trailer goes here (centred under the facts bar, no heading
       # or caption); gameplay clips and GIFs stay in the sections, case by case
       trailer=('y', 'MFwlyEzBR5s', 'Blight: Survival trailer'),
       sections=[]),

  dict(slug='fable', title='Fable', meta='AAA · EIDOS-MONTRÉAL × PLAYGROUND GAMES', years='2023 – 2024', role='Level Designer',
       studio='Eidos-Montréal', platform='Console · PC', engine='Proprietary engine', hero=None, scene='fable-pushpull', still=4.7,
       tagline='Open-world level design for the hub city of a flagship AAA RPG.',
       intro='More info coming soon.',
       stats=[('#4', 'most wishlisted game on Steam'), ('5', 'designers coached')],
       bullets=[],
       note='',
       trailer=('y', 'FuJjIgntefE', 'Fable trailer'),
       sections=[]),

  dict(slug='the-spaceship-factory', title='The Spaceship Factory', meta='ACTION-ADVENTURE · AA', years='', role='', studio='', platform='', engine='',
       hero=None, hero_bg='linear-gradient(135deg,#07090f,#141a33 50%,#2b3a6b)', scene='ship-stealth', still=6.0,
       tagline='A 90-minute action-adventure dungeon: shifting rooms, platforming and puzzles.',
       intro='A 90-minute dungeon built from shifting rooms, platforming and puzzles, taken from a molecular map all the way to a playable greybox.',
       stats=[],
       bullets=['Dungeon flow planned as a molecular map before any blockout.',
                'Shifting rooms, platforming and puzzles paced over a 90-minute run.',
                'Taken all the way to a playable greybox.'],
       note='The full case study, with maps and greybox footage, is coming soon.',
       sections=[]),

  dict(slug='hot-wheels-unlimited', title='Hot Wheels Unlimited', meta='MOBILE · BUDGE STUDIOS', years='2020 – 2022', role='Game / Level Designer',
       studio='Budge Studios', platform='iOS · Android', engine='Unity', hero='assets/img/hwu.jpg', scene='hotwheels', still=5.6, hero_bg='linear-gradient(135deg,#0b1830,#123d6e 50%,#1f73c4)',
       tagline='Build your own race tracks, drive on them, solve puzzles and win races to unlock new cars and track pieces.',
       intro='Hot Wheels Unlimited lets kids build and race tracks made of pieces inspired by the real toys. I designed puzzles, race tracks, toy-based track pieces and the hint system.',
       stats=[('80+', 'race tracks'), ('250+', 'puzzles'), ('4.4★', 'App Store, 157K ratings')],
       bullets=['Designed race tracks and puzzles on a rational difficulty curve.',
                'Designed toy-based track pieces, each built around one mechanic.',
                'Designed the hint system that helps kids get unstuck.'],
       note='',
       trailer=('y', 'jPHa4kOQIvQ', 'Hot Wheels Unlimited trailer'),
       sections=[
         dict(label='GAME DESIGN', title='The hint button',
              text='Puzzles are incomplete race tracks, and some have more than one solution. Instead of showing a fixed answer, the hint button looks at what the player has already built and points to the best solution from there. It recharges over time, so it helps without replacing the puzzle.',
              media=[('v', 'assets/p/hwu/HelpButton.mp4', 'Hint button', 'Reads the player’s attempt, then suggests the next piece.')]),
         dict(label='LEVEL DESIGN', title='Puzzle design',
              text='With so many track pieces and mechanics, difficulty could not be judged by feel alone. I defined a list of parameters that control how hard a puzzle is, then used it to place each puzzle on the curve, from easy to hard.',
              media=[]),
         dict(label='LEVEL DESIGN', title='Race design',
              text='Race tracks sit in packed environments on purpose: clutter close to the track makes the player feel the speed. Each race is built around one point of interest the player has to master.',
              media=[('i', 'assets/p/hwu/MEGA_LOOP_AVENUE.jpg', 'Mega Loop Avenue', '3 laps. Master the zigzag boost on the loop.'),
                     ('i', 'assets/p/hwu/MEGA_GORILLA_BOULEVARD.jpg', 'Mega Gorilla Boulevard', '3 laps. Avoid being smashed by the gorilla.'),
                     ('i', 'assets/p/hwu/EXTREME_POWER_CIRCUIT.jpg', 'Extreme Power Circuit', '7 laps. A short, chaotic race.')],
              table=[('Extreme Power Circuit', '7', 'Short, chaotic race'),
                     ('Booming Series Adventure', '3', 'Lots of boost; passing under the bridge arches'),
                     ('Premium Gas Domain', '3', 'Short turn that needs anticipation; avoid the fluid from special pieces'),
                     ('Heroic Chicane Face-Off', '3', 'Mastering the slalom piece'),
                     ('Wacky Gas Trouble', '3', 'Short curves that need anticipation; avoid the liquid from special pieces'),
                     ('Slippery Gas Trouble', '2', 'Mastering a winding road'),
                     ('Wacky Wave Speedway', '1', 'Navigating giant track pieces'),
                     ('Mega Loop Avenue', '3', 'Mastering the zigzag boost on the loop'),
                     ('Slippery Pedal Boulevard', '5', 'Avoiding obstacles'),
                     ('Dire Blaze Cataclysm', '2', 'Racing inside the volcano; mastering different curve types'),
                     ('Mega Gorilla Boulevard', '3', 'Avoid being smashed by the gorilla'),
                     ('Mega Fire Festival', '3', 'Avoiding obstacles')]),
         dict(label='GAME DESIGN', title='Track pieces',
              text='Every track piece is based on a real toy, and each one either serves a specific mechanic or adds visual flair.',
              media=[('v', 'assets/p/hwu/Loop.mp4', 'Loop', 'The series’ most iconic shape. Offset zipper boosts must be chained in a zigzag.'),
                     ('v', 'assets/p/hwu/TurnKicker.mp4', 'Turn Kicker', 'Boosts at both ends and a tilted track: take the U-turn sharp to keep your speed.'),
                     ('v', 'assets/p/hwu/GorillaSmash.mp4', 'Gorilla Smash', 'Drive between the gorilla’s legs. Get slammed and you are stunned; stay on the track when it lifts and you fly.'),
                     ('v', 'assets/p/hwu/FuelStop.mp4', 'Fuel Stop', 'Spills gas to dodge. Driving through it makes you skid and slow down.')]),
       ]),

  dict(slug='paw-patrol-rescue-world', title='PAW Patrol Rescue World', meta='MOBILE · BUDGE STUDIOS', years='2020 – 2022', role='Game / Level Designer',
       studio='Budge Studios', platform='iOS · Android', engine='Unity · Maya', hero='assets/img/pprw.jpg', scene='paw-notes', still=5.4, hero_bg='linear-gradient(135deg,#17122e,#33205e 50%,#6a3aa0)',
       tagline='An open-world sandbox where players become the PAW Patrol pups and help Adventure Bay through good deeds.',
       intro='PAW Patrol Rescue World is a sandbox of small activities for four-year-olds. I designed open-world activities and built parts of Adventure Bay, from 2D sketch to 3D blockout. It was a team effort: every activity was refined with other designers and specialists.',
       stats=[('20+', 'open-world activities'), ('3+', 'mini-games'), ('4.3★', 'App Store, 577K ratings')],
       bullets=['Designed open-world activities and mini-games for preschool players.',
                'Sketched Adventure Bay zones in 2D, then blocked them out in 3D in Maya.'],
       note='',
       trailer=('y', 'uURDqigP6u8', 'PAW Patrol Rescue World trailer'),
       sections=[
         dict(label='GAME DESIGN', title='Open-world activities',
              text='Small, readable activities built for four-year-olds.',
              media=[('v', 'assets/p/pprw/TugOfWar.mp4', 'Tug of War', ''),
                     ('v', 'assets/p/pprw/SandBlast.mp4', 'Sand Blast', ''),
                     ('v', 'assets/p/pprw/PigRodeo.mp4', 'Pig Rodeo', ''),
                     ('v', 'assets/p/pprw/Hopscotch.mp4', 'Musical Hopscotch', ''),
                     ('v', 'assets/p/pprw/Walrus.mp4', 'Walrus Volleyball', '')]),
         dict(label='LEVEL DESIGN', title='Designing Adventure Bay',
              text='I was assigned zones of Adventure Bay. Each zone started as a 2D sketch, then I blocked it out in 3D in Maya before it went to art.',
              media=[('v', 'assets/p/pprw/GridTools.mp4', '2D layout', 'A zone sketched in 2D on a grid.'),
                     ('v', 'assets/p/pprw/BoostJump.mp4', 'In the editor', 'A zone and its boost jump, in engine.')]),
       ]),

  dict(slug='storm', title='Storm: Canyon Coaster', meta='VR ARCADE · TRIOTECH', years='2019 – 2020', role='Junior Game Designer',
       studio='Triotech', platform='VR motion simulator', engine='Unreal Engine', hero='assets/p/storm/Title.jpg',
       tagline='A VR arcade ride where you collect points with your hands while riding a coaster through the canyon.',
       intro='Storm is a two-seat VR attraction on a motion platform, now in 200+ locations. On Canyon Coaster I worked on the game design document, the difficulty intensity curve and the sphere patterns players catch along the ride.',
       stats=[('200+', 'locations worldwide'), ('2', 'players per machine')],
       bullets=['Gameplay design, integration and difficulty curves for the attraction.',
                'Wrote the design doc and built the sphere patterns that set the difficulty.',
                'Also at Triotech: R&D on TeamBattle, a 40-player team rail-shooter theatre using the Rabbids IP with Ubisoft.'],
       note='',
       sections=[
         dict(label='GAME DESIGN', title='Design doc',
              text='Players grab spheres with their hands while the ride moves them, so the rules had to read in seconds. The design doc covered the core loop and the tutorial.',
              media=[('i', 'assets/p/storm/GameplayMockup.jpg', 'Gameplay mockup', 'The in-headset view.'),
                     ('v', 'assets/p/storm/SphereTutorial.mp4', 'Sphere tutorial', 'Teaching each sphere type before the ride starts.'),
                     ('w', 'assets/p/storm/Machine.jpg', 'The machine', 'Two seats on a motion platform.')]),
         dict(label='LEVEL DESIGN', title='Difficulty intensity curve',
              text='How the intensity rises and falls along the ride.',
              media=[('y', 'c8s0QDnKaE8', 'Difficulty intensity curve', '')]),
         dict(label='LEVEL DESIGN', title='Pattern difficulty',
              text='Sphere patterns follow the track and get harder along the ride.',
              media=[('i', 'assets/p/storm/Vignette01.jpg', 'Easy pattern', ''),
                     ('i', 'assets/p/storm/Vignette02.jpg', 'Harder pattern', '')]),
       ]),

  dict(slug='dnd-campaign', title='My D&D campaign', meta='TABLETOP · PERSONAL', years='Ongoing', role='Game master', studio='Personal', platform='Tabletop', engine='Dungeondraft',
       hero=None, hero_bg='linear-gradient(135deg,#120d09,#2a1d13 50%,#5c3d22)', scene='dnd-multipath', still=9.5,
       tagline='Mines, stealth missions and side quests, mapped in Dungeondraft and playtested every session.',
       intro='I run a home D&D campaign and map its dungeons in Dungeondraft, with the same rigour as a work level. Every session is a playtest for quest and puzzle ideas, on very honest players.',
       stats=[],
       bullets=['Mines, stealth missions and side quests, each mapped in Dungeondraft.',
                'Quest and puzzle ideas tested at the table, then reworked from what the players actually did.'],
       note='',
       sections=[]),

]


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
