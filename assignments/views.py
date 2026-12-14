from django.shortcuts import render
from .models import Assignment
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required


from django.shortcuts import render, redirect, get_object_or_404
from .models import Assignment, AssignmentSubmission

@role_required("STUDENT")
def assignment_list(request):

    assignments = Assignment.objects.all().order_by("-created_at")

    return render(
        request,
        "assignment_list.html",
        {
            "assignments": assignments
        }
    )

@login_required
@role_required("STUDENT")
def submit_assignment(request, assignment_id):

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id
    )

    if request.method == "POST":

        file = request.FILES.get("submission_file")
        comment = request.POST.get("comment")

        AssignmentSubmission.objects.create(
            assignment=assignment,
            student=request.user,
            submission_file=file,
            comment=comment
        )

        return redirect("assignment_list")

    return render(
        request,
        "submit_assignment.html",
        {
            "assignment": assignment
        }
    )

@login_required
@role_required("STUDENT")
def submitted_assignments(request):

    submissions = AssignmentSubmission.objects.filter(
        student=request.user
    ).order_by("-submitted_at")

    return render(
        request,
        "submitted_assignments.html",
        {
            "submissions": submissions
        }
    )

