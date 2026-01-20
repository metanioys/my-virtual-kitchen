from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics, permissions, parsers
from django.db.models import Q
from .models import Category, Dish, Ingredient, DishImage, FavoriteDish
from .serializers import (
    CategorySerializer, 
    DishSerializer, 
    IngredientSerializer, 
    DishImageSerializer,
    FavoriteDishSerializer
)
from users.permissions import IsChef  # استيراد الصلاحيات التي كتبناها سابقاً

# ==========================================
# 1. Public Views (للعملاء والزوار)
# ==========================================

# عرض جميع التصنيفات (مثل: إفطار، غداء، حلويات)
class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

# عرض قائمة الطعام (مع البحث والفلترة)
class PublicDishListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        # جلب الأطباق المتاحة فقط
        queryset = Dish.objects.filter(is_available=True)

        # فلترة حسب التصنيف (Category)
        category_id = request.query_params.get('category_id')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # البحث بالاسم (Search)
        search_query = request.query_params.get('search')
        if search_query:
            queryset = queryset.filter(title__icontains=search_query)

        serializer = DishSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# عرض تفاصيل طبق معين
class DishDetailView(generics.RetrieveAPIView):
    queryset = Dish.objects.filter(is_available=True)
    serializer_class = DishSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'id'

# ==========================================
# 2. Chef Views (إدارة الأطباق للطهاة)
# ==========================================

# إنشاء طبق جديد + عرض أطباق الشيف الخاصة به فقط
class ChefDishListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsChef]

    def get(self, request):
        # الشيف يرى أطباقه فقط
        chef = request.user.chef
        dishes = Dish.objects.filter(chef=chef)
        serializer = DishSerializer(dishes, many=True)
        return Response(serializer.data)

    def post(self, request):
        # عند إنشاء الطبق، نربطه بالشيف الحالي تلقائياً
        serializer = DishSerializer(data=request.data)
        if serializer.is_valid():
            # حفظ الطبق مع ربطه ببروفايل الشيف
            serializer.save(chef=request.user.chef)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# تعديل وحذف الطبق (CRUD)
class ChefDishDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated, IsChef]
    serializer_class = DishSerializer
    
    def get_queryset(self):
        # التأكد أن الشيف يعدل أطباقه هو فقط وليس أطباق غيره
        return Dish.objects.filter(chef=self.request.user.chef)

# إضافة مكونات للطبق (Ingredients)
class AddIngredientView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsChef]

    def post(self, request, dish_id):
        try:
            dish = Dish.objects.get(id=dish_id, chef=request.user.chef)
        except Dish.DoesNotExist:
            return Response({"error": "Dish not found or not owned by you"}, status=status.HTTP_404_NOT_FOUND)

        serializer = IngredientSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(dish=dish)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# رفع صور للطبق (Upload Image)
class UploadDishImageView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsChef]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser] # لدعم رفع الملفات

    def post(self, request, dish_id):
        try:
            dish = Dish.objects.get(id=dish_id, chef=request.user.chef)
        except Dish.DoesNotExist:
            return Response({"error": "Dish not found or not owned by you"}, status=status.HTTP_404_NOT_FOUND)

        # ننشئ نسخة من البيانات ونضيف لها معرف الطبق
        data = request.data.copy()
        
        # ملاحظة: في الموديل اسم الحقل هو image_url وهو ImageField
        # يجب أن يرسل الفرونت إند الملف باسم 'image_url'
        
        serializer = DishImageSerializer(data=data)
        if serializer.is_valid():
            serializer.save(dish=dish)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ==========================================
# 3. Customer Favorites (المفضلة)
# ==========================================

class ToggleFavoriteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, dish_id):
        user = request.user
        try:
            dish = Dish.objects.get(id=dish_id)
        except Dish.DoesNotExist:
            return Response({"error": "Dish not found"}, status=status.HTTP_404_NOT_FOUND)

        # التحقق: إذا كان موجوداً نحذفه، وإذا لم يكن نضيفه
        favorite_item, created = FavoriteDish.objects.get_or_create(user=user, dish=dish)
        
        if not created:
            # إذا كان موجوداً مسبقاً، قم بحذفه (Remove)
            favorite_item.delete()
            return Response({"message": "Removed from favorites"}, status=status.HTTP_200_OK)
        
        return Response({"message": "Added to favorites"}, status=status.HTTP_201_CREATED)

class ListFavoritesView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = FavoriteDishSerializer

    def get_queryset(self):
        return FavoriteDish.objects.filter(user=self.request.user)