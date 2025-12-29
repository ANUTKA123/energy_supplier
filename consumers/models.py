from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator

User = get_user_model()


class BaseModel(models.Model):
    """Абстрактная базовая модель с общими полями."""
    
    created_at = models.DateTimeField(
        'Дата создания',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        'Дата обновления',
        auto_now=True
    )
    
    class Meta:
        abstract = True


class Consumer(BaseModel):
    """Модель потребителя электроэнергии."""
    
    CONSUMER_TYPE_CHOICES = [
        ('individual', 'Физическое лицо'),
        ('legal', 'Юридическое лицо'),
    ]
    
    consumer_type = models.CharField(
        'Тип потребителя',
        max_length=20,
        choices=CONSUMER_TYPE_CHOICES,
        default='individual'
    )
    first_name = models.CharField(
        'Имя',
        max_length=100,
        blank=True
    )
    last_name = models.CharField(
        'Фамилия',
        max_length=100,
        blank=True
    )
    middle_name = models.CharField(
        'Отчество',
        max_length=100,
        blank=True
    )
    company_name = models.CharField(
        'Название компании',
        max_length=200,
        blank=True
    )
    inn = models.CharField(
        'ИНН',
        max_length=20,
        blank=True,
        help_text='ИНН для юридических лиц'
    )
    phone = models.CharField(
        'Телефон',
        max_length=20
    )
    email = models.EmailField(
        'Email',
        blank=True
    )
    address = models.TextField(
        'Адрес',
        help_text='Адрес потребителя'
    )
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='consumer',
        verbose_name='Пользователь системы'
    )
    
    class Meta:
        verbose_name = 'Потребитель'
        verbose_name_plural = 'Потребители'
        ordering = ('last_name', 'first_name', 'company_name')
    
    def __str__(self):
        if self.consumer_type == 'legal':
            return f'{self.company_name} (ИНН: {self.inn})'
        return f'{self.last_name} {self.first_name} {self.middle_name}'.strip()
    
    def get_full_name(self):
        """Получить полное имя потребителя."""
        if self.consumer_type == 'legal':
            return self.company_name
        parts = [self.last_name, self.first_name, self.middle_name]
        return ' '.join([p for p in parts if p]).strip()


class Tariff(BaseModel):
    """Модель тарифа на электроэнергию."""
    
    name = models.CharField(
        'Название тарифа',
        max_length=200
    )
    description = models.TextField(
        'Описание',
        blank=True
    )
    price_per_kwh = models.DecimalField(
        'Цена за кВт·ч',
        max_digits=10,
        decimal_places=4,
        validators=[MinValueValidator(0)],
        help_text='Стоимость одного киловатт-часа'
    )
    is_active = models.BooleanField(
        'Активен',
        default=True
    )
    
    class Meta:
        verbose_name = 'Тариф'
        verbose_name_plural = 'Тарифы'
        ordering = ('name',)
    
    def __str__(self):
        return f'{self.name} ({self.price_per_kwh} руб/кВт·ч)'


class Contract(BaseModel):
    """Модель договора между компанией и потребителем."""
    
    STATUS_CHOICES = [
        ('active', 'Действующий'),
        ('suspended', 'Приостановлен'),
        ('terminated', 'Расторгнут'),
    ]
    
    contract_number = models.CharField(
        'Номер договора',
        max_length=50,
        unique=True
    )
    consumer = models.ForeignKey(
        Consumer,
        on_delete=models.CASCADE,
        related_name='contracts',
        verbose_name='Потребитель'
    )
    tariff = models.ForeignKey(
        Tariff,
        on_delete=models.SET_NULL,
        null=True,
        related_name='contracts',
        verbose_name='Тариф'
    )
    start_date = models.DateField(
        'Дата начала действия'
    )
    end_date = models.DateField(
        'Дата окончания действия',
        null=True,
        blank=True
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    notes = models.TextField(
        'Примечания',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Договор'
        verbose_name_plural = 'Договоры'
        ordering = ('-start_date', 'contract_number')
    
    def __str__(self):
        return f'Договор №{self.contract_number} - {self.consumer}'
    
    def is_active(self):
        """Проверяет, действует ли договор."""
        today = timezone.now().date()
        if self.status != 'active':
            return False
        if self.start_date > today:
            return False
        if self.end_date and self.end_date < today:
            return False
        return True
    
    is_active.boolean = True
    is_active.short_description = 'Действует'


class Consumption(BaseModel):
    """Модель потребления электроэнергии."""
    
    contract = models.ForeignKey(
        Contract,
        on_delete=models.CASCADE,
        related_name='consumptions',
        verbose_name='Договор'
    )
    period_start = models.DateField(
        'Начало периода',
        help_text='Начало расчетного периода'
    )
    period_end = models.DateField(
        'Конец периода',
        help_text='Конец расчетного периода'
    )
    kwh_consumed = models.DecimalField(
        'Потреблено кВт·ч',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Количество потребленных киловатт-часов'
    )
    meter_reading = models.DecimalField(
        'Показания счетчика',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Текущие показания счетчика'
    )
    previous_meter_reading = models.DecimalField(
        'Предыдущие показания',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Предыдущие показания счетчика'
    )
    total_cost = models.DecimalField(
        'Общая стоимость',
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Общая стоимость потребленной электроэнергии'
    )
    entered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='consumptions_entered',
        verbose_name='Внесено пользователем'
    )
    notes = models.TextField(
        'Примечания',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Потребление'
        verbose_name_plural = 'Потребление'
        ordering = ('-period_end', '-period_start')
        unique_together = ('contract', 'period_start', 'period_end')
    
    def __str__(self):
        return f'Потребление {self.contract.contract_number} за период {self.period_start} - {self.period_end}'
    
    def calculate_cost(self):
        """Рассчитать стоимость на основе тарифа."""
        if self.contract.tariff:
            return self.kwh_consumed * self.contract.tariff.price_per_kwh
        return 0


class Payment(BaseModel):
    """Модель платежа за электроэнергию."""
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачено'),
        ('overdue', 'Просрочено'),
        ('cancelled', 'Отменено'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('transfer', 'Банковский перевод'),
        ('online', 'Онлайн платеж'),
    ]
    
    consumption = models.ForeignKey(
        Consumption,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Потребление'
    )
    amount = models.DecimalField(
        'Сумма платежа',
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    due_date = models.DateField(
        'Срок оплаты',
        help_text='Дата, до которой должен быть произведен платеж'
    )
    payment_date = models.DateField(
        'Дата оплаты',
        null=True,
        blank=True,
        help_text='Фактическая дата оплаты'
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    payment_method = models.CharField(
        'Способ оплаты',
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        blank=True
    )
    payment_reference = models.CharField(
        'Номер платежного документа',
        max_length=100,
        blank=True,
        help_text='Номер квитанции, чека или другого документа'
    )
    notes = models.TextField(
        'Примечания',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
        ordering = ('-due_date', '-payment_date')
    
    def __str__(self):
        return f'Платеж {self.consumption.contract.contract_number} - {self.amount} руб.'
    
    def is_overdue(self):
        """Проверяет, просрочен ли платеж."""
        if self.status == 'paid':
            return False
        if self.status == 'cancelled':
            return False
        today = timezone.now().date()
        return self.due_date < today
    
    is_overdue.boolean = True
    is_overdue.short_description = 'Просрочен'
    
    def is_paid_on_time(self):
        """Проверяет, оплачен ли платеж вовремя."""
        if not self.payment_date:
            return False
        return self.payment_date <= self.due_date
    
    is_paid_on_time.boolean = True
    is_paid_on_time.short_description = 'Оплачен вовремя'

