# E-Commerce Backend Simulation

A production-like E-Commerce backend simulation built with Django. This system handles complex concurrency, row-level inventory locking, payment failures, logging events, and atomic transactional integrity. It provides both a powerful **Web Interface** and an interactive **Command Line Simulator**.

## Features

- **Pessimistic Locking & Transactions**: Prevents overselling during high-concurrency bursts using `select_for_update` coupled with Django's atomic transactions.
- **Microservices Architecture (Monolithic approach)**: 
  - `Core`: Event Bus for pub-sub signals and Lock Managers.
  - `Services`: Business logic isolated into domain-specific modules (Inventory, Order, Cart, Product, Payment, Logging).
  - `Engines`: Policy and rules layers (Discounts, Failure injection, Fraud detection).
- **Interactive UI & CLI**: Manage the entire store from a modern, glassmorphic Web Dashboard or via the Terminal.
- **Threaded Concurrency Testing**: Launch 15 separate threaded users simultaneously trying to buy identical products to rigorously test the row-level locking capabilities.
- **Action Rollbacks**: Payment failures proactively trigger atomic database rollbacks.

## Architecture & Directory Structure

```text
ecommerce_sim/
│
├── core/
│   ├── event_bus.py               # Django signals (ORDER_CREATED, PAYMENT_SUCCESS, etc.)
│   ├── lock_manager.py            # select_for_update() row locking 
│   └── transaction_manager.py     # atomic block decorators
│
├── engines/
│   ├── discount_engine.py         # Promotional logic engine (> $1000 = 10% off)
│   ├── failure_engine.py          # Injects network payment failures dynamically
│   └── fraud_engine.py            # Anti-abuse velocity checks (limits orders per minute)
│
├── services/
│   ├── cart_service.py            # Cart management logic
│   ├── inventory_service.py       # Stock reserving & releasing logic
│   ├── logging_service.py         # Subscribes to events and writes to Logs
│   ├── order_service.py           # Orchestrates checkout, payments, and rollbacks
│   ├── payment_service.py         # Simulated payment gateway
│   └── product_service.py         # Product management logic
│
├── management/commands/
│   └── run_simulation.py          # Interactive Terminal Simulation Interface
│
├── views.py & urls.py             # HTTP handlers providing the web Dashboard
└── templates/sim/                 # Web GUIs (index.html, cart.html)
```

## Setup Instructions

1. **Activate your Virtual Environment** (Recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. **Install Requirements**:
   Currently, the primary dependency is Django. If not already installed:
   ```powershell
   pip install django
   ```

3. **Apply Database Migrations**:
   The database automatically utilizes Python's built-in `sqlite3` driver.
   ```powershell
   python manage.py makemigrations sim
   python manage.py migrate
   ```

## Usage

You can use either the Web Interface or the Command Line Interface.

### Option 1: Web Interface (Recommended)
Launch the built-in development server:
```powershell
python manage.py runserver
```
Navigate to `http://localhost:8000/` in your browser. From here you can:
- Add products and view stock.
- Add items to your cart and execute checkouts.
- **Simulate Concurrency**: Click the "Simulate Concurrency" button to rapidly execute 15 parallel purchase threads.
- Monitor live event logs that trace the full lifecycle of payments and orders.
- Toggle Payment Failure to witness real-time transactional rollbacks when a payment error disrupts the checkout flow.

### Option 2: Command Line Interactive Simulator
To strictly run the environment in your terminal:
```powershell
python manage.py run_simulation
```
Navigate the menu options using numeric inputs. The text-based interface provides identical parity with the features accessed through the Web dashboard.
