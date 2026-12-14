
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Company
from .forms import CompanyForm


def is_placement_admin(user):
    return (
        user.is_authenticated
        and (user.is_superuser or user.role == "ADMIN")
    )


def role_required(test_func):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


@login_required
@role_required(is_placement_admin)
def company_list(request):
    companies = Company.objects.all()

    return render(
        request,
        "companies/company_list.html",
        {"companies": companies},
    )


@login_required
@role_required(is_placement_admin)
def company_create(request):
    form = CompanyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company added successfully.")
        return redirect("company_list")

    return render(
        request,
        "companies/company_form.html",
        {"form": form, "page_title": "Add Company"},
    )


@login_required
@role_required(is_placement_admin)
def company_edit(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    form = CompanyForm(request.POST or None, instance=company)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company updated successfully.")
        return redirect("company_list")

    return render(
        request,
        "companies/company_form.html",
        {"form": form, "page_title": "Edit Company"},
    )


@login_required
@role_required(is_placement_admin)
@require_POST
def company_delete(request, company_id):
    company = get_object_or_404(Company, id=company_id)

    try:
        company.delete()
        messages.success(request, "Company deleted successfully.")
    except ProtectedError:
        messages.error(
            request,
            "This company has linked jobs and cannot be deleted.",
        )

    return redirect("company_list")
