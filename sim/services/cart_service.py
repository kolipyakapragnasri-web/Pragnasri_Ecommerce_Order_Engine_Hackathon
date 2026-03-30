from sim.models import Cart, CartItem
from sim.services.product_service import get_product

def view_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart

def add_to_cart(user, product_id, quantity):
    cart = view_cart(user)
    product = get_product(product_id)
    
    if not product:
        raise ValueError("Product not found")

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, 
        product=product,
        defaults={'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save(update_fields=['quantity'])

    return cart_item

def clear_cart(user):
    cart = view_cart(user)
    cart.items.all().delete()
