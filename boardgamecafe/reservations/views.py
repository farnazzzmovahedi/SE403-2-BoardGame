# reservations/view.py
from .models import Reservation
from .serializers import ReservationSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from .serializers import SessionCreateSerializer, EndSessionSerializer, EndCustomerSessionSerializer


class SessionViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def create(self, request):
        """ایجاد یه سشن جدید"""
        serializer = SessionCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()

        return Response({
            "status": "Session created successfully",
            "session_id": session.session_id,
            "table_number": serializer.validated_data['table_number']
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['put'], url_path='end')
    def end_session(self, request):
        """پایان دادن به یه سشن"""
        serializer = EndSessionSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()

        return Response({
            "status": "Session ended successfully",
            "session_id": session.session_id,
            "end_time": session.end_time
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['put'], url_path='end-customer')
    def end_customer_session(self, request):
        """پایان دادن به سشن یه مشتری"""
        serializer = EndCustomerSessionSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        customer = serializer.save()

        return Response({
            "status": "Customer session ended successfully",
            "customer_id": customer.customer_id,
            "leave_time": customer.leave_time
        }, status=status.HTTP_200_OK)


class ReservationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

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


    def update(self, request, pk=None):
        user = request.user
        if not user.cafe:
            return Response({"error": "User is not associated with any cafe"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            reservation = Reservation.objects.get(pk=pk, table__cafe=user.cafe)
        except Reservation.DoesNotExist:
            return Response({"error": "Reservation not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ReservationSerializer(reservation, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)