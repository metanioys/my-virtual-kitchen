from django.db import models
from django.conf import settings
# نستخدم الإشارة النصية للمودلز لتجنب مشاكل Circular Imports
# from users.models import User, Chef, DeliveryAgent (غير مطلوب إذا استخدمنا string reference)
# from menu.models import Dish (غير مطلوب إذا استخدمنا string reference)

class Order(models.Model):
    # حالات الطلب (مدمجة ومحسنة لتطابق رحلة المستخدم في التطبيق)
    STATUS_CHOICES = (
        ('pending', 'Pending'),                  # بانتظار موافقة الشيف
        ('accepted', 'Accepted by Chef'),        # وافق الشيف
        ('cooking', 'Cooking'),                  # جاري التحضير
        ('ready_for_pickup', 'Ready for Pickup'),# جاهز، بانتظار المندوب
        ('out_for_delivery', 'Out for Delivery'),# في الطريق
        ('delivered', 'Delivered'),              # تم التوصيل
        ('cancelled', 'Cancelled'),              # ملغي
    )

    # --- العلاقات (Relations) ---
    # 1. العميل: نستخدم related_name='client_orders' لتمييز طلبات العميل
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_orders')
    
    # 2. الشيف: نستخدم related_name='chef_orders' لتمييز الطلبات التي يطبخها
    chef = models.ForeignKey('users.Chef', on_delete=models.CASCADE, related_name='chef_orders')
    
    # 3. المندوب: نستخدم related_name='delivered_orders' لتمييز الطلبات التي يوصلها
    agent = models.ForeignKey('users.DeliveryAgent', on_delete=models.SET_NULL, null=True, blank=True, related_name='delivered_orders')

    # --- التفاصيل المالية ---
    # جعلنا الخانات 10 لتستوعب أسعاراً كبيرة
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) 
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # --- تفاصيل العنوان والحالة ---
    delivery_address = models.TextField()
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username} ({self.get_order_status_display()})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    dish = models.ForeignKey('menu.Dish', on_delete=models.CASCADE)
    
    quantity = models.PositiveIntegerField(default=1)
    
    # تخزين السعر وقت الطلب
    unit_price = models.DecimalField(max_digits=10, decimal_places=2) 
    
    # الملاحظات: بدون بصل، زيادة شطة...
    customizations = models.TextField(blank=True, null=True)

    def __str__(self):
        # نستخدم dish.title بحذر، يفضل استخدام related manager إذا أردت الطباعة
        return f"Item for Order #{self.order.id}"
