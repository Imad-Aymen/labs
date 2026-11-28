/* ==========================================================================
   FakeBrowser — a "Firefox" window that maps virtual hostnames
   (e.g. http://fakebank.thm/) onto Django routes served in an iframe
   (e.g. /env/offensive/sim/fakebank/). Unknown hosts show an error page.
   ========================================================================== */
(function () {
  'use strict';

  class FakeBrowser {
    constructor(win, opts) {
      this.win = win;
      this.sites = opts.sites || {};          // { "fakebank.thm": "/env/offensive/sim/fakebank/" }
      this.home = opts.home;
      this.frame = win.querySelector('.browser-frame');
      this.url = win.querySelector('.browser-url');
      this.error = win.querySelector('.browser-error');
      this.current = null;

      win.querySelector('.browser-form').addEventListener('submit', (e) => {
        e.preventDefault();
        this.navigate(this.url.value);
        this.url.blur();
      });
      this.url.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') { e.preventDefault(); this.navigate(this.url.value); this.url.blur(); }
      });
      this.url.addEventListener('focus', () => this.url.select());
      win.querySelectorAll('[data-nav]').forEach((b) => b.addEventListener('click', () => this.nav(b.dataset.nav)));
      this.frame.addEventListener('load', () => this._syncFromFrame());
    }

    /** "fakebank.thm/bank-transfer" -> {virtual:"http://fakebank.thm/bank-transfer", real:"/env/.../bank-transfer"} */
    resolve(input) {
      let raw = (input || '').trim();
      if (!raw) return null;
      if (!/^[a-z]+:\/\//i.test(raw)) raw = 'http://' + raw;
      let u;
      try { u = new URL(raw); } catch (e) { return { virtual: input, host: input, real: null }; }
      const prefix = this.sites[u.hostname.toLowerCase()];
      const virtual = u.protocol + '//' + u.host + u.pathname + u.search;
      if (!prefix || u.protocol !== 'http:') return { virtual, host: u.host, real: null };
      return { virtual, host: u.host, real: prefix + u.pathname.replace(/^\//, '') + u.search };
    }

    navigate(input) {
      const r = this.resolve(input);
      if (!r) return;
      this.url.value = r.virtual;
      if (!r.real) {
        this.error.classList.remove('hidden');
        this.error.querySelector('.browser-error-host').textContent = r.host;
        this.current = r;
        return;
      }
      this.error.classList.add('hidden');
      this.current = r;
      this.frame.src = r.real;
    }

    nav(action) {
      const w = this.frame.contentWindow;
      try {
        if (action === 'back') w.history.back();
        else if (action === 'forward') w.history.forward();
        else if (action === 'reload') this.current && this.current.real ? w.location.reload() : this.navigate(this.url.value);
        else if (action === 'home') this.navigate(this.home);
      } catch (e) { this.navigate(this.home); }
    }

    /** Keep the address bar in sync when the page navigates by itself (links, forms, history). */
    _syncFromFrame() {
      let loc;
      try { loc = this.frame.contentWindow.location; } catch (e) { return; }
      if (!loc || loc.href === 'about:blank') return;
      for (const [host, prefix] of Object.entries(this.sites)) {
        if (loc.pathname.startsWith(prefix)) {
          const rest = loc.pathname.slice(prefix.length);
          this.url.value = 'http://' + host + '/' + rest + loc.search;
          this.error.classList.add('hidden');
          this.current = { virtual: this.url.value, real: loc.pathname + loc.search };
          document.dispatchEvent(new CustomEvent('lab:page', { detail: { url: this.url.value } }));
          return;
        }
      }
    }
  }

  window.FakeBrowser = FakeBrowser;
})();
