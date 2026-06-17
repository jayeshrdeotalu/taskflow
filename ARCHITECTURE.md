# TaskFlow Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Client (User)                               │
│                                                                     │
│  (Frontend/Mobile/PostMan/cURL)                                   │
└────────────────────────┬────────────────────────────────────────────┘
                         │
                    HTTP/HTTPS
                         │
         ┌───────────────▼───────────────┐
         │                               │
         │       Django Web Server       │
         │    (Gunicorn/Django Dev)      │
         │                               │
         │  ┌─────────────────────────┐  │
         │  │  REST API Endpoints     │  │
         │  │  - Auth                 │  │
         │  │  - Jobs                 │  │
         │  │  - Users                │  │
         │  └────────────┬────────────┘  │
         │               │                │
         │  ┌────────────▼────────────┐  │
         │  │  ViewSets & Serializers │  │
         │  │  - JobViewSet           │  │
         │  │  - AuthViewSet          │  │
         │  │  - UserViewSet          │  │
         │  └────────────┬────────────┘  │
         │               │                │
         │  ┌────────────▼────────────┐  │
         │  │  Celery Task Queue      │  │
         │  │  - process_job_task()   │  │
         │  │  - Job logic            │  │
         │  └────────────┬────────────┘  │
         │               │                │
         └───────────────┼────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
   ┌─────────┐     ┌─────────┐     ┌──────────┐
   │  Redis  │     │  Celery │     │PostgreSQL│
   │         │     │ Workers │     │ Database │
   │ - Queue │     │         │     │          │
   │ - Cache │     │ Process │     │ - Users  │
   │         │     │  Tasks  │     │ - Jobs   │
   │         │     │         │     │ - Logs   │
   └─────────┘     └─────────┘     └──────────┘
        │               │
        └───────┬───────┘
                │
           Async Job
          Processing
```

## Component Diagram

```
TaskFlow Project Structure
│
├── Apps (Business Logic)
│   ├── accounts/
│   │   ├── models.py ────────────► Extended User Model
│   │   ├── serializers.py ───────► User/Auth Serializers
│   │   ├── views.py ─────────────► AuthViewSet, UserViewSet
│   │   ├── urls.py ──────────────► Route mapping
│   │   └── admin.py ─────────────► Django Admin
│   │
│   └── jobs/
│       ├── models.py ───────────► Job, JobLog, Choices
│       ├── serializers.py ──────► Job Serializers
│       ├── views.py ───────────► JobViewSet
│       ├── urls.py ─────────────► Route mapping
│       └── admin.py ────────────► Django Admin
│
├── Config (Django Settings)
│   ├── settings.py ────────► Main configuration
│   ├── urls.py ───────────► Root URL router
│   ├── celery.py ─────────► Celery app initialization
│   ├── wsgi.py ───────────► Production server
│   └── asgi.py ───────────► Async server
│
├── Tasks (Celery Jobs)
│   └── job_tasks.py ──────► Background task definitions
│       ├── process_job_task() ──► Main processor
│       ├── generate_report() ───► Report generation
│       ├── send_email_task() ───► Email sending
│       ├── process_image_metadata() ► Image processing
│       └── data_cleanup_task() ► Data cleanup
│
├── Services (Business Logic)
│   └── __init__.py
│
├── Utils (Helpers)
│   ├── logging.py ─────────► Logging utilities
│   └── helpers.py ─────────► Helper functions
│
└── Tests (Quality Assurance)
    ├── test_models.py ────► Model tests
    ├── test_api.py ───────► API endpoint tests
    └── test_tasks.py ────► Celery task tests
```

## Data Flow Diagram

### Job Submission Flow
```
1. User submits job via API
   POST /api/jobs/
        │
2. JobViewSet.create() ──► Validate data
        │
3. Save to database
        │
        ├─► Job created with PENDING status
        │
4. Queue to Celery
        │
        ├─► process_job_task.apply_async()
        │
5. Response to user
        │
        └─► 201 Created with job details
```

### Job Processing Flow
```
1. Job in PENDING state
   (waiting in Celery queue)
        │
2. Celery Worker picks up task
        │
3. Job status → PROCESSING
   started_at timestamp set
        │
4. Execute job logic based on type
   ├─► generate_report()
   ├─► send_email_task()
   ├─► process_image_metadata()
   └─► data_cleanup_task()
        │
5. Two outcomes:
   │
   ├─ SUCCESS
   │  ├─► Set status → COMPLETED
   │  ├─► Save result
   │  ├─► Set completed_at
   │  └─► Log completion
   │
   └─ FAILURE
      ├─► Check retry count
      │
      ├─ If retry_count < MAX_RETRIES
      │  ├─► Increment retry_count
      │  ├─► Status → PENDING
      │  ├─► Log retry
      │  └─► Schedule retry with exponential backoff
      │
      └─ If retry_count >= MAX_RETRIES
         ├─► Status → FAILED
         ├─► Save error message
         ├─► Set completed_at
         └─► Log failure
```

## Database Schema

```
User (from Django Auth)
├── id (PK)
├── username (unique)
├── email
├── password (hashed)
├── first_name
├── last_name
└── date_joined

Job
├── id (PK)
├── owner_id (FK → User)
├── job_name
├── job_type (enum)
├── payload (JSON)
├── priority (enum: high, medium, low)
├── status (enum: pending, queued, processing, completed, failed)
├── retry_count
├── celery_task_id
├── error_message
├── result (JSON)
├── created_at (indexed)
├── started_at
├── completed_at

JobLog
├── id (PK)
├── job_id (FK → Job)
├── action (enum)
├── message
└── timestamp (indexed)
```

## Deployment Architecture

### Docker Compose Stack
```
┌──────────────────────────────────────────┐
│         Docker Compose Network           │
│                                          │
│  ┌──────────────────────────────────┐   │
│  │    Django Web Container          │   │
│  │  Port: 8000                      │   │
│  │  - REST APIs                     │   │
│  │  - Admin interface               │   │
│  │  - Migrations                    │   │
│  └──────────────────┬───────────────┘   │
│                     │                    │
│  ┌──────────────────┼───────────────┐   │
│  │                  │               │   │
│  ▼                  ▼               ▼   │
│ ┌─────────┐   ┌──────────┐   ┌─────────┐│
│ │PostgreSQL   │  Redis   │   │ Celery  ││
│ │ Database    │ Message  │   │ Workers ││
│ │ Port: 5432  │ Broker   │   │ Jobs    ││
│ │             │ Cache    │   │         ││
│ │             │ Port:6379│   │         ││
│ └─────────┘   └──────────┘   └─────────┘│
│                                          │
│  ┌──────────────────────────────────┐   │
│  │  Celery Beat (Scheduler)         │   │
│  │  - Periodic tasks                │   │
│  │  - Scheduled jobs                │   │
│  └──────────────────────────────────┘   │
│                                          │
└──────────────────────────────────────────┘
```

### Production Deployment Options

```
Option 1: AWS ECS + RDS + ElastiCache
┌─────────────────────────────────────┐
│         AWS ECS Cluster             │
│  - Django tasks                     │
│  - Celery worker tasks              │
│  - Auto-scaling                     │
└─────────────┬───────────────────────┘
              │
    ┌─────────┼─────────┐
    ▼         ▼         ▼
  ┌──────┐ ┌───────┐ ┌──────────┐
  │ RDS  │ │ Cache │ │   S3/EBS │
  │ PgSQL│ │ElastiC│ │  Storage │
  └──────┘ └───────┘ └──────────┘

Option 2: Google Cloud
┌─────────────────────────────────────┐
│    Cloud Run / Cloud Tasks          │
│  - Django app                       │
│  - Celery workers                   │
└─────────┬───────────────────────────┘
          │
    ┌─────┼──────┐
    ▼     ▼      ▼
  Cloud SQL  MemoryStore  Pub/Sub

Option 3: Traditional Server
┌──────────────────────────┐
│      Linux Server        │
│  ┌────────────────────┐  │
│  │ Nginx (Reverse     │  │
│  │ Proxy, SSL)        │  │
│  └──────────┬─────────┘  │
│             │            │
│  ┌──────────▼─────────┐  │
│  │ Gunicorn           │  │
│  │ (Django App)       │  │
│  └──────────┬─────────┘  │
│             │            │
│  ┌──────────▼─────────┐  │
│  │ Supervisor/systemd│  │
│  │ (Celery Workers)  │  │
│  └────────────────────┘  │
│                          │
│  Separate servers for:   │
│  - PostgreSQL            │
│  - Redis                 │
│  - Backups               │
└──────────────────────────┘
```

## Scalability Considerations

### Horizontal Scaling
```
Load Balancer
    │
    ├─► Django Instance 1
    ├─► Django Instance 2
    └─► Django Instance 3
    
    Shared:
    ├─► PostgreSQL (read replicas)
    ├─► Redis Cluster
    └─► Celery Worker Pool
        ├─► Worker 1
        ├─► Worker 2
        ├─► Worker N...
```

### Performance Optimization
1. **Database**: Connection pooling, query optimization
2. **Redis**: Clustering, persistence
3. **Celery**: Task routing, priority queues, worker concurrency
4. **Django**: Caching, pagination, indexing

## Security Layers

```
        │ HTTPS/TLS Encryption
        │
┌───────▼───────┐
│  API Gateway  │ ◄─ Rate limiting, DDoS protection
├───────────────┤
│  Auth Layer   │ ◄─ JWT tokens, permission checks
├───────────────┤
│  App Layer    │ ◄─ Input validation, serializers
├───────────────┤
│  Data Layer   │ ◄─ SQL injection prevention, ORM
├───────────────┤
│  DB Layer     │ ◄─ Password hashing, credentials
└───────────────┘
```

---

This architecture follows Django best practices and is designed to scale from small projects to enterprise applications.
