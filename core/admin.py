
from django.contrib import admin
from .models import Category, Transaction, Budget


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "category_type",
        "user",
        "is_active",
        "created_at",
    )

    list_filter = ("category_type", "is_active", "created_at")

    search_fields = ("name", "user__username")

    readonly_fields = ("created_at",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "transaction_type",
        "category",
        "amount",
        "date",
        "payment_method",
    )

    list_filter = (
        "transaction_type",
        "payment_method",
        "date",
    )

    search_fields = (
        "user__username",
        "category__name",
        "description",
    )

    date_hierarchy = "date"

    readonly_fields = ("created_at", "updated_at")


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "category",
        "month",
        "amount",
    )

    list_filter = ("month",)

    search_fields = (
        "user__username",
        "category__name",
    )

    readonly_fields = ("created_at", "updated_at")
