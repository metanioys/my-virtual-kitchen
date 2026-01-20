from django.urls import path
# 1. تجميع كل الاستيرادات في مكان واحد لتجنب الأخطاء
from .views import (
    # Authentication
    LoginView, 
    CustomerRegisterView, 
    ChefRegisterView, 
    RiderRegisterView,
    
    # Password Reset
    ForgotPasswordView, 
    VerifyOTPView, 
    ResetPasswordView,
    
    # Admin Dashboard
    AdminDashboardStatsView,
    AdminManageChefsView,
    AdminManageCustomersView,
    AdminManageRidersView,
    AdminDeleteUserView,
    AdminProfileView
)

urlpatterns = [
    # --- 1. المصادقة (Authentication) ---
    path('login/', LoginView.as_view(), name='login'),
    path('register/customer/', CustomerRegisterView.as_view(), name='register_customer'),
    path('register/chef/', ChefRegisterView.as_view(), name='register_chef'),
    path('register/rider/', RiderRegisterView.as_view(), name='register_rider'),

    # --- 2. استعادة كلمة المرور (Password Reset) ---
    path('password/forgot/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('password/verify-code/', VerifyOTPView.as_view(), name='verify_code'),
    path('password/reset/', ResetPasswordView.as_view(), name='reset_password'),

    # --- 3. لوحة تحكم الأدمن (Admin Dashboard) ---
    path('admin/dashboard-stats/', AdminDashboardStatsView.as_view(), name='admin_stats'),
    path('admin/manage/chefs/', AdminManageChefsView.as_view(), name='admin_chefs_list'),
    path('admin/manage/customers/', AdminManageCustomersView.as_view(), name='admin_customers_list'),
    path('admin/manage/riders/', AdminManageRidersView.as_view(), name='admin_riders_list'),
    
    # حذف مستخدم
    path('admin/delete-user/<int:user_id>/', AdminDeleteUserView.as_view(), name='admin_delete_user'),
    
    # بروفايل الأدمن
    path('admin/profile/', AdminProfileView.as_view(), name='admin_profile'),
]

