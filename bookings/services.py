from django.db import transaction

from vehicles.models import Vehicle

from .models import Booking

CLOSED = ('Completed', 'Cancelled')


class BookingError(Exception):
    """A booking rule was broken. The message is safe to show to the customer."""


@transaction.atomic
def create_booking(user, data):
    vehicle = data['vehicle_instance']

    # Checks and takes the vehicle in one step, so two customers can't both get it.
    taken = Vehicle.objects.filter(id=vehicle.id, availability_status=True).update(availability_status=False)
    if not taken:
        raise BookingError('Vehicle is not available for booking.')
    vehicle.refresh_from_db()

    return Booking.objects.create(
        user=user,
        vehicle=vehicle,
        pickup_location=data['pickup_location'],
        drop_off_location=data['drop_off_location'],
        start_date=data['start_date'],
        end_date=data['end_date'],
        total_cost=vehicle.daily_rent * data['duration'],
    )


@transaction.atomic
def change_status(booking_id, new_status, user=None):
    """Changes a booking's status. Pass the user to limit it to their own bookings."""
    bookings = Booking.objects.select_for_update()
    if user is not None:
        bookings = bookings.filter(user=user)
    booking = bookings.get(id=booking_id)

    # Closing a booking frees the vehicle, and someone else may have it by now.
    if booking.status in CLOSED:
        raise BookingError(f'This booking is already {booking.status.lower()}.')

    booking.status = new_status
    booking.save(update_fields=['status', 'updated_at'])
    if new_status in CLOSED:
        Vehicle.objects.filter(id=booking.vehicle_id).update(availability_status=True)
    return booking
