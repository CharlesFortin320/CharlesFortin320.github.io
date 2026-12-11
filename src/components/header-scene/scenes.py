"""Header scenes: build-time generator for the animated project headers.

Each scene is an SVG authored on a 1440 x 460 board, in the same 32 px grid as
the page (every resting point, wall and block sits on a grid line). The SVG is
never scaled: header-scene.css centres it and centres the grid the same way, so
both stay locked together at any window width.
A scene returns its markup; the text '@@OVER@@' splits it in two layers:
  back  = drawn under the shade (right-hand art)
  over  = drawn above the shade, under the text (art that lives beside the title)
Approved in the canvas on 2026-12-10: Blight (7 s fight), Fable (push-pull room).
Hot Wheels (track builder, 11 s) and PAW Patrol (note sequencer, 9 s) approved the same day.
Pure SMIL; header-scene.js only pauses it for reduced motion.
"""
import math, os, importlib.util as _ilu
_spec = _ilu.spec_from_file_location('cf_tokens', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'core', 'tokens.py'))
_tok = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_tok)
W, H = 1440, 460
# brand colours come from core/tokens.css; the other colours in this file are
# scene art (per-game palettes), like material parameters on a level's props
TEAL, GOLD = _tok.TOKENS['accent'], _tok.TOKENS['gold']
SLOW = 1.0

def a(attr, stops, T, mode='linear', spline=None):
    if stops[0][0] > 0: stops = [(0, stops[0][1])] + stops
    if stops[-1][0] < T: stops = stops + [(T, stops[-1][1])]
    kt = ';'.join(f'{min(max(t / T, 0), 1):.4f}' for t, _ in stops)
    vs = ';'.join(str(v) for _, v in stops)
    ex = ''
    if spline:
        mode = 'spline'; ex = f' keySplines="{";".join([spline] * (len(stops) - 1))}"'
    return f'<animate attributeName="{attr}" dur="{T * SLOW:g}s" repeatCount="indefinite" calcMode="{mode}" keyTimes="{kt}" values="{vs}"{ex}/>'

EASE = '.45 0 .25 1'

def move(stops, T):
    """stops: (t, x, y) -> cx/cy animations, eased."""
    return a('cx', [(t, x) for t, x, y in stops], T, spline=EASE) + a('cy', [(t, y) for t, x, y in stops], T, spline=EASE)

DEFS = f'''<defs>
<radialGradient id="gTeal"><stop offset="0" stop-color="#E6FFFB"/><stop offset=".45" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
<radialGradient id="gRed"><stop offset="0" stop-color="#FFD9D2"/><stop offset=".45" stop-color="#D9483B"/><stop offset="1" stop-color="#D9483B" stop-opacity="0"/></radialGradient>
<radialGradient id="gGold"><stop offset="0" stop-color="#FFF3D6"/><stop offset=".45" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<radialGradient id="gWarm"><stop offset="0" stop-color="#FFF6DC" stop-opacity=".9"/><stop offset="1" stop-color="#FFF6DC" stop-opacity="0"/></radialGradient>
</defs>'''

# ---------------- Blight: top-down tactical fight, 5 s ----------------
def blight():
    global SLOW
    SLOW = 1.4   # authored on a 5 s timeline, played over 7 s
    T = 5.0
    s = DEFS
    # cover: grey blocks on the grid
    for x, y, w, h in [(1088, 192, 32, 64), (928, 320, 64, 32), (1280, 224, 32, 32), (1152, 352, 64, 32),
                       (512, 160, 32, 64), (320, 288, 64, 32), (704, 224, 32, 32), (800, 96, 32, 32)]:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#2b2a2e" fill-opacity=".75" stroke="#ffffff" stroke-opacity=".14"/>'
    def unit(grad, core, r, stops, alive, letter, ink='#0b0f14'):
        txt = (f'<text font-size="{11 if len(letter) > 1 else 13}" font-weight="900" font-family="Inter,Arial" text-anchor="middle" dominant-baseline="central" fill="{ink}">'
               f'{a("x", [(t, x) for t, x, y in stops], T, spline=EASE)}{a("y", [(t, y) for t, x, y in stops], T, spline=EASE)}{letter}</text>')
        return (f'<g>{a("opacity", alive, T)}'
                f'<circle r="{r * 2.2}" fill="url(#{grad})" opacity=".55">{move(stops, T)}</circle>'
                f'<circle r="{r}" fill="{core}" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5">{move(stops, T)}</circle>{txt}</g>')
    def slash(cx, cy, ang, t):
        r = 34
        a0, a1 = math.radians(ang - 55), math.radians(ang + 55)
        d = f'M{cx + r * math.cos(a0):.1f},{cy + r * math.sin(a0):.1f} A{r},{r} 0 0 1 {cx + r * math.cos(a1):.1f},{cy + r * math.sin(a1):.1f}'
        return f'<path d="{d}" fill="none" stroke="#E6FFFB" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1">{a("stroke-dashoffset", [(0, 1), (t, 1), (t + .14, 0)], T)}{a("opacity", [(0, 0), (t - .01, 0), (t, 1), (t + .2, 1), (t + .35, 0)], T)}</path>'
    def burst(x, y, t, col):
        out = ''
        for k in range(8):
            ang = k / 8 * math.tau
            out += f'<circle cx="{x}" cy="{y}" r="2.5" fill="{col}">{a("cx", [(0, x), (t, x), (t + .35, x + 26 * math.cos(ang))], T)}{a("cy", [(0, y), (t, y), (t + .35, y + 26 * math.sin(ang))], T)}{a("opacity", [(0, 0), (t - .01, 0), (t, 1), (t + .35, 0)], T)}</circle>'
        return out
    RED, RCORE = 'gRed', '#B23A2E'
    # ---- right squad: P1 vs 2 zombies + archer ----
    P0, P1, P2 = (992, 256), (992, 192), (1216, 160)
    Z1 = [(0, 1280, 160), (1.0, 1024, 224), (1.3, 1024, 224)]
    Z2 = [(0, 1280, 352), (1.0, 1200, 320), (2.6, 1056, 288), (3.1, 1056, 288)]
    s += unit(RED, RCORE, 15, Z1, [(0, 0), (.25, 1), (1.25, 1), (1.6, 0)], 'Z')
    s += unit(RED, RCORE, 15, Z2, [(0, 0), (.25, 1), (3.05, 1), (3.4, 0)], 'Z')
    s += unit('gGold', '#C9963F', 14, [(0, 1248, 128), (4.0, 1248, 128)], [(0, 0), (.3, 1), (4.15, 1), (4.5, 0)], 'A')
    s += f'<line x1="1248" y1="128" x2="{P0[0]}" y2="{P0[1]}" stroke="#D9483B" stroke-width="1.5" stroke-dasharray="6 6">{a("opacity", [(0, 0), (1.6, 0), (1.7, .8), (2.25, .8), (2.3, 0)], T)}{a("stroke-dashoffset", [(1.6, 0), (2.3, -24)], T)}</line>'
    s += f'<line x1="-14" y1="0" x2="8" y2="0" stroke="#FFE6B0" stroke-width="2.5" stroke-linecap="round"><animateMotion dur="{T * SLOW:g}s" repeatCount="indefinite" path="M1248,128 L{P0[0] - 60},{P0[1] + 32}" rotate="auto" keyPoints="0;0;1;1" keyTimes="0;{2.3 / T:.4f};{2.75 / T:.4f};1" calcMode="linear"/>{a("opacity", [(0, 0), (2.29, 0), (2.3, 1), (2.75, 1), (2.85, 0)], T)}</line>'
    Pst = [(0, *P0), (2.15, *P0), (2.35, *P1), (2.7, *P1), (3.0, 1024, 256), (3.45, 1024, 256), (3.95, *P2), (4.4, *P2), (4.75, *P2), (5.0, *P0)]
    s += f'<line x1="1024" y1="256" x2="{P2[0]}" y2="{P2[1]}" stroke="{TEAL}" stroke-width="10" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1">{a("stroke-dashoffset", [(0, 1), (3.45, 1), (3.95, 0)], T)}{a("opacity", [(0, 0), (3.44, 0), (3.45, .35), (3.95, .35), (4.3, 0)], T)}</line>'
    s += unit('gTeal', TEAL, 16, Pst, [(0, 0), (.2, 1), (4.5, 1), (4.85, 0), (5, 0)], 'P1')
    s += slash(*P0, -15, 1.1) + slash(1024, 256, 40, 2.9) + slash(*P2, -20, 4.05)
    s += burst(1024, 224, 1.25, '#FFB4A8') + burst(1056, 288, 3.05, '#FFB4A8') + burst(1248, 128, 4.15, '#FFE6B0')
    s += '@@OVER@@<g transform="translate(0,-96)">'
    # ---- left squad, under the text: P2 + P3 vs 3 zombies ----
    Q2, Q3 = (448, 224), (608, 320)
    Z3 = [(0, 288, 112), (1.4, 384, 192), (1.7, 384, 192)]
    Z4 = [(0, 768, 400), (2.5, 672, 352), (2.85, 672, 352)]
    Z5 = [(0, 256, 416), (2.4, 368, 352), (3.8, 512, 288), (4.1, 512, 288)]
    s += unit(RED, RCORE, 15, Z3, [(0, 0), (.3, 1), (1.65, 1), (2.0, 0)], 'Z')
    s += unit(RED, RCORE, 15, Z4, [(0, 0), (.3, 1), (2.8, 1), (3.15, 0)], 'Z')
    s += unit(RED, RCORE, 19, Z5, [(0, 0), (.3, 1), (4.05, 1), (4.4, 0)], 'Z')
    P2st = [(0, *Q2), (1.3, *Q2), (1.45, 416, 192), (1.8, 416, 192), (3.4, 448, 256), (3.75, 480, 256), (4.4, 480, 256), (5.0, *Q2)]
    P3st = [(0, *Q3), (2.4, *Q3), (2.55, 640, 320), (2.9, 640, 320), (3.4, 576, 320), (3.75, 544, 288), (4.4, 544, 288), (5.0, *Q3)]
    s += unit('gTeal', TEAL, 16, P2st, [(0, 0), (.2, 1), (4.5, 1), (4.85, 0), (5, 0)], 'P2')
    s += unit('gTeal', TEAL, 16, P3st, [(0, 0), (.2, 1), (4.5, 1), (4.85, 0), (5, 0)], 'P3')
    s += slash(416, 192, 220, 1.5) + slash(640, 320, 20, 2.6) + slash(480, 256, 200, 3.8) + slash(544, 288, 150, 3.9)
    s += burst(384, 192, 1.65, '#FFB4A8') + burst(672, 352, 2.8, '#FFB4A8') + burst(512, 288, 4.05, '#FFB4A8')
    s += '</g>'
    SLOW = 1.0
    return s

# ---------------- Fable B: push-pull rooms to reach a button ----------------
def fable_pushpull():
    T = 11.0
    U = 64
    s = DEFS
    WALL = f'stroke="{GOLD}" stroke-opacity=".55" stroke-width="5" stroke-linecap="round" fill="none"'
    def room(ox, oy, cols, rows, inner, crates_static, button, hero, crates, press_t, hold=8.6, fade=9.4):
        P = lambda c, r: (ox + c * U + U / 2, oy + r * U + U / 2)
        out = f'<rect x="{ox}" y="{oy}" width="{cols * U}" height="{rows * U}" rx="6" fill="#141a10" fill-opacity=".25" {WALL}/>'
        for (c0, r0, c1, r1) in inner:
            out += f'<line x1="{ox + c0 * U}" y1="{oy + r0 * U}" x2="{ox + c1 * U}" y2="{oy + r1 * U}" {WALL}/>'
        for (c, r) in crates_static:   # pillars
            x, y = P(c, r)
            out += f'<rect x="{x - 26}" y="{y - 26}" width="52" height="52" rx="6" fill="#3a3524" fill-opacity=".6" stroke="{GOLD}" stroke-opacity=".3"/>'
        bx, by = P(*button)
        out += f'<circle cx="{bx}" cy="{by}" r="16" fill="none" stroke="{GOLD}" stroke-width="2" stroke-opacity=".7"/>'
        out += f'<circle cx="{bx}" cy="{by}" r="9" fill="{GOLD}">{a("fill-opacity", [(0, .25), (press_t, .25), (press_t + .15, 1), (hold, 1), (fade, .25)], T)}{a("r", [(0, 9), (press_t, 9), (press_t + .1, 6), (press_t + .25, 9)], T)}</circle>'
        out += f'<circle cx="{bx}" cy="{by}" fill="none" stroke="#FFF3D6" stroke-width="2">{a("r", [(0, 10), (press_t, 10), (press_t + .8, 60)], T)}{a("opacity", [(0, 0), (press_t, 0), (press_t + .01, .9), (press_t + .8, 0)], T)}</circle>'
        for k in range(7):
            ang = k / 7 * math.tau
            out += f'<text font-size="14" fill="#FFF3D6" text-anchor="middle">✦{a("x", [(0, bx), (press_t, bx), (press_t + .7, bx + 44 * math.cos(ang))], T)}{a("y", [(0, by + 5), (press_t, by + 5), (press_t + .7, by + 5 + 44 * math.sin(ang))], T)}{a("opacity", [(0, 0), (press_t - .01, 0), (press_t + .05, 1), (press_t + .7, 0)], T)}</text>'
        vis = a('opacity', [(0, 0), (.25, 1), (hold, 1), (fade, 0), (T, 0)], T)
        for track in crates:
            xs = [(t, P(c, r)[0] - 26) for t, c, r in track]; ys = [(t, P(c, r)[1] - 26) for t, c, r in track]
            out += (f'<g>{vis}<rect width="52" height="52" rx="6" fill="#F2E6C4" fill-opacity=".16" stroke="{GOLD}" stroke-width="2">{a("x", xs, T, spline=EASE)}{a("y", ys, T, spline=EASE)}</rect>'
                    f'<path d="M0,0 L36,36 M36,0 L0,36" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.5"><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyTimes="{";".join(f"{min(t / T, 1):.4f}" for t, _, _ in [(0, 0, 0)] + track + [(T, 0, 0)])}" values="{";".join(f"{P(c, r)[0] - 18} {P(c, r)[1] - 18}" for _, c, r in [(0, *track[0][1:])] + track + [(T, *track[-1][1:])])}" keySplines="{";".join([EASE] * (len(track) + 1))}"/></path></g>')
        hs = [(t, *P(c, r)) for t, c, r in hero]
        out += f'<g>{vis}<circle r="24" fill="url(#gGold)" opacity=".55">{move(hs, T)}</circle><circle r="10" fill="#FFF3D6">{move(hs, T)}</circle></g>'
        return out
    # one room across the full width, three zones split by walls with one doorway each
    s += '@@OVER@@'
    s += room(64, 32, 20, 6,
              [(7, 0, 7, 2), (7, 3, 7, 6), (14, 0, 14, 4), (14, 5, 14, 6)],
              [(2, 1), (3, 1), (9, 0), (10, 5), (15, 1), (19, 4)], (17, 0),
              hero=[(0, 1, 4), (.3, 1, 4), (1.1, 5, 4), (1.2, 5, 4), (1.7, 5, 1), (1.8, 5, 1), (2.0, 6, 1), (2.1, 6, 1), (2.6, 6, 2),
                    (2.7, 6, 2), (3.1, 8, 2), (3.2, 8, 2), (3.5, 8, 4), (3.6, 8, 4), (4.3, 12, 4), (4.4, 12, 4), (4.9, 11, 4),
                    (5.0, 11, 4), (5.2, 11, 3), (5.3, 11, 3), (5.7, 13, 3), (5.8, 13, 3), (6.0, 13, 4), (6.1, 13, 4), (6.7, 17, 4),
                    (6.8, 17, 4), (8.0, 17, 1), (T, 17, 1)],
              crates=[[(0, 6, 2), (2.1, 6, 2), (2.6, 6, 3), (T, 6, 3)],
                      [(0, 13, 4), (4.4, 13, 4), (4.9, 12, 4), (T, 12, 4)],
                      [(0, 17, 3), (6.8, 17, 3), (8.0, 17, 0), (T, 17, 0)]],
              press_t=8.0, hold=10.0, fade=10.6)
    return s


# ---------------- Hot Wheels: finish the track, then race it (11 s) ----------------
def hotwheels():
    T = 11.0
    U, ox, oy = 64, 64, 32
    P = lambda c, r: (ox + c * U + U / 2, oy + r * U + U / 2)
    OLD, NEW = '#E07A2E', '#FFD54A'
    s = DEFS + '@@OVER@@'
    # flat tiles, same language as the Blight cover blocks: thin outline, translucent fill, small radius
    def tile(c, r, col, fo=.32):
        x, y = ox + c * U, oy + r * U
        return f'<rect x="{x + 3}" y="{y + 3}" width="{U - 6}" height="{U - 6}" rx="3" fill="{col}" fill-opacity="{fo}" stroke="{col}" stroke-opacity=".9" stroke-width="1.5"/>'
    # the whole route, in driving order; None marks where a placed piece goes
    A = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1)]
    P1 = [(4, 1), (5, 1)]                                   # straight, 2 tiles
    B = [(6, 1), (6, 0), (7, 0), (8, 0)]
    P2 = [(9, 0), (10, 0), (10, 1)]                         # elbow, 3 tiles
    C = [(10, 2), (11, 2), (12, 2), (12, 1), (13, 1), (14, 1)]
    P3 = [(15, 1)]                                          # catapult, last piece
    D = [(18, 3), (19, 3), (19, 4), (20, 4)]                # landing, after the pit
    for c, r in A + B + C + D:
        s += tile(c, r, OLD)
    # the pit: a hatched no-go zone the car can only cross by air
    px, py, pw, ph = ox + 16 * U, oy, 2 * U, 6 * U
    s += f'<clipPath id="hwPit"><rect x="{px + 4}" y="{py + 4}" width="{pw - 8}" height="{ph - 8}" rx="3"/></clipPath>'
    s += f'<rect x="{px + 4}" y="{py + 4}" width="{pw - 8}" height="{ph - 8}" rx="3" fill="#050b16" fill-opacity=".55" stroke="#D9483B" stroke-opacity=".4" stroke-width="1.5" stroke-dasharray="6 6"/>'
    s += '<g clip-path="url(#hwPit)">' + ''.join(f'<line x1="{px + k * 24}" y1="{py}" x2="{px + k * 24 + ph}" y2="{py + ph}" stroke="#D9483B" stroke-opacity=".14" stroke-width="6"/>' for k in range(-17, 6)) + '</g>'
    # lane: a faint dotted centre line along the finished route
    lane = [P(c, r) for c, r in A + P1 + B + P2 + C + P3]
    s += f'<polyline points="{" ".join(f"{x:g},{y:g}" for x, y in lane)}" fill="none" stroke="#ffffff" stroke-opacity=".18" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>'
    s += f'<polyline points="{" ".join(f"{x:g},{y:g}" for x, y in [P(c, r) for c, r in D])}" fill="none" stroke="#ffffff" stroke-opacity=".18" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>'
    # finish: one thin line across the last tile, it brightens when the car crosses
    fx = ox + 20 * U + U / 2
    t_end = 9.4
    s += f'<line x1="{fx}" y1="{oy + 4 * U + 8}" x2="{fx}" y2="{oy + 5 * U - 8}" stroke="#ffffff" stroke-width="2" stroke-dasharray="4 4">{a("stroke-opacity", [(0, .45), (t_end - .1, .45), (t_end, 1), (t_end + .9, .45)], T)}</line>'
    s += f'<circle cx="{fx}" cy="{oy + 4.5 * U}" fill="none" stroke="#ffffff" stroke-width="1.5">{a("r", [(0, 8), (t_end, 8), (t_end + .7, 40)], T)}{a("opacity", [(0, 0), (t_end - .01, 0), (t_end, .6), (t_end + .7, 0)], T)}</circle>'
    fade = [(10.2, 1), (10.7, 0)]
    def piece(cells, t0, extra=''):
        body = ''.join(tile(c, r, NEW, .42) for c, r in cells) + extra
        drop = (f'<animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="0;{t0 / T:.4f};{(t0 + .3) / T:.4f};{(t0 + .45) / T:.4f};1" values="0 -48;0 -48;0 4;0 0;0 0" '
                # SVG needs spline values in 0..1, so the overshoot is its own keyframe (lands 4 px low, settles)
                f'keySplines="0 0 1 1;.3 .8 .6 1;.4 0 .6 1;0 0 1 1"/>')
        flash = ''.join(f'<rect x="{ox + c * U + 1}" y="{oy + r * U + 1}" width="{U - 2}" height="{U - 2}" rx="4" fill="none" stroke="#FFF6DC" stroke-width="2">{a("opacity", [(0, 0), (t0 + .4, 0), (t0 + .45, 1), (t0 + .9, 0)], T)}</rect>' for c, r in cells)
        return f'<g>{a("opacity", [(0, 0), (t0, 0), (t0 + .2, 1)] + fade, T)}<g>{drop}{body}</g>{flash}</g>'
    s += piece(P1, .5)
    s += piece(P2, 1.3)
    t_go, t_launch, t_air, t_land = 3.0, 7.2, 7.4, 8.4
    cx0, cy0 = ox + 15 * U, oy + 1 * U
    hinge = f'{cx0 + 10} {cy0 + 40}'
    arm = (f'<g><animateTransform attributeName="transform" type="rotate" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
           f'keyTimes="0;{t_launch / T:.4f};{t_air / T:.4f};{(t_air + .8) / T:.4f};1" values="0 {hinge};0 {hinge};-40 {hinge};0 {hinge};0 {hinge}" '
           f'keySplines="0 0 1 1;.2 .9 .3 1;.45 0 .55 1;0 0 1 1"/>'
           f'<rect x="{cx0 + 8}" y="{cy0 + 36}" width="50" height="8" rx="2" fill="{NEW}" fill-opacity=".25" stroke="#FFF6DC" stroke-width="1.5"/>'
           f'<circle cx="{cx0 + 10}" cy="{cy0 + 40}" r="3.5" fill="#FFF6DC"/></g>')
    s += piece(P3, 2.1, arm)
    # the car: ground run (steady), launch arc over the pit, landing, roll to the finish
    g1 = lane
    land, end = P(18, 3), (fx + 24, oy + 4.5 * U)
    g3 = [land, P(19, 3), P(19, 4), end]
    ctrl = ((g1[-1][0] + land[0]) / 2, oy - 48)
    def qlen(p0, c, p1, n=200):
        pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (k / n for k in range(n + 1))]
        return sum(math.dist(pts[k], pts[k + 1]) for k in range(n))
    pl = lambda pts: sum(math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1))
    L1, L2, L3 = pl(g1), qlen(g1[-1], ctrl, land), pl(g3)
    Lt = L1 + L2 + L3
    path = ('M' + ' L'.join(f'{x:g},{y:g}' for x, y in g1) + f' Q{ctrl[0]:g},{ctrl[1]:g} {land[0]:g},{land[1]:g} '
            + ' '.join(f'L{x:g},{y:g}' for x, y in g3[1:]))
    f1, f2 = L1 / Lt, (L1 + L2) / Lt
    kt = [0, t_go, t_launch, t_air, t_land, t_end + .25, T]
    kp = [0, 0, f1, f1, f2, 1, 1]
    motion = (f'<animateMotion dur="{T}s" repeatCount="indefinite" path="{path}" calcMode="spline" keyTimes="{";".join(f"{t / T:.4f}" for t in kt)}" '
              f'keyPoints="{";".join(f"{k:.4f}" for k in kp)}" keySplines="0 0 1 1;0 0 1 1;0 0 1 1;.3 .1 .7 .9;.2 .6 .4 1;0 0 1 1"/>')
    # tile glow: each tile lights up as the car rolls over it (ground run is linear, landing roll eases out)
    def bez_x_for_y(y, x1, y1, x2, y2):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            u = (lo + hi) / 2
            by = 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y2 + u ** 3
            lo, hi = (u, hi) if by < y else (lo, u)
        return 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u * u * x2 + u ** 3
    def glow(c, r, t, col):
        x, y = P(c, r)
        return (f'<rect x="{x - U / 2 + 1}" y="{y - U / 2 + 1}" width="{U - 2}" height="{U - 2}" rx="4" fill="url(#gGold)" stroke="#FFF6DC" stroke-width="2">'
                f'{a("opacity", [(0, 0), (t - .08, 0), (t, .75), (t + .9, 0)], T)}</rect>')
    d = 0.0
    route = A + P1 + B + P2 + C + P3
    for k, (c, r) in enumerate(route):
        if k: d += math.dist(P(*route[k - 1]), P(c, r))
        s += glow(c, r, t_go + d / L1 * (t_launch - t_go), NEW)
    d = 0.0
    for k, (c, r) in enumerate(D):
        if k: d += math.dist(P(*D[k - 1]), P(c, r))
        y = d / L3
        s += glow(c, r, t_land + bez_x_for_y(y, .2, .6, .4, 1) * (t_end + .25 - t_land), OLD)
    vis = a('opacity', [(0, 0), (t_go - .3, 0), (t_go, 1), (10.2, 1), (10.7, 0)], T)
    s += f'<g>{vis}<circle r="30" fill="url(#gTeal)" opacity=".55"/><circle r="13" fill="{TEAL}" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5"/>{motion}</g>'
    for k in range(6):
        ang = math.pi + k / 5 * math.pi
        s += (f'<circle cx="{land[0]}" cy="{land[1]}" r="2.5" fill="#FFF6DC">{a("cx", [(0, land[0]), (t_land, land[0]), (t_land + .4, land[0] + 28 * math.cos(ang))], T)}'
              f'{a("cy", [(0, land[1]), (t_land, land[1]), (t_land + .4, land[1] + 28 * math.sin(ang))], T)}{a("opacity", [(0, 0), (t_land - .01, 0), (t_land, 1), (t_land + .4, 0)], T)}</circle>')
    return s


# ---------------- PAW Patrol: notes on a sequencer grid, a playhead plays them (9 s) ----------------
def paw_notes():
    T = 9.0
    U, ox, oy, cols, rows = 64, 64, 32, 20, 6
    COLS = ['#FF6B9A', '#FFC83D', '#2EC4B6', '#7C8CFF', '#FF8A3D', '#9BE15D']
    s = DEFS   # staff goes in the back layer: the over layer is masked, and a mask would cut the endless lines
    # sequencer frame: pitch rows, a stronger line every 4 steps (one bar)
    # staff: pitch rows run edge to edge (the SVG overflows the board, so they never end)
    FAR = 4000
    for r in range(rows):
        if r % 2 == 0:
            s += f'<rect x="{-FAR}" y="{oy + r * U}" width="{2 * FAR + W}" height="{U}" fill="#ffffff" fill-opacity=".035"/>'
    for r in range(rows + 1):
        s += f'<line x1="{-FAR}" y1="{oy + r * U}" x2="{W + FAR}" y2="{oy + r * U}" stroke="#ffffff" stroke-opacity=".14" stroke-width="1.5"/>'
    for c in range(0, cols + 1, 4):
        s += f'<line x1="{ox + c * U}" y1="{oy}" x2="{ox + c * U}" y2="{oy + rows * U}" stroke="#ffffff" stroke-opacity=".16" stroke-width="2"/>'
    s += '@@OVER@@'
    s += '<defs>' + ''.join(f'<radialGradient id="pawG{k}"><stop offset="0" stop-color="{c}" stop-opacity=".9"/><stop offset=".4" stop-color="{c}" stop-opacity=".45"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for k, c in enumerate(COLS)) + '</defs>'
    melody = [4, 3, 2, None, 1, 2, 3, None, 4, 2, 0, None, 1, 3, 5, None, 2, 1, 0, 0]
    notes = [(c, r) for c, r in enumerate(melody) if r is not None] + [(8, 5), (16, 4), (10, 2)]
    notes.sort()
    t_sweep0, t_sweep1 = 2.8, 7.8
    x0, x1 = ox, ox + cols * U
    for k, (c, r) in enumerate(notes):
        cx, cy = ox + c * U + U / 2, oy + r * U + U / 2
        col = COLS[r]
        tin = .2 + k * (2.2 / len(notes))
        th = t_sweep0 + (cx - x0) / (x1 - x0) * (t_sweep1 - t_sweep0)
        s += (f'<g>{a("opacity", [(0, 0), (tin, 0), (tin + .15, 1), (8.2, 1), (8.7, 0)], T)}'
              f'<circle cx="{cx}" cy="{cy}" r="58" fill="url(#pawG{r})">{a("opacity", [(0, 0), (th - .02, 0), (th + .08, 1), (th + .9, 0)], T)}</circle>'
              f'<circle cx="{cx}" cy="{cy}" fill="{col}" fill-opacity=".35">{a("r", [(0, 0), (tin, 0), (th, 26), (th + .05, 26), (th + .5, 0)], T)}{a("opacity", [(0, 0), (th - .01, 0), (th, 1), (th + .5, 0)], T)}</circle>'
              f'<circle cx="{cx}" cy="{cy}" fill="{col}" stroke="#ffffff" stroke-opacity=".7" stroke-width="2">'
              f'{a("r", [(0, 0), (tin, 0), (tin + .18, 21), (tin + .3, 17), (th, 17), (th + .08, 23), (th + .35, 17)], T)}</circle>'
              f'<circle cx="{cx}" cy="{cy}" fill="none" stroke="{col}" stroke-width="2.5">{a("r", [(0, 17), (th, 17), (th + .6, 48)], T)}{a("opacity", [(0, 0), (th - .01, 0), (th, 1), (th + .6, 0)], T)}</circle>'
              f'<text x="{cx}" font-size="18" font-weight="700" text-anchor="middle" fill="{col}">♪{a("y", [(0, cy - 26), (th, cy - 26), (th + .7, cy - 62)], T)}{a("opacity", [(0, 0), (th, 0), (th + .1, 1), (th + .7, 0)], T)}</text></g>')
    # playhead
    vis = [(0, 0), (t_sweep0 - .15, 0), (t_sweep0, 1), (t_sweep1, 1), (t_sweep1 + .2, 0)]
    xs = [(0, x0), (t_sweep0, x0), (t_sweep1, x1), (T, x1)]
    s += f'<rect y="{oy}" width="{U}" height="{rows * U}" fill="#ffffff" fill-opacity=".07">{a("x", [(t, x - U) for t, x in xs], T)}{a("opacity", vis, T)}</rect>'
    s += f'<line y1="{oy - 8}" y2="{oy + rows * U + 8}" stroke="#FFF6DC" stroke-width="3" stroke-linecap="round">{a("x1", xs, T)}{a("x2", xs, T)}{a("opacity", vis, T)}</line>'
    s += f'<path d="M-9,{oy - 14} L9,{oy - 14} L0,{oy - 2} Z" fill="#FFF6DC">{a("opacity", vis, T)}<animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" keyTimes="0;{t_sweep0 / T:.4f};{t_sweep1 / T:.4f};1" values="{x0} 0;{x0} 0;{x1} 0;{x1} 0"/></path>'
    return s


# ---------------- Spaceship Factory: modules roll in, snap into a blueprint, the ship launches (10 s) ----------------
def ship_factory():
    T = 10.0
    U, ox, oy = 64, 64, 32
    AMB = '#FFB547'
    import random
    rnd = random.Random(11)
    s = DEFS
    # back layer: a few stars twinkling on grid intersections
    for k in range(26):
        x, y = 32 * rnd.randint(1, 44), 32 * rnd.randint(1, 13)
        t0 = rnd.random() * T
        s += f'<circle cx="{x}" cy="{y}" r="{rnd.choice([1.2, 1.6, 2.2])}" fill="#ffffff">{a("opacity", [(0, .25), (t0, .25), (min(t0 + .4, T), .9), (min(t0 + 1.0, T), .25)], T)}</circle>'
    s += '@@OVER@@'
    cell = lambda c, r: (ox + c * U, oy + r * U)
    # conveyor along the top row, dashes scrolling right
    cy = oy + U - 4
    s += f'<line x1="-4000" y1="{cy}" x2="{ox + 18 * U}" y2="{cy}" stroke="#ffffff" stroke-opacity=".22" stroke-width="2"/>'
    s += f'<line x1="-4000" y1="{cy + 6}" x2="{ox + 18 * U}" y2="{cy + 6}" stroke="#ffffff" stroke-opacity=".3" stroke-width="3" stroke-dasharray="6 26">{a("stroke-dashoffset", [(0, 0), (T, -320)], T)}</line>'
    # blueprint of the ship: dashed slots, pointing right
    slots = [(14, 2, 'body'), (15, 1, 'wing'), (15, 3, 'wing'), (15, 2, 'body'), (16, 2, 'body'), (17, 2, 'nose')]
    for c, r, kind in slots:
        x, y = cell(c, r)
        s += f'<rect x="{x + 4}" y="{y + 4}" width="{U - 8}" height="{U - 8}" rx="3" fill="none" stroke="#9FD8FF" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="5 5"/>'
    def shape(kind, x, y):
        if kind == 'nose':
            return f'<path d="M{x + 4},{y + 4} L{x + U - 6},{y + U / 2} L{x + 4},{y + U - 4} Z" fill="{AMB}" fill-opacity=".35" stroke="{AMB}" stroke-width="1.5" stroke-linejoin="round"/>'
        if kind == 'wing':
            return (f'<rect x="{x + 4}" y="{y + 4}" width="{U - 8}" height="{U - 8}" rx="3" fill="{AMB}" fill-opacity=".22" stroke="{AMB}" stroke-width="1.5"/>'
                    f'<line x1="{x + 12}" y1="{y + U - 12}" x2="{x + U - 12}" y2="{y + 12}" stroke="{AMB}" stroke-opacity=".6" stroke-width="1.5"/>')
        return (f'<rect x="{x + 4}" y="{y + 4}" width="{U - 8}" height="{U - 8}" rx="3" fill="{AMB}" fill-opacity=".35" stroke="{AMB}" stroke-width="1.5"/>'
                f'<circle cx="{x + U / 2}" cy="{y + U / 2}" r="7" fill="none" stroke="#FFF6DC" stroke-opacity=".7" stroke-width="1.5"/>')
    # modules: ride the conveyor from off-board, stop above their column, drop into the slot
    t_launch, t_gone = 6.8, 8.0
    mods = ''
    for k, (c, r, kind) in enumerate(slots):
        t0 = .3 + k * .8
        x1, y1 = cell(c, r)
        xs = [(0, -U), (t0, -U), (t0 + .9, x1), (T, x1)]
        ys = [(0, oy), (t0 + .9, oy), (t0 + 1.25, y1), (T, y1)]
        mods += (f'<g>{a("opacity", [(0, 0), (t0, 0), (t0 + .1, 1), (8.9, 1), (9.4, 0)], T)}'
                 f'<g><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
                 f'keyTimes="0;{t0 / T:.4f};{(t0 + .9) / T:.4f};{(t0 + 1.25) / T:.4f};1" values="{-U - x1} {oy - y1};{-U - x1} {oy - y1};0 {oy - y1};0 0;0 0" keySplines="0 0 1 1;.4 0 .6 1;.5 0 .9 .6;0 0 1 1"/>'
                 f'{shape(kind, x1, y1)}</g>'
                 f'<rect x="{x1 + 1}" y="{y1 + 1}" width="{U - 2}" height="{U - 2}" rx="4" fill="url(#gGold)" stroke="#FFF6DC" stroke-width="2">{a("opacity", [(0, 0), (t0 + 1.2, 0), (t0 + 1.27, .8), (t0 + 1.9, 0)], T)}</rect></g>')
    # thruster at the tail, then the whole ship leaves to the right
    tx, ty = cell(14, 2)
    flame = (f'<path d="M{tx + 4},{ty + 18} L{tx - 40},{ty + U / 2} L{tx + 4},{ty + U - 18} Z" fill="url(#gWarm)">'
             f'{a("opacity", [(0, 0), (5.9, 0), (6.2, .9), (8.0, .9), (8.2, 0)], T)}'
             f'<animateTransform attributeName="transform" type="scale" additive="sum" dur=".25s" repeatCount="indefinite" values="1 1;1 1.15;1 1"/></path>')
    trail = (f'<rect x="{tx - 300}" y="{ty + U / 2 - 2}" width="300" height="4" rx="2" fill="#FFF6DC">{a("opacity", [(0, 0), (t_launch, 0), (t_launch + .3, .5), (t_gone, 0)], T)}</rect>')
    s += (f'<g><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
          f'keyTimes="0;{t_launch / T:.4f};{t_gone / T:.4f};{(t_gone + .01) / T:.4f};1" values="0 0;0 0;760 -40;0 0;0 0" keySplines="0 0 1 1;.6 0 .9 .5;0 0 1 1;0 0 1 1"/>'
          f'{trail}{flame}{mods}</g>')
    return s


# ---------------- D&D campaign: a token explores a fogged dungeon, the boss room ends on a natural 20 (11 s) ----------------
def dnd_dungeon():
    T = 11.0
    INK, WALL = '#0c0806', '#E9CFA0'
    s = DEFS
    # rooms (x, y, w, h) on the 32 px grid, and the corridors that join them
    rooms = [(352, 64, 160, 128), (608, 32, 192, 192), (896, 64, 192, 160), (928, 288, 224, 128), (1216, 160, 192, 224)]
    halls = [(512, 112, 96, 32), (800, 112, 96, 32), (960, 224, 32, 64), (1152, 320, 64, 32)]
    s += '@@OVER@@'
    for x, y, w, h in halls:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#3a2a1c" fill-opacity=".55"/>'
    for x, y, w, h in rooms:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#3a2a1c" fill-opacity=".55" stroke="{WALL}" stroke-opacity=".75" stroke-width="3"/>'
    # props, revealed with their room
    s += f'<rect x="{640}" y="{64}" width="32" height="32" rx="3" fill="none" stroke="{WALL}" stroke-opacity=".5"/><rect x="{736}" y="{160}" width="32" height="32" rx="3" fill="none" stroke="{WALL}" stroke-opacity=".5"/>'
    s += f'<circle cx="1008" cy="128" r="14" fill="none" stroke="{WALL}" stroke-opacity=".5" stroke-dasharray="3 4"/>'
    s += f'<text x="1312" y="282" font-size="34" text-anchor="middle" fill="#D9483B" fill-opacity=".85">☠</text>'
    # token route through room centres and corridors, one stop per room
    route = [(0, 432, 128), (.4, 432, 128), (1.4, 704, 128), (2.1, 704, 128), (3.0, 992, 128), (3.6, 992, 128), (4.1, 992, 256), (4.6, 1040, 352), (5.2, 1040, 352),
             (5.8, 1184, 336), (6.3, 1280, 320), (T, 1280, 320)]
    enter = [.4, 1.4, 3.0, 4.6, 6.3]
    # fog: each room (and the corridor leading to it) is dark until the token walks in
    lift = lambda t: a('opacity', [(0, .92), (max(t - .25, 0), .92), (t + .35, 0), (9.9, 0), (10.6, .92)], T)
    for (x, y, w, h), t in zip(rooms, enter):
        s += f'<rect x="{x - 4}" y="{y - 4}" width="{w + 8}" height="{h + 8}" rx="4" fill="{INK}">{lift(t)}</rect>'
    for (x, y, w, h), t in zip(halls, [1.0, 2.6, 3.8, 5.8]):
        s += f'<rect x="{x}" y="{y + 4 if h == 32 else y}" width="{w}" height="{h - 8 if h == 32 else h}" fill="{INK}">{lift(t)}</rect>'
    # torch light + token
    vis = a('opacity', [(0, 0), (.3, 1), (9.9, 1), (10.5, 0)], T)
    s += f'<g>{vis}<circle r="70" fill="url(#gWarm)" opacity=".35">{move(route, T)}</circle><circle r="13" fill="{TEAL}" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5">{move(route, T)}</circle></g>'
    # the roll: a d20 pops over the boss room and lands on a natural 20
    t_roll, t_crit = 6.8, 7.6
    hx, hy, R = 1312, 236, 34
    hexp = ' '.join(f'{hx + R * math.cos(math.radians(90 + 60 * k)):.1f},{hy + R * math.sin(math.radians(90 + 60 * k)):.1f}' for k in range(6))
    s += (f'<g>{a("opacity", [(0, 0), (t_roll, 0), (t_roll + .2, 1), (9.9, 1), (10.4, 0)], T)}'
          f'<animateTransform attributeName="transform" type="rotate" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;{t_roll / T:.4f};{t_crit / T:.4f};1" '
          f'values="-540 {hx} {hy};-540 {hx} {hy};0 {hx} {hy};0 {hx} {hy}" keySplines="0 0 1 1;.2 .7 .3 1;0 0 1 1"/>'
          f'<polygon points="{hexp}" fill="#141012" fill-opacity=".85" stroke="{GOLD}" stroke-width="2.5"/>'
          f'<text x="{hx}" y="{hy + 8}" font-size="22" font-weight="900" font-family="Inter,Arial" text-anchor="middle" fill="{GOLD}">20</text></g>')
    s += f'<circle cx="{hx}" cy="{hy}" fill="none" stroke="{GOLD}" stroke-width="2.5">{a("r", [(0, 30), (t_crit, 30), (t_crit + .8, 90)], T)}{a("opacity", [(0, 0), (t_crit - .01, 0), (t_crit, 1), (t_crit + .8, 0)], T)}</circle>'
    for k in range(8):
        ang = k / 8 * math.tau
        s += f'<text font-size="14" fill="{GOLD}" text-anchor="middle">✦{a("x", [(0, hx), (t_crit, hx), (t_crit + .7, hx + 60 * math.cos(ang))], T)}{a("y", [(0, hy + 5), (t_crit, hy + 5), (t_crit + .7, hy + 5 + 60 * math.sin(ang))], T)}{a("opacity", [(0, 0), (t_crit - .01, 0), (t_crit + .05, 1), (t_crit + .7, 0)], T)}</text>'
    return s


# ---------------- Spaceship Factory B: stealth run, P1 crosses the factory floor past two monsters (12 s) ----------------
def ship_stealth():
    """Same top-down language as Blight: grid cover, units as letter tokens.
    P1 hides behind crates, slips behind a patrolling monster and leaves by
    the exit just as the second monster turns. Generic level
    furniture only: nothing from the real level is shown."""
    T = 12.0
    RED = '#D9483B'
    s = DEFS
    s += '@@OVER@@'
    s += (f'<defs><radialGradient id="gCone" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="176">'
          f'<stop offset="0" stop-color="{RED}" stop-opacity=".42"/><stop offset="1" stop-color="{RED}" stop-opacity=".04"/></radialGradient></defs>')
    def tf(kind, stops, spline=EASE):
        if stops[0][0] > 0: stops = [(0, stops[0][1])] + stops
        if stops[-1][0] < T: stops = stops + [(T, stops[-1][1])]
        kt = ';'.join(f'{t / T:.4f}' for t, _ in stops)
        vs = ';'.join(str(v) for _, v in stops)
        return (f'<animateTransform attributeName="transform" type="{kind}" dur="{T:g}s" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="{kt}" values="{vs}" keySplines="{";".join([spline] * (len(stops) - 1))}"/>')
    def cone(L, half):
        x, y = L * math.cos(math.radians(half)), L * math.sin(math.radians(half))
        return (f'<path d="M0,0 L{x:.1f},{-y:.1f} A{L},{L} 0 0 1 {x:.1f},{y:.1f} Z" fill="url(#gCone)" '
                f'stroke="{RED}" stroke-opacity=".35" stroke-width="1"/>')
    def token(r, core, letter, ink='#0b0f14', grad='gRed'):
        return (f'<circle r="{r * 2.2}" fill="url(#{grad})" opacity=".55"/>'
                f'<circle r="{r}" fill="{core}" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5"/>'
                f'<text font-size="{11 if len(letter) > 1 else 13}" font-weight="900" font-family="Inter,Arial" text-anchor="middle" dominant-baseline="central" fill="{ink}">{letter}</text>')
    def monster(pos, ang, extra=''):
        """pos: (t, x, y), ang: (t, degrees; 0 = right, 90 = down). The cone turns, the token stays upright."""
        return (f'<g>{tf("translate", [(t, f"{x} {y}") for t, x, y in pos])}'
                f'<g>{tf("rotate", ang)}{cone(128, 25)}</g>{token(15, "#B23A2E", "M")}{extra}</g>')
    # ---- level furniture: cover crates, machines, the exit ----
    crates = [(256, 64, 32, 64), (800, 64, 32, 64), (1056, 256, 32, 64)]
    deco = [(640, 32, 64, 32), (960, 352, 64, 32), (1280, 64, 64, 32), (1280, 352, 64, 32)]
    for x, y, w, h in deco:
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#232a3a" fill-opacity=".7" stroke="#ffffff" stroke-opacity=".1"/>'
    for x, y, w, h in crates:
        s += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#2b3142" fill-opacity=".85" stroke="#ffffff" stroke-opacity=".18"/>'
              f'<line x1="{x + 6}" y1="{y + 6}" x2="{x + w - 6}" y2="{y + h - 6}" stroke="#ffffff" stroke-opacity=".1"/>')
    # exit door on the right wall, lights up when P1 reaches it
    s += f'<rect x="1400" y="192" width="12" height="64" rx="3" fill="{TEAL}" fill-opacity=".35" stroke="{TEAL}" stroke-width="1.5"/>'
    s += f'<circle cx="1406" cy="224" r="44" fill="url(#gTeal)">{a("opacity", [(0, 0), (8.7, 0), (9.0, .7), (9.8, 0)], T)}</circle>'
    # ---- P1 route, drawn behind it as it goes ----
    route = [(0, -32, 96), (1.0, 224, 96), (3.1, 224, 96), (4.2, 512, 96), (5.0, 768, 96), (5.6, 768, 96), (6.4, 864, 224),
             (7.0, 1024, 288), (8.0, 1024, 288), (8.3, 1024, 224), (9.0, 1376, 224)]
    pts = [(x, y) for _, x, y in route]
    seg = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg.append(seg[-1] + math.hypot(x1 - x0, y1 - y0))
    prog = [(t, f'{1 - d / seg[-1]:.4f}') for (t, _, _), d in zip(route, seg)] + [(10.6, 0), (10.61, 1)]
    s += (f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linejoin="round" '
          f'stroke-opacity=".45" pathLength="1" stroke-dasharray="1 1">{a("stroke-dashoffset", prog, T, spline=EASE)}'
          f'{a("opacity", [(0, 1), (9.6, 1), (10.5, 0), (10.6, 0), (10.65, 1)], T)}</polyline>')
    # ---- M1: patrols on the left, looks at the crate P1 hides behind, then walks away ----
    s += monster([(0, 576, 160), (1.5, 416, 160), (3.0, 416, 160), (4.0, 576, 160)],
               [(0, 180), (1.6, 180), (2.0, 155), (2.5, 205), (2.8, 180), (3.0, 0), (6.0, 0), (6.3, 180)])
    # ---- M2: vertical patrol on the right; turns toward the exit just after it closes ----
    huh = (f'<text y="-30" font-size="22" font-weight="900" font-family="Inter,Arial" text-anchor="middle" fill="{GOLD}">?'
           f'{a("opacity", [(0, 0), (9.25, 0), (9.35, 1), (10.0, 1), (10.3, 0)], T)}</text>')
    s += monster([(0, 1184, 288), (1.4, 1184, 96), (1.7, 1184, 96), (4.0, 1184, 384), (4.3, 1184, 384), (6.0, 1184, 128), (6.3, 1184, 128),
                (8.0, 1184, 384), (10.0, 1184, 384), (12.0, 1184, 288)],
               [(0, -90), (1.4, -90), (1.7, -270), (4.0, -270), (4.3, -90), (6.0, -90), (6.3, -270), (9.0, -270), (9.3, -360), (9.9, -360), (10.2, -450)], huh)
    # ---- P1 ----
    pmove = route + [(11.0, 1376, 224), (11.01, -32, 96)]
    s += (f'<g>{tf("translate", [(t, f"{x} {y}") for t, x, y in pmove])}'
          f'<g>{a("opacity", [(0, 1), (9.0, 1), (9.3, 0), (11.5, 0), (11.6, 1)], T)}{token(16, TEAL, "P1", grad="gTeal")}</g></g>')
    return s


# ---------------- D&D campaign B: two paths through a fogged dungeon, with surprises, both end at the boss (12 s) ----------------
def dnd_multipath():
    """Battle-map look (Dungeondraft). The party splits at the entrance:
    P1 takes the upper path (mimic chest, secret door, skeleton ambush),
    P2 the lower one, which runs under the title (spike trap). They meet in
    the boss room, where a d20 lands on a natural 20."""
    T = 12.0
    INK, WALL, FLOOR, RED = '#0c0806', '#E9CFA0', '#3a2a1c', '#D9483B'
    s = DEFS
    def lift(t):
        return a('opacity', [(0, .92), (max(t - .25, 0), .92), (t + .35, 0), (10.4, 0), (11.1, .92)], T)
    def room(x, y, w, h):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{FLOOR}" fill-opacity=".55" stroke="{WALL}" stroke-opacity=".75" stroke-width="3"/>'
    def hall(x, y, w, h):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{FLOOR}" fill-opacity=".55"/>'
    def fog_room(x, y, w, h, t):
        return f'<rect x="{x - 4}" y="{y - 4}" width="{w + 8}" height="{h + 8}" rx="4" fill="{INK}">{lift(t)}</rect>'
    def fog_hall(x, y, w, h, t):
        if h == 32: y, h = y + 4, h - 8
        else: x, w = x + 4, w - 8
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{INK}">{lift(t)}</rect>'
    def bang(x, y, t, col=GOLD):
        return (f'<text x="{x}" y="{y}" font-size="22" font-weight="900" font-family="Inter,Arial" text-anchor="middle" fill="{col}">!'
                f'{a("opacity", [(0, 0), (t - .01, 0), (t, 1), (t + .6, 1), (t + .8, 0)], T)}</text>')
    def burst(x, y, t, col):
        out = ''
        for k in range(8):
            ang = k / 8 * math.tau
            out += f'<circle cx="{x}" cy="{y}" r="2.5" fill="{col}">{a("cx", [(0, x), (t, x), (t + .35, x + 26 * math.cos(ang))], T)}{a("cy", [(0, y), (t, y), (t + .35, y + 26 * math.sin(ang))], T)}{a("opacity", [(0, 0), (t - .01, 0), (t, 1), (t + .35, 0)], T)}</circle>'
        return out
    def slash(cx, cy, ang, t):
        r = 30
        a0, a1 = math.radians(ang - 55), math.radians(ang + 55)
        d = f'M{cx + r * math.cos(a0):.1f},{cy + r * math.sin(a0):.1f} A{r},{r} 0 0 1 {cx + r * math.cos(a1):.1f},{cy + r * math.sin(a1):.1f}'
        return f'<path d="{d}" fill="none" stroke="#E6FFFB" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1">{a("stroke-dashoffset", [(0, 1), (t, 1), (t + .14, 0)], T)}{a("opacity", [(0, 0), (t - .01, 0), (t, 1), (t + .2, 1), (t + .35, 0)], T)}</path>'
    def foe(x, y, r, letter, t_in, t_die, pop=True):
        sc = (f'<animateTransform attributeName="transform" type="scale" additive="sum" dur="{T:g}s" repeatCount="indefinite" '
              f'keyTimes="0;{t_in / T:.4f};{(t_in + .25) / T:.4f};1" values="0;0;1;1"/>') if pop else ''
        return (f'<g>{a("opacity", [(0, 0), (t_in - .05, 0), (t_in, 1), (t_die, 1), (t_die + .25, 0)], T)}'
                f'<g transform="translate({x},{y})"><g>{sc}<circle r="{r * 2.2}" fill="url(#gRed)" opacity=".55"/>'
                f'<circle r="{r}" fill="#B23A2E" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5"/>'
                f'<text font-size="13" font-weight="900" font-family="Inter,Arial" text-anchor="middle" dominant-baseline="central" fill="#0b0f14">{letter}</text></g></g></g>')

    # ---- lower path, under the title: drawn under the shade ----
    under_halls = [((160, 160, 32, 96), .8), ((288, 352, 128, 32), 2.2)]
    under_rooms = [((96, 256, 192, 160), 1.4), ((416, 288, 224, 144), 2.6)]
    for r, _ in under_halls: s += hall(*r)
    for r, _ in under_rooms: s += room(*r).replace('stroke-opacity=".75"', 'stroke-opacity="1"')   # brighter: it sits under the shade
    s += f'<circle cx="528" cy="336" r="10" fill="none" stroke="{WALL}" stroke-opacity=".45" stroke-dasharray="3 4"/>'
    for r, t in under_rooms: s += fog_room(*r, t)
    for r, t in under_halls: s += fog_hall(*r, t)
    s += '@@OVER@@'

    # ---- upper path and the right side ----
    halls = [((256, 80, 96, 32), .9), ((512, 80, 128, 32), 3.0), ((1120, 144, 64, 32), 6.0),
             ((640, 352, 128, 32), 3.6), ((960, 320, 224, 32), 5.4)]
    rooms = [((352, 32, 160, 128), 1.2), ((928, 32, 192, 160), 4.7), ((768, 256, 192, 160), 3.9), ((1184, 128, 224, 256), 6.3)]
    for r, _ in halls: s += hall(*r)
    s += room(96, 32, 160, 128)                     # entrance, always lit
    for r, _ in rooms: s += room(*r)
    # R2 is drawn wall by wall: its right wall hides a secret door
    s += hall(640, 32, 192, 128).replace('/>', ' rx="2"/>')
    s += f'<path d="M832,112 L832,160 L640,160 L640,32 L832,32 L832,80" fill="none" stroke="{WALL}" stroke-opacity=".75" stroke-width="3"/>'
    s += f'<rect x="832" y="80" width="96" height="32" fill="{FLOOR}" fill-opacity=".55" stroke="{GOLD}" stroke-opacity=".6" stroke-dasharray="4 5"/>'
    s += f'<line x1="832" y1="78" x2="832" y2="114" stroke="{WALL}" stroke-opacity=".75" stroke-width="3">{a("opacity", [(0, 1), (4.0, 1), (4.3, 0), (11.0, 0), (11.01, 1)], T)}</line>'
    s += f'<line x1="832" y1="78" x2="832" y2="114" stroke="{GOLD}" stroke-width="5" stroke-linecap="round">{a("opacity", [(0, 0), (3.7, 0), (3.85, 1), (4.3, 0)], T)}</line>'
    s += f'<rect x="704" y="64" width="32" height="32" rx="3" fill="none" stroke="{WALL}" stroke-opacity=".5"/>'
    # mimic: a chest in R1 that bites back
    mx, my = 480, 96
    s += (f'<g>{a("opacity", [(0, 1), (2.5, 1), (2.7, 0), (11.0, 0), (11.01, 1)], T)}'
          f'<rect x="{mx - 14}" y="{my - 11}" width="28" height="22" rx="3" fill="#6b4a1f" stroke="{GOLD}" stroke-width="1.5">{a("fill", [(0, "#6b4a1f"), (1.55, "#6b4a1f"), (1.6, "#8f2a20")], T, mode="discrete")}</rect>'
          f'<line x1="{mx - 14}" y1="{my - 3}" x2="{mx + 14}" y2="{my - 3}" stroke="{GOLD}" stroke-width="1.5"/>'
          f'<polyline points="{mx - 12},{my - 3} {mx - 8},{my + 4} {mx - 4},{my - 3} {mx},{my + 4} {mx + 4},{my - 3} {mx + 8},{my + 4} {mx + 12},{my - 3}" fill="none" stroke="#FFF6DC" stroke-width="1.5">'
          f'{a("opacity", [(0, 0), (1.55, 0), (1.6, 1)], T)}</polyline></g>')
    # spike trap in R6, on P2's way
    for k in range(3):
        tx, ty = 816 + 32 * k, 352
        s += (f'<g>{a("opacity", [(0, .0), (4.25, 0), (4.3, 1), (4.9, .45), (10.4, .45), (10.6, 0)], T)}'
              f'<rect x="{tx + 2}" y="{ty + 2}" width="28" height="28" rx="2" fill="{RED}" fill-opacity=".2"/>'
              + ''.join(f'<path d="M{tx + dx},{ty + 24} L{tx + dx + 4},{ty + 10} L{tx + dx + 8},{ty + 24} Z" fill="{RED}" fill-opacity=".85"/>' for dx in (4, 12, 20))
              + '</g>')
    # foes revealed with their room: skeleton ambush in R3, the boss
    s += foe(1056, 96, 14, 'S', 4.85, 5.55)
    s += foe(1344, 256, 22, 'B', 6.3, 8.4, pop=False)
    for r, t in rooms: s += fog_room(*r, t)
    for r, t in halls: s += fog_hall(*r, t)
    s += fog_room(640, 32, 192, 128, 3.2)
    s += f'<rect x="834" y="76" width="94" height="40" fill="{INK}">{lift(4.1)}</rect>'   # secret passage: hide its outline too

    # ---- the party ----
    p1 = [(0, 160, 96), (.6, 160, 96), (1.5, 432, 96), (1.75, 400, 96), (2.2, 400, 96), (2.35, 448, 96), (2.8, 448, 96),
          (3.6, 736, 96), (4.3, 736, 96), (5.0, 976, 112), (5.8, 976, 112), (6.2, 1088, 160), (6.8, 1248, 192), (10.8, 1248, 192), (11.2, 160, 96)]
    p2 = [(0, 208, 96), (.6, 208, 96), (1.0, 176, 208), (1.7, 192, 336), (2.0, 192, 336), (2.4, 320, 368), (3.0, 528, 368), (3.3, 528, 368),
          (4.25, 832, 368), (4.45, 848, 336), (4.65, 880, 344), (5.4, 880, 344), (5.6, 944, 336), (6.6, 1248, 320), (10.8, 1248, 320), (11.2, 208, 96)]
    vis = a('opacity', [(0, 1), (10.4, 1), (10.7, 0), (11.4, 0), (11.8, 1)], T)
    for route, lbl in ((p1, 'P1'), (p2, 'P2')):
        s += (f'<g>{vis}<circle r="64" fill="url(#gWarm)" opacity=".3">{move(route, T)}</circle>'
              f'<circle r="14" fill="{TEAL}" stroke="#0b0f14" stroke-opacity=".6" stroke-width="1.5">{move(route, T)}</circle>'
              f'<text font-size="11" font-weight="900" font-family="Inter,Arial" text-anchor="middle" dominant-baseline="central" fill="#0b0f14">'
              f'{a("x", [(t, x) for t, x, y in route], T, spline=EASE)}{a("y", [(t, y) for t, x, y in route], T, spline=EASE)}{lbl}</text></g>')
    # surprise beats
    s += bang(400, 68, 1.6) + slash(400, 96, 0, 2.3) + burst(mx, my, 2.5, '#FFB4A8')
    s += f'<text x="832" y="66" font-size="16" fill="{GOLD}" text-anchor="middle">✦{a("opacity", [(0, 0), (3.8, 0), (3.9, 1), (4.5, 0)], T)}</text>'
    s += bang(976, 84, 4.95) + slash(976, 112, -20, 5.4) + burst(1056, 96, 5.55, '#FFB4A8')
    s += bang(832, 340, 4.3)
    # the roll: a d20 between the party lands on a natural 20, the boss falls
    t_roll, t_crit = 7.0, 7.8
    hx, hy, R = 1248, 256, 30
    hexp = ' '.join(f'{hx + R * math.cos(math.radians(90 + 60 * k)):.1f},{hy + R * math.sin(math.radians(90 + 60 * k)):.1f}' for k in range(6))
    s += (f'<g>{a("opacity", [(0, 0), (t_roll, 0), (t_roll + .2, 1), (10.2, 1), (10.6, 0)], T)}'
          f'<animateTransform attributeName="transform" type="rotate" dur="{T:g}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;{t_roll / T:.4f};{t_crit / T:.4f};1" '
          f'values="-540 {hx} {hy};-540 {hx} {hy};0 {hx} {hy};0 {hx} {hy}" keySplines="0 0 1 1;.2 .7 .3 1;0 0 1 1"/>'
          f'<polygon points="{hexp}" fill="#141012" fill-opacity=".9" stroke="{GOLD}" stroke-width="2.5"/>'
          f'<text x="{hx}" y="{hy + 7}" font-size="20" font-weight="900" font-family="Inter,Arial" text-anchor="middle" fill="{GOLD}">20</text></g>')
    s += f'<circle cx="{hx}" cy="{hy}" fill="none" stroke="{GOLD}" stroke-width="2.5">{a("r", [(0, 28), (t_crit, 28), (t_crit + .8, 84)], T)}{a("opacity", [(0, 0), (t_crit - .01, 0), (t_crit, 1), (t_crit + .8, 0)], T)}</circle>'
    s += slash(1248, 192, 30, 8.1) + slash(1248, 320, -30, 8.2) + burst(1344, 256, 8.4, '#FFE6B0') + burst(1344, 256, 8.45, GOLD)
    return s


SCENES = {'blight': blight, 'fable-pushpull': fable_pushpull, 'hotwheels': hotwheels, 'paw-notes': paw_notes, 'ship-factory': ship_factory, 'ship-stealth': ship_stealth, 'dnd-dungeon': dnd_dungeon, 'dnd-multipath': dnd_multipath}


def header_scene(name):
    """Return (back_svg, over_svg) markup for a scene id."""
    svg = SCENES[name]()
    back, _, over = svg.partition('@@OVER@@')
    attrs = f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true" focusable="false"'
    out_back = f'<svg class="cf-hs__scene cf-hs__scene--back" {attrs}>{back}</svg>'
    out_over = f'<svg class="cf-hs__scene cf-hs__scene--over" {attrs}>{DEFS}{over}</svg>' if over else ''
    return out_back, out_over
