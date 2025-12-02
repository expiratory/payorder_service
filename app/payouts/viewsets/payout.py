from django.http import HttpRequest, HttpResponse
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from payouts.models import Payout
from payouts.serializers import PayoutCreateSerializer, PayoutSerializer


@extend_schema_view(
    list=extend_schema(
        responses={200: PayoutSerializer(many=True)},
    ),
    retrieve=extend_schema(
        responses={200: PayoutSerializer()},
    ),
    create=extend_schema(
        request=PayoutCreateSerializer,
        responses={201: PayoutSerializer()},
    ),
    partial_update=extend_schema(
        responses={200: PayoutSerializer()},
    ),
    destroy=extend_schema(
        responses={204: None},
    ),
)
class PayoutViewSet(ModelViewSet):
    queryset = Payout.objects.all()
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self) -> serializers.Serializer:
        serializer_classes = {
            self.create.__name__: PayoutCreateSerializer,
        }
        return serializer_classes.get(self.action, PayoutSerializer)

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
