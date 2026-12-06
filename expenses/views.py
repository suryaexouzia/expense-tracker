from datetime import date

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Category, Expense, Income
from .serializers import (
    CategorySerializer,
    ExpenseSerializer,
    IncomeSerializer,
)


# ============================================================
# JWT API LOGIN
# ============================================================

@api_view(["POST"])
@permission_classes([AllowAny])
def api_login(request):

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {
                "detail": "Username and password are required."
            },
            status=400
        )

    user = authenticate(
        request,
        username=username,
        password=password
    )

    if user is None:
        return Response(
            {
                "detail": "Invalid username or password."
            },
            status=401
        )

    refresh = RefreshToken.for_user(user)

    return Response(
        {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }
    )


# ============================================================
# CATEGORY API
# ========# CATEGORY API
class CategoryViewSet(viewsets.ModelViewSet):

    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(
            user=self.request.user
        ).order_by("name")

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


# EXPENSE API
class ExpenseViewSet(viewsets.ModelViewSet):

    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        queryset = Expense.objects.filter(
            paid_by=self.request.user
        )

        date = self.request.query_params.get("date")
        amount = self.request.query_params.get("amount")
        category_id = self.request.query_params.get("category_id")

        if date:
            queryset = queryset.filter(date=date)

        if amount:
            queryset = queryset.filter(amount=amount)

        if category_id:
            queryset = queryset.filter(
                category_id=category_id
            )

        return queryset.order_by(
            "-date",
            "-created_at"
        )

    def perform_create(self, serializer):
        serializer.save(
            paid_by=self.request.user
        )


# INCOME API
class IncomeViewSet(viewsets.ModelViewSet):

    serializer_class = IncomeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        queryset = Income.objects.filter(
            user=self.request.user
        )

        date = self.request.query_params.get("date")
        amount = self.request.query_params.get("amount")

        if date:
            queryset = queryset.filter(date=date)

        if amount:
            queryset = queryset.filter(amount=amount)

        return queryset.order_by(
            "-date",
            "-created_at"
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        
        )
# ============================================================
# NORMAL WEBSITE LOGIN
# ============================================================

def login_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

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

        return render(
            request,
            "login.html",
            {
                "error": "Invalid username or password"
            }
        )

    return render(
        request,
        "login.html"
    )


# ============================================================
# LOGOUT
# ============================================================

def logout_view(request):

    logout(request)

    return redirect("login")


# ============================================================
# DASHBOARD
# ============================================================

@login_required
def dashboard(request):

    expense_list = Expense.objects.filter(
        paid_by=request.user
    ).select_related(
        "category"
    ).order_by(
        "-date",
        "-created_at"
    )

    income_list = Income.objects.filter(
        user=request.user
    ).order_by(
        "-date",
        "-created_at"
    )

    total_expenses = sum(
        expense.amount
        for expense in expense_list
    )

    total_income = sum(
        income.amount
        for income in income_list
    )

    total_balance = total_income - total_expenses

    today = timezone.localdate()

    monthly_data = []

    for i in range(6):

        month = today.month - i
        year = today.year

        while month <= 0:
            month += 12
            year -= 1

        monthly_expense = Expense.objects.filter(
            paid_by=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_income = Income.objects.filter(
            user=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_data.append(
            {
                "month": date(
                    year,
                    month,
                    1
                ).strftime("%b"),

                "income": monthly_income,

                "expense": monthly_expense,
            }
        )

    monthly_data.reverse()

    return render(
        request,
        "dashboard.html",
        {
            "expense_list": expense_list,
            "income_list": income_list,
            "total_expenses": total_expenses,
            "total_income": total_income,
            "total_balance": total_balance,
            "monthly_data": monthly_data,
        }
    )


# ============================================================
# MONTHLY PROGRESS
# ============================================================

@login_required
def monthly_progress(request):

    income_list = Income.objects.filter(
        user=request.user
    )

    expense_list = Expense.objects.filter(
        paid_by=request.user
    )

    total_income = sum(
        item.amount
        for item in income_list
    )

    total_expenses = sum(
        item.amount
        for item in expense_list
    )

    total_balance = total_income - total_expenses

    today = timezone.localdate()

    monthly_data = []

    for i in range(6):

        month = today.month - i
        year = today.year

        while month <= 0:
            month += 12
            year -= 1

        monthly_income = Income.objects.filter(
            user=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_expense = Expense.objects.filter(
            paid_by=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_data.append(
            {
                "month": date(
                    year,
                    month,
                    1
                ).strftime("%b %Y"),

                "income": monthly_income,

                "expense": monthly_expense,
            }
        )

    monthly_data.reverse()

    return render(
        request,
        "monthly_progress.html",
        {
            "monthly_data": monthly_data,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "total_balance": total_balance,
        }
    )


# ============================================================
# CHARTS
# ============================================================

@login_required
def charts(request):

    expense_list = Expense.objects.filter(
        paid_by=request.user
    )

    income_list = Income.objects.filter(
        user=request.user
    )

    total_expenses = sum(
        expense.amount
        for expense in expense_list
    )

    total_income = sum(
        income.amount
        for income in income_list
    )

    total_balance = total_income - total_expenses

    monthly_data = []

    today = timezone.localdate()

    for i in range(6):

        month = today.month - i
        year = today.year

        while month <= 0:
            month += 12
            year -= 1

        monthly_expense = Expense.objects.filter(
            paid_by=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_income = Income.objects.filter(
            user=request.user,
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        monthly_data.append(
            {
                "month": date(
                    year,
                    month,
                    1
                ).strftime("%b"),

                "income": monthly_income,

                "expense": monthly_expense,
            }
        )

    monthly_data.reverse()

    max_value = max(
        [
            max(
                month["income"],
                month["expense"]
            )
            for month in monthly_data
        ] or [1]
    )

    if max_value == 0:
        max_value = 1

    return render(
        request,
        "charts.html",
        {
            "monthly_data": monthly_data,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "total_balance": total_balance,
            "max_value": max_value,
        }
    )


# ============================================================
# EXPENSES PAGE
# ============================================================

@login_required
def expenses(request):

    categories = Category.objects.filter(
        user=request.user
    ).order_by("name")

    expense_list = Expense.objects.filter(
        paid_by=request.user
    ).select_related(
        "category"
    ).order_by(
        "-date",
        "-created_at"
    )

    return render(
        request,
        "expenses.html",
        {
            "categories": categories,
            "expense_list": expense_list,
        }
    )


# ============================================================
# ADD CATEGORY
# ============================================================

@login_required
def add_category(request):

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        if not name:

            messages.error(
                request,
                "Please enter a category name."
            )

            return redirect("add_category")

        if Category.objects.filter(
            user=request.user,
            name__iexact=name
        ).exists():

            messages.error(
                request,
                "This category already exists."
            )

            return redirect("expenses")

        Category.objects.create(
            user=request.user,
            name=name
        )

        messages.success(
            request,
            "Category added successfully!"
        )

        return redirect("expenses")

    return render(
        request,
        "add_category.html"
    )


# ============================================================
# ADD EXPENSE
# ============================================================

@login_required
def add_expense(request):

    categories = Category.objects.filter(
        user=request.user
    ).order_by("name")

    if request.method == "POST":

        category_id = request.POST.get("category")
        amount = request.POST.get("amount")
        description = request.POST.get(
            "description",
            ""
        ).strip()
        expense_date = request.POST.get("date")

        if not category_id:

            messages.error(
                request,
                "Please select a category."
            )

            return redirect("add_expense")

        if not amount:

            messages.error(
                request,
                "Please enter an amount."
            )

            return redirect("add_expense")

        if not expense_date:

            messages.error(
                request,
                "Please select a date."
            )

            return redirect("add_expense")

        category = get_object_or_404(
            Category,
            id=category_id,
            user=request.user
        )

        Expense.objects.create(
            paid_by=request.user,
            category=category,
            amount=amount,
            description=description,
            date=expense_date
        )

        messages.success(
            request,
            "Expense added successfully!"
        )

        return redirect("expenses")

    return render(
        request,
        "add_expense.html",
        {
            "categories": categories
        }
    )


# ============================================================
# INCOME PAGE
# ============================================================

@login_required
def income(request):

    income_list = Income.objects.filter(
        user=request.user
    ).order_by(
        "-date",
        "-created_at"
    )

    total_income = sum(
        item.amount
        for item in income_list
    )

    return render(
        request,
        "income.html",
        {
            "income_list": income_list,
            "total_income": total_income,
        }
    )


# ============================================================
# ADD INCOME
# ============================================================

@login_required
def add_income(request):

    if request.method == "POST":

        amount = request.POST.get("amount")

        description = request.POST.get(
            "description",
            ""
        ).strip()

        income_date = request.POST.get("date")

        if not amount:

            messages.error(
                request,
                "Please enter an amount."
            )

            return redirect("add_income")

        if not income_date:

            messages.error(
                request,
                "Please select a date."
            )

            return redirect("add_income")

        Income.objects.create(
            user=request.user,
            amount=amount,
            description=description,
            date=income_date
        )

        messages.success(
            request,
            "Income added successfully!"
        )

        return redirect("income")

    return render(
        request,
        "add_income.html"
    )


# ============================================================
# DELETE INCOME
# ============================================================

@login_required
def delete_income(request, income_id):

    income = get_object_or_404(
        Income,
        id=income_id,
        user=request.user
    )

    income.delete()

    messages.success(
        request,
        "Income deleted successfully."
    )

    return redirect("income")


# ============================================================
# DELETE EXPENSE
# ============================================================

@login_required
def delete_expense(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id,
        paid_by=request.user
    )

    expense.delete()

    messages.success(
        request,
        "Expense deleted successfully."
    )

    return redirect("expenses")