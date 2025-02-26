import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken
from core.models import User, Profile

@pytest.mark.django_db
class TestSignupView:

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:signup')

    def test_signup_success(self, client, url):
        # Define the data to be posted to the signup view
        data = {
            'username': 'test_user',
            'email': 'test_user@example.com',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }

        # Make a POST request to the signup view
        response = client.post(url, data, format='json')

        # Check that the response status is 201 Created
        assert response.status_code == status.HTTP_201_CREATED

        # Check that the response contains the expected keys
        assert 'user' in response.data
        assert 'refresh' in response.data
        assert 'access' in response.data

        # Check that the user is created in the database
        user = User.objects.get(username='test_user')
        assert user is not None
        assert user.email == 'test_user@example.com'

    def test_signup_missing_field(self, client, url):
        # Missing required 'username' field
        data = {
            'email': 'test_user@example.com',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

    def test_signup_invalid_email(self, client, url):
        # Invalid email format
        data = {
            'username': 'test_user',
            'email': 'invalid_email',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data

    def test_signup_duplicate_username(self, client, url):
        # First, create an existing user
        User.objects.create_user(
            username='existing_user',
            email='existing_user@example.com',
            password='password123'
        )

        # Try to signup with the same username
        data = {
            'username': 'existing_user',
            'email': 'new_user@example.com',
            'password': 'password123',
            'first_name': 'New',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

    def test_signup_missing_password(self, client, url):
        # Missing 'password' field
        data = {
            'username': 'test_user',
            'email': 'test_user@example.com',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data

@pytest.mark.django_db
class TestLoginView:

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:login')

    def test_login_success(self, client, url):
        # Create a user for testing
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='password123'
        )

        data = {
            'username': 'testuser',
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'refresh' in response.data
        assert 'access' in response.data

    def test_login_invalid_credentials(self, client, url):
        # Create a user for testing
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='password123'
        )

        # Define incorrect login data
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'non_field_errors' in response.data

    def test_login_missing_field(self, client, url):
        # Define login data with missing password
        data = {
            'username': 'testuser',
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data

    def test_login_non_existent_user(self, client, url):
        # Define login data for a non-existent user
        data = {
            'username': 'nonexistentuser',
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'non_field_errors' in response.data

    def test_login_missing_username(self, client, url):
        # Define login data with missing username
        data = {
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

@pytest.mark.django_db
class TestLogoutView:

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:logout')

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser',
                                        email='testuser@example.com',
                                        password='password123')

    @pytest.fixture
    def access_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    @pytest.fixture
    def refresh_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh)

    def test_logout_success(self, client, url, access_token, refresh_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Define the data to be posted to logout
        data = {
            'refresh': refresh_token
        }

        response = client.post(url, data, format='json')

        # Check that the response status is 205 Reset Content (successful logout)
        assert response.status_code == status.HTTP_205_RESET_CONTENT
        assert response.data['detail'] == 'You have successfully logged out.'

    def test_logout_invalid_token(self, client, url, access_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Define invalid refresh token data (not matching any valid token)
        invalid_refresh_token = "invalidrefresh12345"

        # Make a POST request to the logout view with an invalid refresh token
        response = client.post(url, {'refresh': invalid_refresh_token}, format='json')

        # Check that the response status is 400 Bad Request (invalid token)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['error'] == 'Invalid token.'

    def test_logout_missing_refresh_token(self, client, url, access_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Make a POST request to the logout view without providing the refresh token
        response = client.post(url, {}, format='json')

        # Check that the response status is 400 Bad Request (missing refresh token)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {"error": "Invalid token."}

    def test_logout_unauthorized_user(self, client, url):
        data = {"refresh": "some_invalid_token"}

        # Sending a POST request without authentication
        response = client.post(url, data, format='json')

        # Assert that the response status code is 401 Unauthorized
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data == {"detail": "Authentication credentials were not provided."}

@pytest.mark.django_db
class TestProfileView:

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser",
                                        password="password123",
                                        first_name="John",
                                        last_name="Doe",)

    @pytest.fixture
    def url(self, user):
        return reverse('api:profile', kwargs={'user_id': user.id})

    @pytest.fixture
    def profile(self, user):
        return Profile.objects.get(user=user)

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}


    def test_get_profile(self, client, user, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["user"] == user.id
        assert response.data["full_name"] == "John Doe"


    def test_update_profile(self, client, url, profile, headers):
        data = {
            "bio": "Updated test bio",
        }
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Profile updated successfully."
        profile.refresh_from_db()
        assert profile.bio == "Updated test bio"

    def test_delete_profile(self, client, url, profile, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Profile.objects.filter(user=profile.user).exists()
