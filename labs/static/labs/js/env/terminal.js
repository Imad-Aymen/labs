/* ==========================================================================
   FakeTerminal — browser-side terminal UI. Commands are sent to the lab's
   terminal API (Django), which returns simulated output lines:
   { lines: [{t: text, c: cssClass, d: delayMs}], action?: "close" }
   `clear`, `history` and Ctrl+L / Ctrl+C are handled locally.
   ========================================================================== */
(function () {
  'use strict';

  const LOCAL_CMDS = ['clear', 'history'];
  const KNOWN = ['help', 'dirb', 'ping', 'curl', 'nmap', 'ls', 'pwd', 'cd', 'cat', 'whoami', 'id',
                 'hostname', 'uname', 'date', 'echo', 'history', 'clear', 'exit'];

  class FakeTerminal {
    constructor(el, opts) {
      this.el = el;
      this.endpoint = opts.endpoint;
      this.csrf = opts.csrf;
      this.onClose = opts.onClose || (() => {});
      this.out = el.querySelector('.term-output');
      this.form = el.querySelector('.term-form');
      this.input = el.querySelector('.term-input');
      this.promptHTML = el.querySelector('.term-prompt').innerHTML;
      this.history = [];
      this.hIndex = 0;
      this.busy = false;
      this.cancelled = false;

      const welcome = document.getElementById('term-welcome');
      if (welcome) welcome.textContent.split('\n').forEach((l) => this.print(l));

      // Text selection: never steal focus while the user is selecting / has a selection.
      this.mouseDown = false;
      this.copyFn = opts.copy || ((t) => navigator.clipboard.writeText(t).then(() => true, () => false));
      el.addEventListener('mousedown', () => { this.mouseDown = true; });
      window.addEventListener('mouseup', () => {
        if (!this.mouseDown) return;
        this.mouseDown = false;
        setTimeout(() => { if (!this.selectedText()) this.focus(); }, 0);
      });
      const copyBtn = el.parentElement.querySelector('[data-term-copy]');
      if (copyBtn) {
        copyBtn.addEventListener('mousedown', (e) => e.preventDefault()); // keep the selection
        copyBtn.addEventListener('click', (e) => { e.stopPropagation(); this.copy(copyBtn); });
      }
      this.form.addEventListener('submit', (e) => { e.preventDefault(); this.submit(); });
      this.input.addEventListener('keydown', (e) => this.keys(e));
    }

    focus() {
      if (this.busy || this.mouseDown || this.selectedText()) return;
      this.input.focus({ preventScroll: true });
    }

    /** Text currently selected inside this terminal (empty string if none). */
    selectedText() {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed || !sel.rangeCount) return '';
      return this.el.contains(sel.anchorNode) || this.el.contains(sel.focusNode) ? sel.toString() : '';
    }

    /** Copy the selection, or the whole terminal output when nothing is selected. */
    async copy(btn) {
      const text = this.selectedText() || Array.from(this.out.children).map((l) => l.textContent).join('\n');
      const ok = await this.copyFn(text);
      if (btn) {
        const label = btn.querySelector('.label');
        const old = label.textContent;
        label.textContent = ok ? (btn.dataset.copied || 'Copied!') : '✕';
        btn.classList.toggle('text-green-400', ok);
        setTimeout(() => { label.textContent = old; btn.classList.remove('text-green-400'); }, 1400);
      }
    }

    print(text, cls) {
      const line = document.createElement('div');
      line.className = 'term-line' + (cls ? ' ' + cls : '');
      line.textContent = text;
      this.out.appendChild(line);
      this.el.scrollTop = this.el.scrollHeight;
    }

    echoCommand(cmd) {
      const line = document.createElement('div');
      line.className = 'term-line';
      line.innerHTML = this.promptHTML;
      line.appendChild(document.createTextNode(cmd));
      this.out.appendChild(line);
    }

    setBusy(b) {
      this.busy = b;
      this.form.style.display = b ? 'none' : 'flex';
      if (!b) { this.focus(); this.el.scrollTop = this.el.scrollHeight; }
    }

    keys(e) {
      if (e.key === 'Enter') {
        e.preventDefault(); this.submit();
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (this.hIndex > 0) this.input.value = this.history[--this.hIndex];
      } else if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (this.hIndex < this.history.length - 1) this.input.value = this.history[++this.hIndex];
        else { this.hIndex = this.history.length; this.input.value = ''; }
      } else if (e.key === 'Tab') {
        e.preventDefault();
        const v = this.input.value;
        if (!v.includes(' ')) {
          const m = KNOWN.filter((c) => c.startsWith(v));
          if (m.length === 1) this.input.value = m[0] + ' ';
          else if (m.length > 1) { this.echoCommand(v); this.print(m.join('  ')); }
        } else if (/^dirb\s+h?t?t?p?:?\/?\/?$/.test(v)) {
          this.input.value = 'dirb http://';
        }
      } else if ((e.key === 'C' || e.key === 'c') && e.ctrlKey && e.shiftKey) {
        e.preventDefault(); this.copy(this.el.parentElement.querySelector('[data-term-copy]'));
      } else if (e.key === 'l' && e.ctrlKey) {
        e.preventDefault(); this.out.innerHTML = '';
      } else if (e.key === 'c' && e.ctrlKey && !window.getSelection().toString()) {
        e.preventDefault(); this.echoCommand(this.input.value + '^C'); this.input.value = '';
      }
    }

    async submit() {
      const cmd = this.input.value;
      this.input.value = '';
      this.echoCommand(cmd);
      const trimmed = cmd.trim();
      if (!trimmed) { this.el.scrollTop = this.el.scrollHeight; return; }
      this.history.push(trimmed);
      this.hIndex = this.history.length;

      const name = trimmed.split(/\s+/)[0];
      if (LOCAL_CMDS.includes(name)) {
        if (name === 'clear') this.out.innerHTML = '';
        if (name === 'history') this.history.forEach((h, i) => this.print(String(i + 1).padStart(5) + '  ' + h));
        return;
      }

      this.setBusy(true);
      this.cancelled = false;
      const cancel = (e) => { if (e.key === 'c' && e.ctrlKey) { this.cancelled = true; this.print('^C'); } };
      document.addEventListener('keydown', cancel);
      try {
        const res = await fetch(this.endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-CSRFToken': this.csrf },
          body: JSON.stringify({ command: trimmed }),
          credentials: 'same-origin',
        });
        const data = await res.json();
        for (const line of data.lines || []) {
          if (this.cancelled) break;
          if (line.d) await new Promise((r) => setTimeout(r, line.d));
          this.print(line.t, line.c);
        }
        if (data.action === 'close' && !this.cancelled) setTimeout(() => this.onClose(), 300);
        document.dispatchEvent(new CustomEvent('lab:command', { detail: { command: trimmed } }));
      } catch (err) {
        this.print('bash: connection to lab machine lost — try again', 'err');
      } finally {
        document.removeEventListener('keydown', cancel);
        this.setBusy(false);
      }
    }
  }

  window.FakeTerminal = FakeTerminal;
})();
