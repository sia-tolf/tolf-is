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
  menu.onclick = () => menuOpen(!footer.classList.contains('menu-open'));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && footer.classList.contains('menu-open')) { menuOpen(false); menu.focus(); }
  });
  document.addEventListener('click', e => { if (!footer.contains(e.target)) menuOpen(false); });
  const account = document.querySelector('[data-route="account-signin"]');
  const signIn = account.href;
  const logout = document.getElementById('logout');
  const client = document.getElementById('client');
  let run = 0;
  async function updateAccount() {
    const n = ++run;
    let user;
    try {
      const response = await fetch(api + '/me', {credentials:'include',cache:'no-store'});
      if (response.ok) user = await response.json();
    } catch {}
    if (run !== n) return;
    const active = Boolean(user && user.authenticated !== false);
    account.href = active ? 'https://vpn.tolf.is/account/?lang=' + lang : signIn;
    logout.hidden = !active;
    client.hidden = !(active && Number.isSafeInteger(user.number));
    client.textContent = client.hidden ? '' : [user.username, '#' + user.number].filter(Boolean).join(' ');
    account.title = client.textContent;
  }
  logout.onclick = async () => {
    logout.disabled = true;
    try {
      const r = await fetch(api + '/logout', {method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:'{}'});
      if (r.ok || r.status === 401) { window.$chatwoot?.reset(); location.reload(); return; }
      throw new Error();
    } catch {
      logout.disabled = false;
      alert({ru:'Не удалось выйти. Повторите попытку.',en:'Sign-out failed. Try again.',lv:'Neizdevās iziet. Mēģiniet vēlreiz.'}[lang]);
    }
  };
  updateAccount();
  window.addEventListener('pageshow', e => { if (e.persisted) updateAccount(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) updateAccount(); });
})();
