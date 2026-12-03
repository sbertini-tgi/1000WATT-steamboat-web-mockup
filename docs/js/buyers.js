/* Who's Looking Right Now — the arrow buttons page the buyer-card carousel
   one card at a time. The row itself is a native scroll-snap strip, so
   swipe and trackpad scrolling work without this script. */
(function () {
  var row = document.getElementById('buyer-cards');
  if (!row) return;

  function step() {
    var card = row.querySelector('.card');
    if (!card) return row.clientWidth;
    var gap = parseFloat(getComputedStyle(row).columnGap) || 0;
    return card.getBoundingClientRect().width + gap;
  }

  function sync() {
    var max = row.scrollWidth - row.clientWidth - 2;
    document.querySelectorAll('[data-cards]').forEach(function (btn) {
      var atEdge = btn.dataset.cards === 'prev' ? row.scrollLeft <= 2 : row.scrollLeft >= max;
      btn.disabled = atEdge;
    });
  }

  document.querySelectorAll('[data-cards]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      row.scrollBy({ left: (btn.dataset.cards === 'prev' ? -1 : 1) * step(), behavior: 'smooth' });
    });
  });
  row.addEventListener('scroll', sync, { passive: true });
  window.addEventListener('resize', sync);
  sync();
})();
