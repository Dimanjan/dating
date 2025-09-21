import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from factory import Faker, SubFactory
from factory.django import DjangoModelFactory
from .models import Profile, Photo, Preference

User = get_user_model()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    email = Faker('email')
    username = Faker('user_name')
    gender = 'F'
    user_type = 'foreign_woman'
    password = 'testpass123'


class ProfileFactory(DjangoModelFactory):
    class Meta:
        model = Profile

    user = SubFactory(UserFactory)
    first_name = Faker('first_name')
    last_name = Faker('last_name')
    country = 'USA'
    city = 'New York'
    bio = Faker('text', max_nb_chars=200)


class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )

    def test_profile_creation(self):
        profile = Profile.objects.create(
            user=self.user,
            first_name='Jane',
            last_name='Doe',
            country='USA',
            city='New York',
            bio='Test bio'
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.first_name, 'Jane')
        self.assertEqual(profile.last_name, 'Doe')
        self.assertEqual(profile.country, 'USA')
        self.assertEqual(profile.city, 'New York')
        self.assertTrue(profile.is_profile_complete)

    def test_profile_incomplete(self):
        profile = Profile.objects.create(
            user=self.user,
            first_name='Jane',
            last_name='Doe',
            country='',
            city='New York'
        )
        self.assertFalse(profile.is_profile_complete)

    def test_profile_str_representation(self):
        profile = Profile.objects.create(
            user=self.user,
            first_name='Jane',
            last_name='Doe',
            country='USA',
            city='New York'
        )
        expected = 'Jane Doe (test@example.com)'
        self.assertEqual(str(profile), expected)


class PhotoModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )

    def test_photo_creation(self):
        photo = Photo.objects.create(
            user=self.user,
            caption='Test photo'
        )
        self.assertEqual(photo.user, self.user)
        self.assertEqual(photo.caption, 'Test photo')
        self.assertFalse(photo.is_primary)

    def test_primary_photo_uniqueness(self):
        photo1 = Photo.objects.create(
            user=self.user,
            caption='Photo 1',
            is_primary=True
        )
        photo2 = Photo.objects.create(
            user=self.user,
            caption='Photo 2',
            is_primary=True
        )
        
        photo1.refresh_from_db()
        photo2.refresh_from_db()
        
        self.assertFalse(photo1.is_primary)
        self.assertTrue(photo2.is_primary)


class PreferenceModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )

    def test_preference_creation(self):
        preference = Preference.objects.create(
            user=self.user,
            min_age=25,
            max_age=35,
            education_preference='bachelor'
        )
        self.assertEqual(preference.user, self.user)
        self.assertEqual(preference.min_age, 25)
        self.assertEqual(preference.max_age, 35)
        self.assertEqual(preference.education_preference, 'bachelor')


class ProfileAPITest(APITestCase):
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

    def test_create_profile(self):
        url = reverse('profile-list-create')
        data = {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'country': 'USA',
            'city': 'New York',
            'bio': 'Test bio'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['first_name'], 'Jane')
        self.assertEqual(response.data['user'], self.user.id)

    def test_get_profiles_list(self):
        # Create a Nepalese man profile to show to foreign women
        nepalese_user = User.objects.create_user(
            email='nepalese@example.com',
            username='nepaleseuser',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )
        Profile.objects.create(
            user=nepalese_user,
            first_name='John',
            last_name='Doe',
            country='Nepal',
            city='Kathmandu'
        )

        url = reverse('profile-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_get_profile_detail(self):
        profile = Profile.objects.create(
            user=self.user,
            first_name='Jane',
            last_name='Doe',
            country='USA',
            city='New York'
        )

        url = reverse('profile-detail', kwargs={'pk': profile.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], 'Jane')

    def test_update_profile(self):
        profile = Profile.objects.create(
            user=self.user,
            first_name='Jane',
            last_name='Doe',
            country='USA',
            city='New York'
        )

        url = reverse('profile-detail', kwargs={'pk': profile.id})
        data = {'bio': 'Updated bio'}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['bio'], 'Updated bio')

    def test_unauthorized_access(self):
        self.client.credentials()
        url = reverse('profile-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class PreferenceAPITest(APITestCase):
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

    def test_get_preferences(self):
        url = reverse('preference')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should create default preferences if none exist
        self.assertIn('min_age', response.data)

    def test_update_preferences(self):
        url = reverse('preference')
        data = {
            'min_age': 25,
            'max_age': 35,
            'education_preference': 'bachelor'
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['min_age'], 25)
        self.assertEqual(response.data['max_age'], 35)
        self.assertEqual(response.data['education_preference'], 'bachelor')
