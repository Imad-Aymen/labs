/* ==========================================================================
   TabbedWorkspace — remote-workstation style environment (Defensive lab).
   Each tool is a same-origin Django page in its own iframe; the bottom bar
   lists the opened tabs like "Defensive Security C101 (1)".
   Same public API as VirtualDesktop: boot(cb), open(id), booted.
   ========================================================================== */
(function () {
  'use strict';

  class TabbedWorkspace {
    constructor(root) {
      this.root = root;
      this.tabs = JSON.parse(root.dataset.tabs || '[]');
      this.frames = root.querySelector('.ws-frames');
      this.bar = root.querySelector('.ws-taskbar');
      this.empty = root.querySelector('.ws-empty');
      this.opened = {};
      this.active = null;
      this.listeners = {};
      root.querySelector('[data-ws="reload"]').addEventListener('click', () => this.reload());
      root.querySelector('[data-ws="fullscreen"]').addEventListener('click', () => this.fullscreen());
    }

    on(evt, fn) { (this.listeners[evt] ||= []).push(fn); }

    boot(done) {
      const overlay = this.root.querySelector('#vm-boot');
      if (!overlay || this.booted) { this.booted = true; done && done(); return; }
      setTimeout(() => {
        overlay.style.transition = 'opacity .35s';
        overlay.style.opacity = '0';
        setTimeout(() => { overlay.remove(); this.booted = true; done && done(); }, 350);
      }, 1800);
    }

    open(id) {
      const tab = this.tabs.find((t) => t.id === id) || this.tabs[0];
      if (!tab) return;
      if (!this.opened[tab.id]) {
        const frame = document.createElement('iframe');
        frame.className = 'absolute inset-0 w-full h-full border-0 hidden';
        frame.title = tab.label;
        frame.src = tab.src;
        this.frames.insertBefore(frame, this.frames.lastElementChild);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'ws-tab shrink-0 h-7 px-3 rounded text-[11px] font-semibold whitespace-nowrap transition';
        btn.textContent = tab.title;
        btn.title = tab.label;
        btn.addEventListener('click', () => this.open(tab.id));
        this.bar.appendChild(btn);
        this.opened[tab.id] = { frame, btn };
      }
      Object.entries(this.opened).forEach(([key, o]) => {
        const on = key === tab.id;
        o.frame.classList.toggle('hidden', !on);
        o.btn.className = 'ws-tab shrink-0 h-7 px-3 rounded text-[11px] font-semibold whitespace-nowrap transition ' +
          (on ? 'bg-[#7a2a3a] text-white' : 'bg-[#3a4255] text-slate-300 hover:bg-[#4a5368]');
      });
      this.empty.classList.add('hidden');
      this.active = tab.id;
    }

    reload() {
      const o = this.opened[this.active];
      if (o) o.frame.contentWindow.location.reload();
    }

    fullscreen() {
      const el = this.root;
      if (document.fullscreenElement) document.exitFullscreen();
      else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    }
  }

  window.TabbedWorkspace = TabbedWorkspace;
})();
