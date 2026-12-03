
from django import forms

from .models import Category


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category

        fields = [
            "name",
            "category_type",
            "description",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter category name",
            }),

            "category_type": forms.Select(attrs={
                "class": "form-select",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter category description",
                "rows": 4,
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        cleaned_data = super().clean()

        name = cleaned_data.get("name")
        category_type = cleaned_data.get("category_type")

        if name and category_type and self.user:

            existing = Category.objects.filter(
                user=self.user,
                name__iexact=name.strip(),
                category_type=category_type
            )

            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)

            if existing.exists():
                self.add_error(
                    "name",
                    "A category with this name and type already exists."
                )

        if self.instance.pk and category_type:

            has_transactions = self.instance.transactions.exists()
            has_budgets = self.instance.budgets.exists()

            if (
                category_type != self.instance.category_type
                and (has_transactions or has_budgets)
            ):
                self.add_error(
                    "category_type",
                    "You cannot change the type of a category "
                    "that has associated transactions or budgets."
                )

        return cleaned_data

    def save(self, commit=True):

        category = super().save(commit=False)

        if self.user:
            category.user = self.user

        if commit:
            category.save()

        return category
