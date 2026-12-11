/* CF.Media: clips on project pages.
   Videos marked data-cf-autoplay only play while they are on screen, so a page
   with many clips does not decode them all at once. With reduced motion they
   never autoplay: they show their first frame with controls instead. */
(function () {
  var CF = window.CF = window.CF || {};
  CF.Media = {
    mount: function (root) {
      var vids = Array.prototype.slice.call((root || document).querySelectorAll('video[data-cf-autoplay]'));
      if (!vids.length) return;
      var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (reduce || !('IntersectionObserver' in window)) {
        vids.forEach(function (v) { v.controls = true; });
        if (!reduce) vids.forEach(function (v) { v.play().catch(function () {}); });
        return;
      }
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) e.target.play().catch(function () {});
          else e.target.pause();
        });
      }, { threshold: 0.25 });
      vids.forEach(function (v) { io.observe(v); });
    }
  };
  CF.Media.mount(document);
})();
