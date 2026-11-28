/* ==========================================================================
   Room controller: task accordion, answers/hints/reveal (AJAX, no reload),
   progress bar, countdown timer, split-screen virtual environment,
   copy buttons, rating & reset.
   ========================================================================== */
(function () {
  'use strict';

  const cfg = JSON.parse(document.getElementById('room-config').textContent);
  const T = cfg.i18n;
  const csrf = document.querySelector('meta[name="csrf-token"]').content;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const panel = $('#tasks-panel');
  const tasksList = $('#tasks-list');

  async function post(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
      body: JSON.stringify(body || {}),
      credentials: 'same-origin',
    });
    if (res.status === 401) { location.reload(); throw new Error('signed out'); }
    const data = await res.json().catch(() => ({}));
    if (!res.ok && !data.message) throw new Error('HTTP ' + res.status);
    return data;
  }

  function toast(msg, kind = 'ok') {
    const el = $('#toast');
    el.textContent = msg;
    el.className = 'fixed top-16 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-lg text-sm font-semibold shadow-xl ' +
      (kind === 'ok' ? 'bg-thm-lime text-slate-900' : 'bg-thm-red text-white');
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add('hidden'), 2600);
  }

  /** Scroll only the tasks panel (never the page) so nothing overlaps. */
  function scrollPanelTo(el, offset = 12) {
    if (!el) return;
    const top = el.getBoundingClientRect().top - panel.getBoundingClientRect().top + panel.scrollTop - offset;
    panel.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
  }

  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) {
      const ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      ta.remove();
      return ok;
    }
  }
  window.labCopy = copyText;

  /* ---------------------------------------------------------------- timer */
  let timer = cfg.timer;
  let endAt = null;
  let timerInt = null;
  const timerEl = $('#timer');

  function fmt(s) {
    s = Math.max(0, Math.round(s));
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
    return (h ? h + ':' : '') + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0');
  }

  function applyTimer(t) {
    timer = t || timer;
    clearInterval(timerInt);
    const startCard = $('#start-card');
    if (startCard) startCard.classList.toggle('hidden', timer.started);
    const btnStart = $('#btn-start');
    if (btnStart) btnStart.classList.toggle('hidden', timer.started);
    tasksList.classList.toggle('not-started', !timer.started);
    if (!timer.started) { timerEl.textContent = fmt(timer.limit); return; }
    if (timer.finished || timer.expired) {
      timerEl.textContent = fmt(timer.remaining);
      setTimerColor(timer.remaining);
      if (timer.expired) setExpired();
      if (timer.finished) $('#final-time').textContent = '⏱ ' + fmt(timer.limit - timer.remaining);
      return;
    }
    endAt = Date.now() + timer.remaining * 1000;
    const tick = () => {
      const left = (endAt - Date.now()) / 1000;
      timerEl.textContent = fmt(left);
      setTimerColor(left);
      if (left <= 0) { clearInterval(timerInt); setExpired(); }
    };
    tick();
    timerInt = setInterval(tick, 1000);
  }

  function setTimerColor(left) {
    timerEl.classList.toggle('text-red-400', left <= 60);
    timerEl.classList.toggle('text-amber-300', left > 60 && left <= 300);
    timerEl.classList.toggle('text-white', left > 300);
  }

  function setExpired() {
    if (timer.finished) return;
    tasksList.classList.add('time-up');
    $('#timeup-card').classList.remove('hidden');
  }

  /* ------------------------------------------------------------ accordion */
  $$('.task-card').forEach((card) => {
    const header = $('.task-header', card);
    const toggle = (e) => {
      if (e.target.closest('[data-action="view-site"]')) return;
      if (tasksList.classList.contains('not-started')) { toast(T.notStarted, 'err'); return; }
      if (card.classList.contains('is-locked')) { toast(T.lockedMsg, 'err'); return; }
      card.classList.toggle('is-open');
    };
    header.addEventListener('click', toggle);
    header.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(e); } });
  });

  /* ------------------------------------------------- copy buttons on code */
  $$('.thm-content pre').forEach((pre) => {
    pre.classList.add('relative', 'group');
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'copy-btn absolute top-2 right-2 text-[11px] px-2 py-1 rounded bg-white/10 hover:bg-white/20 text-slate-200';
    b.textContent = T.copy;
    b.addEventListener('click', async () => {
      const code = pre.querySelector('code');
      if (await copyText((code ? code.innerText : pre.innerText.replace(b.textContent, '')).trim())) {
        b.textContent = T.copied; setTimeout(() => (b.textContent = T.copy), 1500);
      }
    });
    pre.appendChild(b);
  });

  /* ------------------------------------------------------------- progress */
  function applyProgress(p) {
    if (!p) return;
    $('#progress-bar').style.width = p.percent + '%';
    $('#progress-text').textContent = p.percent + '%';
    let justDone = null, justUnlocked = null;
    p.tasks.forEach((t) => {
      const card = document.querySelector(`.task-card[data-task-id="${t.id}"]`);
      if (!card) return;
      if (card.classList.contains('is-locked') && t.unlocked) justUnlocked = card;
      if (!card.classList.contains('is-done') && t.done) justDone = card;
      card.classList.toggle('is-done', t.done);
      card.classList.toggle('is-locked', !t.unlocked);
    });
    if (p.timer) applyTimer(p.timer);

    // One step at a time: collapse the finished task, THEN open the next one.
    if (justDone) {
      setTimeout(() => {
        justDone.classList.remove('is-open');
        if (justUnlocked) {
          toast(T.taskUnlocked);
          requestAnimationFrame(() => {
            justUnlocked.classList.add('is-open', 'flash');
            scrollPanelTo(justUnlocked);
            setTimeout(() => justUnlocked.classList.remove('flash'), 1300);
          });
        } else if (p.completed) {
          const done = $('#completion-card');
          done.classList.remove('hidden');
          requestAnimationFrame(() => scrollPanelTo(done, 80));
        }
      }, 1100);
    }
  }

  /* ------------------------------------------------------------ questions */
  $$('form.question').forEach((form) => {
    const qid = form.dataset.question;
    const kind = form.dataset.kind;
    const btn = $('.submit-btn', form);
    const label = $('.submit-btn .label', form);
    const feedback = $('.feedback', form);
    const setFeedback = (msg, cls) => { feedback.textContent = msg || ''; feedback.className = 'feedback text-sm ' + (cls || ''); };

    // Click / Enter handlers (no native form submission → also works in sandboxed iframes).
    form.addEventListener('submit', (e) => { e.preventDefault(); check(); });
    btn.addEventListener('click', (e) => { e.preventDefault(); check(); });
    $$('input', form).forEach((i) => i.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); check(); }
    }));

    async function check() {
      if (form.classList.contains('is-solved') || btn.disabled) return;
      let answer;
      if (kind === 'choice') {
        const checked = $('input[type=radio]:checked', form);
        if (!checked) { setFeedback(T.selectOption, 'warn'); return; }
        answer = checked.value;
      } else {
        answer = $('.answer-input', form).value;
        if (!answer.trim()) { setFeedback(T.emptyAnswer, 'warn'); return; }
      }
      btn.disabled = true;
      try {
        const data = await post(cfg.urls.answer, { question: qid, answer });
        if (data.correct) {
          form.classList.add('is-solved');
          label.textContent = T.correct;
          setFeedback('');
          $$('input', form).forEach((i) => (i.disabled = true));
          const ap = $('.answer-panel', form);
          if (ap) ap.classList.add('hidden');
          applyProgress(data.progress);
        } else if (data.need_event) {
          setFeedback(data.message, 'warn');
        } else if (data.expired) {
          setExpired(); setFeedback(data.message, 'err');
        } else {
          setFeedback(data.message || T.incorrect, 'err');
          btn.classList.add('is-wrong');
          form.classList.add('shake');
          setTimeout(() => { btn.classList.remove('is-wrong'); form.classList.remove('shake'); }, 900);
        }
      } catch (err) {
        setFeedback(T.network, 'err');
      } finally {
        btn.disabled = false;
      }
    }

    const hintBtn = $('.hint-btn', form);
    const hintPanel = $('.hint-panel', form);
    hintBtn && hintBtn.addEventListener('click', async () => {
      if (!hintPanel.classList.contains('hidden')) { hintPanel.classList.add('hidden'); return; }
      if (!hintPanel.dataset.loaded) {
        try {
          const data = await post(cfg.urls.hint, { question: qid });
          if (!data.ok) { setFeedback(data.message, 'warn'); return; }
          $('.hint-text', hintPanel).textContent = data.hint;
          hintPanel.dataset.loaded = '1';
        } catch (err) { setFeedback(T.network, 'err'); return; }
      }
      hintPanel.classList.remove('hidden');
    });

    const revealBtn = $('.reveal-btn', form);
    const answerPanel = $('.answer-panel', form);
    if (revealBtn && answerPanel) {
      revealBtn.addEventListener('click', async () => {
        const revealLabel = $('.label', revealBtn);
        if (!answerPanel.classList.contains('hidden')) {
          answerPanel.classList.add('hidden');
          revealLabel.textContent = T.showAnswer;
          return;
        }
        if (!answerPanel.dataset.loaded) {
          if (!window.confirm(T.confirmReveal)) return;
          try {
            const data = await post(cfg.urls.reveal, { question: qid });
            if (!data.ok) { setFeedback(data.message, 'warn'); return; }
            $('.answer-text', answerPanel).textContent = data.answer;
            if (data.note) { const n = $('.answer-note', answerPanel); n.textContent = '⚠ ' + data.note; n.classList.remove('hidden'); }
            if (data.choice) {
              const radio = form.querySelector(`input[value="${data.choice}"]`);
              if (radio) radio.closest('.choice').classList.add('ring-1', 'ring-sky-400/60');
            }
            answerPanel.dataset.loaded = '1';
          } catch (err) { setFeedback(T.network, 'err'); return; }
        }
        answerPanel.classList.remove('hidden');
        revealLabel.textContent = T.hideAnswer;
      });
    }
  });

  /* ---------------------------------------------- split-screen environment */
  const room = $('#room');
  const envPanel = $('#env-panel');
  const splitter = $('#splitter');
  const vmRoot = $('#vm');
  let env = null;

  function initEnvironment(focusApp) {
    if (env) return;
    if (vmRoot.dataset.env === 'workspace') {
      env = new TabbedWorkspace(vmRoot);
    } else {
      env = new VirtualDesktop(vmRoot);
      const termEl = vmRoot.querySelector('[data-terminal]');
      if (termEl) {
        const terminal = new FakeTerminal(termEl, {
          endpoint: vmRoot.dataset.terminalUrl, csrf, copy: copyText,
          onClose: () => env.close('terminal'),
        });
        env.on('focus', (app) => app === 'terminal' && setTimeout(() => terminal.focus(), 30));
      }
      const browserWin = vmRoot.querySelector('.vm-window[data-app="browser"]');
      if (browserWin) {
        const browser = new FakeBrowser(browserWin, { sites: JSON.parse(vmRoot.dataset.sites || '{}'), home: vmRoot.dataset.home });
        env.on('open', (app) => { if (app === 'browser' && !browser.current) browser.navigate(vmRoot.dataset.home); });
      }
    }
    env.boot(() => {
      if (vmRoot.dataset.autostart) env.open(vmRoot.dataset.autostart);
      if (focusApp && focusApp !== vmRoot.dataset.autostart) env.open(focusApp);
    });
  }

  async function openEnv(focusApp) {
    const firstOpen = !room.classList.contains('env-open');
    room.classList.add('env-open');
    if (window.innerWidth <= 900) {
      room.classList.add('show-env');
      room.classList.remove('show-tasks');
    }
    envPanel.classList.remove('hidden');
    splitter.classList.remove('hidden');
    $('#btn-terminate').classList.remove('hidden');
    const bs = $('#btn-start');
    if (bs) bs.classList.add('hidden');
    syncMobileSwitch();
    if (firstOpen) {
      try { const d = await post(cfg.urls.machine, { action: 'start_machine' }); applyTimer(d.timer); } catch (e) { /* offline */ }
    }
    if (!env) initEnvironment(focusApp);
    else if (focusApp && env.booted) env.open(focusApp);
  }

  function closeEnv() {
    room.classList.remove('env-open', 'show-env', 'show-tasks');
    envPanel.classList.add('hidden');
    splitter.classList.add('hidden');
    $('#btn-terminate').classList.add('hidden');
    const bs = $('#btn-start');
    if (bs && (!timer || !timer.started)) bs.classList.remove('hidden');
    post(cfg.urls.machine, { action: 'stop' }).catch(() => {});
  }

  async function startLabTimer() {
    try {
      const d = await post(cfg.urls.machine, { action: 'start' });
      applyTimer(d.timer);
    } catch (e) {
      toast(T.network, 'err');
    }
  }
  const btnStart = $('#btn-start');
  if (btnStart) btnStart.addEventListener('click', startLabTimer);
  const btnStartCard = $('#btn-start-card');
  if (btnStartCard) btnStartCard.addEventListener('click', startLabTimer);

  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-action="view-site"]');
    if (!b) return;
    e.preventDefault();
    e.stopPropagation();
    openEnv(b.dataset.focus || null);
  });
  $('#btn-terminate').addEventListener('click', closeEnv);

  splitter.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    const rect = room.getBoundingClientRect();
    vmRoot.classList.add('is-dragging');
    const move = (ev) => {
      const pct = Math.min(80, Math.max(25, ((ev.clientX - rect.left) / rect.width) * 100));
      envPanel.style.width = pct + '%';
    };
    const up = () => {
      vmRoot.classList.remove('is-dragging');
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
  });

  function syncMobileSwitch() {
    $$('#mobile-switch button').forEach((b) => b.classList.toggle('is-active', room.classList.contains('show-' + b.dataset.show)));
  }
  $$('#mobile-switch button').forEach((b) => b.addEventListener('click', () => {
    room.classList.remove('show-env', 'show-tasks');
    room.classList.add('show-' + b.dataset.show);
    syncMobileSwitch();
  }));

  /* -------------------------------------------------------- rating / reset */
  $$('.rate-btn').forEach((b) => b.addEventListener('click', async () => {
    try {
      const data = await post(cfg.urls.rate, { rating: b.dataset.rate });
      $$('.rate-btn').forEach((x) => x.classList.toggle('is-active', x === b));
      $('#rating-msg').textContent = data.message || '';
    } catch (err) { toast(T.network, 'err'); }
  }));

  $('#btn-reset').addEventListener('click', async () => {
    if (!window.confirm(T.confirmReset)) return;
    await post(cfg.urls.reset);
    location.reload();
  });

  /* ------------------------------------------------------------------ init */
  applyTimer(cfg.timer);
  if (cfg.machineStarted && cfg.openTaskUsesEnv) openEnv(null);
  const firstOpen = document.querySelector('.task-card.is-open');
  if (firstOpen && cfg.progress.percent > 0) requestAnimationFrame(() => scrollPanelTo(firstOpen));
})();
