from rest_framework.test import APITestCase

from .models import CustomUser

PASSWORD = 'Example!Pass1'


class SignOutTest(APITestCase):
    def setUp(self):
        CustomUser.objects.create_user('ada@example.com', PASSWORD, full_name='Ada Obi')
        response = self.client.post('/api/v1/auth/login/', {'email': 'ada@example.com', 'password': PASSWORD})
        self.assertEqual(response.status_code, 200)
        self.refresh = response.data['refreshToken']
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['accessToken']}")

    def sign_out(self, refresh):
        return self.client.post('/api/v1/auth/logout/', {'refresh': refresh})

    def test_the_refresh_token_stops_working_after_sign_out(self):
        renew = lambda: self.client.post('/api/v1/auth/token/refresh/', {'refresh': self.refresh}).status_code
        self.assertEqual(renew(), 200)
        self.assertEqual(self.sign_out(self.refresh).status_code, 205)
        self.assertEqual(renew(), 401)

    def test_a_bad_token_is_refused(self):
        self.assertEqual(self.sign_out('not-a-token').status_code, 400)


class AccountTest(APITestCase):
    def test_nobody_can_sign_up_as_an_admin(self):
        response = self.client.post('/api/v1/auth/register/', {
            'full_name': 'Ada Obi', 'email': 'ada@example.com', 'phone_number': '08000000000',
            'password': PASSWORD, 'role': 'admin',
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(CustomUser.objects.get().role, 'user')

    def test_customers_cannot_make_themselves_admins(self):
        user = CustomUser.objects.create_user('ada@example.com', PASSWORD, full_name='Ada')
        self.client.force_authenticate(user)
        response = self.client.put('/api/v1/auth/update-profile/', {'full_name': 'Ada Obi', 'role': 'admin'})
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual((user.full_name, user.role), ('Ada Obi', 'user'))
