from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Sum
from .models import Record
import json
import re
from datetime import date, timedelta
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from .serializers import RecordSerializer, UserSerializer, AuthTokenSerializer


def get_user_financial_summary(user):
    """Get income, expense, and balance totals for a user."""
    income_total = Record.objects.filter(user=user, type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    expense_total = Record.objects.filter(user=user, type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income_total - expense_total
    return {
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': balance,
    }


@login_required
def dashboard(request):
    """Display dashboard with recent records and financial summary."""
    if request.method == 'POST':
        type = request.POST.get('type')
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')

        if type and amount and category and date_str:
            Record.objects.create(
                user=request.user,
                type=type,
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, f'{type} added successfully!')

        return redirect('dashboard')

    records = Record.objects.filter(user=request.user).order_by('-date')
    summary = get_user_financial_summary(request.user)

    expense_data = Record.objects.filter(user=request.user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')
    chart_labels = [item['category'] for item in expense_data]
    chart_data = [float(item['total']) for item in expense_data]

    return render(request, 'tracker/dashboard.html', {
        'records': records,
        'income_total': summary['income_total'],
        'expense_total': summary['expense_total'],
        'balance': summary['balance'],
        'chart_labels_json': json.dumps(chart_labels),
        'chart_data_json': json.dumps(chart_data),
    })


@login_required
def income(request):
    """Add and display income transactions for the user."""
    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')

        if amount and category and date_str:
            Record.objects.create(
                user=request.user,
                type='Income',
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, 'Income added successfully!')

        return redirect('income')

    incomes = Record.objects.filter(user=request.user, type='Income').order_by('-date')

    return render(request, 'tracker/income.html', {
        'records': incomes,
        'today': date.today(),
    })


@login_required
def expense(request):
    """Add and display expense transactions with category breakdown."""
    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')

        if amount and category and date_str:
            Record.objects.create(
                user=request.user,
                type='Expense',
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, 'Expense added successfully!')

        return redirect('expense')

    expenses = Record.objects.filter(user=request.user, type='Expense').order_by('-date')

    expense_data = Record.objects.filter(user=request.user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')

    chart_labels = [item['category'] for item in expense_data]
    chart_data = [float(item['total']) for item in expense_data]

    chart_labels_json = json.dumps(chart_labels)
    chart_data_json = json.dumps(chart_data)

    return render(request, 'tracker/expense.html', {
        'records': expenses,
        'chart_labels_json': chart_labels_json,
        'chart_data_json': chart_data_json,
        'today': date.today(),
    })


@login_required
def balance(request):
    """Display user's current balance."""
    summary = get_user_financial_summary(request.user)
    return render(request, 'tracker/balance.html', {
        'balance': summary['balance'],
    })


@login_required
def analyzer(request):
    """Display income and expense breakdown by category using charts."""
    income_data = Record.objects.filter(user=request.user, type='Income').values('category').annotate(total=Sum('amount')).order_by('-total')
    expense_data = Record.objects.filter(user=request.user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')

    income_labels = [item['category'] for item in income_data]
    income_data_vals = [float(item['total']) for item in income_data]

    expense_labels = [item['category'] for item in expense_data]
    expense_data_vals = [float(item['total']) for item in expense_data]

    return render(request, 'tracker/analyzer.html', {
        'income_labels': json.dumps(income_labels),
        'income_data': json.dumps(income_data_vals),
        'expense_labels': json.dumps(expense_labels),
        'expense_data': json.dumps(expense_data_vals),
    })


@login_required
def balance_sheet(request):
    """Display balance sheet with income, expenses, and net balance."""
    summary = get_user_financial_summary(request.user)
    return render(request, 'tracker/balance_sheet.html', {
        'income_total': summary['income_total'],
        'expense_total': summary['expense_total'],
        'balance': summary['balance'],
    })


@login_required
def ai_insight(request):
    """Provide AI insights and answer financial queries for the user."""
    response = None

    if request.method == 'POST':
        query = request.POST.get('query', '').lower()
        response = process_query(query, request.user)

    insights = generate_insights(request.user)
    summary = get_user_financial_summary(request.user)
    transaction_count = Record.objects.filter(user=request.user).count()

    return render(request, 'tracker/ai_insight.html', {
        'insights': insights,
        'response': response,
        'total_income': summary['income_total'],
        'total_expense': summary['expense_total'],
        'balance': summary['balance'],
        'transaction_count': transaction_count,
    })


def generate_insights(user):
    """Generate AI insights about user's financial habits and spending patterns."""
    insights = []

    total_income_raw = Record.objects.filter(user=user, type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense_raw = Record.objects.filter(user=user, type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0

    total_income = float(total_income_raw)
    total_expense = float(total_expense_raw)

    balance = total_income - total_expense

    if balance < 0:
        insights.append("Your expenses exceed your income. Consider reducing discretionary spending.")

    top_expense = Record.objects.filter(user=user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total').first()

    if top_expense:
        insights.append(f"Your highest expense category is '{top_expense['category']}' with KSh {top_expense['total']}. Monitor this closely.")

    if total_income > 0:
        savings_rate = (balance / total_income) * 100

        if savings_rate > 20:
            insights.append(f"Great job! You're saving {savings_rate:.1f}% of your income.")
        elif savings_rate < 10:
            insights.append(f"Your savings rate is {savings_rate:.1f}%. Aim to save at least 10-20% of your income.")

    last_30_days = date.today() - timedelta(days=30)

    recent_expenses_raw = Record.objects.filter(user=user, type='Expense', date__gte=last_30_days).aggregate(Sum('amount'))['amount__sum'] or 0
    recent_expenses = float(recent_expenses_raw)

    if total_expense > 0 and recent_expenses > total_expense * 0.5:
        insights.append("You've spent over 50% of your total expenses in the last 30 days. Review your recent transactions.")

    return insights


def process_query(query, user):

    if 'total income' in query or 'how much income' in query:
        total = Record.objects.filter(user=user, type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
        return f"Your total income is KSh {float(total):.2f}."

    elif 'total expense' in query:
        total = Record.objects.filter(user=user, type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
        return f"Your total expenses are KSh {float(total):.2f}."

    elif 'balance' in query:
        income = Record.objects.filter(user=user, type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
        expense = Record.objects.filter(user=user, type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
        balance = float(income) - float(expense)

        return f"Your net balance is KSh {balance:.2f}."

    elif re.search(r'spend.*on (\w+)', query):
        category = re.search(r'spend.*on (\w+)', query).group(1).capitalize()

        total = Record.objects.filter(
            user=user,
            type='Expense',
            category__icontains=category
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        return f"You've spent KSh {float(total):.2f} on {category}."

    elif 'top expense' in query:
        top = Record.objects.filter(user=user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total').first()

        if top:
            return f"Your top expense category is '{top['category']}' with KSh {float(top['total']):.2f}."

        return "No expenses recorded yet."

    elif 'average daily expense' in query:

        total_expense = Record.objects.filter(user=user, type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0

        first = Record.objects.filter(user=user, type='Expense').order_by('date').first()

        days = (date.today() - first.date).days if first else 1

        avg = float(total_expense) / days if days > 0 else 0

        return f"Your average daily expense is KSh {avg:.2f}."

    return "I'm sorry, I couldn't understand your query. Try asking about total income, expenses, balance, or spending on categories."


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Income Tracker.')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserCreationForm()
    
    return render(request, 'tracker/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    
    return render(request, 'tracker/login.html', {'form': form})


@login_required
def logout_view(request):
    """Log out the user and redirect to login page."""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


# API Views for Flutter

@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    form = UserCreationForm(request.data)
    if form.is_valid():
        user = form.save()
        token, created = Token.objects.get_or_create(user=user)
        serializer = AuthTokenSerializer({'token': token.key, 'user': user})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(form.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    form = AuthenticationForm(data=request.data)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        token, created = Token.objects.get_or_create(user=user)
        serializer = AuthTokenSerializer({'token': token.key, 'user': user})
        return Response(serializer.data)
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_logout(request):
    request.user.auth_token.delete()
    logout(request)
    return Response({'detail': 'Successfully logged out.'})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_records(request):
    if request.method == 'GET':
        records = Record.objects.filter(user=request.user)
        type_filter = request.query_params.get('type')
        category_filter = request.query_params.get('category')
        from_date = request.query_params.get('from_date')
        to_date = request.query_params.get('to_date')
        if type_filter:
            records = records.filter(type=type_filter)
        if category_filter:
            records = records.filter(category__icontains=category_filter)
        if from_date:
            records = records.filter(date__gte=from_date)
        if to_date:
            records = records.filter(date__lte=to_date)
        serializer = RecordSerializer(records, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = RecordSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def api_record_detail(request, pk):
    try:
        record = Record.objects.get(pk=pk, user=request.user)
    except Record.DoesNotExist:
        return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = RecordSerializer(record)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = RecordSerializer(record, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        record.delete()
        return Response({'detail': 'Record deleted successfully.'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_summary(request):
    summary = get_user_financial_summary(request.user)
    return Response({
        'income_total': str(summary['income_total']),
        'expense_total': str(summary['expense_total']),
        'balance': str(summary['balance']),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_expense_breakdown(request):
    expense_data = Record.objects.filter(user=request.user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')
    return Response(list(expense_data))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_analyzer(request):
    income_data = Record.objects.filter(user=request.user, type='Income').values('category').annotate(total=Sum('amount')).order_by('-total')
    expense_data = Record.objects.filter(user=request.user, type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')
    return Response({
        'income_categories': list(income_data),
        'expense_categories': list(expense_data),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_ai_insight(request):
    query = request.data.get('query', '').lower()
    response = process_query(query, request.user)
    insights = generate_insights(request.user)
    return Response({
        'response': response,
        'insights': insights,
    })