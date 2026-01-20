
from django.contrib import admin
from django.urls import path
from django.urls import include
from users.views import UserProfileView

urlpatterns = [
    path('admin/', admin.site.urls),
    # virtual_kitchen/urls.py
# ... (داخل القائمة urlpatterns أضف السطر التالي)

    path('api/menu/', include('menu.urls')),
      #  path('api/orders/', include('orders.urls')),
        # virtual_kitchen/urls.py
# ... (أضف السطر التالي)
    path('api/orders/', include('orders.urls')),
  # 1. روابط تسجيل الدخول والخروج وتغيير كلمة المرور (مكتبة dj_rest_auth)
      path('api/auth/user/', UserProfileView.as_view(), name='user_details'),
    path('api/auth/', include('dj_rest_auth.urls')),

    # 2. رابط التسجيل الجديد (Sign Up)
   # path('api/auth/registration/', include('dj_rest_auth.registration.urls')),

    # 3. إذا كان لديك ملف urls.py خاص داخل مجلد users (لملفات التعريف مثلاً)
     path('api/users/', include('users.urls')),

]
