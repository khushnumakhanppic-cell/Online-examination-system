from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from httpx import request
from .models import Exam, Question, Option, Result
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from proctoring.models import CheatingLog
from django.utils import timezone
from django.http import HttpResponse
from .models import Notification, Exam
from datetime import timedelta
from datetime import datetime
from django.contrib import messages
from django.utils.timezone import make_aware
import random
import os
import json
import re
from google import genai



# Create your views here.

def home(request):
    return render(request, 'home.html')

@login_required
def dashboard(request):
    now = timezone.now()

    exams = Exam.objects.filter(
        is_active=True,
        start_time__lte=now,
        end_time__gte=now
    )

    return render(request, 'dashboard.html', {'exams': exams})
@login_required
def select_exam(request):
    exams = Exam.objects.filter(is_active=True)
    return render(request, 'select_exam.html', {'exams': exams})


@login_required
def start_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    now = timezone.now()

    # ❌ Exam expired
    if now > exam.end_time:
        return HttpResponse("Exam time is over. You cannot attend this exam.")

    # ❌ Exam not started
    if now < exam.start_time:
        return HttpResponse("Exam has not started yet.")

    return render(request, "exam_page.html", {"exam": exam})
@login_required
def exam_room(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, is_active=True)
    questions = Question.objects.filter(exam=exam)
    return render(request, 'exam_room.html', {
        'exam': exam,
        'questions': questions
    })

@login_required
def submit_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    now = timezone.now()

    # ❌ Already attempted (double safety)
    if Result.objects.filter(student=request.user, exam=exam).exists():
        return HttpResponse("You have already attempted this exam.")

    # ❌ Exam expired (extra safety)
    if now > exam.end_time:
        return HttpResponse("Exam time is over. Submission not allowed.")

    if request.method == "POST":
        questions = Question.objects.filter(exam=exam)
        score = 0

        for question in questions:
            selected_option_id = request.POST.get(f"question_{question.id}")

            if selected_option_id:
                option = Option.objects.get(id=selected_option_id)
                if option.is_correct:
                    score += question.marks

        # ✅ Save result
        result = Result.objects.create(
            student=request.user,
            exam=exam,
            score=score,
            total_questions=questions.count()
        )

        # 🔥 Direct result page
        return redirect("result_detail", result_id=result.id)

    return redirect('dashboard')

@login_required
def result_detail(request, result_id):
    result = get_object_or_404(Result, id=result_id, student=request.user)

    return render(request, 'result_detail.html', {
        'result': result
    })

@login_required
def result(request):
    results = Result.objects.filter(student=request.user).order_by('-submitted_at')
    return render(request, 'result.html', {'results': results})

@staff_member_required
def admin_dashboard(request):
    exams = Exam.objects.all().order_by("-created_at")
    students = User.objects.filter(is_staff=False)
    results = Result.objects.all().order_by("-submitted_at")
    logs = CheatingLog.objects.all().order_by("-timestamp")

    return render(request, "admin_dashboard.html", {
        "exams": exams,
        "students": students,
        "results": results,
        "logs": logs,
        "total_exams": exams.count(),
        "total_students": students.count(),
        "total_results": results.count(),
        "total_logs": logs.count(),
    })


@staff_member_required
def admin_exam_add(request):
    if request.method == "POST":
        title = request.POST.get("title")
        subject = request.POST.get("subject")
        exam_language = request.POST.get("exam_language")
        duration_minutes = int(request.POST.get("duration_minutes"))
        total_marks = request.POST.get("total_marks")

        start_time = timezone.now()
        end_time = start_time + timedelta(minutes=duration_minutes)

        # 🔥 FIRST → exam create karo
        exam = Exam.objects.create(
            title=title,
            subject=subject,
            exam_language=exam_language,
            duration_minutes=duration_minutes,
            total_marks=total_marks,
            start_time=start_time,
            end_time=end_time,
            is_active=True,
            created_by=request.user
        )

        # 🔥 THEN → notification create karo
        students = User.objects.filter(is_staff=False)

        for student in students:
            Notification.objects.create(
                user=student,
                message=f"New Exam Added: {exam.title}",
                exam=exam
            )

        return redirect("admin_dashboard")

    return render(request, "admin_exam_add.html")
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-created_at")

    # mark as read
    notifications.update(is_read=True)

    return render(request, "notifications.html", {
        "notifications": notifications
    })
@staff_member_required
def admin_question_add(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    if request.method == "POST":
        question_text = request.POST.get("question_text")
        marks = request.POST.get("marks")

        option1 = request.POST.get("option1")
        option2 = request.POST.get("option2")
        option3 = request.POST.get("option3")
        option4 = request.POST.get("option4")

        correct_option = request.POST.get("correct_option")

        question = Question.objects.create(
            exam=exam,
            question_text=question_text,
            marks=marks
        )

        Option.objects.create(
            question=question,
            option_text=option1,
            is_correct=(correct_option == "1")
        )

        Option.objects.create(
            question=question,
            option_text=option2,
            is_correct=(correct_option == "2")
        )

        Option.objects.create(
            question=question,
            option_text=option3,
            is_correct=(correct_option == "3")
        )

        Option.objects.create(
            question=question,
            option_text=option4,
            is_correct=(correct_option == "4")
        )

        return redirect("admin_dashboard")

    return render(request, "admin_question_add.html", {"exam": exam})

@staff_member_required
def admin_exam_edit(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    if request.method == "POST":
        exam.title = request.POST.get("title") or exam.title
        exam.subject = request.POST.get("subject") or exam.subject
        exam.exam_language = request.POST.get("exam_language") or exam.exam_language
        exam.duration_minutes = int(request.POST.get("duration_minutes") or exam.duration_minutes)
        exam.total_marks = int(request.POST.get("total_marks") or exam.total_marks)

        start_date = request.POST.get("start_date")
        start_time = request.POST.get("start_time")
        end_date = request.POST.get("end_date")
        end_time = request.POST.get("end_time")

        if start_date and start_time and end_date and end_time:
            start_dt = datetime.strptime(f"{start_date} {start_time}", "%Y-%m-%d %H:%M")
            end_dt = datetime.strptime(f"{end_date} {end_time}", "%Y-%m-%d %H:%M")

            start_dt = make_aware(start_dt)
            end_dt = make_aware(end_dt)

            if end_dt <= start_dt:
                messages.error(request, "End time must be after start time.")
                return redirect("admin_exam_edit", exam_id=exam.id)

            exam.start_time = start_dt
            exam.end_time = end_dt

        exam.is_active = "is_active" in request.POST
        exam.save()

        messages.success(request, "Exam updated successfully.")
        return redirect("admin_dashboard")

    return render(request, "admin_exam_edit.html", {"exam": exam})
@staff_member_required
def admin_exam_delete(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    exam.delete()
    return redirect("admin_dashboard")

@staff_member_required
def admin_student_detail(request, user_id):
    student = get_object_or_404(User, id=user_id, is_staff=False)

    results = Result.objects.filter(student=student).order_by("-submitted_at")
    logs = CheatingLog.objects.filter(student=student).order_by("-timestamp")

    return render(request, "admin_student_detail.html", {
        "student": student,
        "results": results,
        "logs": logs,
    })

@staff_member_required
def admin_student_delete(request, user_id):
    student = get_object_or_404(User, id=user_id, is_staff=False)

    if request.method == "POST":
        student.delete()
        return redirect("admin_dashboard")

    return redirect("admin_dashboard")

def generate_free_questions(topic, difficulty, num_questions):
    questions = []

    templates = [
        f"What is {topic}?",
        f"Which option is correct about {topic}?",
        f"{topic} is mainly used for what?",
        f"Choose the correct statement about {topic}.",
        f"Which of the following best describes {topic}?"
    ]

    for i in range(num_questions):
        question_text = random.choice(templates)

        options = [
            f"Correct concept of {topic}",
            f"Wrong concept of {topic}",
            f"Unrelated concept",
            f"None of the above"
        ]

        correct_index = 0

        questions.append({
            "question": question_text,
            "options": options,
            "correct_index": correct_index,
            "marks": 1
        })

    return questions


@staff_member_required
def admin_ai_question(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    if request.method == "POST":
        topic = request.POST.get("topic")
        difficulty = request.POST.get("difficulty")
        num_questions = int(request.POST.get("num_questions"))

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

        prompt = f"""
Generate {num_questions} real MCQ questions for an online exam.

Exam Title: {exam.title}
Subject: {exam.subject}
Topic: {topic}
Difficulty: {difficulty}

Rules:
- Each question must be meaningful and exam-like.
- Each question must have exactly 4 options.
- Only one option should be correct.
- Return ONLY valid JSON.
- Do not write explanation.
- Do not use markdown.

JSON format:
[
  {{
    "question": "Question text",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_index": 0,
    "marks": 1
  }}
]
"""

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            ai_text = response.text.strip()

            # Agar Gemini accidentally ```json laga de, to remove kar do
            ai_text = re.sub(r"^```json", "", ai_text)
            ai_text = re.sub(r"^```", "", ai_text)
            ai_text = re.sub(r"```$", "", ai_text).strip()

            questions_data = json.loads(ai_text)

            for item in questions_data:
                question = Question.objects.create(
                    exam=exam,
                    question_text=item["question"],
                    marks=item.get("marks", 1)
                )

                for index, option_text in enumerate(item["options"]):
                    Option.objects.create(
                        question=question,
                        option_text=option_text,
                        is_correct=(index == item["correct_index"])
                    )

            messages.success(request, "Gemini AI questions added successfully.")
            return redirect("admin_dashboard")

        except Exception as e:
            messages.error(request, f"Gemini AI error: {e}")
            return redirect("admin_ai_question", exam_id=exam.id)

    return render(request, "admin_ai_question.html", {"exam": exam})