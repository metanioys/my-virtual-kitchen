from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Chef, DeliveryAgent, AgentVehicle, ChefDeliveryAgent # <--- تأكد من إضافة هذا

# 1. تخصيص عرض المستخدمين
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'email', 'role', 'phone_number', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone_number', 'location', 'profile_picture')}),
    )

# 2. تخصيص عرض الطهاة
class ChefAdmin(admin.ModelAdmin):
    list_display = ['user', 'speciality', 'avg_rating']

# 3. تخصيص عرض المندوبين
class AgentVehicleInline(admin.TabularInline):
    model = AgentVehicle

class DeliveryAgentAdmin(admin.ModelAdmin):
    list_display = ['user', 'status']
    inlines = [AgentVehicleInline]

# 4. تخصيص عرض ربط الشيف بالمندوب (هذا هو الجزء الذي كان ناقصاً)
class ChefDeliveryAgentAdmin(admin.ModelAdmin):
    list_display = ['chef', 'agent', 'status']
    list_filter = ['status']
    search_fields = ['chef__user__username', 'agent__user__username']

# التسجيل في اللوحة
admin.site.register(User, CustomUserAdmin)
admin.site.register(Chef, ChefAdmin)
admin.site.register(DeliveryAgent, DeliveryAgentAdmin)
admin.site.register(ChefDeliveryAgent, ChefDeliveryAgentAdmin) # <--- وتفعيله هنا
