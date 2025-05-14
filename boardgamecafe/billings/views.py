from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from cafe.permissions import IsCafeOwnerOrEmployee
from .models import Invoice, Session
from .serializers import InvoiceCreateSerializer
from django.shortcuts import get_object_or_404


class InvoiceCreateView(APIView):
    permission_classes = [IsAuthenticated, IsCafeOwnerOrEmployee]

    def post(self, request):
        serializer = InvoiceCreateSerializer(data=request.data)
        if serializer.is_valid():
            session_id = serializer.validated_data['session_id']
            session = get_object_or_404(Session, session_id=session_id)
            invoice = Invoice(
                session=session,
                discount_percent=serializer.validated_data.get('discount_percent', 0)
            )
            invoice.save()
            details = invoice.get_invoice_details()
            return Response({
                'invoice_id': invoice.invoice_id,
                'session_id': invoice.session.session_id,
                **details
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
