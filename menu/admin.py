from django.contrib import admin
from .models import Category, Dish, Ingredient, Offer

class DishAdmin(admin.ModelAdmin):
    list_display = ['title', 'chef', 'price', 'category', 'is_available']
    list_filter = ['category', 'is_available']
    search_fields = ['title', 'description']

admin.site.register(Category)
admin.site.register(Dish, DishAdmin)
admin.site.register(Ingredient)
admin.site.register(Offer)
