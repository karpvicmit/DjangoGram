import pytest
from core.models import User, Profile

@pytest.mark.django_db
def test_create_profile_signal():
    """When a user is created, an associated profile is created."""
    user = User.objects.create_user(username='testuser', email='test@example.com', password='testpass',
                                    first_name='Test', last_name='User')
    profile = Profile.objects.get(user=user)
    assert profile.full_name == 'Test User'
    assert profile.bio == ''


@pytest.mark.django_db
def test_create_profile_signal_no_name():
    """If the user does not have a name, the profile is created with an empty full_name."""
    user = User.objects.create_user(username='testuser2', email='test2@example.com', password='testpass')
    profile = Profile.objects.get(user=user)
    assert profile.full_name == ''
    assert profile.bio == ''
