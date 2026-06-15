from rest_framework import generics, permissions
from .models import HeadhuntingRequest
from .serializers import HeadhuntingRequestSerializer


class HeadhuntingRequestCreateView(generics.CreateAPIView):
    queryset = HeadhuntingRequest.objects.all()
    serializer_class = HeadhuntingRequestSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(created_by=self.request.user)
        else:
            serializer.save()
