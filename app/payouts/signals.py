from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from payouts.models import Payout
from payouts.tasks import create_payout


@receiver(post_save, sender=Payout)
def trigger_payout_processing(
    sender: Payout, instance: Payout, created: bool, **kwargs
):
    if created:

        def _trigger_task():
            create_payout.delay(payout_id=instance.id)

        if transaction.get_connection().in_atomic_block:
            transaction.on_commit(_trigger_task)
        else:
            _trigger_task()
