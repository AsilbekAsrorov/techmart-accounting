from django import forms
from django.forms import inlineformset_factory
from .models import JournalEntry, EntryLine


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ['date', 'description', 'reference']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class EntryLineForm(forms.ModelForm):
    class Meta:
        model = EntryLine
        fields = ['account', 'debit', 'credit', 'memo']


# This is the key technical requirement — multiple entry lines in one form
EntryLineFormSet = inlineformset_factory(
    JournalEntry,
    EntryLine,
    form=EntryLineForm,
    fields=['account', 'debit', 'credit', 'memo'],
    extra=3,
    can_delete=True,
)