"""
Seed data for the Offensive Security lab — taken from the room screenshots.
Task bodies (HTML) live in labs/content/offensive/task<N>.<lang>.html.
"""
from . import state

LAB = {
    "slug": "offensive-security-intro",
    "module": "offensive",
    "title_en": "Offensive Security Intro",
    "title_ar": "مقدمة في الأمن الهجومي",
    "summary_en": "Hack your first website (legally in a safe environment) and experience an ethical hacker's job.",
    "summary_ar": "اخترق أول موقع لك (بشكل قانوني في بيئة آمنة) وجرّب عمل المخترق الأخلاقي.",
    "difficulty": "easy",
    "duration_minutes": 10,
    "order": 1,
}

TASKS = [
    {
        "number": 1,
        "title_en": "Think like a Hacker!",
        "title_ar": "فكّر مثل المخترق!",
        "uses_environment": False,
        "questions": [
            {
                "kind": "choice",
                "prompt_en": "Which person is doing offensive security?",
                "prompt_ar": "أي شخص يمارس الأمن الهجومي؟",
                "answer_en": "Sarah",
                "hint_en": "Offensive security means acting like an attacker to find weaknesses. "
                           "Who is trying to get in, and who is keeping attackers out?",
                "hint_ar": "الأمن الهجومي يعني التصرف كمهاجم لإيجاد نقاط الضعف. من يحاول الدخول، ومن يُبقي المهاجمين بالخارج؟",
                "choices": [("Sarah", True, "سارة (Sarah)"), ("Mike", False, "مايك (Mike)")],
            },
        ],
    },
    {
        "number": 2,
        "title_en": "Starting the Lab",
        "title_ar": "بدء المختبر",
        "uses_environment": True,
        "env_focus": "browser",
        "questions": [
            {
                "prompt_en": "What is the bank account number shown in the FakeBank application?",
                "prompt_ar": "ما هو رقم الحساب المصرفي الظاهر في تطبيق FakeBank؟",
                "answer_en": "8881",
                "hint_en": "Press \"View Site\" and look at the top of the FakeBank page, next to \"Bank Account Number\".",
                "hint_ar": "اضغط \"View Site\" وانظر أعلى صفحة FakeBank بجانب \"Bank Account Number\".",
                "requires_event": state.EVENT_SITE_VIEWED,
                "requires_event_msg_en": "Open the FakeBank application with the green \"View Site\" button first.",
                "requires_event_msg_ar": "افتح تطبيق FakeBank بالزر الأخضر \"View Site\" أولًا.",
            },
        ],
    },
    {
        "number": 3,
        "title_en": "Find Hidden Pages",
        "title_ar": "اكتشف الصفحات المخفية",
        "uses_environment": True,
        "env_focus": "terminal",
        "questions": [
            {
                "prompt_en": "Dirb found two URLs, which one of these is more likely to give us access to FakeBank's internal tools?",
                "prompt_ar": "وجد Dirb رابطين، أيهما على الأرجح سيمنحنا الوصول إلى الأدوات الداخلية لـ FakeBank؟",
                "answer_en": "http://fakebank.thm/bank-transfer",
                "accepted_answers": ["fakebank.thm/bank-transfer", "http://fakebank.thm/bank-transfer/"],
                "hint_en": "Run  dirb http://fakebank.thm  in the terminal. One result is just a folder of pictures; "
                           "the other sounds like a banking feature only staff should use.",
                "hint_ar": "نفّذ  dirb http://fakebank.thm  في الطرفية. أحد النتائج مجرد مجلد صور، والآخر يبدو كميزة مصرفية يجب أن يستخدمها الموظفون فقط.",
                "requires_event": state.EVENT_DIRB_SCAN,
                "requires_event_msg_en": "Scan http://fakebank.thm with dirb in the terminal first.",
                "requires_event_msg_ar": "افحص http://fakebank.thm باستخدام dirb في الطرفية أولًا.",
            },
        ],
    },
    {
        "number": 4,
        "title_en": "Attack the Admin Page",
        "title_ar": "هاجم صفحة الإدارة",
        "uses_environment": True,
        "env_focus": "browser",
        "questions": [
            {
                "prompt_en": "<p>What could FakeBank do to make this bank-transfer page secure? Pick the most effective technique:</p>"
                             "<ul><li>Require login</li><li>Make the URL harder to guess</li><li>Move the page to another server</li></ul>",
                "prompt_ar": "<p>ما الذي يمكن أن يفعله FakeBank لجعل صفحة bank-transfer آمنة؟ اختر التقنية الأكثر فعالية:</p>"
                             "<ul><li>Require login (طلب تسجيل الدخول)</li><li>Make the URL harder to guess (جعل الرابط أصعب تخمينًا)</li><li>Move the page to another server (نقل الصفحة إلى خادم آخر)</li></ul>",
                "answer_en": "Require login",
                "accepted_answers": ["Require a login", "Requires login"],
                "hint_en": "Hiding or moving the page doesn't stop someone who finds it. "
                           "Which option checks who the visitor is before letting them in?",
                "hint_ar": "إخفاء الصفحة أو نقلها لا يمنع من يجدها. أي خيار يتحقق من هوية الزائر قبل السماح له بالدخول؟",
            },
            {
                "prompt_en": "<p>When Aymen's account balance turns positive, a pop up with green text appears.</p>"
                             "<p>Enter the green words as the answer (ALL CAPS)</p>",
                "prompt_ar": "<p>عندما يصبح رصيد حساب Aymen موجبًا، تظهر نافذة منبثقة بنص أخضر.</p>"
                             "<p>أدخل الكلمات الخضراء كإجابة (بأحرف كبيرة)</p>",
                "answer_en": "BANK HACKED",
                "case_sensitive": True,
                "hint_en": "Go to http://fakebank.thm/bank-transfer, select account 8881 and deposit at least 2,000. "
                           "The green words appear in the pop-up once the balance is positive.",
                "hint_ar": "اذهب إلى http://fakebank.thm/bank-transfer، اختر الحساب 8881 وأودع 2,000 على الأقل. تظهر الكلمات الخضراء في النافذة المنبثقة عندما يصبح الرصيد موجبًا.",
                "requires_event": state.EVENT_BANK_HACKED,
                "requires_event_msg_en": "Make Aymen's balance positive using the hidden admin page first.",
                "requires_event_msg_ar": "اجعل رصيد Aymen موجبًا باستخدام صفحة الإدارة المخفية أولًا.",
            },
        ],
    },
]
