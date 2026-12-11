/* Home page wiring: mounts the hero flowmap. The template runtime re-renders the
   page on state changes, so we re-attach the same layers on every dc:render. */
(function () {
  let data = null, layers = null;
  function attach() {
    const host = document.querySelector('header.cf-hero');
    if (!host || !data || host.querySelector('.cf-flow')) return;
    if (layers) { host.classList.add('cf-flow-host'); host.prepend(layers.back, layers.front); }
    else layers = CF.FlowMap.mount(host, data);
  }
  fetch('assets/cf/data/hero-paths.json').then(r => r.json()).then(d => { data = d; attach(); });
  document.addEventListener('dc:render', attach);
})();
