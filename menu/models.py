# menu/models.py
from django.db import models
from users.models import Chef
from virtual_kitchen import settings

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)

    def __str__(self):
        return self.name

class Dish(models.Model):
    chef = models.ForeignKey('users.Chef', on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='dishes')
    
    # الحقول الأساسية
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2) # 99999999.99
    preparation_time = models.IntegerField(help_text="Time in minutes") # وقت التحضير بالدقائق
    serving_size = models.CharField(max_length=100, help_text="e.g., 2 persons, 300g")
    is_available = models.BooleanField(default=True)
    avg_rating = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.title} ({self.chef.user.username})"

class Ingredient(models.Model):
# يجب أن يكون الـ related_name هو ingredients (بالجمع)
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='ingredients')
    name = models.CharField(max_length=100)
    is_optional = models.BooleanField(default=False)
class DishImage(models.Model):
# يجب أن يكون الـ related_name هو images (بالجمع)
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='images')
    image_url = models.ImageField(upload_to='dishes/')
# 5. العروض (Offer)


class Offer(models.Model):
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='offers')
    discount_percent = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
class DishRating(models.Model):
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)]) # 1 to 5
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True) # مفيد لمعرفة وقت التقييم

# 7. المفضلة (FavoriteDish)
class FavoriteDish(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'dish') # منع تكرار نفس الطبق في المفضلة لنفس المستخدم