import os
import django
import pytest
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

@pytest.fixture
def authenticated_client():
    """Fixture providing an authenticated API client."""
    from django.contrib.auth import get_user_model
    from rest_framework.test import APIClient
    
    User = get_user_model()
    client = APIClient()
    user = User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )
    client.force_authenticate(user=user)
    return client, user

@pytest.fixture
def test_user():
    """Fixture providing a test user."""
    from django.contrib.auth import get_user_model
    
    User = get_user_model()
    user = User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )
    return user

@pytest.fixture
def test_job(test_user):
    """Fixture providing a test job."""
    from apps.jobs.models import Job, JobType
    
    job = Job.objects.create(
        owner=test_user,
        job_name='Test Job',
        job_type=JobType.GENERATE_REPORT,
        payload={'test': 'data'}
    )
    return job
