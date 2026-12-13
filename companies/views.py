
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404

from .models import Company
from .forms import CompanyForm


def is_placement_admin(user):
    return user.is_superuser or (
        user.is_authenticated and user.role == "ADMIN"
    )


admin_required = user_passes_test(is_placement_admin)


@login_required
@admin_required
def company_list(request):
    companies = Company.objects.all()
    return render(
        request,
        "companies/company_list.html",
        {"companies": companies},
    )


@login_required
@admin_required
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
@admin_required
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
@admin_required
def company_delete(request, company_id):
    company = get_object_or_404(Company, id=company_id)

    if request.method == "POST":
        try:
            company.delete()
            messages.success(request, "Company deleted successfully.")
        except Exception:
            messages.error(
                request,
                "This company has linked jobs and cannot be deleted.",
            )

    return redirect("company_list")
