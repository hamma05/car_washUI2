from datetime import date, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from services.models import Service


class BookingsApiPermissionTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username='staff',
            password='test-password',
            is_staff=True,
        )
        service = Service.objects.create(
            name='Test service',
            description='Test service description',
            price=Decimal('10.00'),
        )
        Booking.objects.create(
            customer_name='Client Test',
            customer_phone='123456',
            service=service,
            date=date(2026, 12, 12),
            time=time(10, 0),
        )
        self.url = reverse('get_bookings')

    def test_booking_list_requires_staff_access(self):
        self.assertEqual(self.client.get(self.url).status_code, 403)

        self.client.force_login(self.staff)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
