
from django.urls import path
from . import views

urlpatterns = [

    path(
        "",
        views.dashboard,
        name="dashboard"
    ),

    path(
        "transactions/",
        views.transaction_list,
        name="transaction_list"
    ),

    path(
        "transactions/add/",
        views.transaction_create,
        name="transaction_create"
    ),

    path(
        "transactions/edit/<int:pk>/",
        views.transaction_update,
        name="transaction_update"
    ),

    path(
        "transactions/delete/<int:pk>/",
        views.transaction_delete,
        name="transaction_delete"
    ),
    
    
# Category Management

path(
    "categories/",
    views.category_list,
    name="category_list"
),

path(
    "categories/add/",
    views.category_create,
    name="category_create"
),

path(
    "categories/edit/<int:pk>/",
    views.category_update,
    name="category_update"
),

path(
    "categories/toggle/<int:pk>/",
    views.category_toggle_status,
    name="category_toggle_status"
),

path(
    "categories/delete/<int:pk>/",
    views.category_delete,
    name="category_delete"
),


]
