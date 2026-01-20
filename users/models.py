# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    USER_ROLES = (
        ('customer', 'Customer'),
        ('chef', 'Chef'),
        ('delivery_agent', 'Delivery Agent'),
        ('admin_user', 'Admin User'),
    )
    
    # 
    # 
   
    # --- التعديل الجديد: إضافة الاسم الأول والأخير بشكل صريح ---
    email = models.EmailField(unique=True, blank=False, null=False)
    first_name = models.CharField(max_length=150, blank=False, null=False) # جعلناه إجبارياً
    last_name = models.CharField(max_length=150, blank=False, null=False)  # جعلناه إجبارياً
    # ---------------------------------------------------------

    role = models.CharField(max_length=20, choices=USER_ROLES, default='customer')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    location = models.CharField(max_length=255)

    # لحل مشكلة التعارض في التسميات مع دجانغو الافتراضي (اختياري ولكنه يمنع الأخطاء)
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name="custom_user_set",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="custom_user_set",
        related_query_name="user",
    )
class Chef(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True) # User_id PK/FK
    speciality = models.CharField(max_length=100, default='General')
    working_hours = models.CharField(max_length=100)
    short_bio = models.TextField(null=True, blank=True)
    avg_rating = models.FloatField(default=0.0)

    def __str__(self):
        return f"Chef: {self.user.username}"

class DeliveryAgent(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        return f"Agent: {self.user.username}"

# جدول لربط الطاهي بمندوبيه الخاصين (Team)
class ChefDeliveryAgent(models.Model):
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE, related_name='delivery_team')
    agent = models.OneToOneField(DeliveryAgent, on_delete=models.CASCADE, related_name='chef_assignment')
    status = models.CharField(max_length=20, default='active')

    class Meta:
        unique_together = ('chef', 'agent')
        # ... (الكود السابق في الملف كما هو) ...

# 4. تقييم الشيف (ChefRating)
# يظهر في وسط الرسمة تحت جدول Chef
class ChefRating(models.Model):
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE, related_name='chef_ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)]) # من 1 إلى 5
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rating for {self.chef.user.username} by {self.user.username}"


# 5. مركبة المندوب (AgentVehicle)
# يظهر في يمين الرسمة تحت جدول DeliveryAgent
class AgentVehicle(models.Model):
    agent = models.OneToOneField(DeliveryAgent, on_delete=models.CASCADE, related_name='vehicle')
    vehicle_type = models.CharField(max_length=50, help_text="e.g., Bike, Car, Scooter")
    license_plate = models.CharField(max_length=20)
    
    def __str__(self):
        return f"{self.vehicle_type} - {self.license_plate}"


# 6. علاقة الشيف بالمندوبين (ChefAgents)
# يظهر في الرسمة كجدول وسيط بين Chef و DeliveryAgent
class ChefAgent(models.Model):
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE, related_name='hired_agents')
    agent = models.ForeignKey(DeliveryAgent, on_delete=models.CASCADE, related_name='working_for_chefs')
    assigned_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('chef', 'agent') # لمنع تكرار نفس العلاقة

    def __str__(self):
        return f"{self.chef.user.username} works with {self.agent.user.username}"
from django.utils import timezone
import datetime


# موديل لتخزين كود استعادة كلمة المرور
class PasswordResetCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        # الكود صالح لمدة 10 دقائق فقط
        return self.created_at >= timezone.now() - datetime.timedelta(minutes=10)

    def __str__(self):
        return f"{self.user.email} - {self.code}"