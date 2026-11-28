"""
python manage.py seed_labs            # create / update every lab
python manage.py seed_labs offensive  # only one lab module

Idempotent: re-running updates the content without touching learner progress
(questions are matched by task + order).
"""
import importlib
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from labs.models import Choice, Lab, Question, Task

MODULES = ["offensive", "defensive"]
CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"
LANGS = ["en", "ar"]


def read_body(module, number, lang):
    path = CONTENT_DIR / module / f"task{number}.{lang}.html"
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


class Command(BaseCommand):
    help = "Load the lab content (labs, tasks, questions, hints, answers)."

    def add_arguments(self, parser):
        parser.add_argument("modules", nargs="*", help=f"Lab modules to seed (default: {', '.join(MODULES)})")

    @transaction.atomic
    def handle(self, *args, **opts):
        self.verbosity = opts.get("verbosity", 1)
        for module in opts["modules"] or MODULES:
            try:
                data = importlib.import_module(f"labs.{module}.seed")
            except ModuleNotFoundError as exc:
                raise CommandError(f"Unknown lab module '{module}'") from exc
            self.seed(module, data)

    def log(self, msg):
        if self.verbosity:
            self.stdout.write(msg)

    def seed(self, module, data):
        lab_fields = dict(data.LAB)
        slug = lab_fields.pop("slug")
        lab, created = Lab.objects.update_or_create(slug=slug, defaults=lab_fields)
        self.log(f"{'Created' if created else 'Updated'} lab: {lab}")

        keep_tasks = []
        for t in data.TASKS:
            t = dict(t)
            questions = t.pop("questions", [])
            number = t.pop("number")
            for lang in LANGS:
                t[f"body_{lang}"] = read_body(module, number, lang)
            task, _ = Task.objects.update_or_create(lab=lab, number=number, defaults=t)
            keep_tasks.append(task.id)

            keep_q = []
            for order, q in enumerate(questions, start=1):
                q = dict(q)
                choices = q.pop("choices", [])
                q.setdefault("kind", "text")
                q.setdefault("accepted_answers", [])
                question, _ = Question.objects.update_or_create(task=task, order=order, defaults=q)
                keep_q.append(question.id)
                if choices:
                    question.choices.all().delete()
                    for c_order, choice in enumerate(choices, start=1):
                        text_en, correct = choice[0], choice[1]
                        text_ar = choice[2] if len(choice) > 2 else ""
                        Choice.objects.create(question=question, order=c_order, text_en=text_en,
                                              text_ar=text_ar, is_correct=correct)
            task.questions.exclude(id__in=keep_q).delete()
            self.log(f"  Task {number}: {task.title_en} ({len(questions)} question(s))")
        lab.tasks.exclude(id__in=keep_tasks).delete()
        self.log(self.style.SUCCESS(f"Lab '{slug}' ready."))
