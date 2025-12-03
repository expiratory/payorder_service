from django.http import HttpRequest, HttpResponse
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from payouts.models import Payout
from payouts.serializers import PayoutCreateSerializer, PayoutSerializer


class PayoutViewSet(ModelViewSet):
    queryset = Payout.objects.all()
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self) -> serializers.Serializer:
        serializer_classes = {
            self.create.__name__: PayoutCreateSerializer,
        }
        return serializer_classes.get(self.action, PayoutSerializer)

    @extend_schema(
        request=PayoutCreateSerializer,
        responses={201: PayoutSerializer()},
    )
    def create(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            PayoutSerializer(serializer.instance).data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )
