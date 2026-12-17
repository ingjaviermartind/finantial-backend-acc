import django_filters
from Backend.models import Municipality, ProductCatalog, Subsegment
from dataclasses import dataclass, field
from django.contrib.auth import get_user_model
from django.db.models import Q
from Backend.models import (
    QuoteLog,
    Municipality,
    Department,
    ProductCatalog,
    Subsegment,
)
User = get_user_model()


class UUIDInFilter(django_filters.BaseInFilter, django_filters.UUIDFilter):
    pass

class MunicipalityFilter(django_filters.FilterSet):
    department = UUIDInFilter(field_name='department_id')
    class Meta:
        model = Municipality
        fields = ['department']

class QuoteFilter(django_filters.FilterSet):
    code = django_filters.CharFilter(
        field_name='code', 
        lookup_expr='exact'
    )
    date_from = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='date__gte'
    )
    date_to = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='date__lte'
    )

    class Meta:
        model = QuoteLog
        fields = ['code', 'date_from', 'date_to']


    # municipality = django_filters.ModelChoiceFilter(queryset=Municipality.objects.all())
    # department = django_filters.ModelChoiceFilter(queryset=Department.objects.all())
    # created_by = django_filters.ModelChoiceFilter(queryset=User.objects.all())
    # capacity_min = django_filters.NumberFilter()
    # capacity_max = django_filters.NumberFilter()
    # product = django_filters.ModelChoiceFilter(queryset=ProductCatalog.objects.all())
    # subsegment = django_filters.ModelChoiceFilter(queryset=Subsegment.objects.all())

    # class Meta:
    #     model = QuoteLog
    #     fields = []
    # def filter_queryset(self, queryset):
    #     data = self.form.cleaned_data
    #     # 1. Filtros comunes a ambas modalidades
    #     common_filters = {}
    #     if data.get('date_from'):
    #         common_filters['created_at__date__gte'] = data['date_from']
    #     if data.get('date_to'):
    #         common_filters['created_at__date__lte'] = data['date_to']
    #     if data.get('created_by'):
    #         common_filters['created_by'] = data['created_by']
    #     base_queryset = queryset.filter(**common_filters)
    #     # 2. Filtros comerciales de la cotización individual
    #     individual_filters = {}
    #     # 3. Filtros comerciales de los servicios grupales
    #     group_filters = {}
    #     filter_mapping = {
    #         'municipality': 'municipality',
    #         'department': 'municipality__department',
    #         'product': 'product',
    #         'subsegment': 'subsegment',
    #     }
    #     for filter_name, model_field in filter_mapping.items():
    #         value = data.get(filter_name)
    #         if value is not None:
    #             individual_filters[f'individual__{model_field}'] = value
    #             group_filters[f'group__items__{model_field}'] = value

    #     if data.get('capacity_min') is not None:
    #         individual_filters['individual__capacity__gte'] = data['capacity_min']
    #         group_filters['group__items__capacity__gte'] = data['capacity_min']

    #     if data.get('capacity_max') is not None:
    #         individual_filters['individual__capacity__lte'] = data['capacity_max']
    #         group_filters['group__items__capacity__lte'] = data['capacity_max']

    #     # 4. Consultas independientes
    #     individual_queryset = base_queryset.filter(**individual_filters)
    #     group_queryset = base_queryset.filter(**group_filters)
    #     # Cotizaciones que cumplen los filtros comerciales
    #     matching_quotes = (
    #         Q(pk__in=individual_queryset.values('pk')) |
    #         Q(pk__in=group_queryset.values('pk'))
    #     )

    #     # Aplicar filtros comunes + comerciales
    #     filtered_queryset = base_queryset.filter(matching_quotes)

    #     # El código exacto prevalece sobre TODOS los demás filtros
    #     code = data.get('code')

    #     if code:
    #         filtered_queryset = queryset.filter(
    #             Q(pk__in=filtered_queryset.values('pk')) |
    #             Q(code=code)
    #     )

    #     return filtered_queryset.distinct()
        
@dataclass
class PricingSiteFilters:
    period_value: int | None = None
    period_unit: str | None = None
    clients: list[str] = field(default_factory=list)
    funnels : list[str] = field(default_factory=list)
    funnel_statuses: list[str] = field(default_factory=list)
    capacity_min: float | None = None
    capacity_max: float | None = None
    departments: list[str] = field(default_factory=list)
    municipalities: list[str] = field(default_factory=list)
    danes: list[str] = field(default_factory=list)
    products: list[str] = field(default_factory=list)
    plans: list[str] = field(default_factory=list)
    product_families: list[str] = field(default_factory=list)
    page: int = 1
    page_size: int = 50

@dataclass
class PricingSiteFilterOptions:
    # Filtros que afectan la población
    period_value: int | None = None
    period_unit: str | None = None
    clients: list[str] = field(default_factory=list)
    funnel_statuses: list[str] = field(default_factory=list)
    capacity_min: float | None = None
    capacity_max: float | None = None
    departments: list[str] = field(default_factory=list)
    municipalities: list[str] = field(default_factory=list)
    danes: list[str] = field(default_factory=list)
    products: list[str] = field(default_factory=list)
    plans: list[str] = field(default_factory=list)
    product_families: list[str] = field(default_factory=list)

@dataclass
class ServiceFilters:
    clients: list[str] = field(default_factory=list)
    capacity_min: float | None = None
    capacity_max: float | None = None
    municipalities: list[str] = field(default_factory=list)
    departments : list[str] = field(default=list)
    products: list[str] = field(default_factory=list)
    plans: list[str] = field(default_factory=list)
    product_families: list[str] = field(default_factory=list)
    subsegments: list[str] = field(default_factory=list)