
from functools import wraps

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy

from .forms import StudentRegistrationForm


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def is_placement_admin(user):
    return user.is_authenticated and user.role == "ADMIN"


def role_required(test_func):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    return redirect("login")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend",
            )
            return redirect("dashboard")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


class RoleBasedLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        if is_placement_admin(self.request.user):
            return reverse_lazy("admin_dashboard")

        if is_student(self.request.user):
            return reverse_lazy("student_dashboard")

        raise PermissionDenied


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("login")


@login_required
def dashboard(request):
    if is_placement_admin(request.user):
        return redirect("admin_dashboard")

    if is_student(request.user):
        return redirect("student_dashboard")

    raise PermissionDenied


@login_required
@role_required(is_student)
def student_dashboard(request):
    return render(request, "accounts/student_dashboard.html")


@login_required
@role_required(is_placement_admin)
def admin_dashboard(request):
    return render(request, "accounts/admin_dashboard.html")
