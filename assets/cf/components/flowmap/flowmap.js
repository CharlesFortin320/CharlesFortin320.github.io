/* ==========================================================================
   CF.FlowMap: animated level-flow ("molecular map") component.

   Data-driven: give it rooms, side branches and a lock per path; it draws the
   map in the same grammar as a real LD flowchart and plays the critical path.
   Reusable for the home hero (carousel of paths) and for case-study maps.

   CF.FlowMap.mount(host, data, options)
     host     element that will receive the layers (must be position:relative)
     data     { viewBox:[w,h], speed, timing:{fadeIn,hold,fadeOut,gap}, paths:[...] }
     options  { loop:true }   (reserved for later variants)

   Layers produced:  .cf-flow--back   under the content (edges, trail, rooms)
                     .cf-flow--front  over the content, under panels (front rooms, pulse)
   Draw order inside a layer: edges < trail < rooms < labels. The pulse hides while
   it crosses a room, so the path always reads as passing under the icons.
   ========================================================================== */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const SHAPES = {
    circle: '<circle r="17"/>',
    diamond: '<path d="M0,-21 L21,0 L0,21 L-21,0Z"/>',
    heart: '<path d="M0,17 C-8,11 -21,3 -21,-6 C-21,-14 -15,-18 -10,-18 C-5,-18 -1,-14 0,-11 C1,-14 5,-18 10,-18 C15,-18 21,-14 21,-6 C21,3 8,11 0,17Z"/>',
    boss: '<path d="M0,-26 L26,0 L0,26 L-26,0Z"/>'
  };
  const RADIUS = { circle: 17, diamond: 21, heart: 19, boss: 26 };
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const f4 = x => (Math.round(x * 1e4) / 1e4).toString();

  // one SMIL <animate> from a list of [seconds, value] stops, looping over T
  function anim(attr, stops, T, mode = 'linear') {
    if (stops[0][0] > 0) stops = [[0, stops[0][1]], ...stops];
    if (stops[stops.length - 1][0] < T) stops = [...stops, [T, stops[stops.length - 1][1]]];
    const kt = stops.map(s => f4(Math.min(Math.max(s[0] / T, 0), 1))).join(';');
    const vs = stops.map(s => s[1]).join(';');
    return `<animate attributeName="${attr}" dur="${T}s" repeatCount="indefinite" calcMode="${mode}" keyTimes="${kt}" values="${vs}"/>`;
  }
  function edge(p, q, r1, r2) {
    const d = dist(p, q), ux = (q[0] - p[0]) / d, uy = (q[1] - p[1]) / d;
    return `M${Math.round(p[0] + ux * r1)},${Math.round(p[1] + uy * r1)} L${Math.round(q[0] - ux * r2)},${Math.round(q[1] - uy * r2)}`;
  }
  const label = (t, type, cls) => `<text class="${cls}" y="${type === 'heart' ? -1 : 3.5}" font-size="${type === 'boss' ? 8 : 9.5}">${t}</text>`;
  const room = (r, cls, inner = '') => `<g transform="translate(${r.x},${r.y})"><g class="${cls}">${inner}${SHAPES[r.type]}${label(r.id, r.type, cls.includes('is-lit') ? 'cf-flow__lbl is-on' : 'cf-flow__lbl')}</g></g>`;
  const lockIcon = (x, y, inner = '') => `<g transform="translate(${x},${y})"><circle class="cf-flow__lockbg" r="11"/><rect x="-6" y="-2" width="12" height="9" rx="2"/><path d="M-4,-2 V-6 A4,4 0 0 1 4,-6 V-2" fill="none">${inner}</path></g>`;

  function timeline(data) {
    const { fadeIn, hold, fadeOut, gap } = data.timing;
    let t = 0;
    const out = data.paths.map(p => {
      const pts = p.rooms.map(r => [r.x, r.y]);
      const cum = [0];
      for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + dist(pts[i - 1], pts[i]));
      const w = { p, pts, cum, start: t, t0: t + fadeIn };
      w.t1 = w.t0 + cum[cum.length - 1] / data.speed;
      w.hold = w.t1 + hold; w.end = w.hold + fadeOut;
      w.arrive = cum.map(c => w.t0 + c / data.speed);
      t = w.end + gap;
      return w;
    });
    return { windows: out, T: Math.round(t * 100) / 100 };
  }

  function render(data) {
    const { windows, T } = timeline(data);
    let back = `<defs><marker id="cf-flow-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="cf-flow__arrow" d="M0,1 L9,5 L0,9z"/></marker>
      <radialGradient id="cf-flow-glow"><stop offset="0" style="stop-color:var(--cf-accent-pale)"/><stop offset=".35" class="cf-flow__glowmid"/><stop offset="1" class="cf-flow__glowend"/></radialGradient></defs>`;
    let front = '';
    for (const w of windows) {
      const { p, pts, start, t0, t1, hold, end, arrive } = w;
      const vis = anim('opacity', [[0, 0], [start, 0], [t0, 1], [hold, 1], [end, 0]], T);
      const crit = 'M' + pts.map(q => q.join(',')).join(' L');
      const byId = Object.fromEntries(p.rooms.map(r => [r.id, r]));

      // 1. edges (main + side branches)
      let edges = '';
      p.rooms.forEach((r, i) => {
        if (i === p.rooms.length - 1) return;
        const n = p.rooms[i + 1];
        edges += `<path d="${edge(pts[i], pts[i + 1], RADIUS[r.type] + 4, RADIUS[n.type] + 4)}" marker-end="url(#cf-flow-arr)"/>`;
      });
      for (const s of p.side) {
        const src = byId[s.from];
        edges += `<path class="is-optional" d="${edge([src.x, src.y], [s.x, s.y], RADIUS[src.type] + 4, RADIUS[s.type] + 4)}" marker-end="url(#cf-flow-arr)"/>`;
        byId[s.id] = s;
      }
      back += `<g class="cf-flow__edges">${vis}${edges}</g>`;

      // 2. trail (under every room)
      back += `<path class="cf-flow__trail" d="${crit}" pathLength="1" stroke-dasharray="1 1">${anim('stroke-dashoffset', [[0, 1], [t0, 1], [t1, 0], [end, 0], [end + .01, 1]], T)}${anim('opacity', [[0, 0], [t0 - .01, 0], [t0, 1], [hold, 1], [end, 0]], T)}</path>`;

      // 3. rooms: resting state, then lit state + ring when the pulse arrives
      let rb = `<g class="cf-flow__rooms">${vis}`, rf = `<g class="cf-flow__rooms">${vis}`;
      for (const s of p.side) rb += room(s, `cf-flow__room is-${s.type}`);
      p.rooms.forEach(r => { const g = room(r, `cf-flow__room is-${r.type}`); if (r.layer === 'front') rf += g; else rb += g; });
      rb += lockIcon(p.lock.x, p.lock.y).replace('<g ', '<g class="cf-flow__lock" ');
      rb += '</g>'; rf += '</g>';
      p.rooms.forEach((r, i) => {
        const on = arrive[i], gold = r.type === 'boss';
        const ring = `<circle class="cf-flow__ring${gold ? ' is-gold' : ''}" r="18">${anim('r', [[0, 18], [on, 18], [on + .9, gold ? 44 : 36], [on + .91, 18]], T)}${anim('opacity', [[0, 0], [on, 0], [on + .01, .8], [on + .9, 0]], T)}</circle>`;
        const lit = `<g transform="translate(${r.x},${r.y})">${ring}<g class="cf-flow__room is-lit${gold ? ' is-gold' : ''}">${anim('opacity', [[0, 0], [on, 0], [on + .15, 1], [hold, 1], [end, 0]], T)}${SHAPES[r.type]}${label(r.id, r.type, 'cf-flow__lbl is-on')}</g></g>`;
        if (r.layer === 'front') rf += lit; else rb += lit;
      });
      // lock opens when the pulse reaches it
      const li = p.rooms.findIndex(r => r.id === p.lock.after);
      const tl = t0 + (w.cum[li] + dist(pts[li], [p.lock.x, p.lock.y])) / data.speed;
      rb += `<g class="cf-flow__lock is-open">${anim('opacity', [[0, 0], [tl - .1, 0], [tl, 1], [hold, 1], [end, 0]], T)}${lockIcon(p.lock.x, p.lock.y,
        `<animateTransform attributeName="transform" type="translate" dur="${T}s" repeatCount="indefinite" keyTimes="0;${f4(tl / T)};${f4((tl + .25) / T)};${f4(hold / T)};${f4(end / T)};1" values="0 0;0 0;0 -4;0 -4;0 0;0 0"/>`)}</g>`;
      back += rb; front += rf;

      // 4. pulse: drawn in the front layer, hidden while it crosses a room
      const dip = 26 / data.speed, op = [[0, 0], [t0, 0], [t0 + .01, 1]];
      arrive.forEach((a, i) => { if (i === 0) { op.push([a + dip, 1]); return; } op.push([a - dip, 1], [a - dip + .01, 0], [a + dip - .01, 0], [a + dip, i === arrive.length - 1 ? 0 : 1]); });
      front += `<g class="cf-flow__pulse"><circle r="14" fill="url(#cf-flow-glow)"/><circle class="cf-flow__core" r="3.5"/>
        <animateMotion dur="${T}s" repeatCount="indefinite" path="${crit}" keyPoints="0;0;1;1;0;0" keyTimes="0;${f4(t0 / T)};${f4(t1 / T)};${f4((t1 + .01) / T)};${f4((t1 + .02) / T)};1" calcMode="linear"/>
        ${anim('opacity', op.sort((a, b) => a[0] - b[0]), T)}</g>`;
    }
    return { back, front, T };
  }

  function mount(host, data) {
    const { back, front } = render(data);
    const vb = `0 0 ${data.viewBox[0]} ${data.viewBox[1]}`;
    const mk = (cls, inner) => {
      const s = document.createElementNS(NS, 'svg');
      s.setAttribute('class', 'cf-flow ' + cls); s.setAttribute('viewBox', vb);
      s.setAttribute('aria-hidden', 'true'); s.innerHTML = inner;
      return s;
    };
    const b = mk('cf-flow--back', back), f = mk('cf-flow--front', front);
    host.classList.add('cf-flow-host');
    host.prepend(b, f);
    return { back: b, front: f };
  }

  window.CF = window.CF || {};
  window.CF.FlowMap = { mount, render };
})();
