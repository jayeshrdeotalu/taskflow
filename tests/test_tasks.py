import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model
from celery.exceptions import MaxRetriesExceededError

from apps.jobs.models import Job, JobStatus, JobType
from tasks.job_tasks import (
    process_job_task,
    generate_report,
    send_email_task,
    process_image_metadata,
)

User = get_user_model()


class JobTaskTest(TestCase):
    """Test cases for Celery job tasks."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_generate_report_task(self):
        """Test generate_report task."""
        payload = {
            'title': 'Test Report',
            'data_points': 100
        }
        
        result = generate_report(payload)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['title'], 'Test Report')
        self.assertEqual(result['status'], 'completed')
        self.assertIn('report_id', result)
        self.assertIn('generated_at', result)
    
    def test_send_email_task(self):
        """Test send_email_task."""
        payload = {
            'to': 'user@example.com',
            'subject': 'Test Email'
        }
        
        result = send_email_task(payload)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['to'], 'user@example.com')
        self.assertEqual(result['status'], 'sent')
        self.assertIn('message_id', result)
    
    def test_process_image_metadata_task(self):
        """Test process_image_metadata task."""
        payload = {
            'filename': 'test.jpg',
            'format': 'JPEG'
        }
        
        result = process_image_metadata(payload)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], 'test.jpg')
        self.assertEqual(result['status'], 'processed')
        self.assertIn('width', result)
        self.assertIn('height', result)
    
    def test_process_job_task_success(self):
        """Test process_job_task with successful completion."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={'title': 'Test'},
            status=JobStatus.PENDING
        )
        
        # Process the job
        result = process_job_task(job.id)
        
        # Verify job was completed
        job.refresh_from_db()
        self.assertEqual(job.status, JobStatus.COMPLETED)
        self.assertIsNotNone(job.completed_at)
        self.assertIsNone(job.error_message)
        
        # Verify result
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['job_id'], job.id)
    
    def test_process_job_task_not_found(self):
        """Test process_job_task with non-existent job."""
        result = process_job_task(9999)
        
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['message'], 'Job not found')
    
    def test_job_logging_on_completion(self):
        """Test that job completion is logged."""
        job = Job.objects.create(
            owner=self.user,
            job_name='Test Job',
            job_type=JobType.GENERATE_REPORT,
            payload={},
            status=JobStatus.PENDING
        )
        
        process_job_task(job.id)
        
        # Check logs
        logs = job.logs.all()
        self.assertGreater(logs.count(), 0)
        
        # Should have at least created and completed logs
        actions = [log.action for log in logs]
        self.assertIn('created', actions)
        self.assertIn('completed', actions)
