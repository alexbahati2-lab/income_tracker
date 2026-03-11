from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('income/', views.income, name='income'),
    path('expense/', views.expense, name='expense'),
    path('balance/', views.balance, name='balance'),
    path('analyzer/', views.analyzer, name='analyzer'),
    path('balance-sheet/', views.balance_sheet, name='balance_sheet'),
    path('ai-insight/', views.ai_insight, name='ai_insight'),
]