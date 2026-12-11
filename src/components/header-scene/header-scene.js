/* CF.HeaderScene: the scene SVGs are built at build time (scenes.py) and play
   with SMIL on their own. This only manages them:
   - load: the scene stays hidden (CSS) until its SMIL clock is running (it only
     starts after the document's load event), then it is restarted at 0 and
     .is-ready fades it in, so no un-animated frame flashes on load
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
      // SMIL only starts its timeline once the whole document has loaded (images,
      // iframes...). Before that the art shows its raw, un-animated attributes, so
      // the scene stays hidden until its clock is really running.
      var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      var still = parseFloat(root.getAttribute('data-still')) || 0;
      var started = function () { return svgs[0].getCurrentTime() > 0; };
      var reveal = function () {
        svgs.forEach(function (s) {
          s.setCurrentTime(reduce ? still : 0);   // in sync, from the first frame
          if (reduce) s.pauseAnimations();
        });
        requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('is-ready'); }); });
      };
      var wait = function () { started() ? reveal() : requestAnimationFrame(wait); };
      wait();
      if (reduce) return;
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
