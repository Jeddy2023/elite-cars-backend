from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import BookingSerializer, CreateBookingSerializer, UpdateBookingStatusSerializer
from .models import Booking
from .services import BookingError, change_status, create_booking

class CreateBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateBookingSerializer(data=request.data)
        if serializer.is_valid():
            try:
                booking = create_booking(request.user, serializer.validated_data)
            except BookingError as error:
                return Response({"message": str(error)}, status=status.HTTP_400_BAD_REQUEST)

            return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)

        first_error = next(iter(serializer.errors.values()))[0] if serializer.errors else "An error occurred"
        return Response({
            'message': first_error 
        }, status=status.HTTP_400_BAD_REQUEST)

class GetUserBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bookings = Booking.objects.filter(user=request.user)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class GetBookingByIdView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, booking_id):
        try:
            booking = Booking.objects.get(id=booking_id, user=request.user)
        except Booking.DoesNotExist:
            return Response({"message": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = BookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)

class GetAllBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.role == 'admin':
            return Response({"message": "You do not have permission to view all bookings."}, status=status.HTTP_403_FORBIDDEN)
        
        bookings = Booking.objects.all()
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class UpdateBookingStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, booking_id):
        if not request.user.role == 'admin':
            return Response({"message": "You do not have permission to update booking status."}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = UpdateBookingStatusSerializer(data=request.data)
        if serializer.is_valid():
            try:
                change_status(booking_id, serializer.validated_data['status'])
            except Booking.DoesNotExist:
                return Response({"message": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)
            except BookingError as error:
                return Response({"message": str(error)}, status=status.HTTP_400_BAD_REQUEST)

            return Response({"message": "Booking status updated successfully"}, status=status.HTTP_200_OK)

        first_error = next(iter(serializer.errors.values()))[0] if serializer.errors else "An error occurred"
        return Response({
            'message': first_error
        }, status=status.HTTP_400_BAD_REQUEST)

class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        try:
            change_status(booking_id, 'Cancelled', user=request.user)
        except Booking.DoesNotExist:
            return Response({"message": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)
        except BookingError:
            return Response({"message": "Cannot cancel this booking"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "Booking cancelled successfully"}, status=status.HTTP_200_OK)
