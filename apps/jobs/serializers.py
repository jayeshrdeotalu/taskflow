from rest_framework import serializers
from apps.jobs.models import Job, JobLog, JobStatus, JobType, JobPriority


class JobLogSerializer(serializers.ModelSerializer):
    """Serializer for job logs."""
    
    class Meta:
        model = JobLog
        fields = ('id', 'action', 'message', 'timestamp')
        read_only_fields = ('id', 'timestamp')


class JobSerializer(serializers.ModelSerializer):
    """Serializer for creating and retrieving jobs."""
    
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    processing_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = (
            'id',
            'owner_username',
            'job_name',
            'job_type',
            'payload',
            'priority',
            'status',
            'retry_count',
            'error_message',
            'result',
            'created_at',
            'started_at',
            'completed_at',
            'processing_time',
        )
        read_only_fields = (
            'id',
            'owner_username',
            'status',
            'retry_count',
            'error_message',
            'result',
            'celery_task_id',
            'created_at',
            'started_at',
            'completed_at',
        )
    
    def get_processing_time(self, obj):
        return obj.processing_time


class JobCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new jobs."""
    
    class Meta:
        model = Job
        fields = ('job_name', 'job_type', 'payload', 'priority')
    
    def validate_job_type(self, value):
        if value not in JobType.values:
            raise serializers.ValidationError(
                f"Invalid job type. Must be one of: {', '.join(JobType.values)}"
            )
        return value
    
    def validate_priority(self, value):
        if value not in JobPriority.values:
            raise serializers.ValidationError(
                f"Invalid priority. Must be one of: {', '.join(JobPriority.values)}"
            )
        return value


class JobDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed job information with logs."""
    
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    logs = JobLogSerializer(many=True, read_only=True)
    processing_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = (
            'id',
            'owner_username',
            'job_name',
            'job_type',
            'payload',
            'priority',
            'status',
            'retry_count',
            'error_message',
            'result',
            'celery_task_id',
            'created_at',
            'started_at',
            'completed_at',
            'processing_time',
            'logs',
        )
        read_only_fields = (
            'id',
            'owner_username',
            'status',
            'retry_count',
            'error_message',
            'result',
            'celery_task_id',
            'created_at',
            'started_at',
            'completed_at',
            'logs',
        )
    
    def get_processing_time(self, obj):
        return obj.processing_time


class JobStatusSerializer(serializers.ModelSerializer):
    """Serializer for checking job status."""
    
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    processing_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = (
            'id',
            'job_name',
            'status',
            'owner_username',
            'created_at',
            'started_at',
            'completed_at',
            'processing_time',
            'retry_count',
        )
        read_only_fields = (
            'id',
            'job_name',
            'status',
            'owner_username',
            'created_at',
            'started_at',
            'completed_at',
            'retry_count',
        )
    
    def get_processing_time(self, obj):
        return obj.processing_time


class JobStatsSerializer(serializers.Serializer):
    """Serializer for job statistics."""
    
    total_jobs = serializers.IntegerField()
    successful_jobs = serializers.IntegerField()
    failed_jobs = serializers.IntegerField()
    pending_jobs = serializers.IntegerField()
    processing_jobs = serializers.IntegerField()
    average_processing_time = serializers.FloatField()
    total_processing_time = serializers.FloatField()
