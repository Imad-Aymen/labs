# CyberLabs — Interactive Cyber Security Labs (Django + Tailwind + JS)

TryHackMe-style rooms with numbered tasks, hints, hideable answers, progress
tracking, a **countdown timer + leaderboard**, and a **split-screen virtual environment**
(environment on the LEFT, tasks on the right). English + Arabic (RTL).

Developed by **Imad Aymen** · Elite Code

| Lab | URL |
|-----|-----|
| Offensive Security Intro | `/labs/offensive-security-intro/` |
| Defensive Security Intro (Cyber101) | `/labs/defensive-security-intro/` |

## Quick start

**One click:** Windows → double-click `run.bat` · Linux/macOS → `./run.sh`
(creates a virtualenv, installs Django, creates the database, loads both labs and starts the server).

Manual:

```bash
cd cyberlabs
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_labs          # loads both labs (tasks / questions / hints / answers)
python manage.py runserver
```

Open http://127.0.0.1:8000/ → enter your name → pick a lab. Tests: `python manage.py test labs`.

> Tailwind is pre-compiled into `labs/static/labs/css/tailwind.css` (no CDN, no Node needed).
> After changing classes, rebuild with the standalone CLI:
> `tailwindcss -c tailwind.config.js -i tailwind/input.css -o labs/static/labs/css/tailwind.css --minify`

## Players, timer & leaderboard

* `/login/` — players sign in with a **name only** (same name = same player, progress resumes).
* Every lab has a countdown (`Lab.time_limit_minutes`, default 30 min) that starts when the player
  presses **Start Lab**. Answers/hints are locked before the start and after the time runs out.
* "Reset progress" restarts the room and the timer; the **best time** is kept.
* `/leaderboard/?lab=<slug>` — completed players first (most time left), then in-progress (by %), then expired.

## Languages (English / العربية)

* Switch with the EN / العربية button in the header (`/lang/<code>/`). Arabic switches the page to RTL;
  the split container stays LTR so the environment is always on the left.
* Lab content: `*_ar` fields in `labs/<lab>/seed.py` + `labs/content/<lab>/task<N>.ar.html`.
* UI strings: `locale/ar/LC_MESSAGES/django.po` (compiled `.mo` included).
  After changing strings: `pip install polib && python scripts/build_arabic.py`
  (no GNU gettext needed; `compilemessages` also works if you have it).

## Offensive lab — answers

| # | Task | Answer | Environment check |
|---|------|--------|-------------------|
| 1 | Think like a Hacker! | Sarah | – |
| 2 | Starting the Lab | 8881 | FakeBank site opened |
| 3 | Find Hidden Pages | http://fakebank.thm/bank-transfer | `dirb http://fakebank.thm` run in terminal |
| 4 | Attack the Admin Page | Require login | – |
|   |                       | BANK HACKED | Balance of Aymen's account 8881 made positive via `/bank-transfer` |

Virtual desktop: Firefox (`http://fakebank.thm/...` → Django pages in an iframe) and a simulated
terminal (`labs/offensive/terminal.py`). Terminal text is selectable; the **Copy** button
(or Ctrl+Shift+C) copies the selection, or the whole output if nothing is selected.

## Defensive lab — answers

| # | Task | Answer | Environment check |
|---|------|--------|-------------------|
| 1 | Introduction | False | – |
| 2 | Phase 1: An Attack Begins | dave.saunders | Username revealed in the "Suspicious Login Attempts" alert |
| 3 | Phase 2: Stopping the Attack | THM{ACCOUNT-LOCKED} | `dave.saunders` locked (padlock) in Account Management |
| 4 | Phase 3: Investigating the Attacker | THM{INTEL-UPDATED} | ShadowFigures incident logged with page `/login` + user `dave.saunders` |
| 5 | Phase 4: Submitting Your Report | SEC-2026-341 | Report submitted (Brute Force · ShadowFigures · 203.0.113.7 · dave.saunders · /login) |

SOC workstation tools (bottom tabs "Defensive Security C101 (1..4)"): Event Management
(+ Security Dashboard, Network Monitor), Account Management, Threat Intelligence, Incident Report.

## Project layout

```
cyberlabs/
├── manage.py · requirements.txt · README.md
├── cyberlabs/                 settings.py (i18n en/ar, LocaleMiddleware) · urls.py
├── locale/ar/LC_MESSAGES/     django.po / django.mo (Arabic UI strings)
├── scripts/                   extract_strings.py · build_arabic.py
├── templates/                 base.html (header, logos, EN/AR) · _footer.html
└── labs/                      single Django app
    ├── models.py              Lab · Task · Question · Choice · Participant · LabProgress · QuestionProgress
    ├── views.py / urls.py     login · leaderboard · room engine + JSON API (answer, hint, reveal, reset, rate, machine)
    ├── utils.py               current participant, @participant_required
    ├── management/commands/seed_labs.py
    ├── content/{offensive,defensive}/task<N>.{en,ar}.html
    ├── offensive/             FakeBank + terminal (mounted at /env/offensive/)
    ├── defensive/             SOC tools + APIs   (mounted at /env/defensive/)
    ├── templates/labs/        login · home · leaderboard · room · partials/ · offensive/ · defensive/
    └── static/labs/           img/ (logos) · css/ · js/room.js · js/env/{desktop,browser,terminal,workspace}.js
```
