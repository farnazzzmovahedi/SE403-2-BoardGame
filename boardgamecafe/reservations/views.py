from rest_framework.views import APIView
from .serializers import SessionCreateSerializer, EndSessionSerializer, EndCustomerSessionSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Reservation
from .serializers import ReservationSerializer


class CreateSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # پاس دادن request به سریالایزر از طریق context
        serializer = SessionCreateSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()

        return Response({
            "status": "Session created successfully",
            "session_id": session.session_id,
            "table_number": serializer.validated_data['table_number']
        }, status=status.HTTP_201_CREATED)


class EndSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = EndSessionSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session = serializer.save()

        return Response({
            "status": "Session ended successfully",
            "session_id": session.session_id,
            "end_time": session.end_time
        }, status=status.HTTP_200_OK)


class EndCustomerSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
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
        # Pass the request context to the serializer for user and other contextual data
        serializer = ReservationSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        # Return serializer errors if not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)