import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import (
    Category, SubCategory, Product, Order, 
    OrderItem, SiteSetting, Review, GalleryImage,
    UserProfile, SavedAddress
)


def common_context(request):
    """Common context data for navbar and cart badge count"""
    cart = request.session.get('cart', {})
    total_items = sum(cart.values())
    site_settings = SiteSetting.objects.first()
    categories = Category.objects.prefetch_related('subcategories').all()
    return {
        'site_settings': site_settings,
        'cart_count': total_items,
        'nav_categories': categories,
    }


def home(request):
    context = common_context(request)
    categories = Category.objects.prefetch_related('subcategories').all()
    all_plants = Product.objects.all().order_by('-id')[:12]
    recent_reviews = Review.objects.filter(is_approved=True)[:4]
    gallery_preview = GalleryImage.objects.all()[:4]

    context.update({
        'categories': categories,
        'featured_products': all_plants,
        'products': all_plants,
        'featured': all_plants,
        'recent_reviews': recent_reviews,
        'gallery_preview': gallery_preview,
    })
    return render(request, 'store/index.html', context)


def catalog(request):
    products = Product.objects.select_related('category', 'subcategory').all()
    categories = Category.objects.prefetch_related('subcategories').all()

    category_slug = request.GET.get('category')
    sub_slug = request.GET.get('subcategory')
    search = request.GET.get('q', '').strip()

    active_cat = None
    subcategories = []

    if category_slug:
        products = products.filter(category__slug=category_slug)
        active_cat = categories.filter(slug=category_slug).first()
        if active_cat:
            subcategories = active_cat.subcategories.all()

    if sub_slug:
        products = products.filter(subcategory__slug=sub_slug)

    if search:
        products = products.filter(name__icontains=search)

    context = common_context(request)
    context.update({
        'products': products,
        'categories': categories,
        'active_category': category_slug,
        'active_subcategory': sub_slug,
        'selected_cat_obj': active_cat,
        'subcategories': subcategories,
        'search_query': search
    })
    return render(request, 'store/catalog.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    reviews = product.reviews.filter(is_approved=True)

    context = common_context(request)
    context.update({
        'product': product,
        'related_products': related_products,
        'reviews': reviews
    })
    return render(request, 'store/product_detail.html', context)


def add_review(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        customer_name = request.POST.get('name', '').strip() or 'Anonymous'
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()

        Review.objects.create(
            product=product,
            customer_name=customer_name,
            rating=rating,
            comment=comment,
            is_approved=True
        )
        messages.success(request, 'Thank you! Your review has been submitted.')
        return redirect('store:product_detail', slug=product.slug)
    return redirect('store:catalog')


def gallery_view(request):
    images = GalleryImage.objects.all()
    context = common_context(request)
    context.update({'images': images})
    return render(request, 'store/gallery.html', context)


def reviews_view(request):
    reviews = Review.objects.filter(is_approved=True)
    context = common_context(request)
    context.update({'reviews': reviews})
    return render(request, 'store/reviews.html', context)


def cart(request):
    cart_session = request.session.get('cart', {})
    cart_items = []
    subtotal = Decimal('0.00')

    product_ids = [int(pid) for pid in cart_session.keys()]
    products = Product.objects.filter(id__in=product_ids)

    for p in products:
        qty = cart_session.get(str(p.id), 1)
        line_total = p.selling_price * qty
        subtotal += line_total
        cart_items.append({
            'product': p,
            'quantity': qty,
            'line_total': line_total
        })

    shipping = Decimal('0.00') if subtotal > 499 or subtotal == 0 else Decimal('60.00')
    total = subtotal + shipping

    context = common_context(request)
    context.update({
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total
    })
    return render(request, 'store/cart.html', context)


def add_to_cart(request, product_id):
    cart_session = request.session.get('cart', {})
    pid = str(product_id)
    cart_session[pid] = cart_session.get(pid, 0) + 1
    request.session['cart'] = cart_session
    messages.success(request, 'Plant added to bag!')
    return redirect('store:cart')


def update_cart(request, product_id):
    if request.method == 'POST':
        action = request.POST.get('action')
        cart_session = request.session.get('cart', {})
        pid = str(product_id)
        if pid in cart_session:
            if action == 'increase':
                cart_session[pid] += 1
            elif action == 'decrease':
                cart_session[pid] -= 1
                if cart_session[pid] <= 0:
                    del cart_session[pid]
            request.session['cart'] = cart_session
    return redirect('store:cart')


def remove_from_cart(request, product_id):
    cart_session = request.session.get('cart', {})
    pid = str(product_id)
    if pid in cart_session:
        del cart_session[pid]
        request.session['cart'] = cart_session
    return redirect('store:cart')


@login_required(login_url='store:login')
def checkout(request):
    cart_session = request.session.get('cart', {})
    if not cart_session:
        messages.warning(request, 'Your shopping bag is currently empty.')
        return redirect('store:catalog')

    user = request.user
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={'phone': 'Not Set'}
    )
    extra_addresses = list(profile.extra_addresses.all())

    has_primary = bool(profile.address and profile.city and profile.pincode)
    has_saved_address = has_primary or len(extra_addresses) > 0

    subtotal = Decimal('0.00')
    cart_items = []
    products = Product.objects.filter(id__in=[int(pid) for pid in cart_session.keys()])
    for p in products:
        qty = cart_session.get(str(p.id), 1)
        line_total = p.selling_price * qty
        subtotal += line_total
        cart_items.append({'product': p, 'quantity': qty, 'line_total': line_total})

    shipping = Decimal('0.00') if subtotal > 499 else Decimal('60.00')
    total = subtotal + shipping

    if request.method == 'POST':
        pay_method = request.POST.get('payment_method', 'cod')
        email = request.POST.get('email', '').strip()

        if has_saved_address:
            selected_addr = request.POST.get('selected_address', 'primary')
            name = profile.full_name or user.username
            phone = profile.phone if (profile.phone and profile.phone != 'Not Set') else ''

            if selected_addr.startswith('extra_'):
                addr_id = selected_addr.replace('extra_', '')
                addr_obj = SavedAddress.objects.filter(id=addr_id, profile=profile).first()
                if addr_obj:
                    address = addr_obj.address
                    city = addr_obj.city
                    state = addr_obj.state
                    pincode = addr_obj.pincode
                else:
                    address, city, state, pincode = profile.address, profile.city, profile.state, profile.pincode
            else:
                address = profile.address
                city = profile.city
                state = profile.state
                pincode = profile.pincode
        else:
            name = request.POST.get('name', '').strip()
            form_phone = request.POST.get('phone', '').strip()
            phone = profile.phone if (profile.phone and profile.phone != 'Not Set') else form_phone
            address = request.POST.get('address', '').strip()
            city = request.POST.get('city', '').strip()
            state = request.POST.get('state', '').strip()
            pincode = request.POST.get('pincode', '').strip()

            # Save the first entered address as the user's primary address
            profile.full_name = name or profile.full_name
            if phone:
                profile.phone = phone
            profile.address = address
            profile.city = city
            profile.state = state
            profile.pincode = pincode
            profile.save()

        order = Order.objects.create(
            customer_name=name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            state=state,
            pincode=pincode,
            subtotal=subtotal,
            shipping=shipping,
            total=total,
            payment_method=pay_method,
            status='confirmed'
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                product_name=item['product'].name,
                unit_price=item['product'].selling_price,
                quantity=item['quantity'],
                line_total=item['line_total']
            )

        request.session['cart'] = {}
        return redirect('store:order_success', order_id=order.id)

    context = common_context(request)
    context.update({
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'profile': profile,
        'extra_addresses': extra_addresses,
        'has_primary': has_primary,
        'has_saved_address': has_saved_address,
    })
    return render(request, 'store/checkout.html', context)


@csrf_exempt
def razorpay_callback(request):
    return redirect('store:home')


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    context = common_context(request)
    context.update({'order': order})
    return render(request, 'store/order_success.html', context)
