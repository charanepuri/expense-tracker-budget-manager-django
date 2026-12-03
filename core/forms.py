
from django import forms

from .models import Transaction, Category


class CategorySelect(forms.Select):

    def create_option(
        self,
        name,
        value,
        label,
        selected,
        index,
        subindex=None,
        attrs=None
    ):

        option = super().create_option(
            name,
            value,
            label,
            selected,
            index,
            subindex,
            attrs
        )

        if value:

            category = getattr(value, "instance", None)

            if category:
                option["attrs"]["data-category-type"] = (
                    category.category_type
                )

        return option


class TransactionForm(forms.ModelForm):

    class Meta:
        model = Transaction

        fields = [
            "transaction_type",
            "category",
            "amount",
            "description",
            "date",
            "payment_method",
        ]

        widgets = {
            "transaction_type": forms.Select(
                attrs={"class": "form-select"}
            ),

            "category": CategorySelect(
                attrs={"class": "form-select"}
            ),

            "amount": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter amount",
                    "step": "0.01",
                    "min": "0.01",
                }
            ),

            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Add transaction description",
                    "rows": 3,
                }
            ),

            "date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "payment_method": forms.Select(
                attrs={"class": "form-select"}
            ),
        }


def __init__(self, *args, user=None, **kwargs):

    super().__init__(*args, **kwargs)

    self.user = user

    if user is not None:

        categories = Category.objects.filter(
            user=user,
            is_active=True
        )

        selected_type = (
            self.data.get("transaction_type")
            if self.is_bound
            else getattr(self.instance, "transaction_type", None)
        )

        if selected_type in ["income", "expense"]:
            categories = categories.filter(
                category_type=selected_type
            )

        self.fields["category"].queryset = categories.order_by("name")


    def clean(self):

        cleaned_data = super().clean()

        transaction_type = cleaned_data.get("transaction_type")
        category = cleaned_data.get("category")

        if category and transaction_type:

            if category.category_type != transaction_type:
                self.add_error(
                    "category",
                    "Please select a category matching the transaction type."
                )

        return cleaned_data

    def save(self, commit=True):

        transaction = super().save(commit=False)

        if self.user is not None:
            transaction.user = self.user

        if commit:
            transaction.full_clean()
            transaction.save()

        return transaction
