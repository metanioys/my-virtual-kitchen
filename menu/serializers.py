from rest_framework import serializers
from .models import (
    Category, Dish, Ingredient, DishImage, 
    Offer, DishRating, FavoriteDish
)

# ---------------------------------------------------------
# 1. السيريالايزرز الفرعية (Helpers)
# ---------------------------------------------------------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'image']

class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ['id', 'name', 'is_optional']

class DishImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = DishImage
        fields = ['id', 'image_url']

class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = ['id', 'discount_percent', 'is_active']

class DishRatingSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.username')
    class Meta:
        model = DishRating
        fields = ['id', 'user', 'user_name', 'rating', 'comment', 'created_at']

# ---------------------------------------------------------
# 2. السيريالايزر الرئيسي للطبق (The Master Dish)
# ---------------------------------------------------------
class DishSerializer(serializers.ModelSerializer):
    ingredients = IngredientSerializer(many=True, read_only=True)
    images = DishImageSerializer(many=True, read_only=True)
    offers = OfferSerializer(many=True, read_only=True)
    ratings = DishRatingSerializer(many=True, read_only=True)
    
    category_name = serializers.ReadOnlyField(source='category.name')
    chef_name = serializers.ReadOnlyField(source='chef.user.username')

    # --- التعديل الجذري هنا ---
    # تعريف الحقل صراحةً بأنه للقراءة فقط، ليتم تجاهله أثناء التحقق (Validation)
    chef = serializers.PrimaryKeyRelatedField(read_only=True)
    # --------------------------

    final_price = serializers.SerializerMethodField()
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = Dish
        fields = [
            'id', 
            'title', 'description', 'price', 'final_price',
            'preparation_time', 'serving_size', 'is_available', 'avg_rating',
            'chef', 'chef_name',
            'category', 'category_name',
            'images',
            'ingredients',
            'offers',
            'ratings',
            'is_favorite'
        ]

    def get_is_favorite(self, obj):
         request = self.context.get('request')
         if request and request.user.is_authenticated:
            return FavoriteDish.objects.filter(user=request.user, dish=obj).exists()
         return False
    
    def get_final_price(self, obj):
        active_offer = obj.offers.filter(is_active=True).first()
        if active_offer:
            discount = (obj.price * active_offer.discount_percent) / 100
            return round(obj.price - discount, 2)
        return obj.price

# ---------------------------------------------------------
# 3. المفضلة (Favorites)
# ---------------------------------------------------------
class FavoriteDishSerializer(serializers.ModelSerializer):
    dish_details = DishSerializer(source='dish', read_only=True)
    class Meta:
        model = FavoriteDish
        fields = ['id', 'user', 'dish', 'dish_details']
