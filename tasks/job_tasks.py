from celery import shared_task
from django.utils import timezone
import logging
import time
import random
import json

from apps.jobs.models import Job, JobStatus, JobLog

logger = logging.getLogger('celery')


@shared_task(bind=True, max_retries=3)
def process_job_task(self, job_id):
    """Process a job asynchronously."""
    try:
        job = Job.objects.get(id=job_id)
        
        # Log: Job started
        job.status = JobStatus.PROCESSING
        job.started_at = timezone.now()
        job.celery_task_id = self.request.id
        job.save()
        
        JobLog.objects.create(
            job=job,
            action='started',
            message=f"Job processing started - Task ID: {self.request.id}"
        )
        
        logger.info(f"Processing job {job_id}: {job.job_name}")
        
        # Process the job based on its type
        result = execute_job_logic(job)
        
        # Update job with result
        job.result = result
        job.status = JobStatus.COMPLETED
        job.completed_at = timezone.now()
        job.save()
        
        # Log: Job completed
        JobLog.objects.create(
            job=job,
            action='completed',
            message=f"Job completed successfully",
        )
        
        logger.info(f"Job {job_id} completed successfully")
        return {'status': 'success', 'job_id': job_id, 'result': result}
    
    except Job.DoesNotExist:
        logger.error(f"Job {job_id} not found")
        return {'status': 'error', 'message': 'Job not found'}
    
    except Exception as exc:
        logger.error(f"Error processing job {job_id}: {str(exc)}")
        
        # Update retry count
        job = Job.objects.get(id=job_id)
        job.retry_count += 1
        
        if job.retry_count >= 3:
            # Max retries reached, mark as failed
            job.status = JobStatus.FAILED
            job.error_message = str(exc)
            job.completed_at = timezone.now()
            job.save()
            
            JobLog.objects.create(
                job=job,
                action='failed',
                message=f"Job failed after {job.retry_count} retries: {str(exc)}"
            )
            
            logger.error(f"Job {job_id} failed after {job.retry_count} retries")
            return {'status': 'failed', 'job_id': job_id, 'error': str(exc)}
        else:
            # Retry the job
            job.status = JobStatus.PENDING
            job.save()
            
            JobLog.objects.create(
                job=job,
                action='retrying',
                message=f"Job retry {job.retry_count}/3"
            )
            
            # Retry with exponential backoff
            retry_delay = 2 ** job.retry_count  # 2, 4, 8 seconds
            raise self.retry(exc=exc, countdown=retry_delay)


def execute_job_logic(job):
    """Execute the actual job logic based on job type."""
    
    logger.info(f"Executing job logic for: {job.job_type}")
    
    if job.job_type == 'generate_report':
        return generate_report(job.payload)
    elif job.job_type == 'send_email':
        return send_email_task(job.payload)
    elif job.job_type == 'process_image':
        return process_image_metadata(job.payload)
    elif job.job_type == 'data_cleanup':
        return data_cleanup_task(job.payload)
    else:
        return process_custom_task(job.payload)


def generate_report(payload):
    """Generate a dummy report."""
    logger.info(f"Generating report with payload: {payload}")
    
    # Simulate processing time
    processing_duration = random.uniform(2, 5)
    time.sleep(processing_duration)
    
    report_data = {
        'report_id': random.randint(1000, 9999),
        'title': payload.get('title', 'Untitled Report'),
        'data_points': payload.get('data_points', 100),
        'generated_at': timezone.now().isoformat(),
        'status': 'completed'
    }
    
    logger.info(f"Report generated: {report_data}")
    return report_data


def send_email_task(payload):
    """Send a dummy email."""
    logger.info(f"Sending email with payload: {payload}")
    
    # Simulate email sending
    processing_duration = random.uniform(1, 3)
    time.sleep(processing_duration)
    
    email_result = {
        'to': payload.get('to', 'user@example.com'),
        'subject': payload.get('subject', 'No Subject'),
        'sent_at': timezone.now().isoformat(),
        'status': 'sent',
        'message_id': f"msg_{random.randint(10000, 99999)}"
    }
    
    logger.info(f"Email sent: {email_result}")
    return email_result


def process_image_metadata(payload):
    """Process image metadata."""
    logger.info(f"Processing image metadata: {payload}")
    
    # Simulate image processing
    processing_duration = random.uniform(3, 8)
    time.sleep(processing_duration)
    
    image_metadata = {
        'filename': payload.get('filename', 'image.jpg'),
        'width': random.randint(800, 2000),
        'height': random.randint(600, 1500),
        'format': payload.get('format', 'JPEG'),
        'file_size_kb': random.randint(100, 5000),
        'processed_at': timezone.now().isoformat(),
        'status': 'processed'
    }
    
    logger.info(f"Image metadata processed: {image_metadata}")
    return image_metadata


def data_cleanup_task(payload):
    """Perform data cleanup."""
    logger.info(f"Performing data cleanup: {payload}")
    
    # Simulate cleanup
    processing_duration = random.uniform(5, 10)
    time.sleep(processing_duration)
    
    cleanup_result = {
        'records_cleaned': random.randint(100, 10000),
        'records_deleted': random.randint(10, 1000),
        'errors_fixed': random.randint(5, 500),
        'cleaned_at': timezone.now().isoformat(),
        'status': 'completed'
    }
    
    logger.info(f"Data cleanup completed: {cleanup_result}")
    return cleanup_result


def process_custom_task(payload):
    """Process a custom task."""
    logger.info(f"Processing custom task: {payload}")
    
    # Simulate custom processing
    processing_duration = random.uniform(2, 6)
    time.sleep(processing_duration)
    
    custom_result = {
        'task_type': payload.get('task_type', 'custom'),
        'input_data': payload,
        'processed_at': timezone.now().isoformat(),
        'status': 'completed',
        'output': f"Processed: {json.dumps(payload)}"
    }
    
    logger.info(f"Custom task processed: {custom_result}")
    return custom_result
