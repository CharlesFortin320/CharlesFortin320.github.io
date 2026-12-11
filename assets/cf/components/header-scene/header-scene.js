/* CF.HeaderScene: the scene SVGs are built at build time (scenes.py) and play
   with SMIL on their own. This only manages them:
   - load: the scene stays hidden (CSS) until it is placed and restarted at 0,
     then .is-ready fades it in, so no half-built frame flashes on load
   - reduced motion: jump to a readable still frame (data-still, seconds) and pause
   - layout: under 1440 px, slide the scene left by a whole number of grid
     cells so its centre stays on screen (grid and scene share --cf-hs-x)
   - off screen: pause, so a long page does not keep animating its header */
(function () {
  var CF = window.CF = window.CF || {};
  CF.HeaderScene = {
    mount: function (root) {
      var svgs = root.querySelectorAll('.cf-hs__scene');
      if (!svgs.length) return;
      var W = 1440, CELL = 32;
      var place = function () {
        var over = Math.max(0, W - root.clientWidth);
        root.style.setProperty('--cf-hs-x', -Math.round(over / 2 / CELL) * CELL + 'px');
      };
      place();
      window.addEventListener('resize', place);
      // reveal only once the art is placed and its first real frame is drawn
      var reveal = function () {
        requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('is-ready'); }); });
      };
      if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) {
        var still = parseFloat(root.getAttribute('data-still')) || 0;
        svgs.forEach(function (s) { s.setCurrentTime(still); s.pauseAnimations(); });
        reveal();
        return;
      }
      // start every scene from 0 at the moment it appears, in sync
      svgs.forEach(function (s) { s.setCurrentTime(0); });
      reveal();
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) {
          es.forEach(function (e) {
            svgs.forEach(function (s) { e.isIntersecting ? s.unpauseAnimations() : s.pauseAnimations(); });
          });
        }).observe(root);
      }
    }
  };
  document.querySelectorAll('.cf-hs').forEach(CF.HeaderScene.mount);
})();
