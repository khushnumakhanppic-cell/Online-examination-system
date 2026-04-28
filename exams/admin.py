from django.contrib import admin

# Register your models here.

from .models import Exam, Question, Option, Result


class OptionInline(admin.TabularInline):
    model = Option
    extra = 4


class QuestionAdmin(admin.ModelAdmin):
    list_display = ("question_text", "exam", "marks")
    list_filter = ("exam",)
    search_fields = ("question_text",)
    inlines = [OptionInline]


class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "exam_language", "duration_minutes", "is_active")
    list_filter = ("subject", "is_active")
    search_fields = ("title", "subject")


class ResultAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "score", "total_questions", "submitted_at")
    list_filter = ("exam", "submitted_at")


admin.site.register(Exam, ExamAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Result, ResultAdmin)