from sim.models import Product

def acquire_product_lock(product_id):
    """
    Acquires a pessimistic write lock on a specific product to prevent race conditions.
    Must be called inside a transaction.atomic() block.
    """
    return Product.objects.select_for_update().get(id=product_id)
