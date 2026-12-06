from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views


router = DefaultRouter()

router.register(
    r"categories",
    views.CategoryViewSet,
    basename="category"
)

router.register(
    r"expenses",
    views.ExpenseViewSet,
    basename="expense"
)

router.register(
    r"income",
    views.IncomeViewSet,
    basename="income"
)


urlpatterns = [

    # API
    path(
        "api/",
        include(router.urls)
    ),

    # JWT LOGIN
    path(
        "api/login/",
        views.api_login,
        name="api_login"
    ),

    # Dashboard
    path(
        "",
        views.dashboard,
        name="dashboard"
    ),

    # Website Login
    path(
        "login/",
        views.login_view,
        name="login"
    ),

    # Logout
    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),

    # Expenses
    path(
        "expenses/",
        views.expenses,
        name="expenses"
    ),

    path(
        "expenses/add/",
        views.add_expense,
        name="add_expense"
    ),

    path(
        "category/add/",
        views.add_category,
        name="add_category"
    ),

    path(
        "expenses/delete/<int:expense_id>/",
        views.delete_expense,
        name="delete_expense"
    ),

    # Income
    path(
        "income/",
        views.income,
        name="income"
    ),

    path(
        "income/add/",
        views.add_income,
        name="add_income"
    ),

    path(
        "income/delete/<int:income_id>/",
        views.delete_income,
        name="delete_income"
    ),

    # Reports
    path(
        "monthly-progress/",
        views.monthly_progress,
        name="monthly_progress"
    ),

    path(
        "charts/",
        views.charts,
        name="charts"
    ),
]