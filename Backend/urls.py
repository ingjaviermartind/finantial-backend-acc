from django.contrib import admin
from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'department', views.DepartmentViewSet, basename='department')
router.register(r'municipalities', views.MunicipalityViewSet, basename='municipalities')
router.register(r'services', views.ServicesViewSet, basename="services")
router.register(r'pricing', views.PricingViewSet, basename='pricing')
router.register(r'product_catalog', views.ProductCatalogViewSet, basename='product-catalog')
router.register(r'subsegments', views.SubsegmentViewSet, basename='subsegments')
router.register(r'financial-variables', views.FinancialVariableViewSet, basename='financial-variables')
router.register(r'pricing-sites',views.PricingSiteViewSet, basename='pricing-sites')
router.register(r'clients', views.ClientOptionsViewSet, basename='clients')
router.register(r'service-options', views.ServiceOptionsViewSet, basename='service-options')
router.register(r'tracker', views.FunnelTrackerViewSet, basename='tracker')
router.register(r'quotes', views.QuoteViewSet, basename='quote')

urlpatterns = [
    path('', include(router.urls)),
    path(
        'change-password/',
        views.ChangePasswordView.as_view(),
    ),
    path("health/", views.health.as_view()),
]

#
# EOF
#