from django.utils import timezone
from sim.models import Order
from datetime import timedelta

def is_fraudulent_order(user):
    """
    Block if more than 3 orders per minute
    """
    one_minute_ago = timezone.now() - timedelta(minutes=1)
    orders_recent = Order.objects.filter(user=user, created_at__gte=one_minute_ago).count()
    return orders_recent >= 3
