from django.shortcuts import render, redirect
from django.contrib import messages
from sim.models import Product, User, Log, Order
from sim.services.product_service import list_products, create_product
from sim.services.cart_service import add_to_cart, view_cart, clear_cart
from sim.services.order_service import process_checkout, PaymentFailedError, FraudError, InsufficientStockError
from sim.engines.failure_engine import toggle_payment_failure, should_fail_payment
import threading

def get_test_user():
    user, _ = User.objects.get_or_create(username='test_user')
    return user

def index(request):
    # Ensure seed data exists
    if not Product.objects.exists():
        Product.objects.create(name='Laptop', price=1200.0, stock=10)
        Product.objects.create(name='Mouse', price=25.0, stock=50)

    products = list_products()
    logs = Log.objects.order_by('-timestamp')[:10]
    return render(request, 'sim/index.html', {'products': products, 'logs': logs, 'failing': should_fail_payment()})

def add_to_cart_view(request, product_id):
    if request.method == 'POST':
        user = get_test_user()
        quantity = int(request.POST.get('quantity', 1))
        add_to_cart(user, product_id, quantity)
        messages.success(request, "Added to cart!")
    return redirect('index')

def cart_view(request):
    user = get_test_user()
    cart = view_cart(user)
    return render(request, 'sim/cart.html', {'cart': cart})

def checkout_view(request):
    if request.method == 'POST':
        user = get_test_user()
        try:
            order = process_checkout(user)
            messages.success(request, f"Order {order.id} placed successfully! Status: {order.status}")
        except PaymentFailedError as e:
            messages.error(request, str(e))
        except FraudError as e:
            messages.error(request, str(e))
        except InsufficientStockError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            
        return redirect('index')
    return redirect('cart')

def toggle_failure_view(request):
    if request.method == 'POST':
        failing = toggle_payment_failure()
        if failing:
            messages.warning(request, "Payment failure is now ON.")
        else:
            messages.success(request, "Payment failure is now OFF.")
    return redirect('index')

def add_product_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        if name and price and stock:
            create_product(name, float(price), int(stock))
            messages.success(request, f"Added product {name} gracefully.")
        else:
            messages.error(request, "Failed to add product: invalid input.")
    return redirect('index')

def simulate_concurrency_view(request):
    if request.method == 'POST':
        product = Product.objects.first()
        if not product:
            messages.error(request, "No products available to simulate concurrency.")
            return redirect('index')
            
        User.objects.get_or_create(username='concurrent_user_1')
        User.objects.get_or_create(username='concurrent_user_2')

        def user_thread(username):
            user = User.objects.get(username=username)
            try:
                add_to_cart(user, product.id, 1)
                process_checkout(user)
            except Exception as e:
                pass # logging handles it or it just fails silently in thread

        threads = []
        for i in range(15):
            t = threading.Thread(target=user_thread, args=(f'concurrent_user_{i%2 + 1}',))
            threads.append(t)
            t.start()
            
        for t in threads:
            t.join()
            
        product.refresh_from_db()
        messages.success(request, f"Concurrency simulation completed! Final stock of {product.name} is {product.stock}.")
    return redirect('index')
