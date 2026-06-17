# Contributing to TaskFlow

## Development Setup

Follow the [SETUP_GUIDE.md](SETUP_GUIDE.md) for initial setup.

## Code Style

### Python
- Follow PEP 8
- Use meaningful variable names
- Max line length: 100 characters
- Use type hints where possible

```python
# Good
def create_job(job_name: str, payload: dict) -> Job:
    """Create a new job with validation."""
    job = Job.objects.create(
        owner=self.user,
        job_name=job_name,
        payload=payload,
    )
    return job

# Avoid
def create_job(name, data):
    return Job.objects.create(owner=self.user, job_name=name, payload=data)
```

### Django Models
- Use descriptive field names
- Add help_text to fields
- Use choices for enums
- Add appropriate indexes

```python
class Job(models.Model):
    job_name = models.CharField(
        max_length=255,
        help_text="Descriptive name for the job"
    )
    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.PENDING,
        db_index=True  # Index frequently queried fields
    )
```

### Django REST Framework Serializers
- Use explicit field definitions
- Add validators
- Document with docstrings

```python
class JobSerializer(serializers.ModelSerializer):
    """Serializer for job data."""
    
    owner_username = serializers.CharField(
        source='owner.username',
        read_only=True
    )
    
    class Meta:
        model = Job
        fields = ('id', 'job_name', 'owner_username', 'status')
```

## Testing Standards

### Test Coverage
- Minimum 70% coverage for new code
- 100% for critical business logic
- All public APIs must have tests

### Test Organization
```python
class JobModelTest(TestCase):
    """Test cases for Job model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(...)
    
    def test_job_creation(self):
        """Test creating a job."""
        job = Job.objects.create(...)
        self.assertEqual(job.status, 'pending')
```

### Test Naming
- Test methods start with `test_`
- Use descriptive names: `test_user_cannot_delete_other_user_job`
- Test both success and failure cases

## Celery Task Guidelines

### Task Definition
- Keep tasks simple and focused
- Set retry limits
- Log important events
- Handle exceptions gracefully

```python
@shared_task(bind=True, max_retries=3)
def process_job_task(self, job_id):
    """Process a job asynchronously."""
    try:
        job = Job.objects.get(id=job_id)
        job.status = JobStatus.PROCESSING
        job.save()
        
        result = execute_logic(job)
        
        job.status = JobStatus.COMPLETED
        job.result = result
        job.save()
        
        return {'status': 'success'}
    
    except Exception as exc:
        job.retry_count += 1
        if job.retry_count >= 3:
            job.status = JobStatus.FAILED
            job.save()
            return {'status': 'failed'}
        
        raise self.retry(exc=exc, countdown=2**job.retry_count)
```

## Git Workflow

### Branches
- `main` - Production-ready code
- `develop` - Development branch
- `feature/feature-name` - Feature branches
- `bugfix/bug-name` - Bug fix branches

### Commit Messages
```
[TYPE] Brief description

Longer explanation if needed.
- Mention related issues: fixes #123
- Include reasoning where helpful

Types:
- feat: New feature
- fix: Bug fix
- refactor: Code refactoring
- docs: Documentation
- test: Test additions
- chore: Build, dependencies
```

### Pull Request Process
1. Create feature branch from `develop`
2. Make changes with clear commit messages
3. Add tests for new functionality
4. Update documentation
5. Push and create pull request
6. Ensure all tests pass
7. Get code review approval
8. Merge to `develop`

## Documentation

### Code Comments
- Explain the "why", not the "what"
- Use clear, professional language
- Keep comments up-to-date

```python
# Good - Explains why
# We use exponential backoff to avoid overwhelming the system
# during high load periods
retry_delay = 2 ** job.retry_count

# Avoid - Just repeats code
# Increment the retry delay
retry_delay = 2 ** job.retry_count
```

### Docstrings
Use Google-style docstrings:

```python
def create_job(user, job_name, job_type, payload):
    """Create and queue a new job for processing.
    
    Args:
        user: User creating the job
        job_name: Descriptive name for the job
        job_type: Type of job (generate_report, send_email, etc)
        payload: Dictionary of input data
    
    Returns:
        Job: The created job instance
    
    Raises:
        ValueError: If job_type is invalid
        ValidationError: If payload is malformed
    """
```

## Performance Guidelines

### Database
- Use `select_related()` for foreign keys
- Use `prefetch_related()` for reverse relations
- Add indexes to frequently queried fields
- Avoid N+1 queries

```python
# Good
jobs = Job.objects.select_related('owner').filter(status='completed')

# Avoid
jobs = Job.objects.filter(status='completed')
for job in jobs:
    print(job.owner.username)  # N+1 query
```

### Celery
- Keep tasks under 5 minutes
- Use task routing for different types
- Monitor task queue depth
- Set appropriate timeout values

### Caching
- Cache frequent database queries
- Cache computed values
- Set appropriate TTLs
- Invalidate on data changes

```python
from django.core.cache import cache

jobs_stats = cache.get('user_jobs_stats')
if not jobs_stats:
    jobs_stats = calculate_stats(user)
    cache.set('user_jobs_stats', jobs_stats, 300)  # 5 minutes
```

## Security Considerations

### User Input
- Always validate and sanitize
- Use DRF serializers for validation
- Never trust user input

### Secrets
- Never commit secrets to git
- Use environment variables
- Rotate keys regularly

### SQL Injection
- Always use ORM
- Never use raw SQL with string formatting
- Use parameterized queries if needed

### CSRF Protection
- Django provides CSRF middleware
- All POST requests need CSRF token
- DRF handles this automatically

## Common Pitfalls to Avoid

1. **Race Conditions**: Use database transactions
2. **N+1 Queries**: Use select_related/prefetch_related
3. **Hardcoded Values**: Use settings and env variables
4. **Ignoring Exceptions**: Always handle exceptions properly
5. **Skipping Tests**: Write tests before code
6. **Large Commits**: Make small, focused commits
7. **No Documentation**: Document new features

## Debugging Tips

### Django Shell
```bash
python manage.py shell
from apps.jobs.models import Job
job = Job.objects.first()
print(job.status)
```

### Celery Flower (Task Monitoring)
```bash
pip install flower
celery -A config flower
# Visit http://localhost:5555
```

### Django Debug Toolbar
```bash
pip install django-debug-toolbar
# Add to INSTALLED_APPS and MIDDLEWARE
# Shows query count, execution time, etc
```

### Logging
```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

## Release Process

1. Update version number
2. Update CHANGELOG.md
3. Ensure all tests pass
4. Create release notes
5. Tag release
6. Deploy to production

```bash
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

## Questions?

- Check existing issues/PRs
- Review test files for examples
- Check Django/DRF documentation
- Ask in project discussions

Thank you for contributing! 🎉
