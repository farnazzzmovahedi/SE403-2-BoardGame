from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import SessionCreateSerializer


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
