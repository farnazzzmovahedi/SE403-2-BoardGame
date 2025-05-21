from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.generics import get_object_or_404
from .serializers import UserSerializer, EmployeeSerializer
from rest_framework import status, viewsets
from .serializers import EmployeeWriteSerializer
from .permissions import IsCafeOwner
from .models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user, context={'request': request})
        return Response(serializer.data)

    def put(self, request):
        user = request.user
        serializer = UserSerializer(
            user,
            data=request.data,
            partial=True,  # اجازه به‌روزرسانی جزئی
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmployeeManagementViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsCafeOwner]

    @swagger_auto_schema(
        request_body=EmployeeWriteSerializer,
        responses={
            201: openapi.Response(
                description="کارمند با موفقیت اضافه شد.",
                schema=EmployeeSerializer()
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            403: "شما مجاز به انجام این عملیات نیستید.",
        }
    )
    def create(self, request):
        serializer = EmployeeWriteSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            employee = serializer.save()
            output_serializer = EmployeeSerializer(employee)
            return Response(output_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="لیست کارمندان کافه با موفقیت دریافت شد.",
                schema=EmployeeSerializer(many=True)
            ),
            403: "شما مجاز به انجام این عملیات نیستید.",
        }
    )
    def list(self, request):
        # فقط کارمندانی که به کافه‌ی صاحب کافه مرتبط هستند
        users = User.objects.filter(cafe=request.user.cafe, role=User.Role.EMPLOYEE)
        serializer = EmployeeSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="حذف یک کارمند خاص از کافه توسط صاحب کافه.",
        responses={
            204: openapi.Response(
                description="کارمند با موفقیت حذف شد."
            ),
            403: "شما مجاز به انجام این عملیات نیستید.",
            404: "کارمند موردنظر پیدا نشد یا متعلق به کافه شما نیست.",
        }
    )
    def destroy(self, request, pk=None):
        # پیدا کردن کارمند با pk و اطمینان از اینکه متعلق به کافه‌ی صاحب کافه است
        employee = get_object_or_404(
            User,
            pk=pk,
            cafe=request.user.cafe,
            role=User.Role.EMPLOYEE
        )
        employee.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
