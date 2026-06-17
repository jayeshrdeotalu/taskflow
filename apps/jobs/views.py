from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Count, Q, Avg, F, ExpressionWrapper, DurationField
from django.utils import timezone
from decimal import Decimal

from apps.jobs.models import Job, JobStatus, JobLog
from apps.jobs.serializers import (
    JobSerializer,
    JobCreateSerializer,
    JobDetailSerializer,
    JobStatusSerializer,
    JobStatsSerializer,
)
from tasks.job_tasks import process_job_task


class JobViewSet(viewsets.ModelViewSet):
    """ViewSet for managing jobs."""
    
    permission_classes = [IsAuthenticated]
    serializer_class = JobSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'job_type']
    search_fields = ['job_name', 'job_type']
    ordering_fields = ['created_at', 'priority', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return jobs for the current user."""
        return Job.objects.filter(owner=self.request.user)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return JobCreateSerializer
        elif self.action == 'retrieve':
            return JobDetailSerializer
        elif self.action == 'status':
            return JobStatusSerializer
        return JobSerializer
    
    def perform_create(self, serializer):
        """Create job and queue it for processing."""
        job = serializer.save(owner=self.request.user)
        
        # Queue the job for processing
        process_job_task.apply_async(
            args=(job.id,),
            priority=self._get_celery_priority(job.priority)
        )
        
        # Log job creation
        JobLog.objects.create(
            job=job,
            action='created',
            message=f"Job {job.job_name} created successfully"
        )
    
    def create(self, request, *args, **kwargs):
        """Create a new job."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        job = serializer.instance
        return Response(
            {
                'message': 'Job created successfully',
                'job': JobSerializer(job).data,
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """Get the status of a specific job."""
        job = self.get_object()
        serializer = JobStatusSerializer(job)
        return Response(serializer.data)
    
    @action(detail=True, methods=['delete'])
    def cancel(self, request, pk=None):
        """Cancel a pending job."""
        job = self.get_object()
        
        if job.status != JobStatus.PENDING:
            return Response(
                {
                    'error': f'Cannot cancel job in {job.status} status',
                    'current_status': job.status,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        job.status = JobStatus.FAILED
        job.error_message = 'Job cancelled by user'
        job.completed_at = timezone.now()
        job.save()
        
        # Log cancellation
        JobLog.objects.create(
            job=job,
            action='failed',
            message="Job cancelled by user"
        )
        
        return Response(
            {
                'message': 'Job cancelled successfully',
                'job': JobSerializer(job).data,
            }
        )
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get job statistics for the current user."""
        queryset = self.get_queryset()
        
        total_jobs = queryset.count()
        successful_jobs = queryset.filter(status=JobStatus.COMPLETED).count()
        failed_jobs = queryset.filter(status=JobStatus.FAILED).count()
        pending_jobs = queryset.filter(status=JobStatus.PENDING).count()
        processing_jobs = queryset.filter(status=JobStatus.PROCESSING).count()
        
        # Calculate average processing time
        completed_jobs = queryset.filter(
            status=JobStatus.COMPLETED,
            started_at__isnull=False,
            completed_at__isnull=False
        )
        
        avg_processing_time = 0.0
        total_processing_time = 0.0
        
        if completed_jobs.exists():
            from django.db.models import F, ExpressionWrapper, DurationField, Avg
            from datetime import timedelta
            
            time_diff = ExpressionWrapper(
                F('completed_at') - F('started_at'),
                output_field=DurationField()
            )
            
            avg_result = completed_jobs.aggregate(
                avg_time=Avg(time_diff)
            )
            
            if avg_result['avg_time']:
                avg_processing_time = avg_result['avg_time'].total_seconds()
            
            total_time = timedelta()
            for job in completed_jobs:
                if job.processing_time:
                    total_time += timezone.timedelta(seconds=job.processing_time)
            total_processing_time = total_time.total_seconds()
        
        data = {
            'total_jobs': total_jobs,
            'successful_jobs': successful_jobs,
            'failed_jobs': failed_jobs,
            'pending_jobs': pending_jobs,
            'processing_jobs': processing_jobs,
            'average_processing_time': round(avg_processing_time, 2),
            'total_processing_time': round(total_processing_time, 2),
        }
        
        serializer = JobStatsSerializer(data)
        return Response(serializer.data)
    
    @staticmethod
    def _get_celery_priority(priority):
        """Convert job priority to Celery priority."""
        priority_map = {
            'high': 10,
            'medium': 5,
            'low': 1,
        }
        return priority_map.get(priority, 5)
