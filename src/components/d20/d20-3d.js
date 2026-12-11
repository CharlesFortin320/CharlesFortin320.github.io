/* Real 3D d20: icosahedron rendered in SVG, no library.
   D20_3D.mount(svgEl, opts) -> { rollTo(n, ms, done), idle(on) }            */
(function () {
  const P = (1 + Math.sqrt(5)) / 2;
  const V = [[-1, P, 0], [1, P, 0], [-1, -P, 0], [1, -P, 0], [0, -1, P], [0, 1, P], [0, -1, -P], [0, 1, -P], [P, 0, -1], [P, 0, 1], [-P, 0, -1], [-P, 0, 1]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = a => mul(a, 1 / Math.hypot(...a));

  // faces = all vertex triples with edge length 2, wound outward
  const F = [];
  for (let i = 0; i < 12; i++) for (let j = i + 1; j < 12; j++) for (let k = j + 1; k < 12; k++) {
    const e = (a, b) => Math.abs(Math.hypot(...sub(V[a], V[b])) - 2) < 1e-6;
    if (e(i, j) && e(j, k) && e(i, k)) {
      let f = [i, j, k];
      const c = mul(add(add(V[i], V[j]), V[k]), 1 / 3);
      if (dot(cross(sub(V[j], V[i]), sub(V[k], V[i])), c) < 0) f = [i, k, j];
      F.push({ v: f, c, n: norm(c) });
    }
  }
  // numbers: opposite faces sum to 21
  const used = new Set(); let lo = 1;
  F.sort((a, b) => (b.n[1] - a.n[1]) || (b.n[0] - a.n[0]));
  F.forEach((f, i) => {
    if (used.has(i)) return;
    const o = F.findIndex(g => dot(g.n, f.n) < -0.999);
    f.num = lo; F[o].num = 21 - lo; lo++; used.add(i); used.add(o);
  });
  F.forEach(f => { f.up = norm(sub(V[f.v[0]], f.c)); });   // "top" of the number = toward vertex 0

  // quaternions
  const qMul = (a, b) => [a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2], a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1], a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]];
  const qAx = (ax, ang) => { ax = norm(ax); const s = Math.sin(ang / 2); return [Math.cos(ang / 2), ax[0] * s, ax[1] * s, ax[2] * s]; };
  const qRot = (q, v) => { const r = qMul(qMul(q, [0, ...v]), [q[0], -q[1], -q[2], -q[3]]); return [r[1], r[2], r[3]]; };
  const qSlerp = (a, b, t) => {
    let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
    if (d < 0) { b = b.map(x => -x); d = -d; }
    if (d > 0.9995) return norm4(a.map((x, i) => x + (b[i] - x) * t));
    const th = Math.acos(d), s = Math.sin(th);
    return a.map((x, i) => (x * Math.sin((1 - t) * th) + b[i] * Math.sin(t * th)) / s);
  };
  const norm4 = q => { const l = Math.hypot(...q); return q.map(x => x / l); };
  const qFromMat = m => {   // rows m[0..2]
    const t = m[0][0] + m[1][1] + m[2][2]; let q;
    if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [s / 4, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s]; }
    else if (m[0][0] > m[1][1] && m[0][0] > m[2][2]) { const s = Math.sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2; q = [(m[2][1] - m[1][2]) / s, s / 4, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s]; }
    else if (m[1][1] > m[2][2]) { const s = Math.sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2; q = [(m[0][2] - m[2][0]) / s, (m[0][1] + m[1][0]) / s, s / 4, (m[1][2] + m[2][1]) / s]; }
    else { const s = Math.sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2; q = [(m[1][0] - m[0][1]) / s, (m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, s / 4]; }
    return norm4(q);
  };
  // orientation that shows face n to the camera, number upright
  const faceQ = n => {
    const f = F.find(g => g.num === n), w = cross(f.up, f.n);
    return qFromMat([w, f.up, f.n]);
  };

  function mount(svg, o = {}) {
    o = Object.assign({ size: 50, base: [46, 196, 182], trace: true }, o);
    const NS = 'http://www.w3.org/2000/svg';
    svg.setAttribute('viewBox', '-60 -60 120 120');
    svg.innerHTML = `<defs><filter id="d3glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter></defs>
      <g class="d3body"></g><path class="d3hull" fill="none"/><path class="d3trace" fill="none" pathLength="1"/><path class="d3traceglow" fill="none" pathLength="1" filter="url(#d3glow)"/>`;
    const body = svg.querySelector('.d3body'), hull = svg.querySelector('.d3hull'), tr = svg.querySelector('.d3trace'), trg = svg.querySelector('.d3traceglow');
    const S = o.size / Math.hypot(1, P), L = norm([-0.4, 0.7, 1]);
    let q = faceQ(20), idleOn = true, anim = null, t0 = performance.now(), nextNudge = t0 + 1800;

    function project(p) { const k = 7 / (7 - p[2] * 0.5); return [p[0] * S * k, -p[1] * S * k, p[2]]; }

    function draw(qq, now) {
      const R = V.map(v => qRot(qq, v)), Pp = R.map(project);
      let out = '';
      const faces = F.map(f => {
        const n = qRot(qq, f.n);
        return { f, n, z: (R[f.v[0]][2] + R[f.v[1]][2] + R[f.v[2]][2]) / 3 };
      }).filter(x => x.n[2] > 0.02).sort((a, b) => a.z - b.z);
      for (const { f, n } of faces) {
        const lam = Math.max(0, dot(n, L)), k = 0.38 + 0.62 * lam, spec = Math.pow(Math.max(0, n[2] * 0.6 + lam * 0.4), 18) * 60;
        const col = o.base.map(c => Math.min(255, Math.round(c * k + spec)));
        const pts = f.v.map(i => Pp[i][0].toFixed(2) + ',' + Pp[i][1].toFixed(2)).join(' ');
        out += `<polygon points="${pts}" fill="rgb(${col})" stroke="#0B1418" stroke-opacity=".55" stroke-width=".8" stroke-linejoin="round"/>`;
        if (n[2] > 0.25) {   // number, mapped onto the face plane
          const c = project(qRot(qq, f.c)), u = qRot(qq, f.up), w = cross(u, n);
          const s = 0.088 * S * (7 / (7 - c[2] * 0.5));
          const a = w[0] * s, b = -w[1] * s, cc = -u[0] * s, d = u[1] * s;
          const fs = f.num >= 10 ? 8.5 : 10;
          out += `<text transform="matrix(${a.toFixed(3)},${b.toFixed(3)},${cc.toFixed(3)},${d.toFixed(3)},${c[0].toFixed(2)},${c[1].toFixed(2)})" font-size="${fs}" font-weight="900" font-family="Inter,Arial,sans-serif" text-anchor="middle" dominant-baseline="central" fill="#fff" fill-opacity="${Math.min(1, (n[2] - .25) * 2.2).toFixed(2)}">${f.num}${f.num === 6 || f.num === 9 ? '.' : ''}</text>`;
        }
      }
      body.innerHTML = out;
      // silhouette = convex hull of projected vertices
      const pts = Pp.map(p => [p[0], p[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const cr = (O, A, B) => (A[0] - O[0]) * (B[1] - O[1]) - (A[1] - O[1]) * (B[0] - O[0]);
      const lower = [], upper = [];
      for (const p of pts) { while (lower.length >= 2 && cr(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop(); lower.push(p); }
      for (const p of pts.slice().reverse()) { while (upper.length >= 2 && cr(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop(); upper.push(p); }
      const h = lower.slice(0, -1).concat(upper.slice(0, -1));
      // start the hull at its top-most point so the trace does not jump
      let top = 0; h.forEach((p, i) => { if (p[1] < h[top][1]) top = i; });
      const hh = h.slice(top).concat(h.slice(0, top));
      const d = 'M' + hh.map(p => p[0].toFixed(2) + ',' + p[1].toFixed(2)).join(' L') + 'Z';
      hull.setAttribute('d', d);
      if (o.trace) {
        tr.setAttribute('d', d); trg.setAttribute('d', d);
        const off = (-(now / 2600) % 1).toFixed(4);
        tr.style.strokeDashoffset = off; trg.style.strokeDashoffset = off;
      }
    }

    const easeOut = t => 1 - Math.pow(1 - t, 3);
    function frame(now) {
      let qq = q;
      if (anim) {
        const t = Math.min(1, (now - anim.start) / anim.ms), e = easeOut(t);
        const spin = qAx(anim.axis, anim.turns * Math.PI * 2 * (1 - e));
        qq = qMul(spin, qSlerp(anim.from, anim.to, e));
        if (t >= 1) { q = anim.to; const cb = anim.done; anim = null; t0 = now; nextNudge = now + 2600; cb && cb(); qq = q; }
      } else if (idleOn) {
        // gentle sway around the resting face, plus a quick nudge now and then
        const t = (now - t0) / 1000;
        let sway = qMul(qAx([0, 1, 0], Math.sin(t * 0.9) * 0.22), qAx([1, 0, 0], Math.sin(t * 0.7 + 1) * 0.14));
        const nd = now - nextNudge;
        if (nd > 0 && nd < 260) {
          const k = Math.sin(nd / 260 * Math.PI) * Math.sin(nd / 260 * Math.PI * 3);
          sway = qMul(qAx([0.3, 0.2, 1], k * 0.16), sway);
        } else if (nd >= 260) nextNudge = now + 2200 + Math.random() * 1400;
        qq = qMul(sway, q);
      }
      draw(qq, now);
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);

    return {
      rollTo(n, ms = 1600, done) {
        const ax = norm([Math.random() - .5, Math.random() - .5, Math.random() * .4]);
        anim = { from: q, to: faceQ(n), start: performance.now(), ms, axis: ax, turns: 2 + Math.random(), done };
      },
      idle(on) { idleOn = on; },
      faces: F
    };
  }
  window.D20_3D = { mount };
})();
