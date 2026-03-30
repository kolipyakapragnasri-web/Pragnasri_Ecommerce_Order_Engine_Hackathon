from sim.models import Product

def create_product(name, price, stock):
    return Product.objects.create(name=name, price=price, stock=stock)

def list_products():
    return Product.objects.all()

def get_product(product_id):
    try:
        return Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return None
