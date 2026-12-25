import re

from django.urls import get_resolver
from rest_framework.test import APITestCase

from users.models import CustomUser

PUBLIC = {
    'auth/register/', 'auth/login/',
    'auth/token/', 'auth/token/refresh/', 'auth/token/blacklist/',
    'vehicles/all/', 'vehicles/vehicle/<int:id>/',
}
SIGNED_IN = {
    'auth/logout/', 'auth/user-details/', 'auth/update-profile/',
    'bookings/create/', 'bookings/user-bookings/',
    'bookings/<int:booking_id>/', 'bookings/cancel/<int:booking_id>/',
}
ADMIN = {
    'auth/users/': 'get',
    'bookings/get-bookings-admin/': 'get',
    'bookings/update-status/<int:booking_id>/': 'put',
    'vehicles/create/': 'post',
    'vehicles/update/<int:pk>/': 'put',
    'vehicles/update-image/<int:pk>/images/<int:image_index>/': 'put',
    'vehicles/delete-images/<int:pk>/': 'delete',
    'vehicles/delete-vehicle/<int:pk>/': 'delete',
}


def api_routes():
    for group in get_resolver().url_patterns:
        prefix = str(group.pattern)
        if prefix.startswith('api/v1/'):
            for route in group.url_patterns:
                yield prefix.removeprefix('api/v1/') + str(route.pattern)


def url(route):
    return '/api/v1/' + re.sub(r'<int:\w+>', '1', route)


class AccessRulesTest(APITestCase):
    def test_every_route_has_an_access_rule(self):
        self.assertEqual(set(api_routes()), PUBLIC | SIGNED_IN | set(ADMIN))

    def test_private_routes_need_sign_in(self):
        for route in SIGNED_IN | set(ADMIN):
            with self.subTest(route):
                self.assertEqual(self.client.get(url(route)).status_code, 401)

    def test_admin_routes_refuse_customers(self):
        self.client.force_authenticate(CustomUser.objects.create_user('ada@example.com', 'Example!Pass1'))
        for route, method in ADMIN.items():
            with self.subTest(route):
                self.assertEqual(getattr(self.client, method)(url(route)).status_code, 403)
