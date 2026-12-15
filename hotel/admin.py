
from django.contrib import admin, messages
from django.utils.html import format_html
from django.db import transaction

from .models import (
    RoomCategory,
    Room,
    Customer,
    Booking,
    ContactMessage,
    Payment
)


@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'price_per_night'
    )


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):

    list_display = (
        'room_number',
        'category',
        'price_per_night',
        'floor',
        'is_available',
        'room_image'
    )

    readonly_fields = (
        'price_per_night',
        'room_image'
    )

    def price_per_night(self, obj):
        if obj and obj.category_id:
            return f"₹{obj.category.price_per_night}"
        return "-"

    price_per_night.short_description = 'Price per night'

    def room_image(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" width="120" height="80" style="object-fit:cover;border-radius:8px;" />',
                obj.image.url
            )
        return "No Image"

    room_image.short_description = 'Room Photo'


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'full_name',
        'email',
        'phone',
        'address',
        'created_at'
    )

    search_fields = (
        'full_name',
        'email',
        'phone'
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'customer',
        'room',
        'check_in',
        'check_out',
        'total_amount',
        'status'
    )

    readonly_fields = (
        'total_amount',
    )

    list_filter = (
        'status',
        'check_in'
    )

    search_fields = (
        'customer__full_name',
        'room__room_number'
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'subject',
        'created_at'
    )

    search_fields = (
        'name',
        'email',
        'subject'
    )

    list_filter = (
        'created_at',
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'booking',
        'customer_name',
        'room_number',
        'total_amount',
        'transaction_id',
        'status',
        'created_at'
    )

    readonly_fields = (
        'booking',
        'transaction_id',
        'created_at',
        'updated_at'
    )

    list_filter = (
        'status',
        'created_at'
    )

    search_fields = (
        'transaction_id',
        'booking__customer__full_name',
        'booking__room__room_number'
    )

    actions = [
        'verify_payments',
        'reject_payments'
    ]

    @admin.display(description='Customer')
    def customer_name(self, obj):
        return obj.booking.customer.full_name

    @admin.display(description='Room')
    def room_number(self, obj):
        return obj.booking.room.room_number

    @admin.display(description='Amount')
    def total_amount(self, obj):
        return f"₹{obj.booking.total_amount}"

    @admin.action(description='Verify selected payments')
    def verify_payments(self, request, queryset):

        verified_count = 0

        with transaction.atomic():

            for payment in queryset.select_related('booking'):

                if payment.status != 'submitted':
                    continue

                if not payment.transaction_id:
                    continue

                # Admin must check actual payment first
                payment.status = 'verified'
                payment.save()

                booking = payment.booking
                booking.status = 'confirmed'
                booking.save()

                verified_count += 1

        self.message_user(
            request,
            f'{verified_count} payment(s) verified successfully.',
            messages.SUCCESS
        )

    @admin.action(description='Reject selected payments')
    def reject_payments(self, request, queryset):

        rejected_count = 0

        with transaction.atomic():

            for payment in queryset.select_related('booking'):

                if payment.status != 'submitted':
                    continue

                payment.status = 'rejected'
                payment.save()

                rejected_count += 1

        self.message_user(
            request,
            f'{rejected_count} payment(s) rejected.',
            messages.WARNING
        )
