from django.contrib import admin

# Register your models here.

from .models import CheatingLog

@admin.register(CheatingLog)
class CheatingLogAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "event_type", "timestamp")
    list_filter = ("event_type", "exam", "timestamp")
    search_fields = ("student__username", "description")