from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.db import transaction

# استيراد المودلز والسيريالايزرز
from .models import Order, OrderItem
from .serializers import OrderSerializer
from menu.models import Dish
from users.models import ChefDeliveryAgent

# ---------------------------------------------------------
# 1. عملية الشراء (Checkout) - للعملاء
# ---------------------------------------------------------
class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        data = request.data
        
        # البيانات القادمة من الواجهة
        chef_id = data.get('chef_id')
        delivery_address = data.get('address')
        items = data.get('items') # [ {"dish_id": 1, "quantity": 2, "notes": "..."}, ... ]

        if not items:
            return Response({"error": "السلة فارغة"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                # أ. إنشاء الطلب الرئيسي
                new_order = Order.objects.create(
                    user=user,
                    chef_id=chef_id,
                    delivery_address=delivery_address,
                    total_amount=0, # سيتم حسابه بالأسفل
                    order_status='pending'
                )

                total_bill = 0

                # ب. إنشاء تفاصيل الطلب (Items)
                for item in items:
                    dish = Dish.objects.get(id=item['dish_id'])
                    
                    # منطق حساب السعر مع الخصم
                    active_offer = dish.offers.filter(is_active=True).first()
                    price_at_order = dish.price
                    
                    if active_offer:
                        price_at_order = dish.price * (1 - active_offer.discount_percent / 100)
                    
                    OrderItem.objects.create(
                        order=new_order,
                        dish=dish,
                        quantity=item['quantity'],
                        unit_price=price_at_order,
                        customizations=item.get('notes', "")
                    )

                    total_bill += (price_at_order * item['quantity'])

                # ج. تحديث الإجمالي النهائي
                new_order.total_amount = total_bill
                new_order.save()

            return Response({
                "message": "Order placed successfully",
                "order_id": new_order.id,
                "total_amount": total_bill
            }, status=status.HTTP_201_CREATED)

        except Dish.DoesNotExist:
            return Response({"error": "One of the dishes does not exist"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------------------------------------------------------
# 2. إدارة الطلبات للشيف (Assign Driver)
# ---------------------------------------------------------
class AssignDriverView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        # التحقق أن المستخدم شيف
        if request.user.role != 'chef':
            raise PermissionDenied("Only chefs can assign drivers.")

        try:
            # البحث عن الطلب والتأكد أنه يخص هذا الشيف
            order = Order.objects.get(id=order_id, chef__user=request.user)
        except Order.DoesNotExist:
            return Response({"error": "Order not found or not belongs to you"}, status=status.HTTP_404_NOT_FOUND)

        agent_id = request.data.get('agent_id') # ID الخاص بجدول DeliveryAgent
        
        # التحقق أن المندوب موجود ضمن فريق الشيف
        is_my_agent = ChefDeliveryAgent.objects.filter(
            chef=request.user.chef, 
            agent_id=agent_id, 
            status='active'
        ).exists()

        if not is_my_agent:
             return Response({"error": "This agent is not in your team."}, status=status.HTTP_400_BAD_REQUEST)

        # تحديث الطلب
        order.agent_id = agent_id
        order.order_status = 'ready_for_pickup' # تغيير الحالة تلقائياً
        order.save()

        return Response({"message": "Driver assigned successfully", "status": order.order_status}, status=status.HTTP_200_OK)


# ---------------------------------------------------------
# 3. إدارة الطلبات للمندوب (Update Status)
# ---------------------------------------------------------
class RiderOrderStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id):
        # التحقق أن المستخدم مندوب
        if request.user.role != 'delivery_agent':
            raise PermissionDenied("Only riders can update status.")

        try:
            # يجب أن يكون الطلب مسنداً لهذا المندوب
            order = Order.objects.get(id=order_id, agent__user=request.user)
        except Order.DoesNotExist:
            return Response({"error": "Order not found assigned to you"}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get('status') # out_for_delivery, delivered
        
        valid_statuses = ['out_for_delivery', 'delivered']
        if new_status not in valid_statuses:
            return Response({"error": "Invalid status update"}, status=status.HTTP_400_BAD_REQUEST)

        order.order_status = new_status
        order.save()

        return Response({"message": "Order status updated", "current_status": order.order_status}, status=status.HTTP_200_OK)


# ---------------------------------------------------------
# 4. قوائم العرض (List Views) - GET Requests
# ---------------------------------------------------------

# أ. عرض طلبات العميل
class CustomerOrderList(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

# ب. عرض طلبات الشيف
class ChefOrderList(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # نعيد الطلبات الخاصة بالشيف فقط
        if hasattr(self.request.user, 'chef'):
            return Order.objects.filter(chef=self.request.user.chef).order_by('-created_at')
        return Order.objects.none()

# ج. عرض طلبات المندوب
class AgentOrderList(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # نعيد الطلبات المسندة للمندوب فقط
        if hasattr(self.request.user, 'deliveryagent'):
            return Order.objects.filter(agent=self.request.user.deliveryagent).order_by('-created_at')
        return Order.objects.none()

