import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from factory import Faker, SubFactory
from factory.django import DjangoModelFactory
from .models import Match, Message, Like, View, Report
from profiles.models import Profile

User = get_user_model()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    email = Faker('email')
    username = Faker('user_name')
    gender = 'F'
    user_type = 'foreign_woman'
    password = 'testpass123'


class MatchModelTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            username='user1',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            username='user2',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )

    def test_match_creation(self):
        match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='pending'
        )
        self.assertEqual(match.user1, self.user1)
        self.assertEqual(match.user2, self.user2)
        self.assertEqual(match.status, 'pending')

    def test_match_str_representation(self):
        match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='pending'
        )
        expected = 'user1@example.com -> user2@example.com (pending)'
        self.assertEqual(str(match), expected)


class MessageModelTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            username='user1',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            username='user2',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )
        self.match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='accepted'
        )

    def test_message_creation(self):
        message = Message.objects.create(
            match=self.match,
            sender=self.user1,
            content='Hello!'
        )
        self.assertEqual(message.match, self.match)
        self.assertEqual(message.sender, self.user1)
        self.assertEqual(message.content, 'Hello!')
        self.assertFalse(message.is_read)


class LikeModelTest(TestCase):
    def setUp(self):
        self.liker = User.objects.create_user(
            email='liker@example.com',
            username='liker',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.liked = User.objects.create_user(
            email='liked@example.com',
            username='liked',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )

    def test_like_creation(self):
        like = Like.objects.create(
            liker=self.liker,
            liked=self.liked
        )
        self.assertEqual(like.liker, self.liker)
        self.assertEqual(like.liked, self.liked)

    def test_like_str_representation(self):
        like = Like.objects.create(
            liker=self.liker,
            liked=self.liked
        )
        expected = 'liker@example.com likes liked@example.com'
        self.assertEqual(str(like), expected)


class MatchAPITest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            username='user1',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            username='user2',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )
        self.token = Token.objects.create(user=self.user1)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_match(self):
        url = reverse('match-create')
        data = {'user2': self.user2.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user1'], self.user1.id)
        self.assertEqual(response.data['user2'], self.user2.id)
        self.assertEqual(response.data['status'], 'pending')

    def test_create_match_with_self(self):
        url = reverse('match-create')
        data = {'user2': self.user1.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_respond_to_match_accept(self):
        match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='pending'
        )
        
        # Switch to user2's token
        self.token2 = Token.objects.create(user=self.user2)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token2.key)
        
        url = reverse('match-respond', kwargs={'match_id': match.id})
        data = {'action': 'accept'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'accepted')

    def test_respond_to_match_reject(self):
        match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='pending'
        )
        
        # Switch to user2's token
        self.token2 = Token.objects.create(user=self.user2)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token2.key)
        
        url = reverse('match-respond', kwargs={'match_id': match.id})
        data = {'action': 'reject'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'rejected')

    def test_get_matches(self):
        Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='accepted'
        )
        
        url = reverse('match-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class MessageAPITest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@example.com',
            username='user1',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.user2 = User.objects.create_user(
            email='user2@example.com',
            username='user2',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )
        self.match = Match.objects.create(
            user1=self.user1,
            user2=self.user2,
            status='accepted'
        )
        self.token = Token.objects.create(user=self.user1)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_send_message(self):
        url = reverse('message-list-create', kwargs={'match_id': self.match.id})
        data = {'content': 'Hello!'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['content'], 'Hello!')
        self.assertEqual(response.data['sender'], self.user1.id)

    def test_get_messages(self):
        Message.objects.create(
            match=self.match,
            sender=self.user1,
            content='Hello!'
        )
        
        url = reverse('message-list-create', kwargs={'match_id': self.match.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['content'], 'Hello!')


class ReportAPITest(APITestCase):
    def setUp(self):
        self.reporter = User.objects.create_user(
            email='reporter@example.com',
            username='reporter',
            password='testpass123',
            gender='F',
            user_type='foreign_woman'
        )
        self.reported_user = User.objects.create_user(
            email='reported@example.com',
            username='reported',
            password='testpass123',
            gender='M',
            user_type='nepalese_man'
        )
        self.token = Token.objects.create(user=self.reporter)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_report(self):
        url = reverse('report-create')
        data = {
            'reported_user': self.reported_user.id,
            'reason': 'inappropriate_content',
            'description': 'Test report'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['reporter'], self.reporter.id)
        self.assertEqual(response.data['reported_user'], self.reported_user.id)
        self.assertEqual(response.data['reason'], 'inappropriate_content')
