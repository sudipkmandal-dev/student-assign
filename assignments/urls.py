from django.urls import path
from . import views

urlpatterns = [

    path(
        "",
        views.assignment_list,
        name="assignment_list"
    ),
    path(
        "submit/<int:assignment_id>/",
        views.submit_assignment,
        name="submit_assignment"
    ),
    path(
    "submitted/",
    views.submitted_assignments,
    name="submitted_assignments"
),

]
