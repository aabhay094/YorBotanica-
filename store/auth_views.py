import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import SiteSetting, UserProfile, SavedAddress, Order, Category


def _auth_context(request):
    cart = request.session.get('cart', {})
    return {
        'site_settings': SiteSetting.objects.first(),
        'cart_count': sum(cart.values()),
        'nav_categories': Category.objects.prefetch_related('subcategories').all(),
    }


def user_login(request):
    if request.user.is_authenticated:
        return redirect('store:home')

    context = _auth_context(request)

    # 1. Guest Login
    if request.method == 'POST' and 'action_guest_login' in request.POST:
        request.session['is_guest'] = True
        return redirect('store:home')

    # 2. Send OTP
    elif request.method == 'POST' and 'action_send_otp' in request.POST:
        phone = request.POST.get('phone', '').strip()
        if len(phone) < 10 or not phone.isdigit():
            messages.error(request, 'Please enter a valid 10-digit mobile number.')
            return render(request, 'store/login.html', context)

        otp = str(random.randint(1000, 9999))
        request.session['auth_phone'] = phone
        request.session['auth_otp'] = otp
        request.session.pop('needs_onboarding', None)

        messages.success(request, f"Demo OTP: {otp} (Use this code to sign in)")
        context.update({
            'phone_sent': phone,
            'otp_sent': True,
        })
        return render(request, 'store/login.html', context)

    # 3. Verify OTP
    elif request.method == 'POST' and 'action_verify_otp' in request.POST:
        entered_otp = request.POST.get('otp', '').strip()
        phone = request.session.get('auth_phone')
        saved_otp = request.session.get('auth_otp')

        if not phone or not saved_otp:
            messages.error(request, 'Session expired. Please enter your mobile number again.')
            return redirect('store:login')

        if entered_otp == saved_otp:
            profile = UserProfile.objects.filter(phone=phone).first()
            if profile and profile.full_name and profile.address:
                login(request, profile.user)
                request.session.pop('auth_otp', None)
                messages.success(request, f'Welcome back, {profile.full_name}!')
                return redirect('store:home')
            else:
                request.session['otp_verified_phone'] = phone
                request.session.pop('auth_otp', None)
                context.update({
                    'needs_onboarding': True,
                    'phone_sent': phone,
                })
                return render(request, 'store/login.html', context)
        else:
            messages.error(request, 'Invalid OTP entered. Please try again.')
            context.update({
                'phone_sent': phone,
                'otp_sent': True,
            })
            return render(request, 'store/login.html', context)

    # 4. Complete New User Onboarding (Name + Address)
    elif request.method == 'POST' and 'action_complete_profile' in request.POST:
        phone = request.session.get('otp_verified_phone')
        if not phone:
            messages.error(request, 'Session expired. Please sign in again.')
            return redirect('store:login')

        full_name = request.POST.get('full_name', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()
        state = request.POST.get('state', '').strip()
        pincode = request.POST.get('pincode', '').strip()

        if not full_name or not address or not city or not pincode:
            messages.error(request, 'Please fill in your full name and complete delivery address.')
            context.update({
                'needs_onboarding': True,
                'phone_sent': phone,
            })
            return render(request, 'store/login.html', context)

        profile = UserProfile.objects.filter(phone=phone).first()
        if not profile:
            username = f"user_{phone[-6:]}"
            if User.objects.filter(username=username).exists():
                username = f"user_{phone}"
            user = User.objects.create_user(username=username)
            profile = UserProfile.objects.create(
                user=user,
                phone=phone,
                full_name=full_name,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
            )
        else:
            profile.full_name = full_name
            profile.address = address
            profile.city = city
            profile.state = state
            profile.pincode = pincode
            profile.save()
            user = profile.user

        login(request, user)
        request.session.pop('otp_verified_phone', None)
        messages.success(request, f'Welcome to YOR BOTANICA, {full_name}!')
        return redirect('store:home')

    return render(request, 'store/login.html', context)


@login_required(login_url='store:login')
def profile_view(request):
    context = _auth_context(request)
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'phone': 'Not Set'}
    )

    if request.method == 'POST':
        if 'save_profile' in request.POST:
            profile.full_name = request.POST.get('full_name', '').strip()
            profile.address = request.POST.get('address', '').strip()
            profile.city = request.POST.get('city', '').strip()
            profile.state = request.POST.get('state', '').strip()
            profile.pincode = request.POST.get('pincode', '').strip()
            if request.FILES.get('avatar'):
                profile.avatar = request.FILES['avatar']
            profile.save()
            messages.success(request, 'Profile details updated successfully!')
            return redirect('store:profile')

        elif 'add_extra_address' in request.POST:
            label = request.POST.get('label', 'Home').strip() or 'Home'
            address = request.POST.get('extra_address', '').strip()
            city = request.POST.get('extra_city', '').strip()
            state = request.POST.get('extra_state', '').strip()
            pincode = request.POST.get('extra_pincode', '').strip()
            if address and city and pincode:
                SavedAddress.objects.create(
                    profile=profile,
                    label=label,
                    address=address,
                    city=city,
                    state=state,
                    pincode=pincode,
                )
                messages.success(request, f'New address ({label}) saved successfully!')
            else:
                messages.error(request, 'Address, City, and Pincode are required.')
            return redirect('store:profile')

        elif 'delete_address_id' in request.POST:
            addr_id = request.POST.get('delete_address_id')
            addr_obj = get_object_or_404(SavedAddress, id=addr_id, profile=profile)
            addr_obj.delete()
            messages.success(request, 'Address removed.')
            return redirect('store:profile')

    user_orders = (
        Order.objects.filter(phone=profile.phone)
        .prefetch_related('items__product')
        .order_by('-created_at')
    )
    extra_addresses = profile.extra_addresses.all()

    context.update({
        'profile': profile,
        'orders': user_orders,
        'extra_addresses': extra_addresses,
    })
    return render(request, 'store/profile.html', context)


@login_required(login_url='store:login')
def order_detail_view(request, order_id):
    context = _auth_context(request)
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'phone': 'Not Set'}
    )
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        id=order_id,
        phone=profile.phone
    )
    context.update({
        'profile': profile,
        'order': order,
    })
    return render(request, 'store/order_detail.html', context)


def user_logout(request):
    logout(request)
    return redirect('store:login')
