from rest_framework import serializers
from .models import User, Chef, DeliveryAgent, AgentVehicle, ChefRating
from .models import User, Chef, DeliveryAgent, AgentVehicle, ChefRating, PasswordResetCode

# --- الأجزاء الفرعية (Sub-parts) ---

class AgentVehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentVehicle
        fields = ['vehicle_type', 'license_plate']

class ChefRatingSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.username') # لعرض اسم المقيّم
    class Meta:
        model = ChefRating
        fields = ['id', 'user', 'user_name', 'rating', 'comment', 'created_at']

# --- الشخصيات الرئيسية (Profiles) ---

class ChefSerializer(serializers.ModelSerializer):
    # نستدعي التقييمات الخاصة بالشيف
    # تأكد أن related_name في موديل ChefRating هو 'chef_ratings'
    ratings = ChefRatingSerializer(many=True, read_only=True, source='chef_ratings')
    
    class Meta:
        model = Chef
        fields = ['user_id', 'speciality', 'working_hours', 'short_bio', 'avg_rating', 'ratings']

class DeliveryAgentSerializer(serializers.ModelSerializer):
    # نظهر تفاصيل المركبة داخل بيانات المندوب مباشرة
    vehicle = AgentVehicleSerializer(read_only=True)
    
    class Meta:
        model = DeliveryAgent
        fields = ['user_id', 'status', 'vehicle']

# --- السيريالايزر المفقود (UserProfileSerializer) ---
# هذا هو الكلاس الذي كان يسبب خطأ ImportError، تم إضافته هنا
class UserProfileSerializer(serializers.ModelSerializer):
    # نعرض البروفايل الخاص (شيف أو مندوب) إذا وجد
    chef_profile = ChefSerializer(source='chef', read_only=True)
    agent_profile = DeliveryAgentSerializer(source='deliveryagent', read_only=True)

    class Meta:
        model = User
        # قمت بتصحيح أسماء الحقول لتطابق قاعدة البيانات (phone_number, profile_picture, role)
        fields = [
            'id', 'username', 'email', 'phone_number', 'location', 
            'profile_picture', 'role', 'chef_profile', 'agent_profile'
        ]
        read_only_fields = ['id', 'username', 'email', 'role']

# --- المستخدم الرئيسي للتسجيل والإدارة (UserSerializer) ---

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # تصحيح أسماء الحقول هنا أيضاً
        fields = ['id', 'username', 'email', 'phone_number', 'location', 'profile_picture', 'role', 'password']
        extra_kwargs = {'password': {'write_only': True}} # كلمة السر للكتابة فقط

    def create(self, validated_data):
        # دالة لإنشاء المستخدم وتشفير كلمة السر
        password = validated_data.pop('password', None)
        instance = self.Meta.model(**validated_data)
        if password is not None:
            instance.set_password(password)
        instance.save()
        return instance
        
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Chef, DeliveryAgent, AgentVehicle

# --- 1. Serializer مخصص لتسجيل الدخول (بالإيميل) ---
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            # نبحث عن المستخدم بواسطة الإيميل لأن دجانغو يعتمد الافتراضي username
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(username=user_obj.username, password=password)
                if not user:
                     raise serializers.ValidationError("Incorrect password.")
            except User.DoesNotExist:
                raise serializers.ValidationError("User with this email does not exist.")
            
            if not user.is_active:
                raise serializers.ValidationError("User account is disabled.")
            
            data['user'] = user
        else:
            raise serializers.ValidationError("Must include 'email' and 'password'.")

        return data

# --- 2. Base Serializer (يحتوي على الحقول المشتركة والتحقق من كلمة المرور) ---
class BaseRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password', 'confirm_password']

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data

# --- 3. Customer Registration Serializer ---
class CustomerRegistrationSerializer(BaseRegistrationSerializer):
    def create(self, validated_data):
        validated_data.pop('confirm_password') # نحذف حقل التأكيد قبل الحفظ
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone_number=validated_data.get('phone_number'),
            password=validated_data['password'],
            role='customer',
            # الحقول الإجبارية first_name و last_name سنضع قيم افتراضية مؤقتاً أو نطلبها من الـ UI
            first_name='Customer', 
            last_name='User'
        )
        return user

# --- 4. Chef Registration Serializer ---
class ChefRegistrationSerializer(BaseRegistrationSerializer):
    # حقول إضافية خاصة بالشيف تظهر في واجهة التسجيل
    speciality = serializers.CharField(max_length=100, required=False) # Dishes unique to it

    class Meta(BaseRegistrationSerializer.Meta):
        fields = BaseRegistrationSerializer.Meta.fields + ['speciality']

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        speciality = validated_data.pop('speciality', 'General')
        
        # 1. إنشاء المستخدم
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone_number=validated_data.get('phone_number'),
            password=validated_data['password'],
            role='chef',
            first_name='Chef',
            last_name='User'
        )
        
        # 2. إنشاء ملف الشيف
        # working_hours سنضع قيمة افتراضية حتى يقوم الشيف بتعديل بروفايله لاحقاً
        Chef.objects.create(user=user, speciality=speciality, working_hours="9 AM - 10 PM")
        
        return user

# --- 5. Rider Registration Serializer ---
class RiderRegistrationSerializer(BaseRegistrationSerializer):
    # حقول إضافية للمركبة
    vehicle_number = serializers.CharField(max_length=20) # Vehicle Number UI
    # ملاحظة: NIC Number موجود في الـ UI لكن غير موجود في الموديل الخاص بك، سأقوم بتجاهله الآن
    
    class Meta(BaseRegistrationSerializer.Meta):
        fields = BaseRegistrationSerializer.Meta.fields + ['vehicle_number']

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        vehicle_number = validated_data.pop('vehicle_number')

        # 1. إنشاء المستخدم
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            phone_number=validated_data.get('phone_number'),
            password=validated_data['password'],
            role='delivery_agent',
            first_name='Rider',
            last_name='User'
        )

        # 2. إنشاء ملف المندوب
        agent = DeliveryAgent.objects.create(user=user, status=True)

        # 3. إنشاء المركبة وربطها بالمندوب
        AgentVehicle.objects.create(
            agent=agent, 
            license_plate=vehicle_number, 
            vehicle_type="Bike" # قيمة افتراضية
        )

        return user
    
# ... (باقي الكود السابق) ...

# 1. Serializer لطلب الكود (إدخال الإيميل)
class ForgotPasswordRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value

# 2. Serializer للتحقق من الكود (إدخال الكود)
class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)

    def validate(self, data):
        email = data['email']
        code = data['code']
        try:
            user = User.objects.get(email=email)
            reset_code = PasswordResetCode.objects.filter(user=user, code=code).last()
            
            if not reset_code or not reset_code.is_valid():
                raise serializers.ValidationError("Invalid or expired code.")
        except User.DoesNotExist:
             raise serializers.ValidationError("User not found.")
        return data
# users/serializers.py

class SetNewPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    # حذفنا حقل code من هنا
    new_password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        # 1. التحقق من تطابق كلمات المرور
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        
        # 2. التحقق من وجود الإيميل (لتجنب الخطأ 500 الذي ظهر لك)
        email = data['email']
        if not User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "User with this email does not exist."})
        
        return data

# --- Admin Serializers ---

class AdminChefListSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    email = serializers.ReadOnlyField(source='user.email')
    phone = serializers.ReadOnlyField(source='user.phone_number')
    profile_picture = serializers.ImageField(source='user.profile_picture', read_only=True)
    
    # حقل محسوب للأرباح (سيتم تفعيله لاحقاً)
    earning_today = serializers.SerializerMethodField()

    class Meta:
        model = Chef
        fields = ['user_id', 'username', 'email', 'phone', 'profile_picture', 'avg_rating', 'earning_today']

    def get_earning_today(self, obj):
        return 0.0  # TODO: ربط هذا الحقل مع جدول الطلبات لاحقاً

class AdminCustomerListSerializer(serializers.ModelSerializer):
    # للعملاء نحتاج الاسم والصورة والمصروف اليومي
    username = serializers.CharField(source='username')
    email = serializers.EmailField()
    profile_picture = serializers.ImageField(read_only=True)
    spending_today = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'profile_picture', 'spending_today']

    def get_spending_today(self, obj):
        return 0.0 # TODO: ربط مع Orders

class AdminRiderListSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    status = serializers.BooleanField() # Available or Busy
    location = serializers.ReadOnlyField(source='user.location')
    earning_today = serializers.SerializerMethodField()

    class Meta:
        model = DeliveryAgent
        fields = ['user_id', 'username', 'status', 'location', 'earning_today']

    def get_earning_today(self, obj):
        return 0.0 # TODO: ربط مع Orders

class AdminProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'location', 'profile_picture']



from dj_rest_auth.serializers import UserDetailsSerializer

class CustomUserDetailsSerializer(UserDetailsSerializer):
    """
    هذا السيريالايزر مخصص لـ dj_rest_auth
    ليسمح بعرض وتعديل الصورة والهاتف عبر الرابط /api/auth/user/
    """
    profile_picture = serializers.ImageField(required=False)
    phone_number = serializers.CharField(required=False)
    
    class Meta(UserDetailsSerializer.Meta):
        model = User
        fields = (
            'pk', 
            'username', 
            'email', 
            'first_name', 
            'last_name', 
            'phone_number',    # <--- تمت الإضافة
            'profile_picture', # <--- تمت الإضافة
            'role',
            'location'
        )
        read_only_fields = ('email', 'role') # نمنع تعديل الإيميل والرتبة من هنا
