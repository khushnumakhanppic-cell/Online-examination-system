from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('select/', views.select_exam, name='select_exam'),
    path('start/<int:exam_id>/', views.start_exam, name='start_exam'),
    path('exam/<int:exam_id>/', views.exam_room, name='exam_room'),
    path('submit/<int:exam_id>/', views.submit_exam, name='submit_exam'),
    path('result/', views.result, name='result'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-exam-add/', views.admin_exam_add, name='admin_exam_add'),
    path('admin-exam-delete/<int:exam_id>/', views.admin_exam_delete, name='admin_exam_delete'),
    path('admin-student/<int:user_id>/', views.admin_student_detail, name='admin_student_detail'),
    path('admin-student-delete/<int:user_id>/', views.admin_student_delete, name='admin_student_delete'),
    path('notifications/', views.notification_list, name='notifications'),
    path('result/<int:result_id>/', views.result_detail, name='result_detail'),
    path('admin-question-add/<int:exam_id>/', views.admin_question_add, name='admin_question_add'),
    path('admin-exam-edit/<int:exam_id>/', views.admin_exam_edit, name='admin_exam_edit'),
    path('admin-ai-question/<int:exam_id>/', views.admin_ai_question, name='admin_ai_question'),
]