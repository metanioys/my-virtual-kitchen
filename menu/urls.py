from django.urls import path
from .views import (
    CategoryListView,
    PublicDishListView,
    DishDetailView,
    ChefDishListCreateView,
    ChefDishDetailView,
    AddIngredientView,
    UploadDishImageView,
    ToggleFavoriteView,
    ListFavoritesView
)

urlpatterns = [
    # --- Public Endpoints (للعملاء) ---
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('dishes/', PublicDishListView.as_view(), name='public-dish-list'), # يدعم البحث ?search=pizza
    path('dishes/<int:id>/', DishDetailView.as_view(), name='dish-detail'),

    # --- Chef Endpoints (للشيف) ---
    path('chef/dishes/', ChefDishListCreateView.as_view(), name='chef-dish-list-create'),
    path('chef/dishes/<int:pk>/', ChefDishDetailView.as_view(), name='chef-dish-edit'), # تعديل/حذف
    
    # روابط لإضافة مكونات وصور للطبق
    path('chef/dishes/<int:dish_id>/add-ingredient/', AddIngredientView.as_view(), name='add-ingredient'),
    path('chef/dishes/<int:dish_id>/upload-image/', UploadDishImageView.as_view(), name='upload-image'),

    # --- Favorites Endpoints (المفضلة) ---
    path('favorites/', ListFavoritesView.as_view(), name='list-favorites'),
    path('favorites/toggle/<int:dish_id>/', ToggleFavoriteView.as_view(), name='toggle-favorite'),
]