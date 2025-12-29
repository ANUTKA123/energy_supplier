from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count
from django.http import Http404
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Consumer, Contract, Consumption, Payment, Tariff
from .forms import ConsumerForm, ConsumptionForm, PaymentForm

User = get_user_model()


def index(request):
    """Главная страница со списком потребителей."""
    consumer_list = Consumer.objects.select_related('user').all()
    
    # Поиск
    search_query = request.GET.get('search', '')
    if search_query:
        consumer_list = consumer_list.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(company_name__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(inn__icontains=search_query)
        )
    
    # Фильтр по типу
    consumer_type = request.GET.get('type', '')
    if consumer_type:
        consumer_list = consumer_list.filter(consumer_type=consumer_type)
    
    paginator = Paginator(consumer_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'consumer_type': consumer_type,
    }
    return render(request, 'consumers/index.html', context)


def consumer_detail(request, consumer_id):
    """Детальная страница потребителя."""
    consumer = get_object_or_404(
        Consumer.objects.select_related('user'),
        pk=consumer_id
    )
    contracts = consumer.contracts.select_related('tariff').all()
    
    context = {
        'consumer': consumer,
        'contracts': contracts,
    }
    return render(request, 'consumers/consumer_detail.html', context)


@login_required
def consumption_create(request, contract_id):
    """Создание записи о потреблении."""
    contract = get_object_or_404(Contract, pk=contract_id)
    
    # Проверка прав доступа
    if not request.user.is_staff and contract.consumer.user != request.user:
        return redirect('consumers:index')
    
    form = ConsumptionForm(request.POST or None)
    if form.is_valid():
        consumption = form.save(commit=False)
        consumption.contract = contract
        consumption.entered_by = request.user
        
        # Автоматический расчет стоимости
        if contract.tariff:
            consumption.total_cost = consumption.kwh_consumed * contract.tariff.price_per_kwh
        
        consumption.save()
        return redirect('consumers:contract_detail', contract_id=contract.id)
    
    context = {
        'form': form,
        'contract': contract,
    }
    return render(request, 'consumers/consumption_form.html', context)


def contract_detail(request, contract_id):
    """Детальная страница договора."""
    contract = get_object_or_404(
        Contract.objects.select_related('consumer', 'tariff'),
        pk=contract_id
    )
    consumptions = contract.consumptions.select_related('entered_by').all()
    payments = Payment.objects.filter(consumption__contract=contract).select_related('consumption')
    
    # Статистика
    total_consumed = consumptions.aggregate(Sum('kwh_consumed'))['kwh_consumed__sum'] or 0
    total_paid = payments.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    total_due = payments.filter(status__in=['pending', 'overdue']).aggregate(Sum('amount'))['amount__sum'] or 0
    
    paginator = Paginator(consumptions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'contract': contract,
        'page_obj': page_obj,
        'payments': payments,
        'total_consumed': total_consumed,
        'total_paid': total_paid,
        'total_due': total_due,
    }
    return render(request, 'consumers/contract_detail.html', context)


@login_required
def payment_create(request, consumption_id):
    """Создание платежа."""
    consumption = get_object_or_404(Consumption.objects.select_related('contract'), pk=consumption_id)
    
    # Проверка прав доступа
    if not request.user.is_staff and consumption.contract.consumer.user != request.user:
        return redirect('consumers:index')
    
    form = PaymentForm(request.POST or None, initial={'amount': consumption.total_cost})
    if form.is_valid():
        payment = form.save(commit=False)
        payment.consumption = consumption
        
        # Автоматическое определение статуса
        if payment.payment_date:
            if payment.payment_date <= payment.due_date:
                payment.status = 'paid'
            else:
                payment.status = 'overdue'
        elif payment.due_date < timezone.now().date():
            payment.status = 'overdue'
        
        payment.save()
        return redirect('consumers:contract_detail', contract_id=consumption.contract.id)
    
    context = {
        'form': form,
        'consumption': consumption,
    }
    return render(request, 'consumers/payment_form.html', context)


@login_required
def payment_update(request, payment_id):
    """Обновление платежа."""
    payment = get_object_or_404(Payment.objects.select_related('consumption__contract'), pk=payment_id)
    
    # Проверка прав доступа
    if not request.user.is_staff and payment.consumption.contract.consumer.user != request.user:
        return redirect('consumers:index')
    
    form = PaymentForm(request.POST or None, instance=payment)
    if form.is_valid():
        payment = form.save(commit=False)
        
        # Обновление статуса
        if payment.payment_date:
            if payment.payment_date <= payment.due_date:
                payment.status = 'paid'
            else:
                payment.status = 'overdue'
        elif payment.due_date < timezone.now().date():
            payment.status = 'overdue'
        
        payment.save()
        return redirect('consumers:contract_detail', contract_id=payment.consumption.contract.id)
    
    context = {
        'form': form,
        'payment': payment,
    }
    return render(request, 'consumers/payment_form.html', context)


@login_required
def monitoring(request):
    """Мониторинг оплаты для администратора."""
    if not request.user.is_staff:
        return redirect('consumers:index')
    
    # Просроченные платежи
    overdue_payments = Payment.objects.filter(
        status__in=['pending', 'overdue'],
        due_date__lt=timezone.now().date()
    ).select_related('consumption__contract__consumer').order_by('due_date')
    
    # Предстоящие платежи
    upcoming_payments = Payment.objects.filter(
        status='pending',
        due_date__gte=timezone.now().date()
    ).select_related('consumption__contract__consumer').order_by('due_date')[:10]
    
    # Статистика
    total_overdue = overdue_payments.aggregate(Sum('amount'))['amount__sum'] or 0
    total_pending = Payment.objects.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
    
    paginator = Paginator(overdue_payments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'upcoming_payments': upcoming_payments,
        'total_overdue': total_overdue,
        'total_pending': total_pending,
    }
    return render(request, 'consumers/monitoring.html', context)

