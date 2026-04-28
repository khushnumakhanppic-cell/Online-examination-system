import json
import base64
from django.http import JsonResponse
from difflib import SequenceMatcher
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from exams.models import Exam
from .models import CheatingLog, ProctorSnapshot, AudioLog
from django.core.files.base import ContentFile

EXAM_KEYWORDS = [
    "answer", "question", "option", "correct", "exam", "test",
    "python", "django", "html", "css", "database", "model",
    "function", "variable", "loop", "list", "tuple", "dictionary",
    "submit", "copy", "help", "code", "program"
]


def check_exam_related(sentence):
    sentence = sentence.lower()

    score = 0

    for word in EXAM_KEYWORDS:
        if word in sentence:
            score += 1

    similarity_score = score / len(EXAM_KEYWORDS)

    is_exam_related = score > 0

    return is_exam_related, similarity_score


@login_required
def analyze_audio(request):
    if request.method == "POST":
        data = json.loads(request.body)

        exam_id = data.get("exam_id")
        text = data.get("text", "")

        exam = Exam.objects.get(id=exam_id)

        is_related, score = check_exam_related(text)

        AudioLog.objects.create(
            student=request.user,
            exam=exam,
            detected_text=text,
            is_exam_related=is_related,
            similarity_score=score
        )

        if is_related:
            CheatingLog.objects.create(
                student=request.user,
                exam=exam,
                event_type="EXAM_RELATED_AUDIO",
                description=f"Exam related speech detected: {text}"
            )

        return JsonResponse({
            "status": "success",
            "is_exam_related": is_related,
            "score": score
        })

    return JsonResponse({"status": "failed"})


@login_required
def save_snapshot(request):
    if request.method == "POST":
        data = json.loads(request.body)

        exam_id = data.get("exam_id")
        image_data = data.get("image")

        exam = Exam.objects.get(id=exam_id)

        format, imgstr = image_data.split(";base64,")
        file_name = f"snapshot_{request.user.id}_{exam.id}.jpg"

        snapshot = ProctorSnapshot(
            student=request.user,
            exam=exam
        )

        snapshot.image.save(
            file_name,
            ContentFile(base64.b64decode(imgstr)),
            save=True
        )

        return JsonResponse({"status": "saved"})

    return JsonResponse({"status": "failed"})


@staff_member_required
def live_monitor_data(request):
    logs = CheatingLog.objects.all().order_by("-timestamp")[:10]
    snapshots = ProctorSnapshot.objects.all().order_by("-captured_at")[:6]

    return JsonResponse({
        "logs": [
            {
                "student": log.student.username,
                "exam": log.exam.title,
                "event": log.event_type,
                "description": log.description,
                "time": log.timestamp.strftime("%H:%M:%S")
            }
            for log in logs
        ],
        "snapshots": [
            {
                "student": snap.student.username,
                "exam": snap.exam.title,
                "image": snap.image.url,
                "time": snap.captured_at.strftime("%H:%M:%S")
            }
            for snap in snapshots
        ]
    })
@login_required
def log_cheating(request):
    if request.method == "POST":
        data = json.loads(request.body)

        exam_id = data.get("exam_id")
        event_type = data.get("event_type")
        description = data.get("description")

        exam = Exam.objects.get(id=exam_id)

        CheatingLog.objects.create(
            student=request.user,
            exam=exam,
            event_type=event_type,
            description=description
        )

        return JsonResponse({"status": "success"})

    return JsonResponse({"status": "failed"})


@login_required
def proctor_dashboard(request):
    logs = CheatingLog.objects.all().order_by("-timestamp")
    return render(request, "proctor_dashboard.html", {"logs": logs})

@staff_member_required
def live_student_data(request, user_id):
    student = get_object_or_404(User, id=user_id, is_staff=False)

    logs = CheatingLog.objects.filter(student=student).order_by("-timestamp")[:10]
    snapshots = ProctorSnapshot.objects.filter(student=student).order_by("-captured_at")[:6]

    return JsonResponse({
        "logs": [
            {
                "exam": log.exam.title,
                "event": log.event_type,
                "description": log.description,
                "time": log.timestamp.strftime("%H:%M:%S")
            }
            for log in logs
        ],
        "snapshots": [
            {
                "exam": snap.exam.title,
                "image": snap.image.url,
                "time": snap.captured_at.strftime("%H:%M:%S")
            }
            for snap in snapshots
        ]
    })