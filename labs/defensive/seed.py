"""
Seed data for the Defensive Security lab — taken from the room screenshots
(Tasks 1-5: Introduction, then Phases 1-4).
Task bodies (HTML) live in labs/content/defensive/task<N>.<lang>.html.
"""
from . import state

LAB = {
    "slug": "defensive-security-intro",
    "module": "defensive",
    "title_en": "Defensive Security Intro",
    "title_ar": "مقدمة في الأمن الدفاعي",
    "summary_en": "Join Cassidy in FakeBank's Security Operations Centre: detect an attack, stop it, "
                  "record threat intelligence and submit an incident report.",
    "summary_ar": "انضم إلى كاسيدي في مركز العمليات الأمنية لبنك FakeBank: اكتشف هجومًا، أوقفه، "
                  "سجّل معلومات التهديد ثم أرسل تقرير الحادث.",
    "difficulty": "easy",
    "duration_minutes": 15,
    "time_limit_minutes": 30,
    "order": 2,
}

TASKS = [
    {
        "number": 1,
        "title_en": "Introduction",
        "title_ar": "مقدمة",
        "uses_environment": False,
        "questions": [
            {
                "kind": "choice",
                "prompt_en": "A SOC team detects a breach in progress. Their first priority should be to "
                             "eliminate the threat immediately. True or false?",
                "prompt_ar": "اكتشف فريق SOC اختراقًا قيد التنفيذ. يجب أن تكون أولويته الأولى هي القضاء على "
                             "التهديد فورًا. صح أم خطأ؟",
                "answer_en": "False",
                "answer_ar": "خطأ",
                "hint_en": "Before removing a threat, a SOC must first contain it and understand what is happening "
                           "— acting blindly can destroy evidence or alert the attacker.",
                "hint_ar": "قبل إزالة التهديد يجب على فريق SOC أولًا احتواؤه وفهم ما يحدث — التصرف دون فهم قد "
                           "يُتلف الأدلة أو يُنبّه المهاجم.",
                "choices": [("True", False, "صح"), ("False", True, "خطأ")],
            },
        ],
    },
    {
        "number": 2,
        "title_en": "Phase 1: An Attack Begins",
        "title_ar": "المرحلة 1: بداية الهجوم",
        "uses_environment": True,
        "env_focus": "events",
        "questions": [
            {
                "prompt_en": "Review the \"Suspicious Login\" alert. What username is being used?",
                "prompt_ar": "راجع تنبيه \"Suspicious Login\". ما اسم المستخدم الذي يتم استخدامه؟",
                "answer_en": state.TARGET_USER,
                "hint_en": "Press \"View Site\", then press \"Click to view\" next to Username in the "
                           "\"Suspicious Login Attempts\" alert.",
                "hint_ar": "اضغط \"View Site\" ثم اضغط \"Click to view\" بجانب Username في تنبيه "
                           "\"Suspicious Login Attempts\".",
                "requires_event": state.EVENT_ALERT_USER,
                "requires_event_msg_en": "Reveal the username inside the alert first (\"Click to view\").",
                "requires_event_msg_ar": "اكشف اسم المستخدم داخل التنبيه أولًا (\"Click to view\").",
            },
        ],
    },
    {
        "number": 3,
        "title_en": "Phase 2: Stopping the Attack",
        "title_ar": "المرحلة 2: إيقاف الهجوم",
        "uses_environment": True,
        "env_focus": "accounts",
        "questions": [
            {
                "prompt_en": "Lock the <code>dave.saunders</code> account by clicking the padlock icon next to the "
                             "name. What value (flag) has appeared once this was done?",
                "prompt_ar": "اقفل حساب <code>dave.saunders</code> بالضغط على أيقونة القفل بجانب الاسم. ما القيمة "
                             "(العلم) التي ظهرت بعد ذلك؟",
                "answer_en": state.FLAG_LOCKED,
                "accepted_answers": ["THM{ACCOUNT LOCKED}"],
                "hint_en": "Open the Account Management page and press the padlock in the dave.saunders row. "
                           "The flag is in the green success message.",
                "hint_ar": "افتح صفحة Account Management واضغط على القفل في سطر dave.saunders. العلم موجود في "
                           "رسالة النجاح الخضراء.",
                "requires_event": state.EVENT_LOCKED,
                "requires_event_msg_en": "Lock the dave.saunders account in Account Management first.",
                "requires_event_msg_ar": "اقفل حساب dave.saunders من صفحة Account Management أولًا.",
            },
        ],
    },
    {
        "number": 4,
        "title_en": "Phase 3: Investigating the Attacker",
        "title_ar": "المرحلة 3: التحقيق في المهاجم",
        "uses_environment": True,
        "env_focus": "intel",
        "questions": [
            {
                "prompt_en": "Update FakeBank's systems to include what page - and username - "
                             "<code>ShadowFigures</code> tried to hack.<br>A green success message will appear. "
                             "What is the value (flag) of that?",
                "prompt_ar": "حدّث أنظمة FakeBank لتتضمن الصفحة - واسم المستخدم - اللذين حاولت "
                             "<code>ShadowFigures</code> اختراقهما.<br>ستظهر رسالة نجاح خضراء. ما قيمة (العلم) فيها؟",
                "answer_en": state.FLAG_INTEL,
                "accepted_answers": ["THM{INTEL UPDATED}"],
                "hint_en": "Search for ShadowFigures, press \"Update Threat Intelligence — Log a New Incident\" "
                           "and enter the page from the alert (/login) and the username you locked.",
                "hint_ar": "ابحث عن ShadowFigures، اضغط \"Update Threat Intelligence — Log a New Incident\" ثم أدخل "
                           "الصفحة من التنبيه (/login) واسم المستخدم الذي قفلته.",
                "requires_event": state.EVENT_INTEL,
                "requires_event_msg_en": "Log the new incident in the Threat Intelligence platform first.",
                "requires_event_msg_ar": "سجّل الحادث الجديد في منصة Threat Intelligence أولًا.",
            },
        ],
    },
    {
        "number": 5,
        "title_en": "Phase 4: Submitting Your Report",
        "title_ar": "المرحلة 4: إرسال تقريرك",
        "uses_environment": True,
        "env_focus": "report",
        "questions": [
            {
                "prompt_en": "<p>What is the identifier of the incident report that you submit?</p>"
                             "<p><strong>This looks like SOC-2026-XXX</strong></p>",
                "prompt_ar": "<p>ما هو معرّف تقرير الحادث الذي أرسلته؟</p>"
                             "<p><strong>يبدو بهذا الشكل SOC-2026-XXX</strong></p>",
                "answer_en": state.REPORT_ID,
                "hint_en": "Fill all 5 \"Click to fill\" fields with what you discovered (Brute Force, "
                           "ShadowFigures, 203.0.113.7, dave.saunders, /login), then submit the report.",
                "hint_ar": "املأ الحقول الخمسة \"Click to fill\" بما اكتشفته (Brute Force، ShadowFigures، "
                           "203.0.113.7، dave.saunders، ‎/login) ثم أرسل التقرير.",
                "requires_event": state.EVENT_REPORT,
                "requires_event_msg_en": "Submit the incident report first.",
                "requires_event_msg_ar": "أرسل تقرير الحادث أولًا.",
            },
        ],
    },
]
