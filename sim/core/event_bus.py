from django.dispatch import Signal
import logging

logger = logging.getLogger(__name__)

# Define Signals
ORDER_CREATED = Signal()
PAYMENT_SUCCESS = Signal()
PAYMENT_FAILED = Signal()

def emit_event(signal, sender, **kwargs):
    logger.info(f"Emitting event: sender={sender}")
    signal.send(sender=sender, **kwargs)
