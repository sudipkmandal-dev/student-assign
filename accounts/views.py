from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from .models import Profile


def register(request):

    if request.method == "POST":

        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = request.POST.get("role")
        confirm_password = request.POST.get("confirm_password")

        # Public registration is limited to Student and Teacher roles.
        # Admin accounts must be created by an existing administrator.
        if role not in ("STUDENT", "TEACHER"):
            return render(request, "register.html", {
                "error": "Please select a valid account role."
            })

        # Password Check
        if password != confirm_password:
            return render(request, "register.html", {
                "error": "Password does not match."
            })

        # Username Check
        if User.objects.filter(username=username).exists():
            return render(request, "register.html", {
                "error": "Username already exists."
            })

        # Email Check
        if User.objects.filter(email=email).exists():
            return render(request, "register.html", {
                "error": "Email already exists."
            })

        # Create User
        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password
        )

        # Create Profile
        if role == "TEACHER":

         Profile.objects.create(
        user=user,
        role=role,
        is_approved=False
    )

        else:

         Profile.objects.create(
        user=user,
        role=role,
        is_approved=True
    )
         
        

        return redirect("login")

    return render(request, "register.html")

def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            profile = Profile.objects.filter(user=user).first()

            if profile is None:
                return render(
                    request,
                    "login.html",
                    {"error": "Your account profile is missing. Please contact the administrator."}
                )

            if profile.role == "TEACHER" and not profile.is_approved:
                return render(
                    request,
                    "login.html",
                    {"error": "Your Teacher Account is waiting for Admin Approval."}
                )

            login(request, user)

            if profile.role == "STUDENT":
                return redirect("student_dashboard")
            elif profile.role == "TEACHER":
                return redirect("teacher_dashboard")
            elif profile.role == "ADMIN":
                return redirect("admin_dashboard")

        else:

            return render(
                request,
                "login.html",
                {
                    "error": "Invalid Username or Password"
                }
            )

    return render(request, "login.html")




def logout_view(request):

    logout(request)

    return redirect("home")




def home(request):

    return render(request, "home.html")



def error(request):

    return render(request, "error.html")
