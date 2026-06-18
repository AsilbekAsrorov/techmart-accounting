from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User


class Account(models.Model):
    TYPES = [
        ('A', 'Asset'),
        ('L', 'Liability'),
        ('E', 'Equity'),
        ('R', 'Revenue'),
        ('X', 'Expense'),
    ]
    code         = models.CharField(max_length=10, unique=True)
    name         = models.CharField(max_length=100)
    account_type = models.CharField(max_length=1, choices=TYPES)
    balance      = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_active    = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.code} — {self.name}'


class JournalEntry(models.Model):
    date        = models.DateField()
    description = models.TextField()
    reference   = models.CharField(max_length=50, blank=True)
    created_by  = models.ForeignKey(User, on_delete=models.PROTECT)
    is_posted   = models.BooleanField(default=False)

    def is_balanced(self):
        from django.db.models import Sum
        totals = self.lines.aggregate(
            total_debit=Sum('debit'),
            total_credit=Sum('credit')
        )
        return totals['total_debit'] == totals['total_credit']

    def __str__(self):
        return f'{self.date} — {self.description}'


class EntryLine(models.Model):
    journal = models.ForeignKey(JournalEntry, on_delete=models.CASCADE, related_name='lines')
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    debit   = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    credit  = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    memo    = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f'{self.account} | DR: {self.debit} | CR: {self.credit}'