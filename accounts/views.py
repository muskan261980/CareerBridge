from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse_lazy

from .forms import StudentRegistrationForm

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
                backend="django.contrib.auth.backends.ModelBackend"
            )
            return redirect("dashboard")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


class RoleBasedLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        if self.request.user.role == "ADMIN":
            return reverse_lazy("admin_dashboard")

        return reverse_lazy("student_dashboard")


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("login")


@login_required
def dashboard(request):
    if request.user.role == "ADMIN":
        return redirect("admin_dashboard")

    return redirect("student_dashboard")


@login_required
@user_passes_test(lambda user: user.role == "STUDENT")
def student_dashboard(request):
    return render(request, "accounts/student_dashboard.html")


@login_required
@user_passes_test(lambda user: user.role == "ADMIN")
def admin_dashboard(request):
    return render(request, "accounts/admin_dashboard.html")
