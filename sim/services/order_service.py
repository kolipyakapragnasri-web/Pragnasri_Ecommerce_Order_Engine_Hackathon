from sim.core.transaction_manager import atomic_transaction
from sim.core.event_bus import emit_event, ORDER_CREATED, PAYMENT_SUCCESS, PAYMENT_FAILED
from sim.engines.fraud_engine import is_fraudulent_order
from sim.engines.discount_engine import apply_rules
from sim.services.cart_service import view_cart, clear_cart
from sim.services.inventory_service import reserve_stock
from sim.services.payment_service import simulate_payment
from sim.models import Order, OrderItem

class PaymentFailedError(Exception):
    pass

class InsufficientStockError(Exception):
    pass

class FraudError(Exception):
    pass

@atomic_transaction
def checkout_and_pay(user):
    cart = view_cart(user)
    items = list(cart.items.select_related('product').all())
    
    if not items:
        raise ValueError("Cart is empty")
        
    total_quantity = sum(item.quantity for item in items)
    subtotal = sum(item.product.price * item.quantity for item in items)
    
    for item in items:
        if not reserve_stock(item.product.id, item.quantity):
            raise InsufficientStockError(f"Insufficient stock for {item.product.name}")
            
    total_amount = apply_rules(subtotal, total_quantity)
    
    order = Order.objects.create(user=user, total_amount=total_amount, status='PENDING')
    
    for item in items:
        OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity, price_at_purchase=item.product.price)
        
    if not simulate_payment(total_amount, user.id):
        raise PaymentFailedError("Payment failed automatically rolling back.")
        
    order.status = 'PAID'
    order.save()
    clear_cart(user)
    return order

def process_checkout(user):
    if is_fraudulent_order(user):
        raise FraudError("Fraudulent activity detected! Order blocked.")
        
    try:
        order = checkout_and_pay(user)
        emit_event(ORDER_CREATED, sender=user.username, order_id=order.id)
        emit_event(PAYMENT_SUCCESS, sender=user.username, order_id=order.id)
        return order
    except PaymentFailedError as e:
        emit_event(PAYMENT_FAILED, sender=user.username, order_id="ROLLED_BACK_NO_ID")
        raise e
