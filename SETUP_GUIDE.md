# TaskFlow Setup Guide

## Quick Start Guide (30 minutes)

### Prerequisites
- Docker & Docker Compose installed, OR
- Python 3.8+, PostgreSQL, Redis

### Option A: Docker (Recommended - 5 minutes)

```bash
# 1. Navigate to project
cd TaskFlow

# 2. Create environment file
cp .env.example .env

# 3. Make startup script executable
chmod +x startup.sh

# 4. Start with one command
./startup.sh docker

# Or manually:
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

**Verify it works:**
```bash
# Check services
docker-compose ps

# View logs
docker-compose logs -f web

# Test API
curl http://localhost:8000/api/
```

### Option B: Local Development (15 minutes)

```bash
# 1. Navigate to project
cd TaskFlow

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create environment file
cp .env.example .env

# 5. Update .env for local PostgreSQL/Redis
# Edit DB_HOST=localhost, REDIS_URL=redis://localhost:6379/0

# 6. Run migrations
python manage.py migrate

# 7. Create superuser
python manage.py createsuperuser

# 8. Start development server
python manage.py runserver

# In another terminal, start Celery worker
celery -A config worker --loglevel=info

# In another terminal (optional), start Celery Beat
celery -A config beat --loglevel=info
```

---

## Detailed Setup Steps

### 1. Environment Configuration

The `.env` file controls all settings:

```env
# Django
DEBUG=True                    # False in production!
SECRET_KEY=your-secret-key   # Change in production!
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=taskflow_db
DB_USER=taskflow_user
DB_PASSWORD=secure_password
DB_HOST=postgres            # 'localhost' for local
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0      # redis://localhost:6379/0 for local
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1

# Security
JWT_SECRET_KEY=your-jwt-secret
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Celery
CELERY_TASK_TIME_LIMIT=300
CELERY_TASK_SOFT_TIME_LIMIT=250
MAX_RETRIES=3

# Logging
LOG_LEVEL=INFO
```

### 2. Database Setup

#### Docker (Automatic)
```bash
docker-compose up -d postgres
docker-compose exec postgres psql -U taskflow_user -d taskflow_db
```

#### Local PostgreSQL
```bash
# Create database
createdb taskflow_db

# Create user
createuser -P taskflow_user
# Enter password: secure_password

# Grant privileges
psql -U postgres
GRANT ALL PRIVILEGES ON DATABASE taskflow_db TO taskflow_user;
\q

# Run migrations
python manage.py migrate
```

### 3. Redis Setup

#### Docker (Automatic)
```bash
docker-compose up -d redis
```

#### Local Installation
```bash
# macOS
brew install redis
redis-server

# Ubuntu/Debian
sudo apt-get install redis-server
redis-server

# Verify
redis-cli ping  # Should return PONG
```

### 4. Django Migrations

```bash
# Create migrations for models
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Check migration status
python manage.py showmigrations
```

### 5. Create Admin User

```bash
python manage.py createsuperuser
# Follow prompts to create account
```

Access admin at: http://localhost:8000/admin/

### 6. Run Development Server

```bash
# Django Server
python manage.py runserver

# Celery Worker (separate terminal)
celery -A config worker --loglevel=info

# Celery Beat Scheduler (separate terminal, optional)
celery -A config beat --loglevel=info
```

### 7. Test the APIs

```bash
# Get API schema
curl http://localhost:8000/api/schema/

# Register user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "email": "john@example.com",
    "password": "Pass123!",
    "password2": "Pass123!"
  }'

# Get token
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "password": "Pass123!"
  }'

# Create job (replace TOKEN)
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "job_name": "Test Job",
    "job_type": "generate_report",
    "priority": "high",
    "payload": {"title": "Test"}
  }'
```

---

## Docker Compose Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f
docker-compose logs -f web      # Specific service
docker-compose logs -f --tail=50  # Last 50 lines

# Execute commands
docker-compose exec web bash    # Shell access
docker-compose exec web python manage.py shell
docker-compose exec postgres psql -U taskflow_user

# Stop services
docker-compose stop

# Remove everything
docker-compose down -v          # -v removes volumes

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

---

## Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=apps --cov-report=html

# Specific test file
pytest tests/test_api.py

# Specific test
pytest tests/test_api.py::JobAPITest::test_create_job -v

# Stop on first failure
pytest -x

# Show print statements
pytest -s

# Parallel execution
pytest -n auto
```

---

## Common Issues & Solutions

### Port 8000 Already in Use
```bash
# Find process
lsof -i :8000
kill -9 <PID>

# Or use different port
python manage.py runserver 8001
```

### Permission Denied (startup.sh)
```bash
chmod +x startup.sh
./startup.sh docker
```

### PostgreSQL Connection Error
```bash
# Check if running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

### Celery Worker Not Processing
```bash
# Check Redis
docker-compose logs redis

# Restart worker
docker-compose restart celery_worker

# Monitor tasks
celery -A config events
```

### Database Migration Issues
```bash
# Show all migrations
python manage.py showmigrations

# Reset (development only!)
python manage.py migrate apps_jobs zero
python manage.py migrate
```

### Import Errors
```bash
# Ensure you're in virtual environment
source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

---

## Next Steps

1. **Read API Documentation**: See [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
2. **Understand Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
3. **Explore Admin Interface**: http://localhost:8000/admin/
4. **Try API Docs**: http://localhost:8000/api/docs/
5. **Run Tests**: `pytest tests/`
6. **Create Sample Jobs**: Use cURL or API docs to test endpoints

---

## Deployment Checklist

Before deploying to production:

- [ ] Set `DEBUG=False` in settings
- [ ] Generate new `SECRET_KEY`
- [ ] Change database credentials
- [ ] Set allowed hosts
- [ ] Configure HTTPS/SSL
- [ ] Set up email backend
- [ ] Configure logging
- [ ] Set up backups
- [ ] Test error handling
- [ ] Configure CDN for static files
- [ ] Set up monitoring/alerts
- [ ] Load test the application

---

## Getting Help

1. **Check logs**: `docker-compose logs -f` or `tail logs/taskflow.log`
2. **API Docs**: http://localhost:8000/api/docs/
3. **Test files**: See `tests/` for usage examples
4. **Django Docs**: https://docs.djangoproject.com/
5. **DRF Docs**: https://www.django-rest-framework.org/
6. **Celery Docs**: https://docs.celeryproject.org/

---

## Project Structure Quick Reference

```
TaskFlow/
├── apps/
│   ├── accounts/      # User auth & profiles
│   └── jobs/          # Job management
├── config/            # Django settings
├── tasks/             # Celery tasks
├── utils/             # Helpers
├── tests/             # Tests
├── README.md          # Project overview
├── API_DOCUMENTATION.md  # API reference
├── ARCHITECTURE.md    # System design
├── SETUP_GUIDE.md     # This file
├── Dockerfile         # Container image
├── docker-compose.yml # Container orchestration
├── requirements.txt   # Python packages
├── .env.example       # Environment template
└── startup.sh         # Startup script
```

---

## Next Commands to Run

After setup:

```bash
# Create and process a job
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"job_name": "Test", "job_type": "generate_report", "priority": "high", "payload": {}}'

# Check job status
curl http://localhost:8000/api/jobs/1/ \
  -H "Authorization: Bearer <TOKEN>"

# Get statistics
curl http://localhost:8000/api/jobs/stats/ \
  -H "Authorization: Bearer <TOKEN>"
```

---

Happy coding! 🚀
