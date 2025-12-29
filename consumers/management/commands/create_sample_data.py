from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from consumers.models import Consumer, Tariff, Contract, Consumption, Payment

User = get_user_model()


class Command(BaseCommand):
    help = 'Создает тестовые данные для системы поставки электроэнергии'

    def handle(self, *args, **options):
        # Создаем администратора
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@energy.ru',
                'first_name': 'Администратор',
                'last_name': 'Системы',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Создан администратор: {admin_user.username}'))
        else:
            self.stdout.write(f'Администратор уже существует: {admin_user.username}')

        # Создаем обычного пользователя
        user1, created = User.objects.get_or_create(
            username='user1',
            defaults={
                'email': 'user1@example.com',
                'first_name': 'Иван',
                'last_name': 'Иванов',
            }
        )
        if created:
            user1.set_password('user123')
            user1.save()
            self.stdout.write(self.style.SUCCESS(f'Создан пользователь: {user1.username}'))

        # Создаем тарифы
        tariff1, _ = Tariff.objects.get_or_create(
            name='Базовый тариф',
            defaults={
                'description': 'Базовый тариф для физических лиц',
                'price_per_kwh': 4.50,
                'is_active': True
            }
        )
        tariff2, _ = Tariff.objects.get_or_create(
            name='Коммерческий тариф',
            defaults={
                'description': 'Тариф для юридических лиц',
                'price_per_kwh': 5.20,
                'is_active': True
            }
        )

        # Создаем потребителей
        consumer1, created = Consumer.objects.get_or_create(
            phone='+7 (999) 123-45-67',
            defaults={
                'consumer_type': 'individual',
                'first_name': 'Иван',
                'last_name': 'Иванов',
                'middle_name': 'Петрович',
                'email': 'ivanov@example.com',
                'address': 'г. Москва, ул. Ленина, д. 1, кв. 10',
                'user': user1
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан потребитель: {consumer1.get_full_name()}'))

        consumer2, created = Consumer.objects.get_or_create(
            phone='+7 (999) 234-56-78',
            defaults={
                'consumer_type': 'legal',
                'company_name': 'ООО "Пример"',
                'inn': '1234567890',
                'email': 'example@company.ru',
                'address': 'г. Москва, ул. Пушкина, д. 5'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан потребитель: {consumer2.get_full_name()}'))

        # Создаем договоры
        contract1, created = Contract.objects.get_or_create(
            contract_number='ДГ-001',
            defaults={
                'consumer': consumer1,
                'tariff': tariff1,
                'start_date': timezone.now().date() - timedelta(days=365),
                'status': 'active'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан договор: {contract1.contract_number}'))

        contract2, created = Contract.objects.get_or_create(
            contract_number='ДГ-002',
            defaults={
                'consumer': consumer2,
                'tariff': tariff2,
                'start_date': timezone.now().date() - timedelta(days=180),
                'status': 'active'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан договор: {contract2.contract_number}'))

        # Создаем потребление
        period_end = timezone.now().date().replace(day=1) - timedelta(days=1)
        period_start = period_end.replace(day=1)

        consumption1, created = Consumption.objects.get_or_create(
            contract=contract1,
            period_start=period_start,
            period_end=period_end,
            defaults={
                'previous_meter_reading': 1000.00,
                'meter_reading': 1250.50,
                'kwh_consumed': 250.50,
                'total_cost': 250.50 * tariff1.price_per_kwh,
                'entered_by': admin_user
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создано потребление для договора {contract1.contract_number}'))

        consumption2, created = Consumption.objects.get_or_create(
            contract=contract2,
            period_start=period_start,
            period_end=period_end,
            defaults={
                'previous_meter_reading': 5000.00,
                'meter_reading': 5750.00,
                'kwh_consumed': 750.00,
                'total_cost': 750.00 * tariff2.price_per_kwh,
                'entered_by': admin_user
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создано потребление для договора {contract2.contract_number}'))

        # Создаем платежи
        payment1, created = Payment.objects.get_or_create(
            consumption=consumption1,
            defaults={
                'amount': consumption1.total_cost,
                'due_date': period_end + timedelta(days=20),
                'payment_date': period_end + timedelta(days=15),
                'status': 'paid',
                'payment_method': 'transfer',
                'payment_reference': 'ПЛ-001'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан платеж для потребления {consumption1.id}'))

        payment2, created = Payment.objects.get_or_create(
            consumption=consumption2,
            defaults={
                'amount': consumption2.total_cost,
                'due_date': period_end + timedelta(days=20),
                'status': 'pending',
                'payment_method': 'transfer'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Создан платеж для потребления {consumption2.id}'))

        self.stdout.write(self.style.SUCCESS(f'\nТестовые данные успешно созданы!'))
        self.stdout.write(f'Всего потребителей: {Consumer.objects.count()}')
        self.stdout.write(f'Всего договоров: {Contract.objects.count()}')
        self.stdout.write(f'Всего потреблений: {Consumption.objects.count()}')
        self.stdout.write(f'Всего платежей: {Payment.objects.count()}')

