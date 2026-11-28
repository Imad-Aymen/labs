"""
Build locale/ar/LC_MESSAGES/django.{po,mo} without GNU gettext (msgfmt).

    pip install polib
    python scripts/build_arabic.py

The compiled .mo file is already shipped, so this is only needed after
changing UI strings.
"""
import sys
from pathlib import Path

import polib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_strings import ROOT, msgs  # noqa: E402

AR = {
    "Labs": "المختبرات",
    "Leaderboard": "لوحة الصدارة",
    "Sign out": "تسجيل الخروج",
    "Developed by": "تطوير",
    "Hands-on training": "تدريب عملي",
    "Interactive Cyber Security Labs": "مختبرات تفاعلية في الأمن السيبراني",
    "Learn by doing: every lab runs a safe, simulated environment right in your browser. Complete each task to unlock the next one.":
        "تعلّم بالممارسة: كل مختبر يشغّل بيئة محاكاة آمنة داخل متصفحك مباشرة. أكمل كل مهمة لفتح المهمة التالية.",
    "min": "دقيقة",
    "tasks": "مهام",
    "Time limit": "الوقت المحدد",
    "Progress": "التقدم",
    "Best time": "أفضل وقت",
    "Welcome, %(name)s!": "مرحبًا، %(name)s!",
    "Sign in": "تسجيل الدخول",
    "Welcome to CyberLabs": "مرحبًا بك في CyberLabs",
    "Enter your name to start training. Your time on each lab is recorded on the leaderboard.":
        "أدخل اسمك لبدء التدريب. يُسجَّل وقتك في كل مختبر على لوحة الصدارة.",
    "Your name": "اسمك",
    "e.g. Imad Aymen": "مثال: عماد أيمن",
    "Start training": "ابدأ التدريب",
    'Each lab has a countdown timer that starts when you press "Start Lab".':
        "لكل مختبر عدّاد تنازلي يبدأ عند الضغط على \"ابدأ المختبر\".",
    "Finish faster to keep more time and climb the leaderboard.": "أنهِ أسرع لتحتفظ بوقت أكثر وتتقدم في لوحة الصدارة.",
    "Using the same name again resumes your progress.": "استخدام الاسم نفسه مرة أخرى يستأنف تقدّمك.",
    "View leaderboard": "عرض لوحة الصدارة",
    "Rankings": "الترتيب",
    "Ranked by completion, then by the time left on the clock.": "الترتيب حسب الإكمال، ثم حسب الوقت المتبقي في العدّاد.",
    "Name": "الاسم",
    "Status": "الحالة",
    "Time used": "الوقت المستغرق",
    "Time left": "الوقت المتبقي",
    "Hints": "التلميحات",
    "you": "أنت",
    "Completed": "مكتمل",
    "Time's up": "انتهى الوقت",
    "In progress": "قيد التنفيذ",
    "No attempts yet — be the first!": "لا توجد محاولات بعد — كن الأول!",
    "Close machine": "إغلاق الجهاز",
    "Drag to resize": "اسحب لتغيير الحجم",
    "Start Lab": "ابدأ المختبر",
    "Reset progress": "إعادة ضبط التقدم",
    "Room progress": "تقدم الغرفة",
    "Ready when you are!": "جاهز عندما تكون جاهزًا!",
    "Time's up!": "انتهى الوقت!",
    'Answers are locked. Press "Reset progress" to try again with a new timer.':
        "الإجابات مقفلة. اضغط \"إعادة ضبط التقدم\" للمحاولة مجددًا بعدّاد جديد.",
    "Room completed!": "اكتملت الغرفة!",
    "You answered every question in this room. Great work!": "لقد أجبت على جميع أسئلة هذه الغرفة. عمل رائع!",
    "How likely are you to recommend this room to others?": "ما مدى احتمال أن توصي بهذه الغرفة للآخرين؟",
    "Environment": "البيئة",
    "Tasks": "المهام",
    'Your %(t)s countdown starts when you press "Start Lab". The time you have left is shown on the leaderboard.':
        "يبدأ العدّاد التنازلي (%(t)s) عند الضغط على \"ابدأ المختبر\". يظهر الوقت المتبقي لك على لوحة الصدارة.",
    "Task": "المهمة",
    "View Site": "عرض الموقع",
    "Complete the previous task to unlock this one.": "أكمل المهمة السابقة لفتح هذه المهمة.",
    "Answer the questions below": "أجب عن الأسئلة أدناه",
    "Answer format:": "صيغة الإجابة:",
    "Correct Answer": "إجابة صحيحة",
    "Submit": "إرسال",
    "Hint": "تلميح",
    "Show answer": "إظهار الإجابة",
    "Answer": "الإجابة",
    "Starting virtual machine…": "جارٍ تشغيل الجهاز الافتراضي…",
    "Copied!": "تم النسخ!",
    "Copy the selection (or all output) — Ctrl+Shift+C": "انسخ النص المحدد (أو كل المخرجات) — Ctrl+Shift+C",
    "Copy": "نسخ",
    "Connecting to the SOC workstation…": "جارٍ الاتصال بمحطة عمل SOC…",
    'Use a "View Site" button to open a tool.': "استخدم زر \"View Site\" لفتح أداة.",
    "Incorrect answer, try again.": "إجابة خاطئة، حاول مرة أخرى.",
    "Please enter a name between 2 and 40 characters.": "يرجى إدخال اسم بين 2 و40 حرفًا.",
    "Please select an option.": "يرجى اختيار خيار.",
    "Please enter an answer.": "يرجى إدخال إجابة.",
    "Hide answer": "إخفاء الإجابة",
    "New task unlocked!": "تم فتح مهمة جديدة!",
    'Press "Start Lab" to start your timer first.': "اضغط \"ابدأ المختبر\" لتشغيل العدّاد أولًا.",
    "Reset all progress for this room? Your timer will restart.": "إعادة ضبط كل التقدم في هذه الغرفة؟ سيُعاد تشغيل العدّاد.",
    "Reveal the answer? Try the hint first!": "إظهار الإجابة؟ جرّب التلميح أولًا!",
    "Network error, please try again.": "خطأ في الشبكة، يرجى المحاولة مرة أخرى.",
    "Thanks for your feedback!": "شكرًا على ملاحظاتك!",
    "Time's up! Reset the room to try again.": "انتهى الوقت! أعد ضبط الغرفة للمحاولة مجددًا.",
    "Complete the previous task first.": "أكمل المهمة السابقة أولًا.",
    "No hint for this question.": "لا يوجد تلميح لهذا السؤال.",
    "Complete the required step in the lab environment first.": "أكمل الخطوة المطلوبة في بيئة المختبر أولًا.",
    "Offensive Security": "الأمن الهجومي",
    "Defensive Security": "الأمن الدفاعي",
    "Easy": "سهل",
    "Medium": "متوسط",
    "Hard": "صعب",
    "Please sign in first.": "يرجى تسجيل الدخول أولًا.",
}

if __name__ == "__main__":
    po = polib.POFile()
    po.metadata = {"Content-Type": "text/plain; charset=UTF-8", "Language": "ar",
                   "Plural-Forms": "nplurals=6; plural=n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : n%100>=3 && n%100<=10 ? 3 : n%100>=11 && n%100<=99 ? 4 : 5;"}
    missing = []
    for msgid, src in msgs.items():
        if msgid not in AR:
            missing.append(msgid)
        po.append(polib.POEntry(msgid=msgid, msgstr=AR.get(msgid, ""), occurrences=[(src, "")],
                                flags=["python-format"] if "%(" in msgid else []))
    out = ROOT / "locale" / "ar" / "LC_MESSAGES"
    out.mkdir(parents=True, exist_ok=True)
    po.save(str(out / "django.po"))
    po.save_as_mofile(str(out / "django.mo"))
    print(f"{len(msgs)} strings, {len(missing)} untranslated")
    for m in missing:
        print("  MISSING:", m)
