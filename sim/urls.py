from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('toggle-failure/', views.toggle_failure_view, name='toggle_failure'),
    path('add-product/', views.add_product_view, name='add_product'),
    path('simulate-concurrency/', views.simulate_concurrency_view, name='simulate_concurrency'),
]
