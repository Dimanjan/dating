import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from factory import Faker, SubFactory
from factory.django import DjangoModelFactory

User = get_user_model()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    email = Faker('email')
    username = Faker('user_name')
    gender = 'F'
    user_type = 'foreign_woman'
    password = 'testpass123'


class UserModelTest(TestCase):
    def test_user_creation(self):
        user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.gender, 'F')
        self.assertEqual(user.user_type, 'foreign_woman')
        self.assertTrue(user.check_password('testpass123'))

    def test_user_age_property(self):
        from datetime import date, timedelta
        birth_date = date.today().replace(year=date.today().year - 25)
        user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman',
            date_of_birth=birth_date
        )
        self.assertEqual(user.age, 25)

    def test_user_str_representation(self):
        user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        expected = 'test@example.com (Foreign Woman)'
        self.assertEqual(str(user), expected)


class UserRegistrationAPITest(APITestCase):
    def test_user_registration_success(self):
        url = reverse('user-register')
        data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'gender': 'F',
            'user_type': 'foreign_woman'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['user']['email'], 'test@example.com')

    def test_user_registration_password_mismatch(self):
        url = reverse('user-register')
        data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'testpass123',
            'password_confirm': 'differentpass',
            'gender': 'F',
            'user_type': 'foreign_woman'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_registration_duplicate_email(self):
        User.objects.create_user(
            email='test@example.com',
            username='existinguser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        
        url = reverse('user-register')
        data = {
            'email': 'test@example.com',
            'username': 'newuser',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'gender': 'F',
            'user_type': 'foreign_woman'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserLoginAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )

    def test_user_login_success(self):
        url = reverse('user-login')
        data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('user', response.data)
        self.assertIn('token', response.data)

    def test_user_login_invalid_credentials(self):
        url = reverse('user-login')
        data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_login_nonexistent_user(self):
        url = reverse('user-login')
        data = {
            'email': 'nonexistent@example.com',
            'password': 'testpass123'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserProfileAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_get_current_user(self):
        url = reverse('current-user')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@example.com')

    def test_update_user_profile(self):
        url = reverse('user-profile')
        data = {
            'phone_number': '+1234567890',
            'date_of_birth': '1995-01-01'
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['phone_number'], '+1234567890')

    def test_unauthorized_access(self):
        self.client.credentials()
        url = reverse('current-user')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
