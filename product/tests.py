from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Product


class UserAuthenticationTests(APITestCase):
    def test_registration_creates_user_and_returns_token(self):
        response = self.client.post(
            '/api/register/',
            {
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password': 'J9!safe-passphrase-47',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user']['username'], 'newuser')
        self.assertNotIn('password', response.data['user'])
        user = get_user_model().objects.get(username='newuser')
        self.assertTrue(user.check_password('J9!safe-passphrase-47'))
        self.assertEqual(response.data['token'], Token.objects.get(user=user).key)

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            '/api/register/',
            {'username': 'newuser', 'password': 'password'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(get_user_model().objects.filter(username='newuser').exists())

    def test_token_endpoint_authenticates_registered_user(self):
        user = get_user_model().objects.create_user(
            username='existinguser',
            password='J9!safe-passphrase-47',
        )
        token = Token.objects.create(user=user)

        response = self.client.post(
            '/api/token/',
            {'username': 'existinguser', 'password': 'J9!safe-passphrase-47'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['token'], token.key)

    def test_product_crud_requires_authentication_and_allows_authenticated_users(self):
        product = Product.objects.create(
            product_name='Starter product',
            product_code='starter-001',
            category='General',
            price='10.00',
            stock_quantity=5,
        )
        products_url = '/api/products/'
        detail_url = f'{products_url}{product.pk}/'
        create_data = {
            'product_name': 'New product',
            'product_code': 'new-001',
            'category': 'General',
            'price': '12.50',
            'stock_quantity': 8,
        }
        update_data = {
            'product_name': 'Updated product',
            'product_code': 'updated-001',
            'category': 'General',
            'price': '12.50',
            'stock_quantity': 8,
        }

        unauthenticated_responses = [
            self.client.get(products_url),
            self.client.post(products_url, create_data, format='json'),
            self.client.get(detail_url),
            self.client.put(detail_url, update_data, format='json'),
            self.client.patch(detail_url, {'price': '11.00'}, format='json'),
            self.client.delete(detail_url),
        ]
        self.assertTrue(
            all(
                response.status_code == status.HTTP_401_UNAUTHORIZED
                for response in unauthenticated_responses
            )
        )

        user = get_user_model().objects.create_user(
            username='authenticateduser',
            password='J9!safe-passphrase-47',
        )
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

        self.assertEqual(self.client.get(products_url).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)
        create_response = self.client.post(products_url, create_data, format='json')
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            self.client.put(detail_url, update_data, format='json').status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(detail_url, {'price': '11.00'}, format='json').status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )
