/* ==========================================================================
   CF.D20 widget: "roll for a fact" card. Mounted into #d20-slot.
   Data: CF_D20_FACTS (src/data/d20-facts.js), lines per face 1-20. Colours: core/tokens.css.
   ========================================================================== */
(function () {
  const TIERS = {
    fail:  { label: 'NAT 1 · CRITICAL FAIL', color: 'var(--cf-tier-fail)' },
    lore:  { label: 'LORE CHECK', color: 'var(--cf-tier-lore)' },
    skill: { label: 'SKILL CHECK · PASSED', color: 'var(--cf-tier-skill)' },
    crit:  { label: 'NAT 20 · CRITICAL HIT!', color: 'var(--cf-tier-crit)' }
  };
  const FACTS = window.CF_D20_FACTS;
  const tierOf = r => r === 1 ? 'fail' : r <= 9 ? 'lore' : r <= 19 ? 'skill' : 'crit';
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wait = ms => new Promise(r => setTimeout(r, reduce ? 0 : ms));
  const last = {};
  const recent = [];
  let sinceCrit = 0;
  function pick() {
    if (sinceCrit >= 7 && !recent.includes(20)) return 20;
    const pool = [];
    for (let n = 1; n <= 20; n++) if (!recent.includes(n)) pool.push(n);
    return pool[Math.floor(Math.random() * pool.length)];
  }

  const card = document.createElement('div');
  card.className = 'd20card';
  card.innerHTML = `
<div class="d20body">
  <div class="d20stage">
    <div class="d20rays" aria-hidden="true"></div>
    <button class="d20die" type="button" aria-label="Roll the d20">
      <svg viewBox="0 0 100 112" aria-hidden="true">
        <defs>
          <linearGradient id="d20o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--cf-accent-hi)"/><stop offset="1" style="stop-color:var(--cf-accent-deep)"/></linearGradient>
          <linearGradient id="d20g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--cf-die-crit-hi)"/><stop offset="1" style="stop-color:var(--cf-die-crit-lo)"/></linearGradient>
          <linearGradient id="d20x" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--cf-die-fail-hi)"/><stop offset="1" style="stop-color:var(--cf-die-fail-lo)"/></linearGradient>
        </defs>
        <polygon class="d20body-poly" points="50,2 96,29 96,83 50,110 4,83 4,29" fill="url(#d20o)"/>
        <polygon points="50,24 82,76 18,76" style="fill:color-mix(in srgb,var(--cf-white) 13%,transparent)"/>
        <g style="stroke:var(--cf-bg)" stroke-opacity=".45" stroke-width="1.4" fill="none"><polygon points="50,24 82,76 18,76"/><path d="M50,2L50,24M4,29L50,24L96,29M96,29L82,76L96,83M82,76L50,110L18,76M4,29L18,76L4,83"/></g>
        <text class="d20num" x="50" y="60" text-anchor="middle" dominant-baseline="central">20</text>
      </svg>
    </button>
    <div class="d20bubble" aria-hidden="true">WOMP<br>WOMP</div>
    <div class="d20sparks" aria-hidden="true"></div>
  </div>
  <div class="d20out">
    <div class="d20intro"><div class="d20eyebrow">◆ SKILL CHECK</div><div class="d20title">Roll the d20, learn one thing about me</div><div class="d20hint">Click the die. The higher the roll, the more it's about the job.</div></div>
    <div class="d20label"></div>
    <p class="d20fact" aria-live="polite"></p>
    <a class="d20link" href="#"></a>
  </div>
</div>
<div class="d20foot">
  <div class="d20bar">
    <div class="seg" style="flex:1"><b style="background:var(--cf-tier-fail)">1</b><span>OOPS</span></div>
    <div class="seg" style="flex:8"><b style="background:var(--cf-tier-lore)">2–9</b><span>LORE</span></div>
    <div class="seg" style="flex:10"><b style="background:var(--cf-tier-skill)">10–19</b><span>SKILLS</span></div>
    <div class="seg" style="flex:1"><b style="background:var(--cf-tier-crit)">20</b><span>CRIT</span></div>
    <i class="d20mark" aria-hidden="true"></i>
  </div>
</div>`;

  const $ = s => card.querySelector(s);
  const die = $('.d20die'), num = $('.d20num'), poly = $('.d20body-poly');
  const label = $('.d20label'), fact = $('.d20fact'), link = $('.d20link'), intro = $('.d20intro');
  let busy = false;
  const bar = $('.d20bar'), mark = $('.d20mark'), segs = [...card.querySelectorAll('.d20bar .seg')];
  const segOf = n => n === 1 ? 0 : n <= 9 ? 1 : n <= 19 ? 2 : 3;
  const SWEEP = 250;   // ms, 0 -> result
  const RANGES = [[1, 1], [2, 9], [10, 19], [20, 20]];
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;   // ease-in-out
  const segColor = i => TIERS[['fail', 'lore', 'skill', 'crit'][i]].color;
  function paint(x) {   // x = px from the bar's left edge
    segs.forEach((g, i) => {
      const b = g.querySelector('b'), l = g.offsetLeft, w = g.offsetWidth;
      const p = Math.max(0, Math.min(1, (x - l) / w)) * 100, c = segColor(i);
      b.style.background = `linear-gradient(90deg, ${c} 0 ${p}%, color-mix(in srgb, ${c} 30%, transparent) ${p}% 100%)`;
    });
    mark.style.left = x + 'px';
  }
  function barRolling() {
    bar.classList.remove('landed'); bar.classList.add('rolling');
    segs.forEach((g, i) => { g.classList.remove('on'); const b = g.querySelector('b'); b.style.boxShadow = ''; b.style.background = segColor(i); });
  }
  function barLand(n) {
    const i = segOf(n), [lo, hi] = RANGES[i], g = segs[i];
    const target = g.offsetLeft + g.offsetWidth * (n - lo + 0.5) / (hi - lo + 1);
    mark.style.background = segColor(i);
    bar.classList.remove('rolling'); bar.classList.add('landed');
    const t0 = performance.now(), dur = reduce ? 0 : SWEEP;
    (function step(now) {
      const t = dur ? Math.min(1, (now - t0) / dur) : 1;
      paint(target * ease(t));
      if (t < 1) return requestAnimationFrame(step);
      g.classList.add('on');
      g.querySelector('b').style.boxShadow = '0 0 16px ' + segColor(i);
    })(t0);
  }



  function sparks() {
    const box = $('.d20sparks');
    box.innerHTML = '';
    for (let i = 0; i < 18; i++) {
      const s = document.createElement('i');
      const a = (i / 18) * Math.PI * 2, d = 70 + Math.random() * 40;
      s.style.setProperty('--x', Math.cos(a) * d + 'px');
      s.style.setProperty('--y', Math.sin(a) * d + 'px');
      s.style.animationDelay = Math.random() * 120 + 'ms';
      box.appendChild(s);
    }
  }

  async function roll() {
    if (busy) return;
    busy = true;
    card.classList.remove('is-crit', 'is-fail', 'is-done');
    poly.setAttribute('fill', 'url(#d20o)');
    link.classList.remove('show');
    label.classList.remove('show');
    fact.textContent = '';
    intro.classList.add('gone');
    barRolling();
    const r = pick(), tier = tierOf(r);
    recent.push(r); if (recent.length > 5) recent.shift();
    sinceCrit = r === 20 ? 0 : sinceCrit + 1;
    const list = FACTS[r];                       // one or more lines per face
    const k = list.length > 1 ? ((last[r] ?? -1) + 1) % list.length : 0;   // two lines alternate
    last[r] = k;
    const f = list[k];

    // 1. tumble while numbers flicker
    die.classList.remove('rolling'); void die.offsetWidth; die.classList.add('rolling');
    if (!reduce) {
      let t = 0, step = 55;
      while (t < 1000) { const fl = 1 + Math.floor(Math.random() * 20); num.textContent = fl; await wait(step); t += step; step *= 1.12; }
    }
    die.classList.remove('rolling');

    // 2. result pops in big, then settles into the face
    num.textContent = r;
    barLand(r);
    num.classList.remove('pop'); void num.getBBox(); num.classList.add('pop');
    if (tier === 'crit') { poly.setAttribute('fill', 'url(#d20g)'); card.classList.add('is-crit'); sparks(); }
    if (tier === 'fail') { poly.setAttribute('fill', 'url(#d20x)'); card.classList.add('is-fail'); }
    await wait(520);

    // 3. label, then the fact types itself out
    label.textContent = tier === 'crit' || tier === 'fail' ? TIERS[tier].label : `${r} · ${TIERS[tier].label}`;
    label.style.color = TIERS[tier].color;
    label.classList.add('show');
    await wait(180);
    if (reduce) fact.textContent = f.t;
    else for (const ch of f.t) { fact.textContent += ch; await wait(ch === ' ' ? 8 : 20); }
    if (f.strike) {   // a word crossed out once typed ("picky… scratch that")
      const i = f.t.indexOf(f.strike);
      const s = document.createElement('s'); s.textContent = f.strike;
      fact.replaceChildren(f.t.slice(0, i), s, f.t.slice(i + f.strike.length));
    }

    // 4. link to the matching page
    if (f.link) {
      link.href = f.link;
      link.textContent = 'Click to find out →';
      link.classList.add('show');
    }
    card.classList.add('is-done');
    busy = false;
  }
  die.addEventListener('click', roll);

  function mount() {
    const slot = document.getElementById('d20-slot');
    if (slot && slot.firstChild !== card) slot.replaceChildren(card);
  }
  document.addEventListener('dc:render', mount);
  mount();
})();
