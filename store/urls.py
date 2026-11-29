from django.urls import path
from . import views, auth_views

app_name = 'store'

urlpatterns = [
    # Entry Gateway: Site open hote hi pehle Login Page aaye
    path('', auth_views.user_login, name='login'),

    # Store Home Page (Guest & Logged in users yahan redirect honge)
    path('store/', views.home, name='home'),

    # Catalog & Product details
    path('catalog/', views.catalog, name='catalog'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('product/<int:product_id>/review/', views.add_review, name='add_review'),

    # Brand Experience
    path('gallery/', views.gallery_view, name='gallery'),
    path('reviews/', views.reviews_view, name='reviews'),

    # Cart Operations
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Checkout & Orders
    path('checkout/', views.checkout, name='checkout'),
    path('razorpay/callback/', views.razorpay_callback, name='razorpay_callback'),
    path('order/<int:order_id>/success/', views.order_success, name='order_success'),
    path('order/<int:order_id>/', auth_views.order_detail_view, name='order_detail'),

    # Authentication & User Profile
    path('login/', auth_views.user_login, name='login_direct'),
    path('logout/', auth_views.user_logout, name='logout'),
    path('profile/', auth_views.profile_view, name='profile'),
]
