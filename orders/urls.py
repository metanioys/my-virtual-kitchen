# orders/urls.py

from django.urls import path
from .views import (
    CheckoutView, 
    CustomerOrderList, 
    ChefOrderList, 
    # ChefUpdateOrder, # استبدلناها بالأكثر تخصصاً
    AgentOrderList,
    AssignDriverView,   # <--- New
    RiderOrderStatusView # <--- New
)

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    
    # Customer
    path('my-orders/', CustomerOrderList.as_view(), name='my-orders'),
    
    # Chef
    path('chef/orders/', ChefOrderList.as_view(), name='chef-orders'),
    # الرابط الجديد لتعيين السائق
    path('chef/orders/<int:order_id>/assign-driver/', AssignDriverView.as_view(), name='assign-driver'),
    
    # Rider
    path('agent/orders/', AgentOrderList.as_view(), name='agent-orders'),
    # الرابط الجديد لتحديث الحالة
    path('agent/orders/<int:order_id>/update-status/', RiderOrderStatusView.as_view(), name='rider-update-status'),
]
