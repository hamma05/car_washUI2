from datetime import date, time
from decimal import Decimal

from django.core import signing
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from services.models import Service
from .models import Booking
from .views import _send_notification


class BookingSecurityTests(TestCase):
    def setUp(self):
        service = Service.objects.create(
            name='Test service',
            description='Test service description',
            price=Decimal('10.00'),
        )
        self.booking = Booking.objects.create(
            customer_name='Client Test',
            customer_phone='123456',
            service=service,
            date=date(2026, 12, 12),
            time=time(10, 0),
        )

    def test_confirmation_requires_a_valid_signed_token(self):
        url = reverse(
            'booking_confirm',
            kwargs={
                'pk': self.booking.pk,
                'token': signing.dumps(self.booking.pk, salt='booking-confirmation'),
            },
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Referrer-Policy'], 'no-referrer')
        self.assertEqual(
            self.client.get(f'/bookings/confirm/{self.booking.pk}/invalid/').status_code,
            404,
        )
        mismatched_token = signing.dumps(self.booking.pk + 1, salt='booking-confirmation')
        self.assertEqual(
            self.client.get(
                f'/bookings/confirm/{self.booking.pk}/{mismatched_token}/'
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(f'/bookings/confirm/{self.booking.pk}/').status_code,
            404,
        )

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        RECIPIENT_EMAIL='staff@example.com',
    )
    def test_notification_escapes_customer_notes_in_html(self):
        self.booking.notes = '<img src=x onerror=alert(1)>'
        self.booking.save(update_fields=['notes'])

        _send_notification(self.booking)

        html_body = mail.outbox[0].alternatives[0][0]
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', html_body)
        self.assertNotIn('<img src=x', html_body)