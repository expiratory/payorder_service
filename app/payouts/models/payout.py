from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models import TimeStampedModel


class Payout(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        PROCESSING = "processing", _("Processing")
        COMPLETED = "completed", _("Completed")
        FAILED = "failed", _("Failed")

    class Currency(models.TextChoices):
        USD = "USD", _("USD")
        EUR = "EUR", _("EUR")
        RUB = "RUB", _("RUB")

    amount = models.DecimalField(
        max_digits=19,
        decimal_places=4,
        verbose_name=_("Amount"),
        validators=[MinValueValidator(0)],
    )
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        verbose_name=_("Currency"),
    )  # ISO 4217
    recipient_details = models.JSONField(
        verbose_name=_("Recipient details"),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("Status"),
    )
    description = models.TextField(
        verbose_name=_("Description"),
        blank=True,
    )

    class Meta:
        verbose_name = _("Payout")
        verbose_name_plural = _("Payouts")
        ordering = ["-pk"]

    def __str__(self) -> str:
        return f"{self.id}: {self.amount} {self.currency}"
