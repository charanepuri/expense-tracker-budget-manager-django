
from django import forms
from django.utils import timezone

from .models import Budget, Category


class BudgetForm(forms.ModelForm):

    class Meta:
        model = Budget

        fields = [
            "category",
            "month",
            "amount",
        ]

        widgets = {

            "category": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),

            "month": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "month",
                },
                format="%Y-%m"
            ),

            "amount": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter monthly budget",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),
        }

        labels = {
            "category": "Expense Category",
            "month": "Budget Month",
            "amount": "Monthly Budget Amount (₹)",
        }

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.user = user

        self.fields["month"].input_formats = [
            "%Y-%m",
            "%Y-%m-%d",
        ]

        if user is not None:

            self.fields["category"].queryset = Category.objects.filter(
                user=user,
                category_type=Category.CategoryType.EXPENSE,
                is_active=True
            ).order_by("name")

    def clean_month(self):

        month = self.cleaned_data["month"]

        if month.day != 1:
            raise forms.ValidationError(
                "Budget month must start on the first day."
            )

        return month

    def clean(self):

        cleaned_data = super().clean()

        category = cleaned_data.get("category")
        month = cleaned_data.get("month")

        if category and month and self.user:

            existing = Budget.objects.filter(
                user=self.user,
                category=category,
                month=month
            )

            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():

                self.add_error(
                    "category",
                    "A budget already exists for this category and month."
                )

        return cleaned_data

    def save(self, commit=True):

        budget = super().save(commit=False)

        if self.user:
            budget.user = self.user

        if commit:
            budget.full_clean()
            budget.save()

        return budget
