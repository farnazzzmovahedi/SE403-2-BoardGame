# reservations/view.py
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.viewsets import GenericViewSet

from .models import Reservation, Session
from .serializers import ReservationSerializer, AddCustomerToSessionSerializer, UpdateSessionCustomerSerializer, SessionListSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from .serializers import SessionCreateSerializer, EndSessionSerializer,UpdateSessionCustomerSerializer, AssignGameToSessionSerializer, UnassignGameFromSessionSerializer
from .swagger_schemas import (
    reservation_create_schema,
    reservation_update_schema,
    session_create_schema,
    add_customer_to_session_schema,
    assign_game_to_session_schema,
    end_session_schema,
    update_customer_schema
)


class SessionViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=session_create_schema,
        responses={
            201: openapi.Response(
                description="Session created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "table_id": openapi.Schema(type=openapi.TYPE_INTEGER)
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "میز یافت نشد یا کاربر به هیچ کافه‌ای مربوط نیست."
        }
    )
    def create(self, request):
        """creating a new session"""
        serializer = SessionCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()
        created_customers = getattr(serializer, '_created_customers', [])
        created_games = getattr(serializer, '_created_games', [])

        return Response({
            "status": "Session created successfully",
            "session_id": session.session_id,
            "table_id": session.table.table_id,
            "customers": [
                {
                    "customer_id": customer.customer_id,
                    "name": customer.name,
                    "join_time": customer.join_time,
                    "leave_time": customer.leave_time
                }
                for customer in created_customers
            ],
            "games": [
                {
                    "session_game_id": game.session_game_id,
                    "game_name": game.cafe_game.game.name
                }
                for game in created_games
            ]
        }, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        request_body=end_session_schema,
        responses={
            200: openapi.Response(
                description="Session ended successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "end_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time")
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "نشست یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    def update(self, request, pk=None):
        """ending a session"""
        serializer = EndSessionSerializer(
            data=request.data,
            context={'request': request, 'session_id': pk}
        )
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()

        return Response({
            "status": "Session ended successfully",
            "session_id": session.session_id,
            "end_time": session.end_time
        }, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=update_customer_schema,
        responses={
            200: openapi.Response(
                description="Customer updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "customer_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "name": openapi.Schema(type=openapi.TYPE_STRING),
                        "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                        "leave_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time")
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "مشتری یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    @action(detail=True, methods=['put'], url_path='customer/(?P<customer_id>[^/.]+)')
    def update_customer(self, request, id=None, customer_id=None):
        """Update customer details or end their session"""
        serializer = UpdateSessionCustomerSerializer(
            data=request.data,
            context={'request': request, 'session_id': id, 'id': customer_id}
        )
        if serializer.is_valid():
            customer = serializer.save()
            return Response({
                "customer_id": customer.customer_id,
                "session_id": customer.session.session_id,
                "name": customer.name,
                "join_time": customer.join_time,
                "leave_time": customer.leave_time
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=add_customer_to_session_schema,
        responses={
            201: openapi.Response(
                description="Customer added to session successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "customer_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "name": openapi.Schema(type=openapi.TYPE_STRING),
                        "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time")
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "نشست یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    @action(detail=True, methods=['post'], url_path='customer')
    def add_customer(self, request, pk=None):
        """add a new customer to the session"""
        serializer = AddCustomerToSessionSerializer(
            data=request.data,
            context={'request': request, 'session_id': pk}
        )
        if serializer.is_valid():
            customer = serializer.save()
            return Response({
                "customer_id": customer.customer_id,
                "session_id": customer.session.session_id,
                "name": customer.name,
                "join_time": customer.join_time
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=assign_game_to_session_schema,
        responses={
            201: openapi.Response(
                description="Game assigned to session successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_game_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "game_name": openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "نشست یا بازی یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    @action(detail=True, methods=['post'], url_path='game')
    def assign_game(self, request, id=None):
        """assign a game to the session"""
        serializer = AssignGameToSessionSerializer(
            data=request.data,
            context={'request': request, 'session_id': id}
        )
        if serializer.is_valid():
            session_game = serializer.save()
            return Response({
                "status": "Game assigned successfully",
                "session_game_id": session_game.session_game_id,
                "session_id": session_game.session.session_id,
                "game_name": session_game.cafe_game.game.name
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="Game unassigned successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "game_name": openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "نشست یا بازی یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    @action(detail=True, methods=['delete'], url_path='game/(?P<session_game_id>[^/.]+)')
    def unassign_game(self, request, id=None, session_game_id=None):
        """Unassign a game from a session"""
        serializer = UnassignGameFromSessionSerializer(
            data={},  # No data needed since IDs come from URL
            context={'request': request, 'session_id': id, 'session_game_id': session_game_id}
        )
        if serializer.is_valid():
            session_game = serializer.save()
            return Response({
                "status": "Game unassigned successfully",
                "session_id": session_game.session.session_id,
                "game_name": session_game.cafe_game.game.name
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="List of sessions",
                schema=openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'session_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'table_number': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'cafe_name': openapi.Schema(type=openapi.TYPE_STRING),
                            'start_time': openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                            'end_time': openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                            'active_customers': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'games': openapi.Schema(
                                type=openapi.TYPE_ARRAY,
                                items=openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        'cafe_game_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                                        'name': openapi.Schema(type=openapi.TYPE_STRING)
                                    }
                                )
                            )
                        }
                    )
                )
            ),
            401: "احراز هویت نامعتبر است."
        }
    )
    def list(self, request):
        """List all sessions for the user's cafe"""
        user = request.user
        cafe = user.cafe
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"},
                status=status.HTTP_400_BAD_REQUEST
            )

        sessions = Session.objects.filter(table__cafe=cafe).order_by('-start_time')
        serializer = SessionListSerializer(sessions, many=True)
        return Response(serializer.data)


class ReservationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        user = request.user

        if not user.cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_400_BAD_REQUEST)

        reservations = Reservation.objects.filter(table__cafe=user.cafe).order_by('-created_at')

        if not reservations.exists():
            return Response({"error": "No reservations found for your cafe."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ReservationSerializer(reservations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        request_body=reservation_create_schema,
        responses={
            201: openapi.Response("رزرو با موفقیت ایجاد شد"),
            400: "داده‌های ارسال‌شده نامعتبر هستند."
        }
    )
    def create(self, request):
        user = request.user
        if not user.cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_400_BAD_REQUEST)

        # Pass the request context to the serializer for user and other contextual data
        serializer = ReservationSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        # Return serializer errors if not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        request_body=reservation_update_schema,
        responses={
            200: openapi.Response("رزرو با موفقیت ویرایش شد"),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            404: "رزرو موردنظر یافت نشد."
        }
    )
    def update(self, request, pk=None):
        user = request.user
        if not user.cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            reservation = Reservation.objects.get(pk=pk, table__cafe=user.cafe)
        except Reservation.DoesNotExist:
            return Response({"error": "رزرو مورد نظر یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ReservationSerializer(reservation, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def destroy(self, request, pk=None):
        user = request.user
        if not user.cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Get the reservation object, ensuring it belongs to the user's cafe
            reservation = Reservation.objects.get(pk=pk, table__cafe=user.cafe)
        except Reservation.DoesNotExist:
            return Response({"error": "Reservation not found or doesn't belong to your cafe"},
                            status=status.HTTP_404_NOT_FOUND)

        # Check if the reservation is already completed (تکمیل شده)
        if reservation.status.name == "تکمیل شده":
            return Response({"error": "Reservation cannot be deleted because it is already completed."},
                            status=status.HTTP_400_BAD_REQUEST)

        # If the reservation is still reserved (رزرو شده), delete it
        reservation.delete()

        return Response({"message": "Reservation successfully deleted."}, status=status.HTTP_204_NO_CONTENT)
