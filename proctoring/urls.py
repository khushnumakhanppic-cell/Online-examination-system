from django.urls import path
from . import views

urlpatterns = [
    path('log-cheating/', views.log_cheating, name='log_cheating'),
    path('dashboard/', views.proctor_dashboard, name='proctor_dashboard'),
    path("save-snapshot/", views.save_snapshot, name="save_snapshot"),
    path("analyze-audio/", views.analyze_audio, name="analyze_audio"),
    path("live-monitor-data/", views.live_monitor_data, name="live_monitor_data"),
    path("live-student-data/<int:user_id>/", views.live_student_data, name="live_student_data"),
]