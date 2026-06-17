import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.jobs.models import Job, JobStatus, JobType, JobPriority, JobLog

User = get_user_model()


class UserModelTest(TestCase):
    """Test cases for User model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_create_user(self):
        """Test creating a user."""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
    
    def test_user_str(self):
        """Test user string representation."""
        self.assertEqual(str(self.user), 'testuser')


class JobModelTest(TestCase):
    """Test cases for Job model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={'test': 'data'},
            priority=JobPriority.MEDIUM,
            status=JobStatus.PENDING
        )
    
    def test_create_job(self):
        """Test creating a job."""
        self.assertEqual(self.job.owner, self.user)
        self.assertEqual(self.job.job_name, 'Test Job')
        self.assertEqual(self.job.status, JobStatus.PENDING)
    
    def test_job_str(self):
        """Test job string representation."""
        self.assertEqual(str(self.job), f"Test Job - {JobStatus.PENDING}")
    
    def test_job_is_completed(self):
        """Test is_completed property."""
        self.assertFalse(self.job.is_completed)
        self.job.status = JobStatus.COMPLETED
        self.assertTrue(self.job.is_completed)
    
    def test_job_is_failed(self):
        """Test is_failed property."""
        self.assertFalse(self.job.is_failed)
        self.job.status = JobStatus.FAILED
        self.assertTrue(self.job.is_failed)
    
    def test_job_can_retry(self):
        """Test can_retry method."""
        self.job.status = JobStatus.FAILED
        self.job.retry_count = 0
        self.assertTrue(self.job.can_retry(max_retries=3))
        
        self.job.retry_count = 3
        self.assertFalse(self.job.can_retry(max_retries=3))


class JobLogModelTest(TestCase):
    """Test cases for JobLog model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={'test': 'data'},
            priority=JobPriority.MEDIUM,
        )
        self.log = JobLog.objects.create(
            job=self.job,
            action='created',
            message='Job created successfully'
        )
    
    def test_create_job_log(self):
        """Test creating a job log."""
        self.assertEqual(self.log.job, self.job)
        self.assertEqual(self.log.action, 'created')
    
    def test_job_log_str(self):
        """Test job log string representation."""
        self.assertEqual(str(self.log), f"Test Job - created")
