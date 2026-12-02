import django_filters
from Backend.models import Municipality, ProductCatalog, Subsegment
from dataclasses import dataclass, field
from django.contrib.auth import get_user_model
from django.db.models import Q
from Backend.models import QuoteLog, Municipality, Department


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
    municipality = django_filters.ModelChoiceFilter(
        field_name='municipality',
        queryset=Municipality.objects.all()
    )
    department = django_filters.ModelChoiceFilter(
        field_name='municipality__department',
        queryset=Department.objects.all()
    )
    created_by = django_filters.ModelChoiceFilter(
        field_name='created_by',
        queryset=User.objects.all()
    )
    capacity_min = django_filters.NumberFilter(
        field_name='capacity',
        lookup_expr='gte'
    )
    capacity_max = django_filters.NumberFilter(
        field_name='capacity',
        lookup_expr='lte'
    )
    product = django_filters.ModelChoiceFilter(
        field_name='product',
        queryset=ProductCatalog.objects.all()
    )
    subsegment = django_filters.ModelChoiceFilter(
        field_name='subsegment',
        queryset=Subsegment.objects.all()
    )

    class Meta:
        model = QuoteLog
        fields = []

    def filter_queryset(self, queryset):
        code = self.form.cleaned_data.get('code')
        # Sin consecutivo, comportamiento normal
        if not code:
            return super().filter_queryset(queryset)
        # Aplicar normalmente todos los filtros
        filtered_queryset = super().filter_queryset(queryset)
        # Recuperar las cotizaciones que coinciden exactamente
        # con el consecutivo, independientemente de los demás filtros
        code_queryset = queryset.filter(code=code)
        # Consecutivo OR demás filtros
        return (filtered_queryset | code_queryset).distinct()

        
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