from datetime import timedelta
from unittest.mock import patch

from django.utils.timezone import now
from rest_framework.test import APITestCase

from users.models import CustomUser
from vehicles.models import Vehicle

from .models import Booking


class BookingTest(APITestCase):
    def setUp(self):
        self.customer = CustomUser.objects.create_user('ada@example.com', 'Example!Pass1')
        self.other = CustomUser.objects.create_user('ben@example.com', 'Example!Pass1')
        self.admin = CustomUser.objects.create_user('admin@example.com', 'Example!Pass1', role='admin')
        self.vehicle = Vehicle.objects.create(
            brand='Toyota', model='Corolla', year=2020, registration_number='ABC-123', daily_rent=20000,
            seating_capacity=5, fuel_type='Petrol', transmission='Automatic', category='Sedan', location='Lagos',
        )

    def book(self, user=None, starts_in=1, days=3, **extra):
        self.client.force_authenticate(user or self.customer)
        start = now().date() + timedelta(days=starts_in)
        return self.client.post('/api/v1/bookings/create/', {
            'vehicle': self.vehicle.id, 'pickup_location': 'Ikeja', 'drop_off_location': 'Yaba',
            'start_date': start, 'end_date': start + timedelta(days=days), **extra,
        })

    def cancel(self, booking_id, user=None):
        self.client.force_authenticate(user or self.customer)
        return self.client.post(f'/api/v1/bookings/cancel/{booking_id}/')

    def set_status(self, booking_id, status):
        self.client.force_authenticate(self.admin)
        return self.client.put(f'/api/v1/bookings/update-status/{booking_id}/', {'status': status})

    def is_available(self):
        self.vehicle.refresh_from_db()
        return self.vehicle.availability_status

    def test_a_booking_takes_the_vehicle_and_costs_the_daily_rate(self):
        response = self.book(total_cost=1, status='Confirmed')
        self.assertEqual(response.status_code, 201)
        booking = Booking.objects.get()
        self.assertEqual((booking.user, booking.total_cost, booking.status), (self.customer, 60000, 'Pending'))
        self.assertFalse(self.is_available())

    def test_bad_dates_are_refused(self):
        self.assertEqual(self.book(starts_in=-1).status_code, 400)
        self.assertEqual(self.book(days=0).status_code, 400)
        self.assertEqual(self.book(days=-1).status_code, 400)
        self.assertTrue(self.is_available())

    def test_a_taken_vehicle_cannot_be_booked(self):
        self.book()
        self.assertEqual(self.book(self.other).status_code, 400)
        self.assertEqual(Booking.objects.count(), 1)

    def test_two_customers_booking_at_once_cannot_both_get_it(self):
        # The second customer read the vehicle as free just before the first one booked it.
        free = Vehicle.objects.get(id=self.vehicle.id)
        self.assertEqual(self.book().status_code, 201)
        with patch('bookings.serializers.Vehicle.objects.get', return_value=free):
            self.assertEqual(self.book(self.other).status_code, 400)
        self.assertEqual(Booking.objects.count(), 1)

    def test_only_the_customer_can_see_or_cancel_their_booking(self):
        booking_id = self.book().data['id']
        self.assertEqual(self.cancel(booking_id, self.other).status_code, 404)
        self.assertEqual(self.client.get(f'/api/v1/bookings/{booking_id}/').status_code, 404)
        self.assertEqual(self.client.get('/api/v1/bookings/user-bookings/').data, [])
        self.assertFalse(self.is_available())

    def test_cancelling_frees_the_vehicle(self):
        booking_id = self.book().data['id']
        self.assertEqual(self.cancel(booking_id).status_code, 200)
        self.assertTrue(self.is_available())
        self.assertEqual(self.cancel(booking_id).status_code, 400)

    def test_an_admin_completing_or_cancelling_frees_the_vehicle(self):
        for status in ('Completed', 'Cancelled'):
            with self.subTest(status):
                booking_id = self.book().data['id']
                self.assertEqual(self.set_status(booking_id, 'Confirmed').status_code, 200)
                self.assertFalse(self.is_available())
                self.assertEqual(self.set_status(booking_id, status).status_code, 200)
                self.assertTrue(self.is_available())

    def test_a_closed_booking_cannot_free_the_next_customers_vehicle(self):
        first = self.book().data['id']
        self.set_status(first, 'Completed')
        self.assertEqual(self.book(self.other).status_code, 201)
        self.assertEqual(self.set_status(first, 'Completed').status_code, 400)
        self.assertEqual(self.set_status(first, 'Confirmed').status_code, 400)
        self.assertFalse(self.is_available())
