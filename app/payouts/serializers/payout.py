from rest_framework import serializers

from payouts.models import Payout


class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = [
            "id",
            "amount",
            "currency",
            "recipient_details",
            "status",
            "description",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {
            "created_at": {"read_only": True},
            "updated_at": {"read_only": True},
        }


class PayoutCreateSerializer(PayoutSerializer):
    class Meta(PayoutSerializer.Meta):
        extra_kwargs = {
            "status": {"read_only": True},
        }
