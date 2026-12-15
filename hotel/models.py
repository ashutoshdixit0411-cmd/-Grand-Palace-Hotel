
from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User


class RoomCategory(models.Model):

    name = models.CharField(max_length=100)

    price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.name


class Room(models.Model):

    room_number = models.CharField(
        max_length=10,
        unique=True
    )

    category = models.ForeignKey(
        RoomCategory,
        on_delete=models.PROTECT
    )

    floor = models.IntegerField(default=1)


    image = models.ImageField(
    upload_to='room_photos/',
    blank=True,
    null=True
)


    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.room_number


class Customer(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    full_name = models.CharField(max_length=150)

    email = models.EmailField(unique=True)

    phone = models.CharField(max_length=15)

    address = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Booking(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT
    )

    guests = models.PositiveSmallIntegerField(default=1)

    check_in = models.DateField()

    check_out = models.DateField()

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    # AUTOMATIC TOTAL AMOUNT CALCULATION

    def save(self, *args, **kwargs):

        if self.guests < 1 or self.guests > 5:
            raise ValidationError(
                "Guests must be between 1 and 5."
            )

        if self.check_in and self.check_out and self.room_id:

            nights = (self.check_out - self.check_in).days

            if nights <= 0:
                raise ValidationError(
                    "Check-out must be after check-in."
                )

            room_price = self.room.category.price_per_night

            self.total_amount = (
                room_price * nights * self.guests
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.customer} - {self.room}"


class ContactMessage(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField()

    subject = models.CharField(max_length=200)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name



class Payment(models.Model):

    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    PAYMENT_METHODS = [
        ('upi', 'UPI'),
        ('cash', 'Cash'),
    ]

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default='upi'
    )

    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    rejection_reason = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Payment - Booking {self.booking.id}"
