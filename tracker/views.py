from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Record
from django.db.models import Sum, Count
import json
from datetime import date, timedelta
import re

def dashboard(request):
    if request.method == 'POST':
        type = request.POST.get('type')
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')
        if type and amount and category and date_str:
            Record.objects.create(
                type=type,
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, f'{type} added successfully!')
        return redirect('dashboard')

    records = Record.objects.all().order_by('-date')
    income_total = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    expense_total = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income_total - expense_total

    expense_data = Record.objects.filter(type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')
    chart_labels = [item['category'] for item in expense_data]
    chart_data = [float(item['total']) for item in expense_data]

    chart_labels_json = json.dumps(chart_labels)
    chart_data_json = json.dumps(chart_data)

    return render(request, 'tracker/dashboard.html', {
        'records': records,
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': balance,
        'chart_labels_json': chart_labels_json,
        'chart_data_json': chart_data_json,
    })

def income(request):
    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')
        if amount and category and date_str:
            Record.objects.create(
                type='Income',
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, 'Income added successfully!')
        return redirect('income')

    incomes = Record.objects.filter(type='Income').order_by('-date')
    return render(request, 'tracker/income.html', {
        'records': incomes,
        'today': date.today(),
    })

def expense(request):
    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        note = request.POST.get('note')
        date_str = request.POST.get('date')
        if amount and category and date_str:
            Record.objects.create(
                type='Expense',
                amount=amount,
                category=category,
                note=note,
                date=date_str
            )
            messages.success(request, 'Expense added successfully!')
        return redirect('expense')

    expenses = Record.objects.filter(type='Expense').order_by('-date')
    expense_data = Record.objects.filter(type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')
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

def balance(request):
    income_total = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    expense_total = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income_total - expense_total

    return render(request, 'tracker/balance.html', {
        'balance': balance,
    })

def analyzer(request):
    income_data = Record.objects.filter(type='Income').values('category').annotate(total=Sum('amount')).order_by('-total')
    expense_data = Record.objects.filter(type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total')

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

def balance_sheet(request):
    income_total = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    expense_total = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income_total - expense_total

    return render(request, 'tracker/balance_sheet.html', {
        'income_total': income_total,
        'expense_total': expense_total,
        'balance': balance,
    })

def ai_insight(request):
    response = None
    if request.method == 'POST':
        query = request.POST.get('query', '').lower()
        response = process_query(query)

    # Generate automatic insights
    insights = generate_insights()

    # Quick stats
    total_income = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense
    transaction_count = Record.objects.count()

    return render(request, 'tracker/ai_insight.html', {
        'insights': insights,
        'response': response,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'transaction_count': transaction_count,
    })

def generate_insights():
    insights = []
    total_income_raw = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense_raw = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_income = float(total_income_raw) if total_income_raw else 0
    total_expense = float(total_expense_raw) if total_expense_raw else 0
    balance = total_income - total_expense

    if balance < 0:
        insights.append("Your expenses exceed your income. Consider reducing discretionary spending.")

    # Top expense category
    top_expense = Record.objects.filter(type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total').first()
    if top_expense:
        insights.append(f"Your highest expense category is '{top_expense['category']}' with KSh {top_expense['total']}. Monitor this closely.")

    # Savings rate
    if total_income > 0:
        savings_rate = (balance / total_income) * 100
        if savings_rate > 20:
            insights.append(f"Great job! You're saving {savings_rate:.1f}% of your income.")
        elif savings_rate < 10:
            insights.append(f"Your savings rate is {savings_rate:.1f}%. Aim to save at least 10-20% of your income.")

    # Recent spending
    last_30_days = date.today() - timedelta(days=30)
    recent_expenses_raw = Record.objects.filter(type='Expense', date__gte=last_30_days).aggregate(Sum('amount'))['amount__sum'] or 0
    recent_expenses = float(recent_expenses_raw) if recent_expenses_raw else 0
    if total_expense > 0 and recent_expenses > total_expense * 0.5:
        insights.append("You've spent over 50% of your total expenses in the last 30 days. Review your recent transactions.")

    return insights

def process_query(query):
    # Simple query processing
    if 'total income' in query or 'how much income' in query:
        total_raw = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
        total = float(total_raw) if total_raw else 0
        return f"Your total income is KSh {total:.2f}."

    elif 'total expense' in query or 'how much expense' in query:
        total_raw = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
        total = float(total_raw) if total_raw else 0
        return f"Your total expenses are KSh {total:.2f}."

    elif 'balance' in query or 'net balance' in query:
        income_raw = Record.objects.filter(type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
        expense_raw = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
        income = float(income_raw) if income_raw else 0
        expense = float(expense_raw) if expense_raw else 0
        balance = income - expense
        return f"Your net balance is KSh {balance:.2f}."

    elif re.search(r'spend.*on (\w+)', query):
        category = re.search(r'spend.*on (\w+)', query).group(1).capitalize()
        total_raw = Record.objects.filter(type='Expense', category__icontains=category).aggregate(Sum('amount'))['amount__sum'] or 0
        total = float(total_raw) if total_raw else 0
        return f"You've spent KSh {total:.2f} on {category}."

    elif 'top expense' in query or 'highest expense' in query:
        top = Record.objects.filter(type='Expense').values('category').annotate(total=Sum('amount')).order_by('-total').first()
        if top:
            top_amount = float(top['total']) if top['total'] else 0
            return f"Your top expense category is '{top['category']}' with KSh {top_amount:.2f}."
        else:
            return "No expenses recorded yet."

    elif 'average daily expense' in query:
        total_expense_raw = Record.objects.filter(type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
        total_expense = float(total_expense_raw) if total_expense_raw else 0
        days = (date.today() - Record.objects.filter(type='Expense').order_by('date').first().date).days if Record.objects.filter(type='Expense').exists() else 1
        avg = total_expense / days if days > 0 else 0
        return f"Your average daily expense is KSh {avg:.2f}."

    else:
        return "I'm sorry, I couldn't understand your query. Try asking about total income, expenses, balance, or spending on specific categories."