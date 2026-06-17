# TaskFlow API Documentation

## Overview
TaskFlow provides RESTful APIs for job submission, status tracking, and user management. All APIs require JWT authentication (except registration and token endpoints).

## Authentication

### JWT Token Flow
1. **Register** → Get credentials
2. **Obtain Token** → Login with username/password
3. **Use Token** → Include in `Authorization: Bearer <token>` header
4. **Refresh Token** → Get new access token when expired

### Base URL
```
http://localhost:8000/api/
```

### Headers Required
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
Content-Type: application/json
```

---

## API Endpoints Reference

### 1. Authentication Endpoints

#### POST /auth/register/
Register a new user account.

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Success Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "user_id": 1,
  "username": "john_doe"
}
```

**Error Response (400 Bad Request):**
```json
{
  "password": ["This password is too common."],
  "password2": ["Password fields didn't match."]
}
```

---

#### POST /token/
Obtain JWT access and refresh tokens.

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

**Success Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "No active account found with the given credentials"
}
```

---

#### POST /token/refresh/
Refresh expired access token.

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Success Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

### 2. User Endpoints

#### GET /users/profile/
Get current authenticated user's profile.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_joined": "2024-01-01T10:30:00Z"
}
```

---

#### PATCH /users/update_profile/
Update current user's profile.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Request Body:**
```json
{
  "email": "newemail@example.com",
  "first_name": "Jonathan",
  "last_name": "Smith"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Profile updated successfully",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "newemail@example.com",
    "first_name": "Jonathan",
    "last_name": "Smith",
    "date_joined": "2024-01-01T10:30:00Z"
  }
}
```

---

### 3. Job Management Endpoints

#### POST /jobs/
Create a new job.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Request Body:**
```json
{
  "job_name": "Generate Q4 Report",
  "job_type": "generate_report",
  "priority": "high",
  "payload": {
    "quarter": "Q4",
    "year": 2024,
    "include_summary": true
  }
}
```

**Valid Job Types:**
- `generate_report`
- `send_email`
- `process_image`
- `data_cleanup`
- `custom`

**Valid Priorities:**
- `high`
- `medium`
- `low`

**Success Response (201 Created):**
```json
{
  "message": "Job created successfully",
  "job": {
    "id": 1,
    "owner_username": "john_doe",
    "job_name": "Generate Q4 Report",
    "job_type": "generate_report",
    "payload": {
      "quarter": "Q4",
      "year": 2024,
      "include_summary": true
    },
    "priority": "high",
    "status": "pending",
    "retry_count": 0,
    "error_message": null,
    "result": {},
    "created_at": "2024-01-01T12:00:00Z",
    "started_at": null,
    "completed_at": null,
    "processing_time": null
  }
}
```

---

#### GET /jobs/
List all jobs for current user.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Query Parameters:**
- `status` - Filter by status (pending, queued, processing, completed, failed)
- `priority` - Filter by priority (low, medium, high)
- `job_type` - Filter by job type
- `ordering` - Order results (created_at, -created_at, priority, status)
- `search` - Search by job name or type
- `page` - Page number for pagination

**Example Request:**
```
GET /jobs/?status=completed&priority=high&ordering=-created_at&page=1
```

**Success Response (200 OK):**
```json
{
  "count": 15,
  "next": "http://localhost:8000/api/jobs/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "owner_username": "john_doe",
      "job_name": "Generate Report",
      "job_type": "generate_report",
      "payload": {},
      "priority": "high",
      "status": "completed",
      "retry_count": 0,
      "error_message": null,
      "result": {
        "report_id": 5432,
        "title": "Q4 Report",
        "status": "completed"
      },
      "created_at": "2024-01-01T12:00:00Z",
      "started_at": "2024-01-01T12:01:00Z",
      "completed_at": "2024-01-01T12:05:30Z",
      "processing_time": 330.5
    }
  ]
}
```

---

#### GET /jobs/{id}/
Get detailed information about a specific job including all logs.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "owner_username": "john_doe",
  "job_name": "Generate Report",
  "job_type": "generate_report",
  "payload": {
    "quarter": "Q4",
    "year": 2024
  },
  "priority": "high",
  "status": "completed",
  "retry_count": 0,
  "error_message": null,
  "result": {
    "report_id": 5432,
    "title": "Q4 2024 Report",
    "data_points": 500,
    "generated_at": "2024-01-01T12:05:30Z",
    "status": "completed"
  },
  "celery_task_id": "abc123def456",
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
      "message": "Job processing started - Task ID: abc123def456",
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

---

#### GET /jobs/{id}/status/
Get quick status check of a job.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Success Response (200 OK):**
```json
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

---

#### DELETE /jobs/{id}/cancel/
Cancel a pending job.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Success Response (200 OK):**
```json
{
  "message": "Job cancelled successfully",
  "job": {
    "id": 1,
    "status": "failed",
    "error_message": "Job cancelled by user",
    ...
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Cannot cancel job in completed status",
  "current_status": "completed"
}
```

---

#### GET /jobs/stats/
Get job statistics for current user.

**Headers:**
```
Authorization: Bearer <ACCESS_TOKEN>
```

**Success Response (200 OK):**
```json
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

---

## Error Responses

### 400 Bad Request
Invalid input or validation error.

```json
{
  "field_name": ["Error message"],
  "another_field": ["Error message 1", "Error message 2"]
}
```

### 401 Unauthorized
Missing or invalid authentication token.

```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
Authenticated but not allowed to access resource.

```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
Resource not found.

```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error
Server error.

```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

Currently not implemented. Should be added in production:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

---

## Pagination

Default page size: 20 items per page

**Example:**
```
GET /jobs/?page=2&limit=25
```

**Response includes:**
```json
{
  "count": 100,
  "next": "http://localhost:8000/api/jobs/?page=3",
  "previous": "http://localhost:8000/api/jobs/?page=1",
  "results": [...]
}
```

---

## Swagger/OpenAPI Documentation

Auto-generated API docs available at:
```
http://localhost:8000/api/docs/
```

---

## Example Usage Flow

### 1. Register User
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
  }'
```

### 2. Get Token
```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

### 3. Create Job
```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -d '{
    "job_name": "My Report",
    "job_type": "generate_report",
    "priority": "high",
    "payload": {"title": "Q4 Report"}
  }'
```

### 4. Check Status
```bash
curl -X GET http://localhost:8000/api/jobs/1/status/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

### 5. Get Statistics
```bash
curl -X GET http://localhost:8000/api/jobs/stats/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

## Best Practices

1. **Always use HTTPS in production**
2. **Store tokens securely** - Never expose in logs or version control
3. **Implement token refresh** - Access tokens expire in 24 hours
4. **Validate payloads** - Ensure payload matches job type expectations
5. **Monitor job status** - Use stats endpoint to track system health
6. **Handle failures gracefully** - Jobs retry automatically up to 3 times
7. **Use appropriate priorities** - Reserve HIGH for urgent jobs
8. **Batch operations** - Create multiple jobs in batch when possible

---

## Troubleshooting

### "Invalid token" error
- Token may be expired - refresh using /token/refresh/
- Token may be malformed - ensure it's copied correctly
- Token may be for different user - check Authorization header

### "Permission denied" error
- Not authenticated - include Authorization header
- Trying to access another user's job - jobs are user-scoped
- Missing required fields in request body

### Job stuck in "PROCESSING"
- Worker may be down - check `docker-compose ps`
- Task may have timed out - check logs
- Restart workers: `docker-compose restart celery_worker`

---
