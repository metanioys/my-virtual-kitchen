from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAdminUser
from .models import Chef, DeliveryAgent # تأكد من استيراد المودلز

from dj_rest_auth.views import UserDetailsView
from .serializers import CustomUserDetailsSerializer

from .serializers import (
    LoginSerializer,
    CustomerRegistrationSerializer, 
    ChefRegistrationSerializer, 
    RiderRegistrationSerializer
)

class UserProfileView(UserDetailsView):
    """
    هذا الـ View بديل عن الـ View الافتراضي للمكتبة.
    الهدف منه إجبار النظام على استخدام السيريالايزر الذي يدعم الصورة والهاتف.
    """
    serializer_class = CustomUserDetailsSerializer

# 1. Login API
class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'role': user.role,
                'email': user.email
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 2. Customer Registration API
class CustomerRegisterView(APIView):
    def post(self, request):
        serializer = CustomerRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Customer registered successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 3. Chef Registration API
class ChefRegisterView(APIView):
    def post(self, request):
        serializer = ChefRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Chef registered successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 4. Rider Registration API
class RiderRegisterView(APIView):
    def post(self, request):
        serializer = RiderRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Rider registered successfully!"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
import random
from django.core.mail import send_mail
from django.conf import settings
from .models import PasswordResetCode, User # تأكد من استيراد الموديل الجديد
from .serializers import (
    ForgotPasswordRequestSerializer,
    VerifyOTPSerializer,
    SetNewPasswordSerializer
)

# ... (باقي الكود السابق) ...

# 1. View لطلب الكود (Forgot Password)
"""
class ForgotPasswordView(APIView):
    def post(self, request):
        serializer = ForgotPasswordRequestSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            user = User.objects.get(email=email)
            
            # توليد كود عشوائي من 6 أرقام
            code = str(random.randint(100000, 999999))
            
            # حفظ الكود في قاعدة البيانات
            PasswordResetCode.objects.create(user=user, code=code)
            
            # إرسال الإيميل (طباعة في الكونسول للتجربة حالياً)
            # send_mail(
            #     'Password Reset Code',
            #     f'Your verification code is: {code}',
            #     settings.EMAIL_HOST_USER,
            #     [email],
            #     fail_silently=False,
            # )
            # ملاحظة: سأقوم بطباعة الكود في التيرمينال لتتمكن من نسخه أثناء الاختبار
            print(f"-------------> RESET CODE FOR {email}: {code}")

            return Response({"message": "Verification code sent to your email."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
"""
# users/views.py

class ForgotPasswordView(APIView):
    def post(self, request):
        # 1. التحقق من صحة الإيميل ووجوده في النظام
        # (السيريالايزر يقوم بهذه المهمة ويرجع خطأ إذا الإيميل غير موجود)
        serializer = ForgotPasswordRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            # 2. في السابق كنا نولد كود ونحفظه هنا... قمنا بحذف ذلك الآن.
            
            # 3. نرجع رسالة نجاح مباشرة
            return Response(
                {"message": "Email exists. Proceed to reset password."}, 
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# users/views.py

class VerifyOTPView(APIView):
    def post(self, request):
        # هنا ألغينا التحقق من السيريالايزر وقاعدة البيانات
        # نقرأ البيانات فقط للتأكد من وصولها (اختياري)
        code = request.data.get('code')
        
        # نرجع رسالة نجاح دائماً مهما كان الكود المرسل
        return Response(
            {"message": "Code verified successfully (Bypassed)."}, 
            status=status.HTTP_200_OK
        )

# 3. View لتعيين كلمة المرور الجديدة (Reset Password)
# users/views.py

class ResetPasswordView(APIView):
    def post(self, request):
        serializer = SetNewPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            new_password = serializer.validated_data['new_password']
            
            # جلب المستخدم وتغيير كلمة المرور مباشرة
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            
            # تنظيف أي أكواد قديمة إن وجدت (اختياري)
            if hasattr(user, 'passwordresetcode'):
                user.passwordresetcode_set.all().delete()
            
            return Response({"message": "Password has been reset successfully. Login now."}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AdminDashboardStatsView(APIView):
    permission_classes = [IsAdminUser] # فقط الأدمن يستطيع رؤية هذا

    def get(self, request):
        # تجميع الأرقام
        total_chefs = Chef.objects.count()
        total_customers = User.objects.filter(role='customer').count()
        active_customers = User.objects.filter(role='customer', is_active=True).count()
        
        # بيانات مؤقتة حتى ننشئ تطبيق Orders
        total_orders = 0 
        overall_earnings = 0
        
        # بيانات الرسم البياني (Graph Data) - بيانات وهمية للعرض حالياً
        graph_data = [
            {"month": "Jan", "value": 10},
            {"month": "Feb", "value": 25},
            {"month": "Mar", "value": 40},
            {"month": "Apr", "value": 55},
            {"month": "May", "value": 70},
            {"month": "Jun", "value": 100},
        ]

        data = {
            "number_of_chefs": total_chefs,
            "total_orders": total_orders,
            "active_customers": active_customers,
            "overall_earnings": overall_earnings,
            "graph_data": graph_data
        }
        return Response(data, status=status.HTTP_200_OK)

# 2. إدارة الطهاة (عرض القائمة)
class AdminManageChefsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        chefs = Chef.objects.all()
        # نستخدم السيريالايزر الجديد الذي أنشأناه
        from .serializers import AdminChefListSerializer 
        serializer = AdminChefListSerializer(chefs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# 3. إدارة العملاء (عرض القائمة)
class AdminManageCustomersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        customers = User.objects.filter(role='customer')
        from .serializers import AdminCustomerListSerializer
        serializer = AdminCustomerListSerializer(customers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# 4. إدارة المندوبين (عرض القائمة)
class AdminManageRidersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        agents = DeliveryAgent.objects.all()
        from .serializers import AdminRiderListSerializer
        serializer = AdminRiderListSerializer(agents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# 5. حذف مستخدم (زر X في التصميم)
class AdminDeleteUserView(APIView):
    permission_classes = [IsAdminUser]

    def delete(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            # لا تسمح للأدمن بحذف نفسه بالخطأ
            if user == request.user:
                return Response({"error": "You cannot delete your own account."}, status=status.HTTP_400_BAD_REQUEST)
            
            user.delete()
            return Response({"message": "User deleted successfully"}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

# 6. بروفايل الأدمن (عرض وتعديل)
class AdminProfileView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from .serializers import AdminProfileSerializer
        serializer = AdminProfileSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        from .serializers import AdminProfileSerializer
        serializer = AdminProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)