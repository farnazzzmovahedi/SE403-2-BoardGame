# reservations/view.py
from django.utils import timezone
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from rest_framework.viewsets import GenericViewSet
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils.timezone import now

from cafe.models import Table, TableStatus
from .models import Reservation, Session, SessionCustomer, SessionGame, ReservationStatus
from .serializers import ReservationSerializer, SessionUpdateSerializer, SessionListSerializer, SessionCreateSerializer, \
    SessionDetailSerializer, TableSessionSerializer
from .swagger_schemas import reservation_create_schema, reservation_update_schema


class SessionViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                "table_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="ID of the table"),
                "reservation_id": openapi.Schema(type=openapi.TYPE_INTEGER, description="ID of the reservation", nullable=True),
                "start_date": openapi.Schema(type=openapi.TYPE_STRING, format="date", description="Start date (YYYY-MM-DD)"),
                "start_time": openapi.Schema(type=openapi.TYPE_STRING, format="time", description="Start time (HH:MM:SS)"),
                "customer_count": openapi.Schema(type=openapi.TYPE_INTEGER, description="Number of customers to create"),
                "games": openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_INTEGER, description="List of cafe_game IDs")
                )
            }
        ),
        responses={
            201: openapi.Response(
                description="Session created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "table_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "customers": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "customer_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    "name": openapi.Schema(type=openapi.TYPE_STRING),
                                    "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                                    "leave_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", nullable=True)
                                }
                            )
                        ),
                        "games": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "session_game_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    "game_name": openapi.Schema(type=openapi.TYPE_STRING)
                                }
                            )
                        )
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "میز یافت نشد یا کاربر به هیچ کافه‌ای مربوط نیست."
        }
    )
    def create(self, request):
        """Creating a new session with separate date and time, and customer count"""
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
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'end_date': openapi.Schema(type=openapi.TYPE_STRING, format='date', description='End date (YYYY-MM-DD)', nullable=True),
                'end_time': openapi.Schema(type=openapi.TYPE_STRING, format='time', description='End time (HH:MM:SS)', nullable=True),
                'customers': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'customer_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'name': openapi.Schema(type=openapi.TYPE_STRING, nullable=True),
                            'join_time': openapi.Schema(type=openapi.TYPE_STRING, format='date-time'),
                            'leave_time': openapi.Schema(type=openapi.TYPE_STRING, format='date-time', nullable=True)
                        }
                    )
                ),
                'games': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_INTEGER, description="List of cafe_game IDs to assign/unassign")
                )
            }
        ),
        responses={
            200: openapi.Response(
                description="Session updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                        "session_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                        "end_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", nullable=True),
                        "updated_customers": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "customer_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    "name": openapi.Schema(type=openapi.TYPE_STRING),
                                    "join_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                                    "leave_time": openapi.Schema(type=openapi.TYPE_STRING, format="date-time", nullable=True)
                                }
                            )
                        ),
                        "assigned_games": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "session_game_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    "game_name": openapi.Schema(type=openapi.TYPE_STRING)
                                }
                            )
                        ),
                        "unassigned_games": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "session_game_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    "game_name": openapi.Schema(type=openapi.TYPE_STRING)
                                }
                            )
                        )
                    }
                )
            ),
            400: "داده‌های ارسال‌شده نامعتبر هستند.",
            401: "احراز هویت نامعتبر است.",
            404: "نشست یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    def update(self, request, pk=None):
        """Update session, customers, and games with separate end_date and end_time"""
        serializer = SessionUpdateSerializer(
            data=request.data,
            context={'request': request, 'session_id': pk}
        )
        if serializer.is_valid():
            response_data = serializer.save()
            return Response(response_data, status=status.HTTP_200_OK)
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
                            'start_date': openapi.Schema(type=openapi.TYPE_STRING, format="date"),
                            'start_time': openapi.Schema(type=openapi.TYPE_STRING, format="time"),
                            'end_date': openapi.Schema(type=openapi.TYPE_STRING, format="date", nullable=True),
                            'end_time': openapi.Schema(type=openapi.TYPE_STRING, format="time", nullable=True),
                            'customers_num': openapi.Schema(type=openapi.TYPE_INTEGER),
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
        """List all sessions for the user's cafe with active customer count"""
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

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="Session details with customers",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'session_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'table_number': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'cafe_name': openapi.Schema(type=openapi.TYPE_STRING),
                        'start_date': openapi.Schema(type=openapi.TYPE_STRING, format="date"),
                        'start_time': openapi.Schema(type=openapi.TYPE_STRING, format="time"),
                        'end_date': openapi.Schema(type=openapi.TYPE_STRING, format="date", nullable=True),
                        'end_time': openapi.Schema(type=openapi.TYPE_STRING, format="time", nullable=True),
                        'customers': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    'customer_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                                    'name': openapi.Schema(type=openapi.TYPE_STRING),
                                    'join_time': openapi.Schema(type=openapi.TYPE_STRING, format="date-time"),
                                    'leave_time': openapi.Schema(type=openapi.TYPE_STRING, format="date-time", nullable=True)
                                }
                            )
                        ),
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
            ),
            401: "احراز هویت نامعتبر است.",
            404: "نشست یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    def retrieve(self, request, pk=None):
        """Retrieve details of a specific session with its customers"""
        user = request.user
        cafe = user.cafe
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            session = Session.objects.get(session_id=pk, table__cafe=cafe)
        except Session.DoesNotExist:
            return Response(
                {"error": "Session not found or doesn't belong to your cafe"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = SessionDetailSerializer(session)
        return Response(serializer.data)

    @swagger_auto_schema(
        responses={
            200: openapi.Response(
                description="List of sessions for the specified table",
                schema=openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'customers_num': openapi.Schema(type=openapi.TYPE_INTEGER, description="Number of active customers"),
                            'games': openapi.Schema(
                                type=openapi.TYPE_ARRAY,
                                items=openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        'cafe_game_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                                        'name': openapi.Schema(type=openapi.TYPE_STRING)
                                    }
                                ),
                                description="List of games in the session"
                            ),
                            'start_time': openapi.Schema(type=openapi.TYPE_STRING, format="time", description="Start time (HH:MM)")
                        }
                    )
                )
            ),
            400: "کاربر به کافه‌ای مرتبط نیست.",
            401: "احراز هویت نامعتبر است.",
            404: "میز یافت نشد یا به کافه کاربر مربوط نیست."
        }
    )
    def list_sessions_by_table(self, request, id=None):
        """List all sessions for a specific table in the user's cafe with active customers, games, and start time"""
        user = request.user
        cafe = user.cafe
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            table = Table.objects.get(table_id=id, cafe=cafe)
        except Table.DoesNotExist:
            return Response(
                {"error": f"Table with ID {id} not found in your cafe"},
                status=status.HTTP_404_NOT_FOUND
            )

        sessions = Session.objects.filter(table=table, end_time=None)
        serializer = TableSessionSerializer(sessions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        responses={
            204: openapi.Response(
                description="Session successfully deleted",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "message": openapi.Schema(type=openapi.TYPE_STRING, description="Confirmation message")
                    }
                )
            ),
            400: openapi.Response(
                description="User is not associated with any cafe",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "error": openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            401: openapi.Response(
                description="Unauthorized",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "detail": openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            404: openapi.Response(
                description="Session not found or doesn't belong to your cafe",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "error": openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            )
        }
    )
    def destroy(self, request, pk=None):
        """Delete a specific session, its customers, and associated games"""
        user = request.user
        cafe = user.cafe
        if not cafe:
            return Response(
                {"error": "User is not associated with any cafe"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            session = Session.objects.get(session_id=pk, table__cafe=cafe)
        except Session.DoesNotExist:
            return Response(
                {"error": "Session not found or doesn't belong to your cafe"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Delete associated SessionCustomer records
        SessionCustomer.objects.filter(session=session).delete()

        # Delete associated SessionGame records and update CafeGame in_use
        session_games = SessionGame.objects.filter(session=session)
        for session_game in session_games:
            cafe_game = session_game.cafe_game
            cafe_game.in_use -= 1
            cafe_game.save()
        session_games.delete()

        # Update table status
        table = session.table
        current_time = timezone.now()
        active_reservations = Reservation.objects.filter(
            table=table,
            start_time__lte=current_time,
            status__name="رزرو شده"
        ).exclude(reservation_id=session.reservation_id if session.reservation else None)
        table.status = TableStatus.objects.get(
            name="رزرو شده" if active_reservations.exists() else "در دسترس"
        )
        table.save()

        # Update reservation status if exists
        if session.reservation:
            reservation = session.reservation
            if session.end_time is None:
                reservation.status = ReservationStatus.objects.get(name="رزرو شده")
            else:
                reservation.status = ReservationStatus.objects.get(name="تکمیل شده")
            reservation.save()

        # Delete the session
        session.delete()

        return Response(
            {"message": "Session successfully deleted."},
            status=status.HTTP_204_NO_CONTENT
        )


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

        serializer = ReservationSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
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
            reservation = Reservation.objects.get(pk=pk, table__cafe=user.cafe)
        except Reservation.DoesNotExist:
            return Response({"error": "Reservation not found or doesn't belong to your cafe"},
                            status=status.HTTP_404_NOT_FOUND)

        if reservation.status.name == "تکمیل شده":
            return Response({"error": "Reservation cannot be deleted because it is already completed."},
                            status=status.HTTP_400_BAD_REQUEST)

        reservation.delete()
        return Response({"message": "Reservation successfully deleted."}, status=status.HTTP_204_NO_CONTENT)