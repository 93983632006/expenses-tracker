from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.utils import timezone

from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Expense, Income, Budget
from .forms import ExpenseForm, IncomeForm, BudgetForm
from .models import Savings
from .forms import SavingsForm
from .models import FinancialGoal
from .forms import FinancialGoalForm


# =========================================================
# DASHBOARD
# =========================================================

@login_required(login_url="login")
def dashboard(request):

    today = timezone.localdate()

    # Get only the logged-in user's expenses
    expenses = Expense.objects.filter(
        user=request.user
    ).order_by("-date", "-id")

    # Search expenses
    search = request.GET.get("search", "").strip()

    if search:
        expenses = expenses.filter(
            title__icontains=search
        )

    # Filter expenses by category
    category = request.GET.get("category", "").strip()

    if category:
        expenses = expenses.filter(
            category=category
        )

    # Calculate total expenses
    total_expenses = (
        Expense.objects
        .filter(user=request.user)
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    # Calculate current month's expenses
    monthly_expenses = (
        Expense.objects
        .filter(
            user=request.user,
            date__year=today.year,
            date__month=today.month
        )
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    # Count expenses
    expense_count = Expense.objects.filter(
        user=request.user
    ).count()

    # Category totals
    category_totals = (
        Expense.objects
        .filter(user=request.user)
        .values("category")
        .annotate(
            total=Sum("amount"),
            count=Count("id")
        )
        .order_by("-total")
    )

    # Category chart data
    category_chart = list(
        Expense.objects
        .filter(user=request.user)
        .values("category")
        .annotate(total=Sum("amount"))
        .order_by("category")
    )

    category_labels = [
        item["category"]
        for item in category_chart
    ]

    category_values = [
        float(item["total"])
        for item in category_chart
    ]

    # Monthly chart data for the current year
    monthly_chart = list(
        Expense.objects
        .filter(
            user=request.user,
            date__year=today.year
        )
        .annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )

    monthly_labels = [
        item["month"].strftime("%b")
        for item in monthly_chart
    ]

    monthly_values = [
        float(item["total"])
        for item in monthly_chart
    ]

    # Add a new expense
    if request.method == "POST":

        form = ExpenseForm(request.POST)

        if form.is_valid():

            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()

            messages.success(
                request,
                "Expense added successfully!"
            )

            return redirect("dashboard")

    else:
        form = ExpenseForm()

    # Dashboard context
    context = {
        "expenses": expenses,
        "total_expenses": total_expenses,
        "monthly_expenses": monthly_expenses,
        "expense_count": expense_count,
        "category_totals": category_totals,
        "category_labels": category_labels,
        "category_values": category_values,
        "monthly_labels": monthly_labels,
        "monthly_values": monthly_values,
        "current_year": today.year,
        "form": form,
        "search": search,
        "selected_category": category,
        "categories": Expense.CATEGORY_CHOICES,
    }

    return render(
        request,
        "expenses/dashboard.html",
        context
    )


# =========================================================
# DELETE EXPENSE
# =========================================================

@login_required(login_url="login")
def delete_expense(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
        user=request.user
    )

    if request.method == "POST":

        expense.delete()

        messages.success(
            request,
            "Expense deleted successfully!"
        )

    return redirect("dashboard")


# =========================================================
# INCOME MANAGEMENT
# =========================================================

@login_required(login_url="login")
def income(request):

    today = timezone.localdate()

    # Get the logged-in user's income records
    incomes = Income.objects.filter(
        user=request.user
    ).order_by("-date", "-id")

    # Calculate total income
    total_income = (
        Income.objects
        .filter(user=request.user)
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    # Calculate current month's income
    monthly_income = (
        Income.objects
        .filter(
            user=request.user,
            date__year=today.year,
            date__month=today.month
        )
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    # Add new income
    if request.method == "POST":

        form = IncomeForm(request.POST)

        if form.is_valid():

            income_record = form.save(commit=False)
            income_record.user = request.user
            income_record.save()

            messages.success(
                request,
                "Income added successfully!"
            )

            return redirect("income")

    else:
        form = IncomeForm()

    context = {
        "form": form,
        "incomes": incomes,
        "total_income": total_income,
        "monthly_income": monthly_income,
    }

    return render(
        request,
        "expenses/income.html",
        context
    )


# =========================================================
# EDIT INCOME
# =========================================================

@login_required(login_url="login")
def edit_income(request, income_id):

    income_record = get_object_or_404(
        Income,
        id=income_id,
        user=request.user
    )

    if request.method == "POST":

        form = IncomeForm(
            request.POST,
            instance=income_record
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Income updated successfully!"
            )

            return redirect("income")

    else:

        form = IncomeForm(
            instance=income_record
        )

    today = timezone.localdate()

    incomes = Income.objects.filter(
        user=request.user
    ).order_by("-date", "-id")

    total_income = (
        Income.objects
        .filter(user=request.user)
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    monthly_income = (
        Income.objects
        .filter(
            user=request.user,
            date__year=today.year,
            date__month=today.month
        )
        .aggregate(total=Sum("amount"))["total"] or 0
    )

    context = {
        "form": form,
        "editing": True,
        "editing_income": income_record,
        "incomes": incomes,
        "total_income": total_income,
        "monthly_income": monthly_income,
    }

    return render(
        request,
        "expenses/income.html",
        context
    )


# =========================================================
# DELETE INCOME
# =========================================================

@login_required(login_url="login")
def delete_income(request, income_id):

    income_record = get_object_or_404(
        Income,
        id=income_id,
        user=request.user
    )

    if request.method == "POST":

        income_record.delete()

        messages.success(
            request,
            "Income deleted successfully!"
        )

    return redirect("income")


# =========================================================
# REGISTER
# =========================================================

def register(request):

    if request.method == "POST":

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            # Automatically log in after registration
            login(request, user)

            messages.success(
                request,
                "Account created successfully!"
            )

            return redirect("dashboard")

    else:
        form = UserCreationForm()

    return render(
        request,
        "registration/register.html",
        {
            "form": form
        }
    )


# =========================================================
# LOGIN
# =========================================================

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

            login(request, user)

            return redirect("dashboard")

        else:

            messages.error(
                request,
                "Invalid username or password."
            )

            return redirect("login")

    return render(
        request,
        "registration/login.html"
    )


# =========================================================
# LOGOUT
# =========================================================

@login_required(login_url="login")
def logout_view(request):

    logout(request)

    return redirect("login")


# =========================================================
# PERSONAL FINANCE
# =========================================================

@login_required(login_url="login")
def personal_finance(request):

    return render(
        request,
        "expenses/personal_finance.html"
    )

# =========================================================
# BUDGET MANAGEMENT
# =========================================================

@login_required(login_url="login")
def budgeting(request):

    today = timezone.localdate()
    current_month = today.replace(day=1)

    # Get all budgets belonging to the logged-in user
    budgets = Budget.objects.filter(
        user=request.user
    ).order_by("-month", "category")

    # Prepare each budget with its actual spending
    budget_rows = []

    for budget in budgets:

        spent = (
            Expense.objects.filter(
                user=request.user,
                category=budget.category,
                date__year=budget.month.year,
                date__month=budget.month.month
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

        remaining = budget.monthly_limit - spent

        if budget.monthly_limit > 0:
            percentage = float(
                spent / budget.monthly_limit * 100
            )
        else:
            percentage = 0

        budget_rows.append({
            "budget": budget,
            "spent": spent,
            "remaining": remaining,
            "percentage": round(percentage, 2),
            "exceeded": spent > budget.monthly_limit,
        })

    # Calculate summary for the current month only
    current_budgets = budgets.filter(
        month=current_month
    )

    total_budget = (
        current_budgets.aggregate(
            total=Sum("monthly_limit")
        )["total"] or 0
    )

    total_spent = 0

    for budget in current_budgets:

        category_spent = (
            Expense.objects.filter(
                user=request.user,
                category=budget.category,
                date__year=current_month.year,
                date__month=current_month.month
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

        total_spent += category_spent

    remaining_budget = total_budget - total_spent

    # Add a new budget
    if request.method == "POST":

        form = BudgetForm(request.POST)

        if form.is_valid():

            budget_record = form.save(commit=False)
            budget_record.user = request.user

            # Avoid duplicate budgets for the same category and month
            duplicate_exists = Budget.objects.filter(
                user=request.user,
                category=budget_record.category,
                month=budget_record.month
            ).exists()

            if duplicate_exists:

                form.add_error(
                    None,
                    "A budget already exists for this category and month."
                )

            else:

                budget_record.save()

                messages.success(
                    request,
                    "Budget added successfully!"
                )

                return redirect("budgeting")

    else:
        form = BudgetForm(
            initial={"month": current_month}
        )

    context = {
        "form": form,
        "budget_rows": budget_rows,
        "total_budget": total_budget,
        "total_spent": total_spent,
        "remaining_budget": remaining_budget,
        "current_month": current_month,
    }

    return render(
        request,
        "expenses/budgeting.html",
        context
    )


# =========================================================
# EDIT BUDGET
# =========================================================

@login_required(login_url="login")
def edit_budget(request, budget_id):

    budget_record = get_object_or_404(
        Budget,
        id=budget_id,
        user=request.user
    )

    if request.method == "POST":

        form = BudgetForm(
            request.POST,
            instance=budget_record
        )

        if form.is_valid():

            updated_budget = form.save(commit=False)

            duplicate_exists = Budget.objects.filter(
                user=request.user,
                category=updated_budget.category,
                month=updated_budget.month
            ).exclude(
                id=budget_record.id
            ).exists()

            if duplicate_exists:

                form.add_error(
                    None,
                    "A budget already exists for this category and month."
                )

            else:

                updated_budget.save()

                messages.success(
                    request,
                    "Budget updated successfully!"
                )

                return redirect("budgeting")

    else:

        form = BudgetForm(
            instance=budget_record
        )

    return render(
        request,
        "expenses/budgeting.html",
        {
            "form": form,
            "editing": True,
            "editing_budget": budget_record,
            "budget_rows": _get_budget_rows(request.user),
            "total_budget": _get_current_budget_total(request.user),
            "total_spent": _get_current_budget_spent(request.user),
            "remaining_budget": (
                _get_current_budget_total(request.user)
                - _get_current_budget_spent(request.user)
            ),
            "current_month": timezone.localdate().replace(day=1),
        }
    )


# =========================================================
# BUDGET HELPER FUNCTIONS
# =========================================================

def _get_budget_rows(user):

    rows = []

    budgets = Budget.objects.filter(
        user=user
    ).order_by("-month", "category")

    for budget in budgets:

        spent = (
            Expense.objects.filter(
                user=user,
                category=budget.category,
                date__year=budget.month.year,
                date__month=budget.month.month
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

        remaining = budget.monthly_limit - spent

        percentage = (
            float(spent / budget.monthly_limit * 100)
            if budget.monthly_limit else 0
        )

        rows.append({
            "budget": budget,
            "spent": spent,
            "remaining": remaining,
            "percentage": round(percentage, 2),
            "exceeded": spent > budget.monthly_limit,
        })

    return rows


def _get_current_budget_total(user):

    current_month = timezone.localdate().replace(day=1)

    return (
        Budget.objects.filter(
            user=user,
            month=current_month
        ).aggregate(total=Sum("monthly_limit"))["total"] or 0
    )


def _get_current_budget_spent(user):

    current_month = timezone.localdate().replace(day=1)

    current_budgets = Budget.objects.filter(
        user=user,
        month=current_month
    )

    total_spent = 0

    for budget in current_budgets:

        total_spent += (
            Expense.objects.filter(
                user=user,
                category=budget.category,
                date__year=current_month.year,
                date__month=current_month.month
            ).aggregate(total=Sum("amount"))["total"] or 0
        )

    return total_spent


# =========================================================
# DELETE BUDGET
# =========================================================

@login_required(login_url="login")
def delete_budget(request, budget_id):

    budget_record = get_object_or_404(
        Budget,
        id=budget_id,
        user=request.user
    )

    if request.method == "POST":

        budget_record.delete()

        messages.success(
            request,
            "Budget deleted successfully!"
        )

    return redirect("budgeting")

# =========================
# SAVINGS MANAGEMENT
# =========================

@login_required
def savings(request):
    savings_records = Savings.objects.filter(
        user=request.user
    ).order_by("-date", "-created_at")

    total_savings = savings_records.aggregate(
        total=Sum("amount")
    )["total"] or 0

    if request.method == "POST":
        form = SavingsForm(request.POST)

        if form.is_valid():
            savings_record = form.save(commit=False)
            savings_record.user = request.user
            savings_record.save()

            messages.success(
                request,
                "Savings record added successfully!"
            )
            return redirect("savings")

    else:
        form = SavingsForm()

    context = {
        "form": form,
        "savings_records": savings_records,
        "total_savings": total_savings,
    }

    return render(
        request,
        "expenses/savings.html",
        context
    )


@login_required
def edit_savings(request, savings_id):
    savings_record = get_object_or_404(
        Savings,
        id=savings_id,
        user=request.user
    )

    if request.method == "POST":
        form = SavingsForm(
            request.POST,
            instance=savings_record
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Savings record updated successfully!"
            )
            return redirect("savings")

    else:
        form = SavingsForm(instance=savings_record)

    context = {
        "form": form,
        "editing": True,
        "savings_record": savings_record,
        "savings_records": Savings.objects.filter(
            user=request.user
        ).order_by("-date", "-created_at"),
        "total_savings": Savings.objects.filter(
            user=request.user
        ).aggregate(total=Sum("amount"))["total"] or 0,
    }

    return render(
        request,
        "expenses/savings.html",
        context
    )


@login_required
def delete_savings(request, savings_id):
    savings_record = get_object_or_404(
        Savings,
        id=savings_id,
        user=request.user
    )

    if request.method == "POST":
        savings_record.delete()

        messages.success(
            request,
            "Savings record deleted successfully!"
        )

    return redirect("savings")


# =========================
# FINANCIAL GOALS MANAGEMENT
# =========================

@login_required
def financial_goals(request):
    goals = FinancialGoal.objects.filter(
        user=request.user
    ).order_by("target_date", "-created_at")

    if request.method == "POST":
        form = FinancialGoalForm(request.POST)

        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()

            messages.success(
                request,
                "Financial goal added successfully!"
            )
            return redirect("financial_goals")

    else:
        form = FinancialGoalForm()

    return render(
        request,
        "expenses/financial_goals.html",
        {
            "form": form,
            "goals": goals,
        }
    )


@login_required
def edit_financial_goal(request, goal_id):
    goal = get_object_or_404(
        FinancialGoal,
        id=goal_id,
        user=request.user
    )

    if request.method == "POST":
        form = FinancialGoalForm(
            request.POST,
            instance=goal
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Financial goal updated successfully!"
            )
            return redirect("financial_goals")

    else:
        form = FinancialGoalForm(instance=goal)

    goals = FinancialGoal.objects.filter(
        user=request.user
    ).order_by("target_date", "-created_at")

    return render(
        request,
        "expenses/financial_goals.html",
        {
            "form": form,
            "goals": goals,
            "editing": True,
            "editing_goal": goal,
        }
    )


@login_required
def delete_financial_goal(request, goal_id):
    goal = get_object_or_404(
        FinancialGoal,
        id=goal_id,
        user=request.user
    )

    if request.method == "POST":
        goal.delete()

        messages.success(
            request,
            "Financial goal deleted successfully!"
        )

    return redirect("financial_goals")


# =========================
# FINANCIAL ANALYSIS
# =========================

@login_required
def financial_analysis(request):

    # Get expenses and income for the logged-in user
    expenses = Expense.objects.filter(user=request.user)
    incomes = Income.objects.filter(user=request.user)

    # Calculate total income
    total_income = (
        incomes.aggregate(total=Sum("amount"))["total"] or 0
    )

    # Calculate total expenses
    total_expenses = (
        expenses.aggregate(total=Sum("amount"))["total"] or 0
    )

    # Calculate net balance
    net_balance = total_income - total_expenses

    # Calculate savings rate
    if total_income > 0:
        savings_rate = (net_balance / total_income) * 100
    else:
        savings_rate = 0

    # Calculate expenses by category
    category_expenses = (
        expenses.values("category")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    # Calculate monthly income
    monthly_income = (
        incomes.annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )

    # Calculate monthly expenses
    monthly_expenses = (
        expenses.annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(total=Sum("amount"))
        .order_by("month")
    )

    # Get budgets belonging to the logged-in user
    budgets = Budget.objects.filter(user=request.user)

    context = {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": net_balance,
        "savings_rate": savings_rate,
        "category_expenses": category_expenses,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "budgets": budgets,
    }

    return render(
        request,
        "expenses/financial_analysis.html",
        context
    )
