from django.shortcuts import render, redirect
from assignments.models import Assignment
from django.contrib.auth.decorators import login_required
from accounts.models import Profile
from accounts.decorators import role_required
from django.shortcuts import render, redirect, get_object_or_404
from assignments.models import AssignmentSubmission
from quizzes.models import Quiz
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404




# Create your views here.


@login_required
@role_required('STUDENT')
def student_dashboard(request):
    available_quizzes = Quiz.objects.filter(is_published=True).count()
    return render(
        request,
        "student_dashboard.html",
        {"available_quizzes": available_quizzes}
    )


@role_required('TEACHER')
def teacher_dashboard(request):

    return render(
        request,
        "teacher_dashboard.html"
    )


@role_required('ADMIN')
def admin_dashboard(request):

    return render(
        request,
        "admin_dashboard.html"
    )

@role_required('STUDENT')
def student_profile(request):

    return render(
        request,
        "student_profile.html"
    )


@login_required
@role_required('TEACHER')
def teacher_dashboard(request):

    profile = Profile.objects.get(user=request.user)

    
    teacher_assignments = Assignment.objects.filter(
        teacher_name__in=[
            request.user.username,
            request.user.get_full_name()
        ]
    )

    # Total assignments created by this teacher
    my_assignments = teacher_assignments.count()

    # Online MCQ quizzes created by this teacher
    my_quizzes = Quiz.objects.filter(teacher=request.user).count()

    
    student_submissions = AssignmentSubmission.objects.filter(
        assignment__in=teacher_assignments
    )

    # Total student submissions
    total_submissions = student_submissions.count()

    
    pending_evaluation = student_submissions.filter(
        marks__isnull=True
    ).count()

    return render(
        request,
        "teacher_dashboard.html",
        {
            "profile": profile,
            "my_assignments": my_assignments,
            "my_quizzes": my_quizzes,
            "student_submissions": total_submissions,
            "pending_evaluation": pending_evaluation,
        }
    )




@login_required
@role_required('TEACHER')
def create_assignment(request):

    if request.method == "POST":

        subject = request.POST.get("subject")
        title = request.POST.get("title")
        description = request.POST.get("description")
        due_date = request.POST.get("due_date")
        assignment_file = request.FILES.get("assignment_file")

        Assignment.objects.create(
            subject=subject,
            title=title,
            description=description,
            due_date=due_date,
            assignment_file=assignment_file,
            teacher_name=request.user.username
        )

        return redirect("teacher_dashboard")

    return render(
        request,
        "create_assignment.html"
    )


@login_required
@role_required('TEACHER')
def my_assignments(request):

    assignments = Assignment.objects.filter(
        teacher_name=request.user.username
    ).order_by("-created_at")

    return render(
        request,
        "my_assignments.html",
        {
            "assignments": assignments
        }
    )

@login_required
@role_required('TEACHER', 'ADMIN')
def edit_assignment(request, id):

    profile = Profile.objects.filter(
        user=request.user
    ).first()

    # Admin check
    is_admin = (
        request.user.is_superuser
        or (
            profile is not None
            and profile.role == "ADMIN"
        )
    )

    # ==============================
    # ADMIN CAN EDIT ANY ASSIGNMENT
    # ==============================

    if is_admin:

        assignment = get_object_or_404(
            Assignment,
            id=id
        )

    else:

        # ==============================
        # TEACHER CAN EDIT OWN ASSIGNMENT
        # ==============================

        assignment = get_object_or_404(
            Assignment,
            id=id,
            teacher_name=request.user.username
        )

    if request.method == "POST":

        assignment.subject = request.POST.get("subject")

        assignment.title = request.POST.get("title")

        assignment.description = request.POST.get("description")

        assignment.due_date = request.POST.get("due_date")

        if request.FILES.get("assignment_file"):

            assignment.assignment_file = request.FILES.get(
                "assignment_file"
            )

        assignment.save()

        # Admin → Assignment Management
        if is_admin:

            return redirect(
                "assignment_management"
            )

        # Teacher → My Assignments
        return redirect(
            "my_assignments"
        )

    return render(
        request,
        "edit_assignment.html",
        {
            "assignment": assignment
        }
    )


@login_required
@role_required('TEACHER', 'ADMIN')
def delete_assignment(request, id):

    profile = Profile.objects.filter(
        user=request.user
    ).first()

    # Admin check
    is_admin = (
        request.user.is_superuser
        or (
            profile is not None
            and profile.role == "ADMIN"
        )
    )

    # ==============================
    # ADMIN CAN DELETE ANY ASSIGNMENT
    # ==============================

    if is_admin:

        assignment = get_object_or_404(
            Assignment,
            id=id
        )

    else:

        # ==============================
        # TEACHER CAN DELETE OWN ASSIGNMENT
        # ==============================

        assignment = get_object_or_404(
            Assignment,
            id=id,
            teacher_name=request.user.username
        )

    if request.method == "POST":

        assignment.delete()

        # Admin → Assignment Management
        if is_admin:

            return redirect(
                "assignment_management"
            )

        # Teacher → My Assignments
        return redirect(
            "my_assignments"
        )

    return render(
        request,
        "delete_assignment.html",
        {
            "assignment": assignment
        }
    )


@login_required
@role_required('TEACHER')
def student_submissions(request):

    submissions = AssignmentSubmission.objects.filter(
        assignment__teacher_name=request.user.username
    ).order_by("-submitted_at")

    return render(
        request,
        "student_submissions.html",
        {
            "submissions": submissions
        }
    )

@login_required
@role_required('TEACHER')
def give_marks(request, id):

    submission = get_object_or_404(
        AssignmentSubmission,
        id=id,
        assignment__teacher_name=request.user.username
    )

    if request.method == "POST":

        submission.marks = request.POST.get("marks")
        submission.feedback = request.POST.get("feedback")

        submission.save()

        return redirect("student_submissions")

    return render(
        request,
        "give_marks.html",
        {
            "submission": submission
        }
    )

@login_required
@role_required('ADMIN')
def teacher_management(request):

    search = request.GET.get("search", "")

    teachers = Profile.objects.filter(
        role="TEACHER"
    )

    if search:

        teachers = teachers.filter(
            Q(user_username_icontains=search) |
            Q(user_email_icontains=search)
        )

    return render(
        request,
        "teacher_management.html",
        {
            "teachers": teachers,
            "search": search
        }
    )

@login_required
@role_required('ADMIN')
def approve_teacher(request, profile_id):

    profile = get_object_or_404(
        Profile,
        id=profile_id,
        role="TEACHER"
    )

    profile.is_approved = True

    profile.save()

    return redirect("teacher_management")

@login_required
@role_required('ADMIN')
def delete_teacher(request, profile_id):

    profile = get_object_or_404(
        Profile,
        id=profile_id,
        role="TEACHER"
    )

    profile.user.delete()

    return redirect("teacher_management")

@login_required
@role_required('ADMIN')
def student_management(request):

    search = request.GET.get("search", "")

    students = Profile.objects.filter(
        role="STUDENT"
    )

    if search:

        students = students.filter(
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search)
        )

    total_students = students.count()

    return render(
        request,
        "student_management.html",
        {
            "students": students,
            "search": search,
            "total_students": total_students,
        }
    )

@login_required
@role_required('ADMIN')
def delete_student(request, profile_id):

    profile = get_object_or_404(
        Profile,
        id=profile_id,
        role="STUDENT"
    )

    profile.user.delete()

    return redirect("student_management")

@login_required
@role_required('ADMIN')
def assignment_management(request):

    search = request.GET.get("search", "")

    assignments = Assignment.objects.all()

    if search:

        assignments = assignments.filter(
            Q(subject__icontains=search) |
            Q(title__icontains=search) |
            Q(teacher_name__icontains=search)
        )

    total_assignments = assignments.count()

    return render(
        request,
        "assignment_management.html",
        {
            "assignments": assignments,
            "search": search,
            "total_assignments": total_assignments,
        }
    )

@login_required
@role_required('ADMIN')
def delete_assignment_admin(request, id):

    assignment = get_object_or_404(
        Assignment,
        id=id
    )

    assignment.delete()

    return redirect("assignment_management")


@login_required
@role_required('ADMIN')
def admin_dashboard(request):

    
    # DASHBOARD STATISTICS
  
    # Total Students
    total_students = Profile.objects.filter(
        role="STUDENT"
    ).count()


    # Total Teachers
    total_teachers = Profile.objects.filter(
        role="TEACHER"
    ).count()


    # Total Assignments
    total_assignments = Assignment.objects.count()


    # Total Student Submissions
    total_submissions = AssignmentSubmission.objects.count()


    # ==============================
    # ADMIN DASHBOARD
    # ==============================

    return render(
        request,
        "admin_dashboard.html",
        {
            "total_students": total_students,
            "total_teachers": total_teachers,
            "total_assignments": total_assignments,
            "total_submissions": total_submissions,
        }
    )



@login_required
@role_required('ADMIN')
def student_management(request):

    search = request.GET.get("search", "")

    students = Profile.objects.filter(
        role="STUDENT"
    )

    if search:
        students = students.filter(
            user__username__icontains=search
        )

    total_students = students.count()

    return render(
        request,
        "student_management.html",
        {
            "students": students,
            "total_students": total_students,
            "search": search,
        }
    )




@login_required
@role_required('ADMIN')
def submission_management(request):

    submissions = AssignmentSubmission.objects.select_related(
        "assignment",
        "student"
    ).all().order_by("-submitted_at")

    return render(
        request,
        "submission_management.html",
        {
            "submissions": submissions,
            "total_submissions": submissions.count(),
        }
    )

@login_required
@role_required('TEACHER')
def teacher_submissions(request):

    submissions = AssignmentSubmission.objects.filter(
        assignment__teacher_name=request.user.username
    ).select_related(
        "assignment",
        "student"
    ).order_by(
        "-submitted_at"
    )

    return render(
        request,
        "teacher_submissions.html",
        {
            "submissions": submissions,
        }
    )

@login_required
@role_required('TEACHER')
def give_marks(request, id):

    submission = get_object_or_404(
        AssignmentSubmission,
        id=id,
        assignment__teacher_name=request.user.username
    )

    if request.method == "POST":

        marks = request.POST.get("marks")

        feedback = request.POST.get("feedback")

        submission.marks = marks

        submission.feedback = feedback

        submission.save()

        return redirect("teacher_submissions")

    return render(
        request,
        "give_marks.html",
        {
            "submission": submission
        }
    )

@login_required
@role_required('STUDENT')
def my_results(request):

    submissions = AssignmentSubmission.objects.filter(
        student=request.user
    ).order_by("-submitted_at")

    return render(
        request,
        "my_results.html",
        {
            "submissions": submissions
        }
    )

@login_required
@role_required('STUDENT')
def student_result(request):

    submissions = AssignmentSubmission.objects.filter(
        student=request.user
    ).select_related("assignment")

    return render(
        request,
        "student_result.html",
        {
            "submissions": submissions
        }
    )



@role_required('TEACHER')
def teacher_profile(request):

    profile = Profile.objects.get(user=request.user)

    return render(
        request,
        "teacher_profile.html",
        {
            "profile": profile
        }
    )

def contact(request):

    return render(
        request,
        "contact.html"
    )