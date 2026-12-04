
import json

from datetime import date
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.shortcuts import render

from .models import Category, Transaction, Budget

from django.utils import timezone


from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect

from .forms import TransactionForm


from django.db.models import Count
from django.db.models.deletion import ProtectedError

from .category_forms import CategoryForm

from .budget_forms import BudgetForm

from django.core.paginator import Paginator
from django.db.models import Q, Sum
from decimal import Decimal

def get_month_start(year, month):
    return date(year, month, 1)


def get_previous_month(year, month):
    if month == 1:
        return year - 1, 12

    return year, month - 1


def dashboard(request):

    today = timezone.localdate()

    if request.user.is_authenticated:
        user = request.user

        transactions = Transaction.objects.filter(user=user)

        income_total = transactions.filter(
            transaction_type=Transaction.TransactionType.INCOME
        ).aggregate(
            total=Coalesce(
                Sum("amount"),
                Decimal("0.00")
            )
        )["total"]

        expense_total = transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE
        ).aggregate(
            total=Coalesce(
                Sum("amount"),
                Decimal("0.00")
            )
        )["total"]

        balance = income_total - expense_total

        # Current month calculations

        month_start = get_month_start(today.year, today.month)

        current_month_transactions = transactions.filter(
            date__year=today.year,
            date__month=today.month
        )

        monthly_income = current_month_transactions.filter(
            transaction_type=Transaction.TransactionType.INCOME
        ).aggregate(
            total=Coalesce(Sum("amount"), Decimal("0.00"))
        )["total"]

        monthly_expenses = current_month_transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE
        ).aggregate(
            total=Coalesce(Sum("amount"), Decimal("0.00"))
        )["total"]

        monthly_budget = Budget.objects.filter(
            user=user,
            month=month_start
        ).aggregate(
            total=Coalesce(Sum("amount"), Decimal("0.00"))
        )["total"]

        monthly_balance = monthly_income - monthly_expenses

        # Budget utilization by category

        budget_records = Budget.objects.filter(
            user=user,
            month=month_start
        ).select_related("category")

        budget_category_ids = [
            budget.category_id for budget in budget_records
        ]

        budget_spending = current_month_transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE,
            category_id__in=budget_category_ids
        ).values(
            "category_id"
        ).annotate(
            spent=Sum("amount")
        )

        spending_map = {
            item["category_id"]: item["spent"]
            for item in budget_spending
        }

        budget_data = []

        for budget in budget_records:
            spent = spending_map.get(
                budget.category_id,
                Decimal("0.00")
            )

            percentage = (
                float(spent / budget.amount * 100)
                if budget.amount > 0 else 0
            )


            status = (
                "exceeded" if percentage >= 100
                else "warning" if percentage >= 80
                else "normal"
            )

            budget_data.append({
                "category": budget.category.name,
                "amount": float(budget.amount),
                "spent": float(spent),
                "remaining": float(budget.amount - spent),
                "percentage": round(percentage, 2),
                "progress_width": min(percentage, 100),
                "status": status,
            })


        # Expense category breakdown

        category_expenses = current_month_transactions.filter(
            transaction_type=Transaction.TransactionType.EXPENSE
        ).values(
            "category__name"
        ).annotate(
            total=Sum("amount")
        ).order_by("-total")

        category_labels = [
            item["category__name"]
            for item in category_expenses
        ]

        category_values = [
            float(item["total"])
            for item in category_expenses
        ]

        # Last six months analytics

        monthly_labels = []
        income_chart_data = []
        expense_chart_data = []

        year, month = today.year, today.month

        for _ in range(6):
            start_date = get_month_start(year, month)

            monthly_records = transactions.filter(
                date__year=year,
                date__month=month
            )

            monthly_totals = monthly_records.values(
                "transaction_type"
            ).annotate(
                total=Sum("amount")
            )

            totals_map = {
                item["transaction_type"]: float(item["total"])
                for item in monthly_totals
            }

            monthly_labels.insert(0, start_date.strftime("%b %Y"))

            income_chart_data.insert(
                0,
                totals_map.get("income", 0)
            )

            expense_chart_data.insert(
                0,
                totals_map.get("expense", 0)
            )

            year, month = get_previous_month(year, month)

        # Recent transactions

        recent_transactions = transactions.select_related(
            "category"
        ).order_by(
            "-date", "-created_at"
        )[:5]

    else:
        income_total = Decimal("0.00")
        expense_total = Decimal("0.00")
        balance = Decimal("0.00")

        monthly_income = Decimal("0.00")
        monthly_expenses = Decimal("0.00")
        monthly_budget = Decimal("0.00")
        monthly_balance = Decimal("0.00")

        budget_data = []
        category_labels = []
        category_values = []

        monthly_labels = []
        income_chart_data = []
        expense_chart_data = []

        recent_transactions = []

    context = {
        "today": today,

        "income_total": income_total,
        "expense_total": expense_total,
        "balance": balance,

        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_budget": monthly_budget,
        "monthly_balance": monthly_balance,

        "budget_data": budget_data,
        "recent_transactions": recent_transactions,

        "monthly_labels": monthly_labels,
        "income_chart_data": income_chart_data,
        "expense_chart_data": expense_chart_data,
        "category_labels": category_labels,
        "category_values": category_values,
    }

    return render(request, "core/dashboard.html", context)


from datetime import date

from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.shortcuts import render

from .models import Category, Transaction


def transaction_list(request):
    user = request.user

    # Start with transactions belonging to the logged-in user.
    transactions = (
        Transaction.objects
        .filter(user=user)
        .select_related("category")
    )

    # Read filter values from the URL.
    search_query = request.GET.get("q", "").strip()
    transaction_type = request.GET.get("type", "")
    category_id = request.GET.get("category", "")
    payment_method = request.GET.get("payment_method", "")
    start_date_value = request.GET.get("start_date", "")
    end_date_value = request.GET.get("end_date", "")
    sort_by = request.GET.get("sort", "-date")

    filter_error = ""

    # 1. Search by description.
    if search_query:
        transactions = transactions.filter(
            Q(description__icontains=search_query)
        )

    # 2. Filter by transaction type.
    valid_types = dict(Transaction.TransactionType.choices)

    if transaction_type in valid_types:
        transactions = transactions.filter(
            transaction_type=transaction_type
        )
    else:
        transaction_type = ""

    # 3. Filter by category.
    categories = Category.objects.filter(user=user).order_by("name")

    if category_id.isdigit():
        category_exists = categories.filter(pk=int(category_id)).exists()

        if category_exists:
            transactions = transactions.filter(
                category_id=int(category_id)
            )
        else:
            category_id = ""

    # 4. Filter by payment method.
    valid_payment_methods = dict(Transaction.PaymentMethod.choices)

    if payment_method in valid_payment_methods:
        transactions = transactions.filter(
            payment_method=payment_method
        )
    else:
        payment_method = ""

    # 5. Filter by date range.
    start_date = None
    end_date = None

    try:
        if start_date_value:
            start_date = date.fromisoformat(start_date_value)

        if end_date_value:
            end_date = date.fromisoformat(end_date_value)

        if start_date and end_date and start_date > end_date:
            filter_error = "Start date cannot be after end date."
            start_date = None
            end_date = None

    except ValueError:
        filter_error = "Please enter valid dates."
        start_date = None
        end_date = None

    if start_date:
        transactions = transactions.filter(date__gte=start_date)

    if end_date:
        transactions = transactions.filter(date__lte=end_date)

    # 6. Sorting.
    sort_options = {
        "-date": "-date",
        "date": "date",
        "-amount": "-amount",
        "amount": "amount",
    }

    if sort_by not in sort_options:
        sort_by = "-date"

    transactions = transactions.order_by(
        sort_options[sort_by], "-created_at"
    )

    # 7. Calculate totals for the filtered transactions.
    summary = transactions.aggregate(
        total_income=Sum(
            "amount",
            filter=Q(transaction_type=Transaction.TransactionType.INCOME),
        ),
        total_expense=Sum(
            "amount",
            filter=Q(transaction_type=Transaction.TransactionType.EXPENSE),
        ),
    )

    total_income = summary["total_income"] or Decimal("0.00")
    total_expense = summary["total_expense"] or Decimal("0.00")
    filtered_balance = total_income - total_expense

    total_transactions = transactions.count()

    # 8. Pagination: 10 records per page.
    paginator = Paginator(transactions, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Preserve active filters when navigating between pages.
    query_params = request.GET.copy()
    query_params.pop("page", None)
    querystring = query_params.urlencode()

    context = {
        "page_obj": page_obj,
        "transactions": page_obj.object_list,
        "categories": categories,
        "transaction_types": Transaction.TransactionType.choices,
        "payment_methods": Transaction.PaymentMethod.choices,
        "search_query": search_query,
        "selected_type": transaction_type,
        "selected_category": category_id,
        "selected_payment_method": payment_method,
        "start_date": start_date_value,
        "end_date": end_date_value,
        "sort_by": sort_by,
        "filter_error": filter_error,
        "total_income": total_income,
        "total_expense": total_expense,
        "filtered_balance": filtered_balance,
        "total_transactions": total_transactions,
        "querystring": querystring,
    }

    return render(request, "core/transaction_list.html", context)---------------------------------

    transactions = Transaction.objects.filter(
        user=request.user
    ).select_related(
        "category"
    )

    context = {
        "transactions": transactions,
    }

    return render(
        request,
        "core/transaction_list.html",
        context
    )


@login_required
def transaction_create(request):

    if request.method == "POST":

        form = TransactionForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Transaction added successfully!"
            )

            return redirect("transaction_list")

        messages.error(
            request,
            "Please correct the errors below."
        )

    else:

        form = TransactionForm(user=request.user)

    return render(
        request,
        "core/transaction_form.html",
        {
            "form": form,
            "page_title": "Add Transaction",
        }
    )


@login_required
def transaction_update(request, pk):

    transaction = get_object_or_404(
        Transaction,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        form = TransactionForm(
            request.POST,
            instance=transaction,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Transaction updated successfully!"
            )

            return redirect("transaction_list")

        messages.error(
            request,
            "Please correct the errors below."
        )

    else:

        form = TransactionForm(
            instance=transaction,
            user=request.user
        )

    return render(
        request,
        "core/transaction_form.html",
        {
            "form": form,
            "page_title": "Edit Transaction",
            "transaction": transaction,
        }
    )


@login_required
def transaction_delete(request, pk):

    transaction = get_object_or_404(
        Transaction,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        transaction.delete()

        messages.success(
            request,
            "Transaction deleted successfully!"
        )

        return redirect("transaction_list")

    return render(
        request,
        "core/transaction_confirm_delete.html",
        {
            "transaction": transaction,
        }
    )



@login_required
def category_list(request):

    categories = Category.objects.filter(
        user=request.user
    ).annotate(
        transaction_count=Count("transactions", distinct=True),
        budget_count=Count("budgets", distinct=True)
    ).order_by(
        "category_type", "name"
    )

    context = {
        "categories": categories,

        "total_categories": categories.count(),

        "income_categories": categories.filter(
            category_type="income"
        ).count(),

        "expense_categories": categories.filter(
            category_type="expense"
        ).count(),

        "active_categories": categories.filter(
            is_active=True
        ).count(),
    }

    return render(
        request,
        "core/category_list.html",
        context
    )


@login_required
def category_create(request):

    if request.method == "POST":

        form = CategoryForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Category created successfully!"
            )

            return redirect("category_list")

    else:

        form = CategoryForm(user=request.user)

    return render(
        request,
        "core/category_form.html",
        {
            "form": form,
            "page_title": "Create Category",
        }
    )


@login_required
def category_update(request, pk):

    category = get_object_or_404(
        Category,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        form = CategoryForm(
            request.POST,
            instance=category,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Category updated successfully!"
            )

            return redirect("category_list")

    else:

        form = CategoryForm(
            instance=category,
            user=request.user
        )

    return render(
        request,
        "core/category_form.html",
        {
            "form": form,
            "page_title": "Edit Category",
            "category": category,
        }
    )


@login_required
def category_toggle_status(request, pk):

    if request.method != "POST":
        return redirect("category_list")

    category = get_object_or_404(
        Category,
        pk=pk,
        user=request.user
    )

    category.is_active = not category.is_active
    category.save(update_fields=["is_active"])

    status = "activated" if category.is_active else "deactivated"

    messages.success(
        request,
        f"Category {status} successfully!"
    )

    return redirect("category_list")


@login_required
def category_delete(request, pk):

    category = get_object_or_404(
        Category,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        try:

            category.delete()

            messages.success(
                request,
                "Category deleted successfully!"
            )

        except ProtectedError:

            messages.error(
                request,
                "This category has associated transactions or budgets. "
                "Deactivate it instead."
            )

        return redirect("category_list")

    return render(
        request,
        "core/category_confirm_delete.html",
        {
            "category": category,
        }
    )


@login_required
def budget_list(request):

    today = timezone.localdate()

    budgets = Budget.objects.filter(
        user=request.user
    ).select_related(
        "category"
    ).order_by(
        "-month", "category__name"
    )

    budget_records = []

    for budget in budgets:

        spent = budget.spent_amount
        remaining = budget.amount - spent

        percentage = (
            float(spent / budget.amount * 100)
            if budget.amount > 0 else 0
        )

        if percentage >= 100:
            status = "exceeded"
            alert = "Budget exceeded!"

        elif percentage >= 80:
            status = "warning"
            alert = "Approaching budget limit"

        else:
            status = "normal"
            alert = "Within budget"

        budget_records.append({
            "object": budget,
            "spent": spent,
            "remaining": remaining,
            "percentage": round(percentage, 2),
            "progress_width": min(percentage, 100),
            "status": status,
            "alert": alert,
        })

    current_month_budgets = [
        item for item in budget_records
        if item["object"].month.year == today.year
        and item["object"].month.month == today.month
    ]

    context = {
        "budget_records": budget_records,
        "current_month_budgets": current_month_budgets,
        "total_budgets": len(budget_records),
        "current_month": today,
        "total_budget_amount": sum(
            (item["object"].amount for item in current_month_budgets),
            Decimal("0.00")
        ),
        "total_spent": sum(
            (item["spent"] for item in current_month_budgets),
            Decimal("0.00")
        ),
        "exceeded_count": sum(
            item["status"] == "exceeded"
            for item in current_month_budgets
        ),
        "warning_count": sum(
            item["status"] == "warning"
            for item in current_month_budgets
        ),
    }

    return render(
        request,
        "core/budget_list.html",
        context
    )


@login_required
def budget_create(request):

    if request.method == "POST":

        form = BudgetForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Monthly budget created successfully!"
            )

            return redirect("budget_list")

    else:

        form = BudgetForm(user=request.user)

    return render(
        request,
        "core/budget_form.html",
        {
            "form": form,
            "page_title": "Create Budget",
        }
    )


@login_required
def budget_update(request, pk):

    budget = get_object_or_404(
        Budget,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        form = BudgetForm(
            request.POST,
            instance=budget,
            user=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Budget updated successfully!"
            )

            return redirect("budget_list")

    else:

        form = BudgetForm(
            instance=budget,
            user=request.user
        )

    return render(
        request,
        "core/budget_form.html",
        {
            "form": form,
            "page_title": "Edit Budget",
            "budget": budget,
        }
    )


@login_required
def budget_delete(request, pk):

    budget = get_object_or_404(
        Budget,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":

        budget.delete()

        messages.success(
            request,
            "Budget deleted successfully!"
        )

        return redirect("budget_list")

    return render(
        request,
        "core/budget_confirm_delete.html",
        {
            "budget": budget,
        }
    )
