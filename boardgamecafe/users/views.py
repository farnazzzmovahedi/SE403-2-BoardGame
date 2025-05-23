from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.generics import get_object_or_404
from .serializers import UserSerializer, EmployeeSerializer, ChangePasswordSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import UserSerializer, EmployeeSerializer, PasswordResetRequestSerializer, PasswordResetConfirmSerializer
from rest_framework import status, viewsets
from .serializers import EmployeeWriteSerializer
from .permissions import IsCafeOwner
from .models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings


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

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=ChangePasswordSerializer,
        responses={
            200: openapi.Response(
                description="رمز عبور شما ویرایش شد."
            ),
            400: openapi.Response(description="داده‌های ارسال‌شده نامعتبر هستند.")
        },
        operation_summary="Change user password",
        operation_description="Allow authenticated users to change their password by providing old password, new password, and confirmation."
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({"detail": "رمز عبور شما ویرایش شد."}, status=status.HTTP_200_OK)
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

class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        request_body=PasswordResetRequestSerializer,
        responses={
            200: "Password reset email sent successfully",
            400: "Invalid email address",
            404: "User not found"
        }
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"detail": "User with this email does not exist."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Generate token
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.user_id))

        # Create reset link
        reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"

        # Send email
        subject = "Password Reset Request"
        message = f"Please use the following link to reset your password: {reset_link}"
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        return Response(
            {"detail": "Password reset email has been sent."},
            status=status.HTTP_200_OK
        )

class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        request_body=PasswordResetConfirmSerializer,
        responses={
            200: "Password has been reset successfully",
            400: "Invalid data or token",
            404: "User not found"
        }
    )
    def post(self, request, uidb64, token):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(user_id=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {"detail": "Invalid user."},
                status=status.HTTP_404_NOT_FOUND
            )

        if not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Set new password
        user.set_password(serializer.validated_data['password'])
        user.save()

        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK
        )
