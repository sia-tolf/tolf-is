(() => {
  'use strict';
  // The support provider accepts embedding on the project domain only.
  // A separate tab lets the caller keep its setup form open.
  if (location.hash === '#support') {
    const fallback = setTimeout(() => {
      if (location.hash === '#support') {
        location.replace('https://vpn.tolf.is/' + document.documentElement.lang + '/contact.html');
      }
    }, 12000);
    window.addEventListener('chatwoot:ready', () => {
      if (location.hash !== '#support') return;
      requestAnimationFrame(() => {
        if (typeof window.$chatwoot?.toggle !== 'function') return;
        window.$chatwoot.toggle('open');
        clearTimeout(fallback);
        history.replaceState(history.state, '', location.pathname + location.search);
      });
    }, {once:true});
  }
  const api = 'https://api.tolf.is';
  const lang = document.documentElement.lang;
  const url = new URL(location.href);
  const atRoot = ['/', '/index.html'].includes(url.pathname);
  const languages = ['en', 'ru', 'lv'];
  const request = url.searchParams.get('lang');
  const pref = 'tolf-manual-language';
  const ref = url.searchParams.get('ref');
  let chosen = false;
  url.searchParams.delete('lang');
  url.searchParams.delete('ui');
  function select(language) {
    if (chosen || !atRoot || !languages.includes(language)) return;
    url.pathname = '/' + language + '/';
    location.replace(url.pathname + url.search + url.hash);
  }
  async function chooseCountry() {
    try {
      const explicit = localStorage.getItem(pref);
      if (languages.includes(explicit)) return select(explicit);
      const legacy = localStorage.getItem('tolf-language');
      if (legacy === 'ru' || legacy === 'lv') return select(legacy);
    } catch {}
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 2500);
    try {
      const r = await fetch(api + '/client-country', {cache:'no-store', credentials:'omit', signal:controller.signal});
      if (!r.ok) return;
      const { countryCode } = await r.json();
      if (countryCode === 'LV') select('lv');
      if (['RU','UA','KZ','BY'].includes(countryCode)) select('ru');
    } catch {} finally { clearTimeout(timeout); }
  }
  if (atRoot && languages.includes(request)) return select(request);
  if (url.search !== location.search) history.replaceState(null, '', url.pathname + url.search + url.hash);
  for (const link of document.querySelectorAll('[data-lang]')) {
    link.search = url.search;
    link.hash = url.hash;
    link.addEventListener('click', () => {
      chosen = true;
      try { localStorage.setItem(pref, link.dataset.lang); } catch {}
    });
  }
  if (atRoot) chooseCountry();
  if (/^[A-Za-z0-9_-]{24}$/.test(ref || '')) {
    for (const link of document.querySelectorAll('[data-route="vpn"],[data-route="account-signin"]')) {
      const target = new URL(link.href);
      target.searchParams.set('ref', ref);
      link.href = target.href;
    }
  }
  document.getElementById('year').textContent = String(new Date().getFullYear());
  const menu = document.querySelector('.footer-menu-toggle');
  const footer = document.querySelector('.footer-inner');
  function menuOpen(open) {
    footer.classList.toggle('menu-open', open);
    menu.setAttribute('aria-expanded', String(open));
  }
  const links = document.getElementById('footer-links');
  function fitFooter() {
    // Measure the actual labels, including the browser's font and text scaling.
    if (footer.clientWidth > 700) {
      footer.classList.remove('has-footer-menu');
      for (const size of ['normal', 'medium', 'compact']) {
        footer.dataset.row = size;
        if (links.scrollWidth <= links.clientWidth) {
          menuOpen(false);
          return;
        }
      }
    }
    delete footer.dataset.row;
    footer.classList.add('has-footer-menu');
  }
  fitFooter();
  if (window.ResizeObserver) new ResizeObserver(fitFooter).observe(footer.parentElement);
  else window.addEventListener('resize', fitFooter);
  document.fonts?.ready.then(fitFooter);
  menu.onclick = () => menuOpen(!footer.classList.contains('menu-open'));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && footer.classList.contains('menu-open')) { menuOpen(false); menu.focus(); }
  });
  document.addEventListener('click', e => { if (!footer.contains(e.target)) menuOpen(false); });
  window.TolfAccountEntry.start();
})();
