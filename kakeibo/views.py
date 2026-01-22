from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Category, Expense, Budget


DEFAULT_CATEGORIES = ["食費", "交通", "日用品", "娯楽", "その他"]


def ensure_default_categories(user):
    for name in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(user=user, name=name)


def month_first_day(d):
    return d.replace(day=1)

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    ensure_default_categories(request.user)

    today = timezone.localdate()
    m = month_first_day(today)

    expenses = Expense.objects.filter(
        user=request.user,
        date__year=m.year,
        date__month=m.month
    ).select_related("category").order_by("-date", "-id")

    total_spent = sum((e.amount for e in expenses), Decimal("0"))

    budgets = Budget.objects.filter(
        user=request.user,
        month=m
    ).select_related("category").order_by("category__id")

    rows = []
    for b in budgets:
        used = sum((e.amount for e in expenses if e.category_id == b.category_id), Decimal("0"))
        pct = int((used / b.amount) * 100) if b.amount and b.amount != 0 else 0
        pct = max(0, min(100, pct))
        rows.append({"budget": b, "used": used, "pct": pct})

    return render(request, "kakeibo/dashboard.html", {
        "month": m,
        "expenses": expenses,
        "total_spent": total_spent,
        "budget_rows": rows,
    })


@login_required
def expense_create(request):
    ensure_default_categories(request.user)
    categories = Category.objects.filter(user=request.user).order_by("id")

    if request.method == "POST":
        date = request.POST.get("date")
        amount = request.POST.get("amount")
        category_id = request.POST.get("category")
        description = request.POST.get("description", "")

        category = get_object_or_404(Category, id=category_id, user=request.user)
        Expense.objects.create(
            user=request.user,
            date=date,
            amount=amount,
            category=category,
            description=description,
        )
        return redirect("dashboard")

    return render(request, "kakeibo/expense_form.html", {"categories": categories})


@login_required
def expense_update(request, pk):
    ensure_default_categories(request.user)
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    categories = Category.objects.filter(user=request.user).order_by("id")

    if request.method == "POST":
        expense.date = request.POST.get("date")
        expense.amount = request.POST.get("amount")
        expense.description = request.POST.get("description", "")

        category_id = request.POST.get("category")
        expense.category = get_object_or_404(Category, id=category_id, user=request.user)

        expense.save()
        return redirect("dashboard")

    return render(request, "kakeibo/expense_form.html", {
        "expense": expense,
        "categories": categories
    })


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == "POST":
        expense.delete()
        return redirect("dashboard")
    return render(request, "kakeibo/expense_confirm_delete.html", {"expense": expense})


@login_required
def budget_setting(request):
    ensure_default_categories(request.user)

    today = timezone.localdate()
    m = month_first_day(today)

    categories = Category.objects.filter(user=request.user).order_by("id")
    budgets = Budget.objects.filter(user=request.user, month=m).select_related("category").order_by("category__id")

    if request.method == "POST":
        category_id = request.POST.get("category")
        amount = request.POST.get("amount")
        category = get_object_or_404(Category, id=category_id, user=request.user)

        Budget.objects.update_or_create(
            user=request.user,
            month=m,
            category=category,
            defaults={"amount": amount},
        )
        return redirect("budget_setting")

    return render(request, "kakeibo/budget.html", {
        "month": m,
        "categories": categories,
        "budgets": budgets,
    })


@login_required
def budget_update(request, pk):
    ensure_default_categories(request.user)

    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    categories = Category.objects.filter(user=request.user).order_by("id")

    if request.method == "POST":
        category_id = request.POST.get("category")
        amount = request.POST.get("amount")

        budget.category = get_object_or_404(Category, id=category_id, user=request.user)
        budget.amount = amount
        budget.save()
        return redirect("budget_setting")

    return render(request, "kakeibo/budget_edit.html", {
        "budget": budget,
        "categories": categories
    })


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == "POST":
        budget.delete()
        return redirect("budget_setting")
    return render(request, "kakeibo/budget_confirm_delete.html", {"budget": budget})
