from rest_framework import status

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from rest_framework_simplejwt.authentication import JWTAuthentication

from django.contrib.auth.models import User
from django.db.models import Exists, OuterRef
from django_filters.rest_framework import DjangoFilterBackend

from Backend.filters import MunicipalityFilter, QuoteFilter
from Backend.models import Municipality, Department, ProductCatalog, Subsegment, QuoteLog
from Backend.serializers import MunicipalitySerializer, DepartmentSerializer, ProductCatalogSerializer, SubsegmentSerializer, QuoteSerializer
from Backend.permissions import can_view_detailed_results

from Backend.serializers import QuoteUserSerializer


class DepartmentViewSet(ModelViewSet):
    authentication_classes = [JWTAuthentication]
    municipalities_unprofitable = Municipality.objects.filter(
        department=OuterRef('pk'),
        unprofitable=True
    )
    # permission_classes = [IsAuthenticated]
    queryset = Department.objects.exclude(
        name__in=[
            'AMAZONAS',
            'ARCHIPIELAGO DE SAN ANDRES'
        ]
    ).annotate(
        unprofitable=Exists(municipalities_unprofitable)
    ).order_by('name')
    serializer_class = DepartmentSerializer

class MunicipalityViewSet(ModelViewSet):
    authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated]
    queryset = Municipality.objects.all()
    serializer_class = MunicipalitySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = MunicipalityFilter


class ProductCatalogViewSet(ReadOnlyModelViewSet):
    authentication_classes = [JWTAuthentication]
    queryset = ProductCatalog.objects.filter(is_active=True)
    serializer_class = ProductCatalogSerializer

class SubsegmentViewSet(ReadOnlyModelViewSet):
    authentication_classes = [JWTAuthentication]
    queryset = Subsegment.objects.filter(is_active=True)
    serializer_class = SubsegmentSerializer


class QuoteViewSet(ReadOnlyModelViewSet):
    authentication_classes = [JWTAuthentication]
    serializer_class = QuoteSerializer
    # permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = QuoteFilter

    def get_queryset(self):
        queryset = (
            QuoteLog.objects
            .select_related(
                'municipality',
                'municipality__department',
                'subsegment',
                'product',
                'created_by',
                'suggested_price',
                'floor_price',
                'suggested_price__financial_cashflow',
                'floor_price__financial_cashflow',
            )
            .order_by('-created_at')
        )
        user = self.request.user
        # ADMIN y PRICING pueden consultar todas las cotizaciones
        if can_view_detailed_results(user):
            return queryset
        # Las demás áreas solamente ven sus propias cotizaciones
        return queryset.filter(created_by=user)

    @action(detail=False, methods=['get'], url_path='users')
    def users(self, request):
        if not can_view_detailed_results(request.user):
            return Response(
                {'detail': 'No tienes permiso para consultar este recurso.'},
                status=status.HTTP_403_FORBIDDEN
            )
        users = (
            User.objects
            .filter(quote_logs__isnull=False)
            .select_related('profile', 'profile__area')
            .distinct()
            .order_by('first_name', 'last_name', 'username')
        )
        serializer = QuoteUserSerializer(users, many=True)
        return Response(serializer.data)