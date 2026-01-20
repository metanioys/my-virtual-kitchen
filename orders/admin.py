from django.contrib import admin
from .models import Order, OrderItem

# لعرض الأطباق داخل صفحة الطلب مباشرة
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0 # لا تعرض صفوف فارغة
    readonly_fields = ['unit_price'] # السعر للقراءة فقط لكي لا يتم التلاعب به

class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'chef', 'order_status', 'total_amount', 'created_at']
    list_filter = ['order_status', 'created_at']
    search_fields = ['user__username', 'chef__user__username', 'id']
    inlines = [OrderItemInline] # <--- هذا السطر السحري

admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
