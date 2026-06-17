from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone


User = get_user_model()


class JobPriority(models.TextChoices):
    LOW = 'low', 'Low'
    MEDIUM = 'medium', 'Medium'
    HIGH = 'high', 'High'


class JobStatus(models.TextChoices):
    PENDING = 'pending', 'Pending'
    QUEUED = 'queued', 'Queued'
    PROCESSING = 'processing', 'Processing'
    COMPLETED = 'completed', 'Completed'
    FAILED = 'failed', 'Failed'


class JobType(models.TextChoices):
    GENERATE_REPORT = 'generate_report', 'Generate Report'
    SEND_EMAIL = 'send_email', 'Send Email'
    PROCESS_IMAGE = 'process_image', 'Process Image Metadata'
    DATA_CLEANUP = 'data_cleanup', 'Data Cleanup Task'
    CUSTOM = 'custom', 'Custom Task'


class Job(models.Model):
    """Model to store job/task information."""
    
    # Basic Information
    id = models.AutoField(primary_key=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobs')
    job_name = models.CharField(max_length=255)
    job_type = models.CharField(
        max_length=50,
        choices=JobType.choices,
        default=JobType.CUSTOM
    )
    
    # Payload and Configuration
    payload = models.JSONField(default=dict, help_text="Input data for the job")
    priority = models.CharField(
        max_length=10,
        choices=JobPriority.choices,
        default=JobPriority.MEDIUM
    )
    
    # Status and Tracking
    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.PENDING
    )
    retry_count = models.IntegerField(default=0)
    celery_task_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="ID of the Celery task"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    # Error Handling
    error_message = models.TextField(blank=True, null=True)
    result = models.JSONField(default=dict, blank=True, help_text="Output of the completed job")
    
    class Meta:
        db_table = 'jobs_job'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner', 'created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['priority', 'status']),
            models.Index(fields=['celery_task_id']),
        ]
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
    
    def __str__(self):
        return f"{self.job_name} - {self.status}"
    
    @property
    def processing_time(self):
        """Calculate processing time in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    @property
    def is_completed(self):
        return self.status == JobStatus.COMPLETED
    
    @property
    def is_failed(self):
        return self.status == JobStatus.FAILED
    
    @property
    def is_processing(self):
        return self.status == JobStatus.PROCESSING
    
    def can_retry(self, max_retries):
        """Check if job can be retried."""
        return self.retry_count < max_retries and self.is_failed


class JobLog(models.Model):
    """Model to store detailed logs for each job."""
    
    JOB_ACTIONS = [
        ('created', 'Job Created'),
        ('queued', 'Job Queued'),
        ('started', 'Job Started'),
        ('progressed', 'Job Progress'),
        ('completed', 'Job Completed'),
        ('failed', 'Job Failed'),
        ('retrying', 'Job Retrying'),
    ]
    
    id = models.AutoField(primary_key=True)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=20, choices=JOB_ACTIONS)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'jobs_job_log'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['job', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.job.job_name} - {self.action}"
