from django.contrib import admin

from payouts.models import Payout


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "amount",
        "currency",
        "status",
    )
    list_filter = ("status", "currency")
