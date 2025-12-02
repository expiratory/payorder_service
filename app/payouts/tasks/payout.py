import time

from core.celery import app
from payouts.exceptions import PayoutProcessingError
from payouts.models import Payout


@app.task
def create_payout(payout_id: int) -> None:
    try:
        instance = Payout.objects.get(id=payout_id)
    except Payout.DoesNotExist:
        return

    instance.status = Payout.Status.PROCESSING
    instance.save(update_fields=["status"])

    try:
        # Предположим здесь какая-то логика обработки заявки,
        # где гипотетически может упасть PayoutProcessingError
        time.sleep(2)
    except PayoutProcessingError:
        instance.status = Payout.Status.FAILED
        instance.save(update_fields=["status"])
        return

    instance.status = Payout.Status.COMPLETED
    instance.save(update_fields=["status"])
