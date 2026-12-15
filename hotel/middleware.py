
from django.utils import timezone
from .models import Booking


class AutoCompleteBookingsMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        today = timezone.localdate()

        Booking.objects.filter(
            status='confirmed',
            check_out__lt=today
        ).update(
            status='completed'
        )

        response = self.get_response(request)

        return response
