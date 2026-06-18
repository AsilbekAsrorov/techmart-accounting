from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounting.models import Account, JournalEntry, EntryLine
import datetime


class Command(BaseCommand):
    help = 'Seed the database with sample accounts and journal entries'

    def handle(self, *args, **kwargs):
        # Create accounts
        accounts_data = [
            ('1010', 'Cash and Bank',        'A', 50000000),
            ('1200', 'Accounts Receivable',  'A', 12000000),
            ('2100', 'Accounts Payable',     'L', 8000000),
            ('3000', 'Owner\'s Equity',      'E', 54000000),
            ('4100', 'Sales Revenue',        'R', 0),
            ('5100', 'Cost of Goods Sold',   'X', 0),
        ]
        accounts = {}
        for code, name, atype, balance in accounts_data:
            acc, _ = Account.objects.get_or_create(
                code=code,
                defaults={'name': name, 'account_type': atype, 'balance': balance}
            )
            accounts[code] = acc

        # Get or create a user for journal entries
        user, _ = User.objects.get_or_create(username='admin')

        # Create 3 journal entries
        je1 = JournalEntry.objects.create(
            date=datetime.date(2024, 1, 10),
            description='Initial capital investment',
            reference='REF-001',
            created_by=user,
            is_posted=True,
        )
        EntryLine.objects.create(journal=je1, account=accounts['1010'], debit=54000000, credit=0)
        EntryLine.objects.create(journal=je1, account=accounts['3000'], debit=0, credit=54000000)

        je2 = JournalEntry.objects.create(
            date=datetime.date(2024, 1, 15),
            description='Sale of goods to customer',
            reference='INV-001',
            created_by=user,
            is_posted=True,
        )
        EntryLine.objects.create(journal=je2, account=accounts['1010'], debit=5000000, credit=0)
        EntryLine.objects.create(journal=je2, account=accounts['4100'], debit=0, credit=5000000)

        je3 = JournalEntry.objects.create(
            date=datetime.date(2024, 1, 20),
            description='Purchase of goods (cost of goods)',
            reference='PO-001',
            created_by=user,
            is_posted=False,
        )
        EntryLine.objects.create(journal=je3, account=accounts['5100'], debit=2000000, credit=0)
        EntryLine.objects.create(journal=je3, account=accounts['2100'], debit=0, credit=2000000)

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))