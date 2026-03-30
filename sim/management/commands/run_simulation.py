from django.core.management.base import BaseCommand
import threading
from sim.models import Product, User, Log, CartItem
from sim.services.product_service import create_product
from sim.services.cart_service import add_to_cart, view_cart
from sim.services.order_service import process_checkout, PaymentFailedError, FraudError, InsufficientStockError
from sim.engines.failure_engine import toggle_payment_failure

class Command(BaseCommand):
    help = 'Run E-Commerce Backend Simulation CLI'

    def handle(self, *args, **options):
        self.seed_data()
        self.stdout.write(self.style.SUCCESS("Welcome to E-Commerce Sim CLI"))
        self.user = User.objects.get(username='test_user')
        
        while True:
            print("\nOptions:")
            print("1. Add product")
            print("2. View products")
            print("3. Add to cart")
            print("4. View cart")
            print("5. Create order")
            print("6. Toggle payment failure")
            print("7. View logs")
            print("8. Simulate concurrent orders")
            print("9. Exit")
            
            try:
                choice = input("Select an option: ")
            except EOFError:
                break
            
            if choice == '1':
                name = input("Product Name: ")
                price = input("Price: ")
                stock = input("Stock: ")
                create_product(name, float(price), int(stock))
                print(f"Added {name}!")
            elif choice == '2':
                for p in Product.objects.all():
                    print(f"[{p.id}] {p.name} - ${p.price} - Stock: {p.stock}")
            elif choice == '3':
                product_id = input("Product ID: ")
                quantity = input("Quantity: ")
                add_to_cart(self.user, int(product_id), int(quantity))
                print("Added to cart!")
            elif choice == '4':
                cart = view_cart(self.user)
                for item in cart.items.all():
                    print(f"{item.product.name} - Qty: {item.quantity}")
                if not cart.items.exists():
                    print("Cart is empty.")
            elif choice == '5':
                try:
                    order = process_checkout(self.user)
                    print(f"Order created successfully! Status: {order.status}, Total: {order.total_amount}")
                except Exception as e:
                    print(f"Checkout Failed: {e}")
            elif choice == '6':
                is_failing = toggle_payment_failure()
                if is_failing:
                    print("Payment failure is now ON.")
                else:
                    print("Payment failure is now OFF.")
            elif choice == '7':
                for log in Log.objects.order_by('-timestamp')[:10]:
                    print(log)
            elif choice == '8':
                self.simulate_concurrency()
            elif choice == '9':
                break
            else:
                print("Invalid choice.")

    def seed_data(self):
        User.objects.get_or_create(username='test_user')
        User.objects.get_or_create(username='concurrent_user_1')
        User.objects.get_or_create(username='concurrent_user_2')
        if not Product.objects.exists():
            Product.objects.create(name='Laptop', price=1200.0, stock=10)
            Product.objects.create(name='Mouse', price=25.0, stock=50)

    def simulate_concurrency(self):
        product = Product.objects.first()
        if not product:
            print("No products available.")
            return

        print(f"Simulating concurrency on {product.name} (Stock: {product.stock})....")
        
        def user_thread(username):
            user = User.objects.get(username=username)
            try:
                add_to_cart(user, product.id, 1)
                process_checkout(user)
                print(f"[{username}] Successfully ordered.")
            except Exception as e:
                print(f"[{username}] Failed: {e}")

        threads = []
        # Create 15 threads to try ordering a stock of 10
        for i in range(15):
            t = threading.Thread(target=user_thread, args=(f'concurrent_user_{i%2 + 1}',))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        product.refresh_from_db()
        print(f"Final stock of {product.name} is {product.stock}")
