from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from .models import Quiz, Question, QuizAttempt, QuizAnswer
from accounts.decorators import role_required


def _is_teacher(user):
    return hasattr(user, "profile") and user.profile.role == "TEACHER"


def _is_student(user):
    return hasattr(user, "profile") and user.profile.role == "STUDENT"


@login_required
@role_required("TEACHER")
def create_quiz(request):
    if not _is_teacher(request.user):
        return render(request, "quiz_error.html", {"message": "Only teachers can create quizzes."})

    if request.method == "POST":
        subject = request.POST.get("subject", "").strip()
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        try:
            question_count = int(request.POST.get("question_count", "0") or 0)
        except (TypeError, ValueError):
            question_count = 0

        if not subject or not title or question_count < 1 or question_count > 100:
            return render(request, "create_quiz.html", {"error": "Enter quiz details and add at least one question."})

        questions_data = []
        for i in range(question_count):
            text = request.POST.get(f"question_{i}", "").strip()
            options = {
                "A": request.POST.get(f"option_a_{i}", "").strip(),
                "B": request.POST.get(f"option_b_{i}", "").strip(),
                "C": request.POST.get(f"option_c_{i}", "").strip(),
                "D": request.POST.get(f"option_d_{i}", "").strip(),
            }
            correct = request.POST.get(f"correct_{i}", "").strip().upper()
            marks_raw = request.POST.get(f"marks_{i}", "1").strip()

            try:
                marks = max(1, int(marks_raw))
            except ValueError:
                marks = 1

            if not text or any(not value for value in options.values()) or correct not in options:
                return render(
                    request,
                    "create_quiz.html",
                    {"error": f"Please complete question {i + 1}, all four options, and choose the correct answer."},
                )

            questions_data.append((text, options, correct, marks))

        with transaction.atomic():
            quiz = Quiz.objects.create(
                subject=subject,
                title=title,
                description=description,
                teacher=request.user,
                is_published=True,
            )
            Question.objects.bulk_create([
                Question(
                    quiz=quiz,
                    text=text,
                    option_a=options["A"],
                    option_b=options["B"],
                    option_c=options["C"],
                    option_d=options["D"],
                    correct_option=correct,
                    marks=marks,
                    order=index + 1,
                )
                for index, (text, options, correct, marks) in enumerate(questions_data)
            ])

        return redirect("my_quizzes")

    return render(request, "create_quiz.html")


@login_required
@role_required("TEACHER")
def my_quizzes(request):
    if not _is_teacher(request.user):
        return render(request, "quiz_error.html", {"message": "Only teachers can access this page."})

    quizzes = Quiz.objects.filter(teacher=request.user).prefetch_related("questions")
    return render(request, "my_quizzes.html", {"quizzes": quizzes})


@login_required
@role_required("TEACHER")
def delete_quiz(request, quiz_id):
    if not _is_teacher(request.user):
        return render(request, "quiz_error.html", {"message": "Only teachers can delete quizzes."})

    quiz = get_object_or_404(Quiz, id=quiz_id, teacher=request.user)
    if request.method == "POST":
        quiz.delete()
        return redirect("my_quizzes")
    return render(request, "delete_quiz.html", {"quiz": quiz})


@login_required
@role_required("STUDENT")
def quiz_list(request):
    if not _is_student(request.user):
        return render(request, "quiz_error.html", {"message": "Only students can access online quizzes."})

    quizzes = Quiz.objects.filter(is_published=True).select_related("teacher").prefetch_related("questions")
    attempts = {
        attempt.quiz_id: attempt
        for attempt in QuizAttempt.objects.filter(student=request.user, quiz__in=quizzes)
    }
    for quiz in quizzes:
        quiz.student_attempt = attempts.get(quiz.id)
    return render(request, "quiz_list.html", {"quizzes": quizzes})


@login_required
@role_required("STUDENT")
def take_quiz(request, quiz_id):
    if not _is_student(request.user):
        return render(request, "quiz_error.html", {"message": "Only students can take quizzes."})

    quiz = get_object_or_404(
        Quiz.objects.prefetch_related("questions"),
        id=quiz_id,
        is_published=True,
    )
    existing = QuizAttempt.objects.filter(quiz=quiz, student=request.user).first()
    if existing:
        return redirect("quiz_result", attempt_id=existing.id)

    if request.method == "POST":
        questions = list(quiz.questions.all())
        score = 0
        answers = []

        for question in questions:
            selected = request.POST.get(f"question_{question.id}", "").strip().upper()
            is_correct = selected in {"A", "B", "C", "D"} and selected == question.correct_option
            marks = question.marks if is_correct else 0
            score += marks
            answers.append(
                QuizAnswer(
                    question=question,
                    selected_option=selected if selected in {"A", "B", "C", "D"} else "",
                    is_correct=is_correct,
                    marks_awarded=marks,
                )
            )

        with transaction.atomic():
            attempt = QuizAttempt.objects.create(
                quiz=quiz,
                student=request.user,
                score=score,
                total_marks=sum(q.marks for q in questions),
            )
            for answer in answers:
                answer.attempt = attempt
            QuizAnswer.objects.bulk_create(answers)

        return redirect("quiz_result", attempt_id=attempt.id)

    return render(request, "take_quiz.html", {"quiz": quiz})


@login_required
@role_required("STUDENT")
def quiz_result(request, attempt_id):
    if not _is_student(request.user):
        return render(request, "quiz_error.html", {"message": "Only students can view quiz results."})

    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("quiz"),
        id=attempt_id,
        student=request.user,
    )
    answers = list(
        attempt.answers.select_related("question").order_by("question__order", "question__id")
    )
    for answer in answers:
        answer.selected_text = answer.question.option_text(answer.selected_option)
        answer.correct_text = answer.question.option_text(answer.question.correct_option)
    return render(
        request,
        "quiz_result.html",
        {
            "attempt": attempt,
            "answers": answers,
        },
    )


@login_required
@role_required("TEACHER")
def teacher_quiz_results(request, quiz_id):
    if not _is_teacher(request.user):
        return render(request, "quiz_error.html", {"message": "Only teachers can view quiz results."})

    quiz = get_object_or_404(Quiz, id=quiz_id, teacher=request.user)
    attempts = quiz.attempts.select_related("student").order_by("-submitted_at")
    return render(request, "teacher_quiz_results.html", {"quiz": quiz, "attempts": attempts})
