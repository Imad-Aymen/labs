"""
Data model for the interactive labs.

Lab ─┬─ Task (numbered stage) ─┬─ Question ── Choice (for multiple choice)
     │                         │
     └─ LabProgress (per browser session) ── QuestionProgress

All learner-facing text is stored twice (``*_en`` / ``*_ar``) so the
Arabic translation can be added later without touching the schema.
"""
import re

from django.db import models
from django.utils import timezone
from django.utils.translation import get_language, gettext_lazy as _


class TranslatableMixin:
    """``obj.tr("title")`` -> value of ``title_<lang>``, falling back to English."""

    def tr(self, field):
        lang = (get_language() or "en")[:2]
        value = getattr(self, f"{field}_{lang}", "") or ""
        if not value:
            value = getattr(self, f"{field}_en", "") or ""
        return value


class Lab(TranslatableMixin, models.Model):
    class Module(models.TextChoices):
        OFFENSIVE = "offensive", _("Offensive Security")
        DEFENSIVE = "defensive", _("Defensive Security")

    class Difficulty(models.TextChoices):
        EASY = "easy", _("Easy")
        MEDIUM = "medium", _("Medium")
        HARD = "hard", _("Hard")

    slug = models.SlugField(unique=True)
    # Which lab logic/environment package handles this lab (labs/offensive, labs/defensive)
    module = models.CharField(max_length=20, choices=Module.choices)
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200, blank=True)
    summary_en = models.TextField(blank=True)
    summary_ar = models.TextField(blank=True)
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.EASY)
    duration_minutes = models.PositiveIntegerField(default=10)
    # Countdown for the leaderboard: starts when the learner presses "Start Lab".
    time_limit_minutes = models.PositiveIntegerField(default=30)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title_en

    @property
    def env_template(self):
        return f"labs/{self.module}/environment.html"

    def question_count(self):
        return Question.objects.filter(task__lab=self).count()


class Task(TranslatableMixin, models.Model):
    """A numbered stage of a lab ("Task 1", "Task 2", ...)."""

    lab = models.ForeignKey(Lab, related_name="tasks", on_delete=models.CASCADE)
    number = models.PositiveIntegerField()
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200, blank=True)
    # Trusted HTML authored by staff (seeded from labs/content/<module>/).
    body_en = models.TextField(blank=True)
    body_ar = models.TextField(blank=True)
    # Show the "View Site" icon in the task header and which window to focus.
    uses_environment = models.BooleanField(default=False)
    env_focus = models.CharField(max_length=30, blank=True, help_text="browser / terminal")

    class Meta:
        ordering = ["number"]
        unique_together = [("lab", "number")]

    def __str__(self):
        return f"{self.lab.slug} · Task {self.number}: {self.title_en}"


class Question(TranslatableMixin, models.Model):
    class Kind(models.TextChoices):
        TEXT = "text", "Free text"
        CHOICE = "choice", "Multiple choice"

    task = models.ForeignKey(Task, related_name="questions", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=1)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TEXT)
    prompt_en = models.TextField()
    prompt_ar = models.TextField(blank=True)
    # Answer shown when the learner chooses "Reveal answer".
    answer_en = models.CharField(max_length=255)
    answer_ar = models.CharField(max_length=255, blank=True)
    # Additional accepted spellings (compared after normalisation).
    accepted_answers = models.JSONField(default=list, blank=True)
    case_sensitive = models.BooleanField(default=False)
    hint_en = models.TextField(blank=True)
    hint_ar = models.TextField(blank=True)
    # Lab-environment event that must have happened before the answer counts
    # (e.g. "dirb_scan", "bank_hacked"). Empty = answer-only validation.
    requires_event = models.CharField(max_length=50, blank=True)
    requires_event_msg_en = models.CharField(max_length=255, blank=True)
    requires_event_msg_ar = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["task__number", "order"]

    def __str__(self):
        return f"T{self.task.number}.Q{self.order} {self.prompt_en[:60]}"

    # -- answer checking -------------------------------------------------
    def _normalise(self, value):
        value = re.sub(r"\s+", " ", (value or "").strip())
        if not self.case_sensitive:
            value = value.lower()
        if value.endswith("/") and len(value) > 1:
            value = value.rstrip("/")
        return value

    def all_answers(self):
        if self.kind == self.Kind.CHOICE:
            return [str(c.id) for c in self.choices.all() if c.is_correct]
        return [self.answer_en, self.answer_ar, *self.accepted_answers]

    def is_correct_answer(self, submitted):
        if self.kind == self.Kind.CHOICE:
            return str(submitted).strip() in self.all_answers()
        target = self._normalise(submitted)
        return any(target == self._normalise(a) for a in self.all_answers() if a)

    @property
    def answer_format(self):
        """THM-style mask, e.g. '8881' -> '****', 'BANK HACKED' -> '**** ******'."""
        return re.sub(r"[^\s/:.\-]", "*", self.answer_en)


class Choice(TranslatableMixin, models.Model):
    question = models.ForeignKey(Question, related_name="choices", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=1)
    text_en = models.CharField(max_length=255)
    text_ar = models.CharField(max_length=255, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text_en


class Participant(models.Model):
    """A learner identified by name only (entered on the login page)."""

    name = models.CharField(max_length=40)
    name_key = models.CharField(max_length=40, unique=True)  # lower-cased name
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class LabProgress(models.Model):
    """A participant's run through one lab, plus the state of its virtual environment."""

    lab = models.ForeignKey(Lab, related_name="progress", on_delete=models.CASCADE)
    participant = models.ForeignKey(Participant, related_name="progress", on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    # Countdown start (first "Start Lab") and finish time of the current attempt.
    timer_started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    # Best completion time (seconds) over all attempts — survives "Reset progress".
    best_seconds = models.PositiveIntegerField(null=True, blank=True)
    machine_started_at = models.DateTimeField(null=True, blank=True)
    # Free-form state owned by the lab module (balances, events, files...).
    env_state = models.JSONField(default=dict, blank=True)
    rating = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        unique_together = [("lab", "participant")]

    def __str__(self):
        return f"{self.lab.slug} · {self.participant}"

    # -- timer ------------------------------------------------------------
    @property
    def limit_seconds(self):
        return self.lab.time_limit_minutes * 60

    def elapsed_seconds(self):
        if not self.timer_started_at:
            return 0
        end = self.completed_at or timezone.now()
        return max(0, int((end - self.timer_started_at).total_seconds()))

    def remaining_seconds(self):
        return max(0, self.limit_seconds - self.elapsed_seconds())

    def is_started(self):
        return self.timer_started_at is not None

    def is_expired(self):
        return self.is_started() and self.completed_at is None and self.remaining_seconds() <= 0

    def start_timer(self):
        if not self.timer_started_at:
            self.timer_started_at = timezone.now()
            self.save(update_fields=["timer_started_at"])

    # -- environment events ---------------------------------------------
    def has_event(self, name):
        return name in self.env_state.get("events", [])

    def add_event(self, name):
        events = self.env_state.setdefault("events", [])
        if name not in events:
            events.append(name)
            self.save(update_fields=["env_state"])

    # -- task / question state -------------------------------------------
    def solved_ids(self):
        return set(self.answers.filter(is_correct=True).values_list("question_id", flat=True))

    def task_states(self):
        """Ordered list of (task, completed, unlocked)."""
        solved = self.solved_ids()
        states, previous_done = [], True
        for task in self.lab.tasks.prefetch_related("questions"):
            q_ids = {q.id for q in task.questions.all()}
            done = q_ids.issubset(solved)
            states.append((task, done, previous_done))
            previous_done = previous_done and done
        return states

    def is_task_unlocked(self, task):
        for t, _done, unlocked in self.task_states():
            if t.id == task.id:
                return unlocked
        return False

    def percent(self):
        total = self.lab.question_count()
        return round(100 * len(self.solved_ids()) / total) if total else 0

    def hints_used(self):
        return self.answers.filter(hint_used=True).count()

    def refresh_completion(self):
        if self.completed_at is None and self.percent() == 100:
            self.completed_at = timezone.now()
            taken = self.elapsed_seconds()
            if self.best_seconds is None or taken < self.best_seconds:
                self.best_seconds = taken
            self.save(update_fields=["completed_at", "best_seconds"])


class QuestionProgress(models.Model):
    progress = models.ForeignKey(LabProgress, related_name="answers", on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    is_correct = models.BooleanField(default=False)
    attempts = models.PositiveIntegerField(default=0)
    hint_used = models.BooleanField(default=False)
    answer_revealed = models.BooleanField(default=False)
    solved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("progress", "question")]
