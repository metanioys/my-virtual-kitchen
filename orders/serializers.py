from rest_framework import serializers
from .models import Order, OrderItem
# نقوم باستدعاء موديلات المنيو والحسابات لجلب التفاصيل عند الحاجة
from menu.models import Dish 

# ---------------------------------------------------------
# 1. محول عناصر الطلب (Order Item)
# ---------------------------------------------------------
class OrderItemSerializer(serializers.ModelSerializer):
    # نعرض اسم الطبق بدلاً من رقمه فقط، لكي يفهم الفرونت إند ماذا يعرض
    dish_name = serializers.ReadOnlyField(source='dish.title')
    
    # خيار إضافي: حساب السعر الاجمالي لهذا السطر (الكمية × السعر)
    row_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'dish', 'dish_name', 'quantity', 'unit_price', 'customizations', 'row_total']

    def get_row_total(self, obj):
        # دالة بسيطة لضرب السعر في الكمية
        return obj.quantity * obj.unit_price


# ---------------------------------------------------------
# 2. محول الطلب الرئيسي (Order)
# ---------------------------------------------------------
class OrderSerializer(serializers.ModelSerializer):
    # أهم نقطة: عرض قائمة الوجبات داخل الطلب مباشرة
    items = OrderItemSerializer(many=True, read_only=True)
    
    # تحويل أرقام العلاقات (IDs) إلى أسماء مقروءة للعرض
    user_name = serializers.ReadOnlyField(source='user.username')
    chef_name = serializers.ReadOnlyField(source='chef.user.username')
    agent_name = serializers.ReadOnlyField(source='agent.user.username') # قد يكون null إذا لم يتم تعيين مندوب بعد

    class Meta:
        model = Order
        fields = [
            'id', 
            'user', 'user_name',        # من طلب؟
            'chef', 'chef_name',        # من يطبخ؟
            'agent', 'agent_name',      # من يوصل؟
            'order_status',             # حالة الطلب
            'total_amount', 
            'delivery_fee', 
            'delivery_address', 
            'created_at', 
            'updated_at',
            'items'                     # <--- هنا تظهر قائمة الطعام المطلوبة
        ]