from django.db import models
from django.conf import settings
from uuid import uuid4
from .evaluations import EvaluationResult
from .catalog import Subsegment, Capacity, ProductCatalog
from .geography import Region, Municipality
from .users import Area

from decimal import Decimal


class FinancialVariable(models.Model):

    class Unit (models.TextChoices):
        USD = "USD"
        COP = "COP"
        COP_USD = "COP/USD"
        USD_MBPS_MES = "USD/Mbps/mes"
        USD_m = "USD/metro"
        COP_CALL = "COP/llamada"
        USD_POSTE_MES = "USD/poste/mes"
        USD_m_MES = "USD/metro/mes"
        PERCENT = "%"
        AD = "adimensional"
    def default_pricing_area():
        return Area.objects.get(key='pricing').pk
    area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name='financial_variables',
        default=default_pricing_area
    )
    key = models.SlugField(max_length=50)
    name = models.CharField(max_length=100)
    value = models.DecimalField(max_digits=15, decimal_places=6)
    unit = models.CharField(
        max_length=20,
        choices=Unit.choices
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['area', 'key'],
                name='unique_financial_variable_per_area'
            )
        ]
    def __str__(self):
        return f'{self.area.name} - {self.name}'

class ReferencePrice(models.Model):

    class PriceType(models.TextChoices):
        BASE = 'BASE', 'Tarifa Base'
        DISCOUNT = 'DISCOUNT', 'Tarifa con Descuento'
        SPECIAL = 'SPECIAL', 'Tarifa Especial'

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False
    )
    subsegment = models.ForeignKey(
        Subsegment,
        on_delete=models.PROTECT,
        related_name='reference_prices',
    )
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name='reference_prices'
    )
    capacity = models.ForeignKey(
        Capacity,
        on_delete=models.PROTECT,
        related_name='reference_prices'
    )
    price_type = models.CharField(
        max_length=20,
        choices=PriceType.choices,
        default=PriceType.BASE
    )
    value = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    'region',
                    'capacity',
                    'price_type'
                ],
                name='unique_reference_price'
            )
        ]
    def __str__(self):
        return (
            f'{self.region} | '
            f'{self.capacity} | '
            f'{self.get_price_type_display()}'
        )


class QuoteServiceBase(models.Model):
    product = models.ForeignKey(
        ProductCatalog,
        on_delete=models.PROTECT
    )
    subsegment = models.ForeignKey(
        Subsegment,
        on_delete=models.PROTECT
    )
    municipality = models.ForeignKey(
        Municipality,
        on_delete=models.PROTECT
    )
    capacity = models.DecimalField(
        max_digits=15,
        decimal_places=6
    )
    sensitivity = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=Decimal("1")
    )
    price_per_mbps = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        null=True,
        blank=True
    )
    initial_income = models.DecimalField(
        max_digits=20,
        decimal_places=6,
        default=Decimal("0")
    )
    initial_capex = models.DecimalField(
        max_digits=20,
        decimal_places=6,
        default=Decimal("0")
    )
    is_direct = models.BooleanField(default=False)

    class Meta:
        abstract = True

class QuoteLog(models.Model):
    TYPE_CHOICES = [
        ('INDIVIDUAL', 'Individual'),
        ('GROUP', 'Grupal')
    ]
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    type = models.CharField(
        max_length=15,
        choices=TYPE_CHOICES,
        default='INDIVIDUAL'
    )
    contract_time = models.PositiveIntegerField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='quote_logs'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    code = models.CharField(
        max_length=40,
        unique=True,
        editable=False,
    )
    class Meta:
        ordering = ['-created_at']
 
class IndividualQuote(QuoteServiceBase):
    quote = models.OneToOneField(
        QuoteLog,
        on_delete=models.PROTECT,
        related_name='individual'
    )
    suggested_price = models.ForeignKey(
        EvaluationResult,
        on_delete=models.PROTECT,
        related_name='suggested_price_quotes',
    )
    floor_price = models.ForeignKey(
        EvaluationResult,
        on_delete=models.PROTECT,
        related_name='floor_price_quotes',
    )
 
class GroupQuote(models.Model):
    quote = models.OneToOneField(
        QuoteLog,
        on_delete=models.PROTECT,
        related_name='group'
    )
    consolidated_result = models.ForeignKey(
        EvaluationResult,
        on_delete=models.PROTECT,
        related_name='group_quotes'
    )
 
class GroupQuoteItem(QuoteServiceBase):
    group = models.ForeignKey(
        GroupQuote,
        on_delete=models.PROTECT,
        related_name='items'
    )
    result = models.ForeignKey(
        EvaluationResult,
        on_delete=models.PROTECT,
        related_name='group_items'
    )



class QuoteSequence(models.Model):
    prefix = models.CharField(
        max_length=3,
        primary_key=True
    )
    last_number = models.PositiveBigIntegerField(default=0)
    class Meta:
        db_table = 'quote_sequences'
    def __str__(self):
        return f'{self.prefix}: {self.last_number}'