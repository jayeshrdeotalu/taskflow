# TaskFlow - Distributed Job Queue & Background Task System

A production-ready backend system for asynchronous job processing using Django REST Framework, Celery, and Redis. Perfect for learning advanced Django concepts like async processing, queue management, and distributed task execution.

## 🎯 Project Overview

TaskFlow is a distributed job queue system that allows users to:
- Submit jobs/tasks via REST APIs
- Process them asynchronously in background workers
- Monitor job status in real-time
- Retry failed jobs automatically
- View comprehensive statistics and logs

### Key Features

✅ **User Authentication** - JWT-based authentication with SimpleJWT
✅ **Job Management** - Create, retrieve, cancel, and monitor jobs
✅ **Async Processing** - Celery workers process jobs in the background
✅ **Priority Queue** - High, Medium, Low priority support
✅ **Retry Mechanism** - Automatic retries with exponential backoff
✅ **Error Handling** - Comprehensive error tracking and logging
✅ **Admin Interface** - Django admin for managing jobs and users
✅ **API Documentation** - Swagger/OpenAPI documentation
✅ **Docker Ready** - Complete Docker and docker-compose setup
✅ **Testing** - Unit tests for models, APIs, and tasks

## 🛠️ Tech Stack

- **Backend**: Django 4.2 + Django REST Framework
- **Task Queue**: Celery 5.3
- **Message Broker**: Redis
- **Database**: PostgreSQL
- **Authentication**: JWT (SimpleJWT)
- **Documentation**: Swagger/OpenAPI
- **Containerization**: Docker & Docker Compose
- **Testing**: Pytest

## 📋 Prerequisites

- Python 3.8+
- Docker & Docker Compose
- PostgreSQL (or use Docker)
- Redis (or use Docker)
- Git

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Clone or navigate to project directory
cd TaskFlow

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Verify services are running
docker-compose ps
```

**Access the application:**
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/
- API Docs: http://localhost:8000/api/docs/

### Option 2: Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and update database/redis settings for local development

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# In another terminal, start Celery worker
celery -A config worker --loglevel=info

# In another terminal, start Celery beat (optional)
celery -A config beat --loglevel=info
```

## 📁 Project Structure

```
TaskFlow/
├── apps/
│   ├── accounts/                 # User authentication & profiles
│   │   ├── models.py            # User model
│   │   ├── serializers.py       # User serializers
│   │   ├── views.py             # Auth endpoints
│   │   ├── urls.py              # URL routing
│   │   ├── admin.py             # Admin interface
│   │   └── apps.py              # App configuration
│   │
│   └── jobs/                     # Job management
│       ├── models.py            # Job, JobLog models
│       ├── serializers.py       # Job serializers
│       ├── views.py             # Job viewsets
│       ├── urls.py              # URL routing
│       ├── admin.py             # Admin interface
│       └── apps.py              # App configuration
│
├── config/                       # Django configuration
│   ├── settings.py              # Main settings
│   ├── urls.py                  # Root URL config
│   ├── celery.py                # Celery configuration
│   ├── wsgi.py                  # WSGI config
│   └── asgi.py                  # ASGI config
│
├── tasks/                        # Celery tasks
│   ├── __init__.py
│   └── job_tasks.py             # Job processing tasks
│
├── services/                     # Business logic
│   └── __init__.py
│
├── utils/                        # Utility functions
│   ├── logging.py               # Logging utilities
│   └── helpers.py               # Helper functions
│
├── tests/                        # Test suite
│   ├── test_models.py           # Model tests
│   ├── test_api.py              # API tests
│   └── test_tasks.py            # Task tests
│
├── logs/                         # Application logs
│   ├── taskflow.log
│   └── celery.log
│
├── manage.py                     # Django management script
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker image
├── docker-compose.yml            # Docker Compose config
├── .env.example                  # Environment template
└── README.md                     # This file
```

## 🔑 Environment Variables

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=taskflow_db
DB_USER=taskflow_user
DB_PASSWORD=secure_password
DB_HOST=postgres
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Celery Settings
CELERY_TASK_TIME_LIMIT=300
CELERY_TASK_SOFT_TIME_LIMIT=250
MAX_RETRIES=3

# Logging
LOG_LEVEL=INFO
```

## 🔌 API Documentation

### Base URL
```
http://localhost:8000/api/
```

### Authentication Endpoints

#### Register User
```http
POST /auth/register/

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}

Response: 201 Created
{
  "message": "User registered successfully",
  "user_id": 1,
  "username": "john_doe"
}
```

#### Get JWT Token
```http
POST /token/

{
  "username": "john_doe",
  "password": "SecurePass123!"
}

Response: 200 OK
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Refresh Token
```http
POST /token/refresh/

{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

Response: 200 OK
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### User Endpoints

#### Get Profile
```http
GET /users/profile/
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_joined": "2024-01-01T12:00:00Z"
}
```

#### Update Profile
```http
PATCH /users/update_profile/
Authorization: Bearer <ACCESS_TOKEN>

{
  "email": "newemail@example.com",
  "first_name": "Jonathan"
}

Response: 200 OK
{
  "message": "Profile updated successfully",
  "user": { ... }
}
```

### Job Endpoints

#### Create Job
```http
POST /jobs/
Authorization: Bearer <ACCESS_TOKEN>
Content-Type: application/json

{
  "job_name": "Generate Monthly Report",
  "job_type": "generate_report",
  "priority": "high",
  "payload": {
    "month": "january",
    "year": 2024,
    "report_format": "pdf"
  }
}

Response: 201 Created
{
  "message": "Job created successfully",
  "job": {
    "id": 1,
    "owner_username": "john_doe",
    "job_name": "Generate Monthly Report",
    "job_type": "generate_report",
    "status": "pending",
    "priority": "high",
    "retry_count": 0,
    "created_at": "2024-01-01T12:00:00Z",
    "started_at": null,
    "completed_at": null,
    "processing_time": null
  }
}
```

#### List Jobs
```http
GET /jobs/?status=completed&priority=high&ordering=-created_at
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "count": 25,
  "next": "http://localhost:8000/api/jobs/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "owner_username": "john_doe",
      "job_name": "Generate Report",
      "job_type": "generate_report",
      "status": "completed",
      "priority": "high",
      ...
    }
  ]
}
```

**Query Parameters:**
- `status`: Filter by status (pending, queued, processing, completed, failed)
- `priority`: Filter by priority (low, medium, high)
- `job_type`: Filter by job type
- `ordering`: Order results (-created_at, created_at, priority, status)
- `search`: Search by job name or type
- `page`: Pagination

#### Get Job Details
```http
GET /jobs/{id}/
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "id": 1,
  "owner_username": "john_doe",
  "job_name": "Generate Report",
  "job_type": "generate_report",
  "payload": { ... },
  "status": "completed",
  "priority": "high",
  "result": { ... },
  "error_message": null,
  "retry_count": 0,
  "created_at": "2024-01-01T12:00:00Z",
  "started_at": "2024-01-01T12:01:00Z",
  "completed_at": "2024-01-01T12:05:30Z",
  "processing_time": 330.5,
  "logs": [
    {
      "id": 1,
      "action": "created",
      "message": "Job created successfully",
      "timestamp": "2024-01-01T12:00:00Z"
    },
    {
      "id": 2,
      "action": "started",
      "message": "Job processing started",
      "timestamp": "2024-01-01T12:01:00Z"
    },
    {
      "id": 3,
      "action": "completed",
      "message": "Job completed successfully",
      "timestamp": "2024-01-01T12:05:30Z"
    }
  ]
}
```

#### Get Job Status
```http
GET /jobs/{id}/status/
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "id": 1,
  "job_name": "Generate Report",
  "status": "completed",
  "owner_username": "john_doe",
  "created_at": "2024-01-01T12:00:00Z",
  "started_at": "2024-01-01T12:01:00Z",
  "completed_at": "2024-01-01T12:05:30Z",
  "processing_time": 330.5,
  "retry_count": 0
}
```

#### Cancel Job
```http
DELETE /jobs/{id}/cancel/
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "message": "Job cancelled successfully",
  "job": { ... }
}
```

#### Get Job Statistics
```http
GET /jobs/stats/
Authorization: Bearer <ACCESS_TOKEN>

Response: 200 OK
{
  "total_jobs": 100,
  "successful_jobs": 85,
  "failed_jobs": 10,
  "pending_jobs": 3,
  "processing_jobs": 2,
  "average_processing_time": 125.45,
  "total_processing_time": 10662.5
}
```

## 📊 Job Types & Examples

### 1. Generate Report
```json
{
  "job_name": "Q4 Sales Report",
  "job_type": "generate_report",
  "priority": "high",
  "payload": {
    "title": "Q4 2024 Sales Report",
    "data_points": 500,
    "format": "pdf"
  }
}
```

### 2. Send Email
```json
{
  "job_name": "Welcome Email",
  "job_type": "send_email",
  "priority": "medium",
  "payload": {
    "to": "user@example.com",
    "subject": "Welcome to TaskFlow!",
    "template": "welcome",
    "context": {
      "name": "John Doe"
    }
  }
}
```

### 3. Process Image
```json
{
  "job_name": "Extract Image Metadata",
  "job_type": "process_image",
  "priority": "medium",
  "payload": {
    "filename": "photo.jpg",
    "format": "JPEG",
    "extract_exif": true
  }
}
```

### 4. Data Cleanup
```json
{
  "job_name": "Monthly Data Cleanup",
  "job_type": "data_cleanup",
  "priority": "low",
  "payload": {
    "target_date": "2024-01-01",
    "delete_inactive": true,
    "archive_old_logs": true
  }
}
```

## 📝 Job Status Flow

```
┌─────────┐
│ PENDING │ ◄──── Initial state after creation
└────┬────┘
     │
     ▼
┌─────────┐
│ QUEUED  │ ◄──── Task queued in Redis/Celery
└────┬────┘
     │
     ▼
┌──────────────┐
│ PROCESSING   │ ◄──── Worker is processing
└────┬────┬───┘
     │    │
     │    └─────────────────┐
     │                      │
     ▼                      ▼
┌──────────┐          ┌────────┐
│COMPLETED │ ◄────    │ FAILED │
└──────────┘          └────┬───┘
                           │
                    (Retry if < MAX_RETRIES)
                           │
                           ▼
                      ┌──────────┐
                      │ RETRY #1 │
                      └──────────┘
```

## 🔄 Retry Mechanism

Jobs automatically retry on failure:
- **Max Retries**: 3 (configurable)
- **Backoff Strategy**: Exponential (2s, 4s, 8s)
- **Retry Logging**: All retries are logged

Example:
```
Job fails → Retry #1 (after 2s) → 
Retry #2 (after 4s) → 
Retry #3 (after 8s) → 
Mark as FAILED (if all retries fail)
```

## 🧪 Testing

### Run All Tests
```bash
# Using pytest
pytest

# With coverage
pytest --cov=apps --cov-report=html

# Using Django test runner
python manage.py test
```

### Run Specific Tests
```bash
# Test models
pytest tests/test_models.py

# Test API endpoints
pytest tests/test_api.py

# Test Celery tasks
pytest tests/test_tasks.py

# Run single test
pytest tests/test_api.py::JobAPITest::test_create_job -v
```

### Test Coverage
```bash
pytest --cov=apps --cov-report=term-missing
```

## 📊 Monitoring & Logging

### Log Files
```
logs/
├── taskflow.log  # Main application logs
└── celery.log    # Celery worker logs
```

### Log Levels
- DEBUG: Detailed diagnostic information
- INFO: Confirmation of program operation
- WARNING: Warnings about potential issues
- ERROR: Error messages
- CRITICAL: Critical system failures

### View Real-time Logs (Docker)
```bash
# Django logs
docker-compose logs -f web

# Celery worker logs
docker-compose logs -f celery_worker

# All services
docker-compose logs -f
```

## 🔐 Security Considerations

- Use strong `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use environment variables for sensitive data
- Enable CORS only for trusted origins
- Implement rate limiting for APIs
- Use HTTPS in production
- Validate all user inputs
- Use database transactions for critical operations

## 📈 Performance Tips

1. **Optimize Database Queries**
   - Use `select_related()` and `prefetch_related()`
   - Add database indexes on frequently queried fields

2. **Celery Optimization**
   - Adjust worker concurrency: `--concurrency=N`
   - Use task routing for different task types
   - Monitor queue depth regularly

3. **Caching**
   - Cache frequently accessed data
   - Use Redis for caching
   - Implement cache invalidation strategies

4. **Database Optimization**
   - Use connection pooling
   - Optimize slow queries
   - Regular backups

## 🚢 Deployment

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure allowed hosts
- [ ] Set up HTTPS/SSL
- [ ] Configure email backend
- [ ] Set up database backups
- [ ] Configure Redis persistence
- [ ] Set up monitoring and alerts
- [ ] Configure logging aggregation
- [ ] Test disaster recovery

### Deployment Options
1. **Docker on Linux Server**
   - Deploy docker-compose to production
   - Use nginx as reverse proxy
   - Configure SSL with Let's Encrypt

2. **Cloud Platforms**
   - AWS (ECS, RDS, ElastiCache)
   - Google Cloud (Cloud Run, Cloud SQL)
   - Azure (App Service, Database for PostgreSQL)

3. **Traditional Servers**
   - Use Gunicorn for Django
   - Use Supervisor/systemd for Celery
   - Configure nginx as reverse proxy

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📚 Learning Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Redis Documentation](https://redis.io/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 👤 Author

Created as an educational project for learning Django, DRF, Celery, and distributed systems.

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Find and kill process on port 8000
lsof -i :8000
kill -9 <PID>

# Or change port
python manage.py runserver 8001
```

### Database Connection Error
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Verify credentials in .env
# Check logs
docker-compose logs postgres
```

### Celery Worker Not Processing Tasks
```bash
# Check Redis connection
docker-compose logs redis

# Restart workers
docker-compose restart celery_worker

# Monitor tasks
celery -A config events
```

### Database Migrations Failed
```bash
# Check migration files
python manage.py showmigrations

# Apply pending migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations
```

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review test files for usage examples
3. Check Django/DRF/Celery documentation
4. Open an issue with detailed information

---

**Happy coding! 🚀**
