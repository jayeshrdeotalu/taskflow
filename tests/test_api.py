import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.jobs.models import Job, JobStatus, JobType

User = get_user_model()


class JobAPITest(TestCase):
    """Test cases for Job API endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='testuser2',
            email='test2@example.com',
            password='testpass123'
        )
    
    def test_create_job(self):
        """Test creating a job."""
        self.client.force_authenticate(user=self.user)
        
        data = {
            'job_name': 'Test Job',
            'job_type': JobType.GENERATE_REPORT,
            'payload': {'test': 'data'},
            'priority': 'high'
        }
        
        response = self.client.post('/api/jobs/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['job']['job_name'], 'Test Job')
    
    def test_list_jobs(self):
        """Test listing jobs."""
        # Create jobs
        Job.objects.create(
            owner=self.user,
            job_name='Job 1',
            job_type=JobType.GENERATE_REPORT,
            payload={},
        )
        Job.objects.create(
            owner=self.user,
            job_name='Job 2',
            job_type=JobType.SEND_EMAIL,
            payload={},
        )
        Job.objects.create(
            owner=self.user2,
            job_name='Job 3',
            job_type=JobType.GENERATE_REPORT,
            payload={},
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/jobs/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # User should only see their jobs
        self.assertEqual(response.data['results'].__len__(), 2)
    
    def test_retrieve_job(self):
        """Test retrieving a specific job."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={'test': 'data'},
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/jobs/{job.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['job_name'], 'Test Job')
    
    def test_cannot_view_other_user_job(self):
        """Test that users cannot view other users' jobs."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
        )
        
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(f'/api/jobs/{job.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_job_stats(self):
        """Test getting job statistics."""
        # Create jobs with different statuses
        Job.objects.create(
            owner=self.user,
            job_name='Completed Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
            status=JobStatus.COMPLETED
        )
        Job.objects.create(
            owner=self.user,
            job_name='Failed Job',
            job_type=JobType.SEND_EMAIL,
            payload={},
            status=JobStatus.FAILED
        )
        Job.objects.create(
            owner=self.user,
            job_name='Pending Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
            status=JobStatus.PENDING
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/jobs/stats/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_jobs'], 3)
        self.assertEqual(response.data['successful_jobs'], 1)
        self.assertEqual(response.data['failed_jobs'], 1)
    
    def test_cancel_pending_job(self):
        """Test cancelling a pending job."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
            status=JobStatus.PENDING
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/jobs/{job.id}/cancel/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that job is marked as failed
        job.refresh_from_db()
        self.assertEqual(job.status, JobStatus.FAILED)
    
    def test_cannot_cancel_processing_job(self):
        """Test that processing jobs cannot be cancelled."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
            status=JobStatus.PROCESSING
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/jobs/{job.id}/cancel/')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class AuthAPITest(TestCase):
    """Test cases for authentication endpoints."""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_user_registration(self):
        """Test user registration."""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'SecurePass123!',
            'password2': 'SecurePass123!'
        }
        
        response = self.client.post('/api/auth/register/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_registration_password_mismatch(self):
        """Test registration with mismatched passwords."""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'SecurePass123!',
            'password2': 'DifferentPass123!'
        }
        
        response = self.client.post('/api/auth/register/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
