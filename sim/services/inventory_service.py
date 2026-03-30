from sim.core.lock_manager import acquire_product_lock

def reserve_stock(product_id, quantity):
    """
    Reserves stock for a given product using row-level locks.
    Must be called inside a transaction block.
    """
    product = acquire_product_lock(product_id)
    if product.stock >= quantity:
        product.stock -= quantity
        product.save(update_fields=['stock'])
        return True
    return False

def release_stock(product_id, quantity):
    """
    Releases stock back using locks.
    Must be called inside a transaction block.
    """
    product = acquire_product_lock(product_id)
    product.stock += quantity
    product.save(update_fields=['stock'])
    return True
