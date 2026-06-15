from django.urls import path
from .views import PricingPlanViewSet, OrderCreateView, OrderListView

urlpatterns = [
    path("plans/", PricingPlanViewSet.as_view({"get": "list"}), name="pricing-plans"),
    path("plans/<int:pk>/", PricingPlanViewSet.as_view({"get": "retrieve"}), name="pricing-plan"),
    path("orders/", OrderCreateView.as_view(), name="order-create"),
    path("orders/list/", OrderListView.as_view(), name="order-list"),
]
