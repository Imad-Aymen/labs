from django.contrib import admin

from .models import Choice, Lab, LabProgress, Question, QuestionProgress, Task


class TaskInline(admin.StackedInline):
    model = Task
    extra = 0
    fields = ("number", "title_en", "title_ar", "uses_environment", "env_focus")
    show_change_link = True


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 0
    show_change_link = True


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ("title_en", "module", "difficulty", "duration_minutes", "is_published", "order")
    list_filter = ("module", "is_published")
    prepopulated_fields = {"slug": ("title_en",)}
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("__str__", "lab", "number", "uses_environment")
    list_filter = ("lab",)
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "kind", "answer_en", "requires_event")
    list_filter = ("task__lab", "kind")
    inlines = [ChoiceInline]


class QuestionProgressInline(admin.TabularInline):
    model = QuestionProgress
    extra = 0


@admin.register(LabProgress)
class LabProgressAdmin(admin.ModelAdmin):
    list_display = ("__str__", "lab", "started_at", "completed_at", "rating")
    list_filter = ("lab",)
    inlines = [QuestionProgressInline]
