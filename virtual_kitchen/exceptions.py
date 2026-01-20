# virtual_kitchen/exceptions.py

from rest_framework.views import exception_handler
from rest_framework.response import Response

def custom_exception_handler(exc, context):
    # أولاً، دع DRF يعالج الخطأ بالطريقة العادية
    response = exception_handler(exc, context)

    # إذا كان هناك استجابة (أي أن الخطأ معروف لدى DRF مثل 404, 400, 401)
    if response is not None:
        
        # ننشئ هيكلاً موحداً للرد
        custom_data = {
            "status": "error",
            "status_code": response.status_code,
            "message": "Something went wrong", # رسالة افتراضية
            "errors": {}
        }

        # 1. إذا كان الخطأ عبارة عن رسالة نصية بسيطة (مثل PermissionDenied)
        if "detail" in response.data:
            custom_data["message"] = response.data["detail"]
            custom_data["errors"] = None

        # 2. إذا كان الخطأ قائمة (مثل أخطاء التحقق Validation)
        else:
            custom_data["message"] = "Validation Error"
            custom_data["errors"] = response.data

        # نستبدل البيانات الأصلية بالبيانات المنظمة
        response.data = custom_data

    return response
