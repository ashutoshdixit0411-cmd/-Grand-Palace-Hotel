import qrcode
import base64

from io import BytesIO
from urllib.parse import urlencode
from django.shortcuts import render, redirect
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout
from django.contrib.auth.models import User

from .models import Room, Customer, Booking, ContactMessage
from .forms import RegisterForm
from .models import Room
from django.contrib.auth.decorators import login_required
from .models import Payment

# HOME PAGE

def home(request):
    rooms = Room.objects.select_related('category').filter(
        is_available=True
    )[:6]

    return render(request, 'home.html', {
        'rooms': rooms
    })


# ABOUT PAGE

def about(request):
    return render(request, 'about.html')



# ROOMS PAGE

def rooms(request):
    all_rooms = Room.objects.select_related('category').all()

    return render(request, 'rooms.html', {
        'rooms': all_rooms
    })




# ROOM DETAILS PAGE

def room_detail(request, room_id):

    room = get_object_or_404(
        Room.objects.select_related('category'),
        id=room_id
    )

    return render(request, 'room_detail.html', {
        'room': room
    })


# BOOKING PAGE

def book_room(request):

    selected_room = None

    room_list = Room.objects.filter(
        is_available=True
    ).select_related('category')

    room_id = request.GET.get('room_id')

    if room_id:
        selected_room = Room.objects.filter(
            id=room_id
        ).select_related('category').first()

    if request.method == 'POST':

        try:

            room = Room.objects.get(
    id=request.POST.get('room_id')
)

            selected_room = room

            name = request.POST.get(
                'full_name', ''
            ).strip()

            email = request.POST.get(
                'email', ''
            ).strip().lower()

            phone = request.POST.get(
                'phone', ''
            ).strip()

            address = request.POST.get(
                'address', ''
            ).strip()

            # GET GUEST COUNT

            guests = int(request.POST.get('guests', 1))

            if guests < 1 or guests > 5:
                raise ValueError(
                    "Guests must be between 1 and 5."
                )

            # GET BOOKING DATES

            check_in = date.fromisoformat(
                request.POST.get('check_in', '')
            )

            check_out = date.fromisoformat(
                request.POST.get('check_out', '')
            )

            # CUSTOMER VALIDATION

            if not all([name, email, phone, address]):
                raise ValueError(
                    "Please fill all customer details."
                )

            if check_in < timezone.localdate():
                raise ValueError(
                    "Check-in date cannot be in the past."
                )

            if check_out <= check_in:
                raise ValueError(
                    "Check-out must be after check-in."
                )

            # CHECK ROOM AVAILABILITY

            overlapping = Booking.objects.filter(
                room=room,
                status__in=['pending', 'confirmed'],
                check_in__lt=check_out,
                check_out__gt=check_in
            ).exists()

            if overlapping:
                raise ValueError(
                    "This room is already booked for these dates."
                )

            # SAVE CUSTOMER DETAILS

            customer, created = Customer.objects.get_or_create(
                email=email,
                defaults={
                    'full_name': name,
                    'phone': phone,
                    'address': address
                }
            )

            if not created:
                customer.full_name = name
                customer.phone = phone
                customer.address = address
                customer.save()

            # CALCULATE TOTAL AMOUNT

            nights = (check_out - check_in).days

            total = (
                room.category.price_per_night
                * nights
                * guests
            )

            # SAVE BOOKING

            booking = Booking.objects.create(
                customer=customer,
                room=room,
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                total_amount=total,
                status='pending'
            )

            Payment.objects.create(
               booking=booking
            )

            return redirect('payment', booking_id=booking.id)

            

        except (
            ValueError,
            Room.DoesNotExist,
            ValidationError
        ) as error:

            return render(request, 'booking.html', {
                'room': selected_room,
                'room_list': room_list,
                'error': str(error)
            })

    return render(request, 'booking.html', {
        'room': selected_room,
        'room_list': room_list
    })


# CONTACT PAGE

def contact(request):

    success = False

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if all([name, email, subject, message]):

            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )

            success = True

    return render(request, 'contact.html', {
        'success': success
    })


# LOGIN VIEW

def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    error = False

    if request.method == 'POST':

        email = request.POST.get(
            'username', ''
        ).strip().lower()

        password = request.POST.get('password', '')

        account = User.objects.filter(
            email__iexact=email
        ).first()

        if account:

            user = authenticate(
                request,
                username=account.username,
                password=password
            )

            if user is not None:

                auth_login(request, user)

                return redirect('home')

        error = True

    return render(request, 'login.html', {
        'error': error
    })


# REGISTRATION VIEW

def register_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            full_name = (
                form.cleaned_data['first_name'] + ' ' +
                form.cleaned_data['last_name']
            )

            customer, created = Customer.objects.get_or_create(
                email=user.email,
                defaults={
                    'user': user,
                    'full_name': full_name,
                    'phone': form.cleaned_data['phone'],
                    'address': form.cleaned_data['address']
                }
            )

            if not created:

                if customer.user is not None:

                    user.delete()

                    form.add_error(
                        'email',
                        'This email is already linked to another account.'
                    )

                    return render(request, 'register.html', {
                        'form': form
                    })

                customer.user = user
                customer.full_name = full_name
                customer.phone = form.cleaned_data['phone']
                customer.address = form.cleaned_data['address']

                customer.save()

            return redirect('login')

    else:

        form = RegisterForm()

    return render(request, 'register.html', {
        'form': form
    })


# LOGOUT VIEW

def logout_view(request):

    logout(request)

    return redirect('home')



def generate_upi_qr(booking):

    upi_id = "ashutosh.dixit0411@oksbi"

    amount = format(booking.total_amount, '.2f')

    payment_data = {
        'pa': upi_id,
        'pn': 'Grand Palace Hotel',
        'am': amount,
        'cu': 'INR',
        'tn': f'Booking {booking.id}'
    }

    upi_link = "upi://pay?" + urlencode(payment_data)

    qr = qrcode.QRCode(
        box_size=8,
        border=2
    )

    qr.add_data(upi_link)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    qr_code = base64.b64encode(
        buffer.getvalue()
    ).decode('utf-8')

    return "data:image/png;base64," + qr_code

# PAYMENT PAGE

def payment_view(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    payment = get_object_or_404(
        Payment,
        booking=booking
    )

    qr_code = generate_upi_qr(booking)

    if request.method == 'POST':

        transaction_id = request.POST.get(
            'transaction_id', ''
        ).strip()

        if not transaction_id:
            return render(request, 'payment.html', {
                'booking': booking,
                'payment': payment,
                'qr_code': qr_code,
                'error': 'Please enter Transaction ID.'
            })

        if payment.status == 'verified':
            return render(request, 'payment.html', {
                'booking': booking,
                'payment': payment,
                'qr_code': qr_code,
                'error': 'Payment is already verified.'
            })

        if Payment.objects.filter(
            transaction_id=transaction_id
        ).exclude(id=payment.id).exists():

            return render(request, 'payment.html', {
                'booking': booking,
                'payment': payment,
                'qr_code': qr_code,
                'error': 'This Transaction ID is already used.'
            })

        payment.transaction_id = transaction_id
        payment.status = 'submitted'
        payment.save()

        return render(request, 'payment.html', {
            'booking': booking,
            'payment': payment,
            'qr_code': qr_code,
            'success': 'Payment details submitted. Waiting for admin verification.'
        })

    return render(request, 'payment.html', {
        'booking': booking,
        'payment': payment,
        'qr_code': qr_code
    })