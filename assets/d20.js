// Fun-fact d20 for the home page. Mounted into #d20-slot after each template render.
(function () {
  const TIERS = {
    fail:  { label: 'NAT 1 · CRITICAL FAIL', color: '#ef4444' },
    lore:  { label: 'LORE CHECK', color: '#a78bfa' },
    skill: { label: 'SKILL CHECK · PASSED', color: '#2EC4B6' },
    crit:  { label: 'NAT 20 · CRITICAL HIT!', color: '#f5c26b' }
  };
  const FACTS = {
    fail: [
      { t: 'The die rolled off the table. The DM grants one free reroll.' },
      { t: 'A natural 1. Even the dice need a coffee break. Roll again.' }
    ],
    lore: [
      { t: 'Runs a home D&D campaign and tests puzzle ideas on very honest players.', link: 'about.html', cta: 'Outside work' },
      { t: 'Years of improv theatre: handy for pitching ideas and running reviews.', link: 'about.html', cta: 'Outside work' },
      { t: 'Coordinated his college improv committee. Meetings were never boring.', link: 'about.html', cta: 'Outside work' },
      { t: 'Has given level design talks at NAD-UQAC and Cégep de Bois-de-Boulogne.', link: 'about.html', cta: 'Outside work' },
      { t: 'If a room of grey cubes excites the team, he knows he is on the right track.' },
      { t: 'Maps his D&D dungeons in Dungeondraft, with the same rigour as a work level.', link: 'about.html', cta: 'Outside work' }
    ],
    skill: [
      { t: 'Level design on Fable (2027), in co-development with Playground Games.', link: 'fable.html', cta: 'Fable project' },
      { t: 'Designed race tracks, puzzles and toy-based track pieces for Hot Wheels Unlimited.', link: 'hot-wheels-unlimited.html', cta: 'Hot Wheels Unlimited project' },
      { t: 'Storm, the VR ride he designed for, runs in 200+ locations.', link: 'storm.html', cta: 'Storm project' },
      { t: 'Designed open-world activities for four-year-olds in PAW Patrol Rescue World.', link: 'paw-patrol-rescue-world.html', cta: 'PAW Patrol project' },
      { t: 'Delivered about 50 puzzle prototypes as lead level designer.', link: '#sheet', cta: 'Puzzle design skill' },
      { t: 'Built LD pipelines and tools that directors approved for the whole team.', link: '#party', cta: 'Leadership' },
      { t: 'Senior level designer at Behaviour Interactive, on Blight: Survival.', link: 'resume.html', cta: 'Resume' }
    ],
    crit: [
      { t: 'Lead Level Designer at Eidos-Montréal: owned the level design vision and coached the team.', link: 'resume.html', cta: 'Career path' }
    ]
  };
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
          <linearGradient id="d20o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5ED6CB"/><stop offset="1" stop-color="#0E6B63"/></linearGradient>
          <linearGradient id="d20g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde68a"/><stop offset="1" stop-color="#b45309"/></linearGradient>
          <linearGradient id="d20x" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6b7280"/><stop offset="1" stop-color="#1f2937"/></linearGradient>
        </defs>
        <polygon class="d20body-poly" points="50,2 96,29 96,83 50,110 4,83 4,29" fill="url(#d20o)"/>
        <polygon points="50,24 82,76 18,76" fill="#ffffff22"/>
        <g stroke="#12161f" stroke-opacity=".45" stroke-width="1.4" fill="none"><polygon points="50,24 82,76 18,76"/><path d="M50,2L50,24M4,29L50,24L96,29M96,29L82,76L96,83M82,76L50,110L18,76M4,29L18,76L4,83"/></g>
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
    <div class="seg" style="flex:1"><b style="background:#ef4444">1</b><span>OOPS</span></div>
    <div class="seg" style="flex:8"><b style="background:#a78bfa">2–9</b><span>LORE</span></div>
    <div class="seg" style="flex:10"><b style="background:#2EC4B6">10–19</b><span>SKILLS</span></div>
    <div class="seg" style="flex:1"><b style="background:#f5c26b">20</b><span>CRIT</span></div>
    <i class="d20mark" aria-hidden="true"></i>
  </div>
</div>`;

  const $ = s => card.querySelector(s);
  const die = $('.d20die'), num = $('.d20num'), poly = $('.d20body-poly');
  const label = $('.d20label'), fact = $('.d20fact'), link = $('.d20link'), intro = $('.d20intro');
  let busy = false;
  const bar = $('.d20bar'), mark = $('.d20mark'), segs = [...card.querySelectorAll('.d20bar .seg')];
  const segOf = n => n === 1 ? 0 : n <= 9 ? 1 : n <= 19 ? 2 : 3;
  function setMark(n, landed) {
    bar.classList.add('active');
    bar.classList.toggle('landed', !!landed);
    mark.style.left = ((n - 0.5) / 20 * 100) + '%';
    mark.style.background = landed ? TIERS[tierOf(n)].color : '#fff';
    segs.forEach((g, i) => { const on = i === segOf(n); g.classList.toggle('on', on); g.querySelector('b').style.boxShadow = landed && on ? '0 0 16px ' + TIERS[tierOf(n)].color : ''; });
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
    const r = pick(), tier = tierOf(r);
    recent.push(r); if (recent.length > 5) recent.shift();
    sinceCrit = r === 20 ? 0 : sinceCrit + 1;
    const list = FACTS[tier];
    let k = Math.floor(Math.random() * list.length);
    if (list.length > 1 && k === last[tier]) k = (k + 1) % list.length;
    last[tier] = k;
    const f = list[k];

    // 1. tumble while numbers flicker
    die.classList.remove('rolling'); void die.offsetWidth; die.classList.add('rolling');
    if (!reduce) {
      let t = 0, step = 55;
      while (t < 1000) { const fl = 1 + Math.floor(Math.random() * 20); num.textContent = fl; setMark(fl); await wait(step); t += step; step *= 1.12; }
    }
    die.classList.remove('rolling');

    // 2. result pops in big, then settles into the face
    num.textContent = r;
    setMark(r, true);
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
