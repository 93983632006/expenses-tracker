from django import forms
from .models import Expense, Income, Budget, Savings, FinancialGoal

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = [
            'title',
            'amount',
            'category',
            'date',
            'description',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter expense title',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter amount',
                'step': '0.01',
            }),
            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter description',
                'rows': 3,
            }),
        }
# =====================================================
# INCOME FORM
# =====================================================

from .models import Income


class IncomeForm(forms.ModelForm):

    class Meta:
        model = Income

        fields = [
            "source",
            "amount",
            "date",
            "description",
        ]

        widgets = {

            "source": forms.Select(
                attrs={
                    "class": "form-control"
                }
            ),

            "amount": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter income amount",
                    "min": "0.01",
                    "step": "0.01"
                }
            ),

            "date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date"
                }
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter description (optional)",
                    "rows": 3
                }
            ),
        }
      
# =====================================================
# BUDGET FORM
# =====================================================

class BudgetForm(forms.ModelForm):

    month = forms.DateField(
        input_formats=["%Y-%m"],
        widget=forms.DateInput(
            format="%Y-%m",
            attrs={
                "class": "form-control",
                "type": "month",
            }
        )
    )

    class Meta:
        model = Budget

        fields = [
            "category",
            "monthly_limit",
            "month",
        ]

        widgets = {
            "category": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "monthly_limit": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter monthly budget",
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
        }

    def clean_month(self):
        selected_month = self.cleaned_data["month"]
        return selected_month.replace(day=1)

# Savings Form

class SavingsForm(forms.ModelForm):

    class Meta:
        model = Savings

        fields = [
            "goal_name",
            "amount",
            "date",
            "description",
        ]

        widgets = {
            "goal_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter savings goal name"
            }),

            "amount": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter savings amount",
                "min": "0.01",
                "step": "0.01"
            }),

            "date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter description (optional)",
                "rows": 3
            }),
        }

# =========================
# FINANCIAL GOALS FORM
# =========================

from django import forms
from .models import FinancialGoal


class FinancialGoalForm(forms.ModelForm):

    class Meta:
        model = FinancialGoal

        fields = [
            "goal_name",
            "target_amount",
            "current_amount",
            "target_date",
            "description",
        ]

        widgets = {
            "goal_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your financial goal"
            }),

            "target_amount": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter target amount",
                "min": "0.01",
                "step": "0.01"
            }),

            "current_amount": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter amount saved so far",
                "min": "0",
                "step": "0.01"
            }),

            "target_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter goal description (optional)",
                "rows": 3
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        target_amount = cleaned_data.get("target_amount")
        current_amount = cleaned_data.get("current_amount")

        if (
            target_amount is not None
            and current_amount is not None
            and current_amount > target_amount
        ):
            self.add_error(
                "current_amount",
                "Current savings cannot exceed the target amount."
            )

        return cleaned_data
