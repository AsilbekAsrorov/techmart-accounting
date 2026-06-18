from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponse
from .models import Account, JournalEntry, EntryLine
from .forms import JournalEntryForm, EntryLineFormSet
from decimal import Decimal
import csv


# Feature 1 — Chart of Accounts
@login_required
def chart_of_accounts(request):
    accounts = Account.objects.filter(is_active=True)
    account_type = request.GET.get('type')
    if account_type:
        accounts = accounts.filter(account_type=account_type)
    return render(request, 'accounting/chart_of_accounts.html', {
        'accounts': accounts,
        'types': Account.TYPES,
    })


# Feature 2 — Create Journal Entry
@login_required
def create_journal_entry(request):
    if request.method == 'POST':
        form = JournalEntryForm(request.POST)
        formset = EntryLineFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            # Validate debits == credits before saving
            total_debit  = sum(f.cleaned_data.get('debit', 0) for f in formset if f.cleaned_data and not f.cleaned_data.get('DELETE'))
            total_credit = sum(f.cleaned_data.get('credit', 0) for f in formset if f.cleaned_data and not f.cleaned_data.get('DELETE'))
            if total_debit != total_credit:
                form.add_error(None, 'Total debits must equal total credits.')
            else:
                entry = form.save(commit=False)
                entry.created_by = request.user
                entry.save()
                formset.instance = entry
                formset.save()
                return redirect('journal_entry_list')
    else:
        form = JournalEntryForm()
        formset = EntryLineFormSet()
    return render(request, 'accounting/create_journal_entry.html', {
        'form': form,
        'formset': formset,
    })


# Journal Entry list page
@login_required
def journal_entry_list(request):
    entries = JournalEntry.objects.all().order_by('-date')
    return render(request, 'accounting/journal_entry_list.html', {'entries': entries})


# Feature 3 — Post Entry
@login_required
def post_entry(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk)
    if not entry.is_posted and entry.is_balanced():
        with transaction.atomic():
            for line in entry.lines.all():
                # For assets/expenses: debit increases balance
                # For liabilities/equity/revenue: credit increases balance
                acc = line.account
                if acc.account_type in ('A', 'X'):
                    acc.balance += line.debit - line.credit
                else:
                    acc.balance += line.credit - line.debit
                acc.save()
            entry.is_posted = True
            entry.save()
    return redirect('journal_entry_list')


# Feature 4 — Trial Balance
@login_required
def trial_balance(request):
    accounts = Account.objects.annotate(
        total_debit=Sum('entryline__debit'),
        total_credit=Sum('entryline__credit'),
    )
    total_dr = sum(a.total_debit or 0 for a in accounts)
    total_cr = sum(a.total_credit or 0 for a in accounts)
    return render(request, 'accounting/trial_balance.html', {
        'accounts': accounts,
        'total_dr': total_dr,
        'total_cr': total_cr,
        'balanced': total_dr == total_cr,
    })


# Feature 5 — Account Ledger
@login_required
def account_ledger(request, pk):
    account = get_object_or_404(Account, pk=pk)

    raw_lines = (
        EntryLine.objects
        .filter(account=account, journal__is_posted=True)
        .select_related('journal')
        .order_by('journal__date', 'journal__id', 'id')
    )

    running_balance = Decimal('0.00')
    lines = []

    for line in raw_lines:
        if account.account_type in ('A', 'X'):
            movement = (line.debit or 0) - (line.credit or 0)
        else:
            movement = (line.credit or 0) - (line.debit or 0)

        running_balance += movement

        lines.append({
            'date': line.journal.date,
            'description': line.journal.description,
            'reference': line.journal.reference,
            'debit': line.debit,
            'credit': line.credit,
            'memo': line.memo,
            'running_balance': running_balance,
        })

    return render(request, 'accounting/account_ledger.html', {
        'account': account,
        'lines': lines,
        'entry_count': len(lines),
    })


# Bonus — Income Statement
@login_required
def income_statement(request):
    date_from = request.GET.get('from')
    date_to   = request.GET.get('to')
    lines = EntryLine.objects.filter(journal__is_posted=True)
    if date_from:
        lines = lines.filter(journal__date__gte=date_from)
    if date_to:
        lines = lines.filter(journal__date__lte=date_to)
    revenue = lines.filter(account__account_type='R').aggregate(total=Sum('credit'))['total'] or 0
    expense = lines.filter(account__account_type='X').aggregate(total=Sum('debit'))['total'] or 0
    net_income = revenue - expense
    return render(request, 'accounting/income_statement.html', {
        'revenue': revenue,
        'expense': expense,
        'net_income': net_income,
        'date_from': date_from,
        'date_to': date_to,
    })


# Bonus — Balance Sheet
@login_required
def balance_sheet(request):
    assets      = Account.objects.filter(account_type='A')
    liabilities = Account.objects.filter(account_type='L')
    equity      = Account.objects.filter(account_type='E')
    total_assets = sum(a.balance for a in assets)
    total_liab   = sum(a.balance for a in liabilities)
    total_equity = sum(a.balance for a in equity)
    return render(request, 'accounting/balance_sheet.html', {
        'assets': assets, 'liabilities': liabilities, 'equity': equity,
        'total_assets': total_assets, 'total_liab': total_liab, 'total_equity': total_equity,
    })


# Bonus — CSV Export (Trial Balance)
@login_required
def export_trial_balance_csv(request):
    accounts = Account.objects.annotate(
        total_debit=Sum('entryline__debit'),
        total_credit=Sum('entryline__credit'),
    )
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="trial_balance.csv"'
    writer = csv.writer(response)
    writer.writerow(['Code', 'Name', 'Type', 'Total Debit', 'Total Credit'])
    for acc in accounts:
        writer.writerow([acc.code, acc.name, acc.get_account_type_display(),
                         acc.total_debit or 0, acc.total_credit or 0])
    return response