
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Category(models.Model):

    class CategoryType(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories"
    )

    name = models.CharField(max_length=50)

    category_type = models.CharField(
        max_length=10,
        choices=CategoryType.choices
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "name", "category_type"],
                name="unique_user_category_type"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"


class Transaction(models.Model):

    class TransactionType(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Cash"
        UPI = "upi", "UPI"
        CARD = "card", "Debit/Credit Card"
        BANK = "bank", "Bank Transfer"
        OTHER = "other", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="transactions"
    )

    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    description = models.TextField(blank=True)

    date = models.DateField(default=timezone.localdate)

    payment_method = models.CharField(
        max_length=10,
        choices=PaymentMethod.choices,
        default=PaymentMethod.OTHER
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [
            models.Index(
                fields=["user", "date"],
                name="transaction_user_date_idx"
            ),
            models.Index(
                fields=["user", "transaction_type"],
                name="transaction_user_type_idx"
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name="transaction_amount_positive"
            )
        ]

    def clean(self):
        super().clean()

        if self.category_id and self.user_id:
            if self.category.user_id != self.user_id:
                raise ValidationError({
                    "category": "Select a category belonging to your account."
                })

            if self.category.category_type != self.transaction_type:
                raise ValidationError({
                    "category": "Category type must match transaction type."
                })

    def __str__(self):
        return f"{self.transaction_type.title()} - ₹{self.amount}"


class Budget(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="budgets"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="budgets"
    )

    month = models.DateField(
        help_text="Select the first day of the budget month."
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-month"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "category", "month"],
                name="unique_monthly_category_budget"
            ),
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name="budget_amount_positive"
            ),
        ]

    def clean(self):
        super().clean()

        if self.month and self.month.day != 1:
            raise ValidationError({
                "month": "Budget month must start on the first day."
            })

        if self.category_id and self.user_id:
            if self.category.user_id != self.user_id:
                raise ValidationError({
                    "category": "Select a category belonging to your account."
                })

            if self.category.category_type != Category.CategoryType.EXPENSE:
                raise ValidationError({
                    "category": "Budgets can only be created for expense categories."
                })

    @property
    def spent_amount(self):
        return Transaction.objects.filter(
            user=self.user,
            category=self.category,
            transaction_type=Transaction.TransactionType.EXPENSE,
            date__year=self.month.year,
            date__month=self.month.month
        ).aggregate(
            total=models.Sum("amount")
        )["total"] or 0

    @property
    def remaining_amount(self):
        return self.amount - self.spent_amount

    @property
    def utilization_percentage(self):
        if self.amount == 0:
            return 0

        return round(
            (self.spent_amount / self.amount) * 100, 2
        )

    def __str__(self):
        return f"{self.category.name} - {self.month:%B %Y}"
