# TaskFlow Quick Reference

## Common Commands

### Docker
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
docker-compose logs -f web

# Execute in container
docker-compose exec web python manage.py shell
docker-compose exec web bash

# Stop and remove
docker-compose down
docker-compose down -v  # Also remove volumes

# Rebuild images
docker-compose build --no-cache
```

### Django Management
```bash
# Database migrations
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations

# Create admin user
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic

# Database reset (dev only)
python manage.py flush
```

### Celery
```bash
# Start worker
celery -A config worker --loglevel=info

# Start beat scheduler
celery -A config beat --loglevel=info

# Monitor tasks (install flower first)
celery -A config flower

# Purge queue
celery -A config purge
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test file
pytest tests/test_api.py

# Run specific test
pytest tests/test_api.py::JobAPITest::test_create_job -v

# Stop on first failure
pytest -x

# Show print statements
pytest -s
```

## API Quick Reference

### Authentication
```bash
# Register
POST /api/auth/register/
{
  "username": "user",
  "email": "user@example.com",
  "password": "Pass123!",
  "password2": "Pass123!"
}

# Get token
POST /api/token/
{
  "username": "user",
  "password": "Pass123!"
}

# Refresh token
POST /api/token/refresh/
{
  "refresh": "refresh_token_here"
}
```

### Jobs
```bash
# Create job
POST /api/jobs/
{
  "job_name": "Report",
  "job_type": "generate_report",
  "priority": "high",
  "payload": {}
}

# List jobs
GET /api/jobs/
GET /api/jobs/?status=completed&priority=high

# Get job
GET /api/jobs/{id}/

# Get status
GET /api/jobs/{id}/status/

# Cancel job
DELETE /api/jobs/{id}/cancel/

# Get stats
GET /api/jobs/stats/

# Get profile
GET /api/users/profile/

# Update profile
PATCH /api/users/update_profile/
```

## File Locations

| File | Purpose |
|------|---------|
| `config/settings.py` | Django settings |
| `config/urls.py` | Root URL routing |
| `config/celery.py` | Celery configuration |
| `apps/accounts/models.py` | User model |
| `apps/jobs/models.py` | Job model |
| `tasks/job_tasks.py` | Celery tasks |
| `tests/test_api.py` | API tests |
| `.env` | Environment variables |
| `docker-compose.yml` | Container orchestration |

## Environment Variables

```env
DEBUG=True                              # False in production
SECRET_KEY=your-secret                  # Change in production
DB_HOST=postgres                        # localhost for local
REDIS_URL=redis://redis:6379/0         # redis://localhost:6379/0 for local
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
JWT_SECRET_KEY=your-jwt-secret
MAX_RETRIES=3
LOG_LEVEL=INFO
```

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Server Error |

## Job Status Flow

```
PENDING → QUEUED → PROCESSING → COMPLETED
                           ↓
                        FAILED (→ RETRY or FINAL)
```

## Job Types

- `generate_report` - Report generation
- `send_email` - Email sending
- `process_image` - Image processing
- `data_cleanup` - Data cleanup
- `custom` - Custom tasks

## Priorities

- `high` - Process first
- `medium` - Default
- `low` - Process last

## Database Indexes

Jobs are indexed by:
- `owner, created_at` - User job history
- `status` - Status filtering
- `priority, status` - Priority queue
- `celery_task_id` - Task lookup

## Debugging

```python
# Django shell
python manage.py shell
>>> from apps.jobs.models import Job
>>> job = Job.objects.first()
>>> print(job.status)

# View logs
# Docker: docker-compose logs -f
# Local: tail -f logs/taskflow.log

# Check Celery tasks
# Install flower: pip install flower
# Run: celery -A config flower
# Visit: http://localhost:5555
```

## Common Issues

### Port 8000 in use
```bash
lsof -i :8000
kill -9 <PID>
```

### Database connection error
```bash
# Check PostgreSQL
docker-compose logs postgres
docker-compose restart postgres
```

### Celery worker not processing
```bash
# Check Redis
docker-compose logs redis
docker-compose restart celery_worker
```

### Import errors
```bash
# Reinstall packages
pip install -r requirements.txt --force-reinstall
```

## Email Configuration (Optional)

```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True
```

## Production Checklist

- [ ] `DEBUG=False`
- [ ] Strong `SECRET_KEY`
- [ ] HTTPS enabled
- [ ] Database backups
- [ ] Error monitoring (Sentry)
- [ ] Log aggregation
- [ ] Worker monitoring
- [ ] Rate limiting
- [ ] CORS configured
- [ ] Database indexes verified

## Useful Links

- Admin: http://localhost:8000/admin/
- API: http://localhost:8000/api/
- Docs: http://localhost:8000/api/docs/
- Flower (if running): http://localhost:5555

## Useful Files

- **Setup**: SETUP_GUIDE.md
- **API**: API_DOCUMENTATION.md
- **Architecture**: ARCHITECTURE.md
- **Contributing**: CONTRIBUTING.md

## Code Snippets

### Create job in shell
```python
from apps.jobs.models import Job
from django.contrib.auth import get_user_model

User = get_user_model()
user = User.objects.first()

job = Job.objects.create(
    owner=user,
    job_name="Test Job",
    job_type="generate_report",
    payload={"test": "data"}
)
```

### Process job manually
```python
from tasks.job_tasks import process_job_task

result = process_job_task(job.id)
print(result)
```

### Query jobs
```python
from apps.jobs.models import Job, JobStatus

# All jobs
Job.objects.all()

# User jobs
Job.objects.filter(owner=user)

# Completed jobs
Job.objects.filter(status=JobStatus.COMPLETED)

# Failed jobs
Job.objects.filter(status=JobStatus.FAILED)

# By priority
Job.objects.filter(priority="high")

# Recent jobs
Job.objects.order_by("-created_at")[:10]
```

### View logs
```bash
# Application logs
tail -f logs/taskflow.log

# Celery logs
tail -f logs/celery.log

# Docker logs
docker-compose logs -f web
docker-compose logs -f celery_worker
```

---

**For detailed information, see the full documentation files.**
