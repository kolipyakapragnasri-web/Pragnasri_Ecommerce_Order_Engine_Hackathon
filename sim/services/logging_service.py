from django.dispatch import receiver
from sim.models import Log
from sim.core.event_bus import ORDER_CREATED, PAYMENT_SUCCESS, PAYMENT_FAILED

@receiver(ORDER_CREATED)
def log_order_created(sender, **kwargs):
    Log.objects.create(
        event_type="ORDER_CREATED",
        message=f"Order {kwargs.get('order_id')} created for user: {sender}"
    )

@receiver(PAYMENT_SUCCESS)
def log_payment_success(sender, **kwargs):
    Log.objects.create(
        event_type="PAYMENT_SUCCESS",
        message=f"Payment succeeded for Order {kwargs.get('order_id')} (User: {sender})"
    )

@receiver(PAYMENT_FAILED)
def log_payment_failed(sender, **kwargs):
    Log.objects.create(
        event_type="PAYMENT_FAILED",
        message=f"Payment failed for Order {kwargs.get('order_id')} (User: {sender})"
    )
