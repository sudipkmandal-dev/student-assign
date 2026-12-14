from django.urls import path
from . import views

urlpatterns = [

    path(
        "student/",
        views.student_dashboard,
        name="student_dashboard"
    ),
    path(
        "student/profile/",
        views.student_profile,
        name="student_profile"
    ),

    path(
        "teacher/",
        views.teacher_dashboard,
        name="teacher_dashboard"
    ),

    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),
    path(
    "create-assignment/",
    views.create_assignment,
    name="create_assignment"
    ),
    path(
    "my-assignments/",
    views.my_assignments,
    name="my_assignments"
    ),
    path(
    "edit-assignment/<int:id>/",
    views.edit_assignment,
    name="edit_assignment"
    ),
    path(
    "delete-assignment/<int:id>/",
    views.delete_assignment,
    name="delete_assignment"
    ),
    path(
    "student-submissions/",
    views.student_submissions,
    name="student_submissions"
    ),
    path(
    "give-marks/<int:id>/",
    views.give_marks,
    name="give_marks"
    ),
    path(
    "teachers/",
    views.teacher_management,
    name="teacher_management"
    ),

    path(
    "approve-teacher/<int:profile_id>/",
    views.approve_teacher,
    name="approve_teacher"
    ),

    path(
    "delete-teacher/<int:profile_id>/",
    views.delete_teacher,
    name="delete_teacher"
    ),

    path(
    "students/",
    views.student_management,
    name="student_management"
    ),

    path(
    "delete-student/<int:profile_id>/",
    views.delete_student,
    name="delete_student"
    ),

    path(
    "assignment-management/",
    views.assignment_management,
    name="assignment_management"
    ),

    path(
    "delete-assignment-admin/<int:id>/",
    views.delete_assignment_admin,
    name="delete_assignment_admin"
    ),
     path(
        "student-management/",
        views.student_management,
        name="student_management"
    ),
    path(
        "submission-management/",
        views.submission_management,
        name="submission_management"
    ),
    path(
    "teacher-submissions/",
    views.teacher_submissions,
    name="teacher_submissions"
    ),
    path(
    "give-marks/<int:id>/",
    views.give_marks,
    name="give_marks"
    ),
    path(
    "my-results/",
    views.my_results,
    name="my_results"
    ),
    path(
    "student-result/",
    views.student_result,
    name="student_result"
    ),
    
    path("teacher-profile/", views.teacher_profile, name="teacher_profile"),

    path("contact/", views.contact, name="contact"),

    

    

    



]

