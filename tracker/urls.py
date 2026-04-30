from django.urls import path

from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('', views.dashboard, name='dashboard'),
    path('income/', views.income, name='income'),
    path('expense/', views.expense, name='expense'),
    path('balance/', views.balance, name='balance'),
    path('analyzer/', views.analyzer, name='analyzer'),
    path('balance-sheet/', views.balance_sheet, name='balance_sheet'),
    path('ai-insight/', views.ai_insight, name='ai_insight'),

    # API endpoints for Flutter
    path('api/register/', views.api_register, name='api_register'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/records/', views.api_records, name='api_records'),
    path('api/records/<int:pk>/', views.api_record_detail, name='api_record_detail'),
    path('api/summary/', views.api_summary, name='api_summary'),
    path('api/expense-breakdown/', views.api_expense_breakdown, name='api_expense_breakdown'),
    path('api/analyzer/', views.api_analyzer, name='api_analyzer'),
    path('api/ai-insight/', views.api_ai_insight, name='api_ai_insight'),
]