from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.create_quiz, name="create_quiz"),
    path("my-quizzes/", views.my_quizzes, name="my_quizzes"),
    path("delete/<int:quiz_id>/", views.delete_quiz, name="delete_quiz"),
    path("", views.quiz_list, name="quiz_list"),
    path("<int:quiz_id>/take/", views.take_quiz, name="take_quiz"),
    path("result/<int:attempt_id>/", views.quiz_result, name="quiz_result"),
    path("<int:quiz_id>/results/", views.teacher_quiz_results, name="teacher_quiz_results"),
]
