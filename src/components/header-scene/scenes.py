"""Header scenes: build-time generator for the animated project headers.

Each scene is an SVG authored on a 1440 x 460 board, in the same 32 px grid as
the page (every resting point, wall and block sits on a grid line). The SVG is
never scaled: header-scene.css centres it and centres the grid the same way, so
both stay locked together at any window width.
A scene returns its markup; the text '@@OVER@@' splits it in two layers:
  back  = drawn under the shade (right-hand art)
  over  = drawn above the shade, under the text (art that lives beside the title)
Approved in the canvas on 2026-12-10: Blight (7 s fight), Fable (push-pull room).
Pure SMIL; header-scene.js only pauses it for reduced motion.
"""
import math
W, H = 1440, 460
TEAL, GOLD = '#2EC4B6', '#F5C26B'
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


SCENES = {'blight': blight, 'fable-pushpull': fable_pushpull}


def header_scene(name):
    """Return (back_svg, over_svg) markup for a scene id."""
    svg = SCENES[name]()
    back, _, over = svg.partition('@@OVER@@')
    attrs = f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true" focusable="false"'
    out_back = f'<svg class="cf-hs__scene cf-hs__scene--back" {attrs}>{back}</svg>'
    out_over = f'<svg class="cf-hs__scene cf-hs__scene--over" {attrs}>{DEFS}{over}</svg>' if over else ''
    return out_back, out_over
