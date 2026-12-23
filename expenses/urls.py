from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [

    # =========================
    # DASHBOARD
    # =========================

    path(
        "",
        views.dashboard,
        name="dashboard"
    ),

    # =========================
    # LOGIN
    # =========================

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login"
    ),

    # =========================
    # LOGOUT
    # =========================

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # =========================
    # REGISTER
    # =========================

    path(
        "register/",
        views.register,
        name="register"
    ),

    # =========================
    # PERSONAL FINANCE
    # =========================

    path(
        "personal-finance/",
        views.personal_finance,
        name="personal_finance"
    ),

    # =========================
    # DELETE EXPENSE
    # =========================

    path(
        "delete/<int:expense_id>/",
        views.delete_expense,
        name="delete_expense"
    ),

    # =========================
    # INCOME MANAGEMENT
    # =========================

    # View income page and add income
    path(
        "income/",
        views.income,
        name="income"
    ),

    # Edit an existing income record
    path(
        "income/edit/<int:income_id>/",
        views.edit_income,
        name="edit_income"
    ),

    # Delete an existing income record
    path(
        "income/delete/<int:income_id>/",
        views.delete_income,
        name="delete_income"
    ),

    # =========================
    # BUDGET MANAGEMENT
    # =========================

    # View budgets and add a budget
    path(
        "budgeting/",
        views.budgeting,
        name="budgeting"
    ),

    # Edit an existing budget
    path(
        "budgeting/edit/<int:budget_id>/",
        views.edit_budget,
        name="edit_budget"
    ),

    # Delete an existing budget
    path(
        "budgeting/delete/<int:budget_id>/",
        views.delete_budget,
        name="delete_budget"
    ),
      # Savings Management
    path("savings/", views.savings, name="savings"),
    path("savings/edit/<int:savings_id>/", views.edit_savings, name="edit_savings"),
    path("savings/delete/<int:savings_id>/", views.delete_savings, name="delete_savings"),

    # Financial Goals
    path("financial-goals/", views.financial_goals, name="financial_goals"),

    path(
            "financial-goals/edit/<int:goal_id>/",
            views.edit_financial_goal,
            name="edit_financial_goal"
        ),

    path(
            "financial-goals/delete/<int:goal_id>/",
            views.delete_financial_goal,
            name="delete_financial_goal"
        ),
        path(
    "financial-analysis/",
    views.financial_analysis,
    name="financial_analysis"
),
    
]
      