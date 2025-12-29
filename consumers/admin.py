from django.contrib import admin
from .models import Consumer, Tariff, Contract, Consumption, Payment


@admin.register(Consumer)
class ConsumerAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'consumer_type', 'phone', 'email', 'created_at')
    list_filter = ('consumer_type', 'created_at')
    search_fields = ('first_name', 'last_name', 'company_name', 'inn', 'phone', 'email')
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('Тип потребителя', {
            'fields': ('consumer_type',)
        }),
        ('Данные физического лица', {
            'fields': ('first_name', 'last_name', 'middle_name'),
            'classes': ('collapse',)
        }),
        ('Данные юридического лица', {
            'fields': ('company_name', 'inn'),
            'classes': ('collapse',)
        }),
        ('Контактная информация', {
            'fields': ('phone', 'email', 'address')
        }),
        ('Система', {
            'fields': ('user', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_per_kwh', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('is_active',)


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ('contract_number', 'consumer', 'tariff', 'start_date', 'end_date', 'status', 'is_active')
    list_filter = ('status', 'start_date', 'tariff')
    search_fields = ('contract_number', 'consumer__first_name', 'consumer__last_name', 'consumer__company_name')
    raw_id_fields = ('consumer', 'tariff')
    date_hierarchy = 'start_date'
    list_editable = ('status',)


@admin.register(Consumption)
class ConsumptionAdmin(admin.ModelAdmin):
    list_display = ('contract', 'period_start', 'period_end', 'kwh_consumed', 'total_cost', 'entered_by', 'created_at')
    list_filter = ('period_start', 'period_end', 'created_at')
    search_fields = ('contract__contract_number', 'contract__consumer__first_name', 'contract__consumer__last_name')
    raw_id_fields = ('contract', 'entered_by')
    date_hierarchy = 'period_end'
    readonly_fields = ('total_cost', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Договор', {
            'fields': ('contract',)
        }),
        ('Период', {
            'fields': ('period_start', 'period_end')
        }),
        ('Потребление', {
            'fields': ('previous_meter_reading', 'meter_reading', 'kwh_consumed', 'total_cost')
        }),
        ('Дополнительно', {
            'fields': ('entered_by', 'notes', 'created_at', 'updated_at')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('consumption', 'amount', 'due_date', 'payment_date', 'status', 'is_overdue', 'is_paid_on_time')
    list_filter = ('status', 'due_date', 'payment_date', 'payment_method')
    search_fields = ('consumption__contract__contract_number', 'payment_reference')
    raw_id_fields = ('consumption',)
    date_hierarchy = 'due_date'
    list_editable = ('status',)
    
    fieldsets = (
        ('Потребление', {
            'fields': ('consumption',)
        }),
        ('Платеж', {
            'fields': ('amount', 'due_date', 'payment_date', 'status')
        }),
        ('Способ оплаты', {
            'fields': ('payment_method', 'payment_reference')
        }),
        ('Дополнительно', {
            'fields': ('notes',)
        }),
    )

