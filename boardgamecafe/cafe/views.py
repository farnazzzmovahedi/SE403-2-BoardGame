# cafe/views.py
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from reservations.models import Reservation, Session
from reservations.serializers import ReservationSerializer
from .models import Cafe, CafeGame, Table
from .permissions import IsCafeOwner
from .serializers import CafeGameSerializer, AddNewGameToCafeSerializer, CafeGameEditSerializer, TableSerializer, \
    CafeSerializer, TableSessionSerializer
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from games.serializers import GameSerializer
from .swagger_schemas import add_new_game_request_schema, update_game_schema, table_create_schema, \
    list_sessions_by_table_response
from django.utils.timezone import now


class CafeGameViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        cafe_games = CafeGame.objects.filter(cafe=cafe).select_related('game')
        if not cafe_games.exists():
            return Response({"error": "No games found for this cafe"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CafeGameSerializer(cafe_games, many=True, context={'include_ai_description': False})
        return Response(serializer.data)

    def retrieve(self, request, cafe_game_id=None):
        """
        Retrieve detailed information about a CafeGame for the authenticated user's cafe.
        """
        cafe = getattr(request.user, 'cafe', None)
        if not cafe:
            return Response(
                {"error": "کاربر به هیچ کافه‌ای مرتبط نیست"},
                status=status.HTTP_403_FORBIDDEN
            )

        cafe_game = get_object_or_404(CafeGame, cafe=cafe, cafe_game_id=cafe_game_id)
        serializer = CafeGameSerializer(cafe_game, context={'include_ai_description': True})
        return Response(serializer.data)

    @swagger_auto_schema(
        request_body=add_new_game_request_schema,
        responses={
            201: openapi.Response("بازی با موفقیت به کافه اضافه شد", CafeGameSerializer),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
        }
    )
    def create(self, request):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddNewGameToCafeSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        cafe_game = serializer.save()
        return Response(CafeGameSerializer(cafe_game).data, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        request_body=update_game_schema,
        responses={200: openapi.Response("بازی با موفقیت ویرایش شد"),
                   400: "داده‌های ارسال‌شده نامعتبر هستند."}
    )
    def update(self, request, pk=None):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        cafe_game = get_object_or_404(CafeGame, cafe=cafe, cafe_game_id=pk)

        serializer = CafeGameEditSerializer(cafe_game, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"status": "بازی با موفقیت ویرایش شد"})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        cafe_game = get_object_or_404(CafeGame, cafe=cafe, cafe_game_id=pk)
        cafe_game.delete()
        return Response({"status": "Game deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


class TableViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        tables = Table.objects.filter(cafe=cafe)
        serializer = TableSerializer(tables, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], url_path='reservations/upcoming')
    def upcoming_reservations(self, request, pk=None):
        user = request.user
        if not user.cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            table = Table.objects.get(pk=pk, cafe=user.cafe)
        except Table.DoesNotExist:
            return Response({"error": "میزی با این مشخصات یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        today = now().date()
        reservation = Reservation.objects.filter(
            table=table,
            start_time__date__gte=today,
            status__name__in=['رزرو شده']
        ).order_by('start_time').first()

        serializer = ReservationSerializer(reservation)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=table_create_schema,
        responses={
            201: openapi.Response("میز با موفقیت ایجاد شد", TableSerializer),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            404: "کافه‌ای با این شناسه پیدا نشد.",
        }
    )
    def create(self, request):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        serializer = TableSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(cafe=cafe)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def destroy(self, request, pk=None):
        cafe = request.user.cafe
        if not cafe:
            return Response({"error": "کافه‌ای برای این کاربر ثبت نشده است."}, status=status.HTTP_404_NOT_FOUND)

        try:
            table = Table.objects.get(pk=pk, cafe=cafe)
        except Table.DoesNotExist:
            return Response(
                {"detail": "میزی با این مشخصات در این کافه یافت نشد."},
                status=status.HTTP_404_NOT_FOUND
            )

        table.delete()
        return Response(
            {"detail": "میز با موفقیت حذف شد."},
            status=status.HTTP_204_NO_CONTENT
        )

    @swagger_auto_schema(
        method='get',
        responses={
            200: list_sessions_by_table_response,
            400: "کاربر به کافه‌ای مرتبط نیست.",
            401: "احراز هویت نامعتبر است.",
            404: "میز یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    @action(detail=True, methods=['get'], url_path='session')
    def list_sessions_by_table(self, request, pk=None):
        """
        List all active sessions for a specific table in the user's cafe.
        Each session includes:
        - number of customers
        - list of games
        - session start time
        """
        cafe = getattr(request.user, 'cafe', None)
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            table = Table.objects.get(table_id=pk, cafe=cafe)
        except Table.DoesNotExist:
            return Response(
                {"error": f"Table with ID {pk} not found in your cafe"},
                status=status.HTTP_404_NOT_FOUND
            )

        sessions = Session.objects.filter(
            table=table, end_time__isnull=True
        ).select_related('table__cafe').prefetch_related(
            'sessiongame_set__cafe_game__game'
        ).order_by('-start_time')

        serializer = TableSessionSerializer(sessions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CafeViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated, IsCafeOwner]

    @swagger_auto_schema(
        method='put',
        operation_description="Update the hourly rate of the authenticated user's cafe",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['hourly_rate'],
            properties={
                'hourly_rate': openapi.Schema(
                    type=openapi.TYPE_NUMBER,
                    description='New hourly rate for the cafe',
                    example=15000.0
                ),
            },
        ),
        responses={
            200: openapi.Response(description="Cafe updated successfully", schema=CafeSerializer),
            400: openapi.Response(
                description="Invalid input",
                examples={"application/json": {"error": "hourly_rate الزامی است"}}
            ),
            404: openapi.Response(
                description="Cafe not found",
                examples={"application/json": {"error": "کافه‌ای برای این کاربر یافت نشد"}}
            )
        }
    )
    @action(detail=False, methods=['put'], url_path='update-hourly-rate')
    def update_hourly_rate(self, request):
        cafe = getattr(request.user, 'cafe', None)
        if not cafe:
            return Response(
                {"error": "کافه‌ای برای این کاربر یافت نشد"},
                status=status.HTTP_404_NOT_FOUND
            )

        hourly_rate = request.data.get('hourly_rate')
        if hourly_rate is None:
            return Response(
                {"error": "hourly_rate الزامی است"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            cafe.hourly_rate = float(hourly_rate)
        except (ValueError, TypeError):
            return Response(
                {"error": "مقدار hourly_rate نامعتبر است"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cafe.save()
        return Response(CafeSerializer(cafe).data, status=status.HTTP_200_OK)
