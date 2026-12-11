/* CF.HeaderScene: the scene SVGs are built at build time (scenes.py) and play
   with SMIL on their own. This only manages them:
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
      if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) {
        var still = parseFloat(root.getAttribute('data-still')) || 0;
        svgs.forEach(function (s) { s.setCurrentTime(still); s.pauseAnimations(); });
        return;
      }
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
