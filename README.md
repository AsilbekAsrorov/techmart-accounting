# TechMart Financial Accounting System

A Django web app for double-entry bookkeeping.

## Setup

```bash
# git clone <your-repo-url>
cd techmart_accounting
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
# pip install django django-crispy-forms crispy-bootstrap5 django-tables2  ## Use when you didn't download django
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data
python manage.py runserver  # For running the server
```

Visit http://127.0.0.1:8000

## Features
- Chart of Accounts with type filtering
- Create journal entries with debit/credit validation
- Post entries to update account balances
- Trial Balance report
- Account Ledger (T-account view)
- Income Statement and Balance Sheet
- CSV export