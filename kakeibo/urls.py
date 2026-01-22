from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("expense/new/", views.expense_create, name="expense_create"),
    path("expense/<int:pk>/edit/", views.expense_update, name="expense_update"),
    path("expense/<int:pk>/delete/", views.expense_delete, name="expense_delete"),
    path("budget/", views.budget_setting, name="budget_setting"),
    path("budget/<int:pk>/edit/", views.budget_update, name="budget_update"),
    path("budget/<int:pk>/delete/", views.budget_delete, name="budget_delete"),
    path("accounts/signup/", views.signup, name="signup"),
]
