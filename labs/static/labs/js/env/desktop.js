/* ==========================================================================
   VirtualDesktop — tiny window manager for the simulated lab machine.
   Reusable by every lab: windows are `.vm-window[data-app]`, launchers are
   `[data-open="<app>"]`, window buttons are `[data-win="min|max|close"]`.
   ========================================================================== */
(function () {
  'use strict';

  class VirtualDesktop {
    constructor(root) {
      this.root = root;
      this.desktop = root.querySelector('#vm-desktop');
      this.windows = {};
      this.z = 10;
      this.listeners = {};
      root.querySelectorAll('.vm-window').forEach((w) => {
        this.windows[w.dataset.app] = w;
        this._wire(w);
      });
      root.querySelectorAll('[data-open]').forEach((el) => {
        el.addEventListener('click', () => this.open(el.dataset.open));
      });
      this._clock();
    }

    on(evt, fn) { (this.listeners[evt] ||= []).push(fn); }
    emit(evt, data) { (this.listeners[evt] || []).forEach((fn) => fn(data)); }

    boot(done) {
      const overlay = this.root.querySelector('#vm-boot');
      if (!overlay || this.booted) { this.booted = true; done && done(); return; }
      setTimeout(() => {
        overlay.style.transition = 'opacity .35s';
        overlay.style.opacity = '0';
        setTimeout(() => { overlay.remove(); this.booted = true; done && done(); }, 350);
      }, 2300);
    }

    open(app) {
      const w = this.windows[app];
      if (!w) return;
      const wasHidden = w.classList.contains('is-hidden');
      w.classList.remove('is-hidden');
      if (wasHidden) {
        w.classList.add('is-opening');
        setTimeout(() => w.classList.remove('is-opening'), 200);
        this.emit('open', app);
      }
      this.focus(app);
      this._taskbar();
    }

    focus(app) {
      const w = this.windows[app];
      if (!w) return;
      w.style.zIndex = ++this.z;
      this.emit('focus', app);
    }

    close(app) {
      const w = this.windows[app];
      if (!w) return;
      w.classList.add('is-hidden');
      this.emit('close', app);
      this._taskbar();
    }

    minimize(app) {
      const w = this.windows[app];
      w && w.classList.add('is-hidden');
      this._taskbar();
    }

    toggleMax(app) {
      const w = this.windows[app];
      w && w.classList.toggle('is-max');
    }

    _taskbar() {
      this.root.querySelectorAll('.vm-task').forEach((t) => {
        const w = this.windows[t.dataset.open];
        t.classList.toggle('is-running', !!w && !w.classList.contains('is-hidden'));
      });
    }

    _wire(w) {
      const app = w.dataset.app;
      w.addEventListener('mousedown', () => this.focus(app), true);
      w.querySelectorAll('[data-win]').forEach((b) => {
        b.addEventListener('click', (e) => {
          e.stopPropagation();
          const a = b.dataset.win;
          if (a === 'close') this.close(app);
          else if (a === 'min') this.minimize(app);
          else this.toggleMax(app);
        });
      });

      // Drag by title bar
      const bar = w.querySelector('.vm-titlebar');
      bar.addEventListener('dblclick', () => this.toggleMax(app));
      bar.addEventListener('pointerdown', (e) => {
        if (e.target.closest('[data-win], [data-term-copy]') || w.classList.contains('is-max')) return;
        this._drag(e, w, (dx, dy, start) => {
          const area = this.desktop.getBoundingClientRect();
          const left = Math.min(Math.max(start.left + dx, -w.offsetWidth + 80), area.width - 80);
          const top = Math.min(Math.max(start.top + dy, 0), area.height - 36);
          w.style.left = left + 'px';
          w.style.top = top + 'px';
        });
      });

      // Resize from bottom-right corner
      const grip = w.querySelector('.vm-resize');
      grip && grip.addEventListener('pointerdown', (e) => {
        e.stopPropagation();
        this._drag(e, w, (dx, dy, start) => {
          w.style.width = Math.max(280, start.width + dx) + 'px';
          w.style.height = Math.max(180, start.height + dy) + 'px';
        });
      });
    }

    _drag(e, w, move) {
      e.preventDefault();
      const start = { x: e.clientX, y: e.clientY, left: w.offsetLeft, top: w.offsetTop, width: w.offsetWidth, height: w.offsetHeight };
      this.root.classList.add('is-dragging');
      const onMove = (ev) => move(ev.clientX - start.x, ev.clientY - start.y, start);
      const onUp = () => {
        this.root.classList.remove('is-dragging');
        window.removeEventListener('pointermove', onMove);
        window.removeEventListener('pointerup', onUp);
      };
      window.addEventListener('pointermove', onMove);
      window.addEventListener('pointerup', onUp);
    }

    _clock() {
      const el = this.root.querySelector('#vm-clock');
      if (!el) return;
      const tick = () => {
        const d = new Date();
        el.textContent = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
      };
      tick();
      setInterval(tick, 10000);
    }
  }

  window.VirtualDesktop = VirtualDesktop;
})();
