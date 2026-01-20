# users/permissions.py
from rest_framework import permissions

class IsChefOrReadOnly(permissions.BasePermission):
    """
    يسمح للجميع بالقراءة (GET)، ولكن يسمح فقط للطهاة بالتعديل والإضافة (POST, PUT, DELETE).
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS: # GET, HEAD, OPTIONS
            return True
        return request.user.is_authenticated and request.user.role == 'chef'

class IsChef(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'chef'

class IsCustomer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'customer'
    
# users/permissions.py (أضف هذا في نهاية الملف)

class IsDeliveryAgent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'delivery_agent'