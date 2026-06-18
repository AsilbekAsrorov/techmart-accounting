from django.contrib import admin
from .models import Account, JournalEntry, EntryLine


class EntryLineInline(admin.TabularInline):
    model = EntryLine
    extra = 2


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    inlines = [EntryLineInline]
    list_display = ['date', 'description', 'reference', 'is_posted', 'created_by']


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'account_type', 'balance', 'is_active']
    list_filter  = ['account_type']


admin.site.register(EntryLine)