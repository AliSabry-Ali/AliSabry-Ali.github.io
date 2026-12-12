(() => {
  document.documentElement.classList.add('js');
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hover / focus previews on cards.
  $$('a.card, a.hero-card').forEach((card) => {
    const video = card.querySelector('video[data-preview]');
    if (!video || reduced) return;
    let loaded = false;
    const start = () => {
      if (!loaded) { video.src = video.dataset.preview; loaded = true; }
      card.classList.add('is-playing');
      video.play().catch(() => {});
    };
    const stop = () => { card.classList.remove('is-playing'); video.pause(); };
    card.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') start(); });
    card.addEventListener('pointerleave', stop);
    card.addEventListener('focus', start);
    card.addEventListener('blur', stop);
    addEventListener('pagehide', stop);
  });

  // Filter on the work index.
  const grid = document.getElementById('grid');
  if (grid) {
    const cards = $$('.card', grid);
    const chips = $$('.chip');
    const empty = document.querySelector('.empty');
    chips.forEach((chip) => chip.addEventListener('click', () => {
      const f = chip.dataset.filter;
      chips.forEach((c) => c.classList.toggle('is-on', c === chip));
      let shown = 0;
      cards.forEach((c) => {
        const cat = c.closest('.card').dataset.category || '';
        const on = f === 'all' || cat === f;
        c.classList.toggle('is-hidden', !on);
        if (on) shown++;
      });
      if (empty) empty.hidden = shown > 0;
      history.replaceState(null, '', f === 'all' ? location.pathname : '#' + f.replace(/\W+/g, '-'));
    }));
  }

  // Click-to-play on a project page.
  $$('.player .play').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (btn.dataset.external === '1') {
        window.open(btn.dataset.src, '_blank', 'noopener');
        return;
      }
      const video = document.createElement('video');
      video.src = btn.dataset.src;
      video.controls = true;
      video.autoplay = true;
      video.playsInline = true;
      video.preload = 'auto';
      video.setAttribute('aria-label', btn.dataset.title);
      btn.parentElement.replaceChildren(video);
      video.focus();
    });
  });
})();
