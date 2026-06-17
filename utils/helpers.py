"""Utility functions for job processing."""

from django.utils import timezone
from apps.jobs.models import JobLog


def create_job_log(job, action, message):
    """Create a log entry for a job."""
    return JobLog.objects.create(
        job=job,
        action=action,
        message=message
    )


def get_user_job_stats(user):
    """Get job statistics for a user."""
    from apps.jobs.models import Job, JobStatus
    
    jobs = Job.objects.filter(owner=user)
    
    total = jobs.count()
    completed = jobs.filter(status=JobStatus.COMPLETED).count()
    failed = jobs.filter(status=JobStatus.FAILED).count()
    pending = jobs.filter(status=JobStatus.PENDING).count()
    processing = jobs.filter(status=JobStatus.PROCESSING).count()
    
    return {
        'total_jobs': total,
        'completed_jobs': completed,
        'failed_jobs': failed,
        'pending_jobs': pending,
        'processing_jobs': processing,
        'success_rate': (completed / total * 100) if total > 0 else 0,
    }
