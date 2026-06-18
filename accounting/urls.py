from django.urls import path
from . import views

urlpatterns = [
    path('',                          views.chart_of_accounts,    name='chart_of_accounts'),
    path('journal/',                  views.journal_entry_list,   name='journal_entry_list'),
    path('journal/create/',           views.create_journal_entry, name='create_journal_entry'),
    path('journal/<int:pk>/post/',    views.post_entry,           name='post_entry'),
    path('trial-balance/',            views.trial_balance,        name='trial_balance'),
    path('accounts/<int:pk>/ledger/', views.account_ledger,       name='account_ledger'),
    path('income-statement/',         views.income_statement,     name='income_statement'),
    path('balance-sheet/',            views.balance_sheet,        name='balance_sheet'),
    path('export/trial-balance/',     views.export_trial_balance_csv, name='export_trial_balance'),
]