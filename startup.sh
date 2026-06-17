#!/bin/bash
# TaskFlow Startup Script
# Usage: bash startup.sh [dev|docker]

set -e

PROJECT_NAME="TaskFlow"
ENVIRONMENT="${1:-docker}"

echo "======================================"
echo "TaskFlow - Startup Script"
echo "======================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_env_file() {
    if [ ! -f .env ]; then
        log_warn ".env file not found. Creating from .env.example..."
        cp .env.example .env
        log_info ".env file created. Please update with your settings."
    else
        log_info ".env file found."
    fi
}

startup_docker() {
    log_info "Starting TaskFlow with Docker Compose..."
    
    check_env_file
    
    log_info "Pulling latest images..."
    docker-compose pull
    
    log_info "Building services..."
    docker-compose build
    
    log_info "Starting services..."
    docker-compose up -d
    
    log_info "Waiting for services to be healthy..."
    sleep 5
    
    log_info "Running migrations..."
    docker-compose exec -T web python manage.py migrate
    
    log_info "Creating superuser (if needed)..."
    docker-compose exec -T web python manage.py createsuperuser --noinput \
        --username admin --email admin@example.com 2>/dev/null || log_info "Superuser already exists"
    
    log_info "Collecting static files..."
    docker-compose exec -T web python manage.py collectstatic --noinput 2>/dev/null || true
    
    log_info ""
    log_info "======================================"
    log_info "TaskFlow is running!"
    log_info "======================================"
    log_info ""
    log_info "Access points:"
    log_info "  - API:             http://localhost:8000/api/"
    log_info "  - Admin:           http://localhost:8000/admin/"
    log_info "  - API Docs:        http://localhost:8000/api/docs/"
    log_info "  - Database:        localhost:5432"
    log_info "  - Redis:           localhost:6379"
    log_info ""
    log_info "Default credentials:"
    log_info "  - Username:        admin"
    log_info "  - Password:        (set during creation)"
    log_info ""
    log_info "Useful commands:"
    log_info "  - View logs:       docker-compose logs -f"
    log_info "  - Stop services:   docker-compose down"
    log_info "  - Restart:         docker-compose restart"
    log_info "  - Shell:           docker-compose exec web bash"
    log_info ""
}

startup_dev() {
    log_info "Starting TaskFlow in development mode..."
    
    check_env_file
    
    # Check if venv exists
    if [ ! -d "venv" ]; then
        log_info "Creating virtual environment..."
        python -m venv venv
    else
        log_info "Virtual environment found."
    fi
    
    log_info "Activating virtual environment..."
    source venv/bin/activate
    
    log_info "Installing dependencies..."
    pip install -q -r requirements.txt
    
    log_info "Running migrations..."
    python manage.py migrate
    
    log_info "Creating superuser (if needed)..."
    python manage.py createsuperuser --noinput \
        --username admin --email admin@example.com 2>/dev/null || log_info "Superuser already exists"
    
    log_info ""
    log_info "======================================"
    log_info "TaskFlow Development Setup Complete!"
    log_info "======================================"
    log_info ""
    log_info "Start the development server in separate terminals:"
    log_info ""
    log_info "Terminal 1 - Django Development Server:"
    log_info "  source venv/bin/activate"
    log_info "  python manage.py runserver"
    log_info ""
    log_info "Terminal 2 - Celery Worker:"
    log_info "  source venv/bin/activate"
    log_info "  celery -A config worker --loglevel=info"
    log_info ""
    log_info "Terminal 3 - Celery Beat (optional):"
    log_info "  source venv/bin/activate"
    log_info "  celery -A config beat --loglevel=info"
    log_info ""
    log_info "Access points:"
    log_info "  - API:             http://localhost:8000/api/"
    log_info "  - Admin:           http://localhost:8000/admin/"
    log_info "  - API Docs:        http://localhost:8000/api/docs/"
    log_info ""
}

case $ENVIRONMENT in
    docker)
        startup_docker
        ;;
    dev)
        startup_dev
        ;;
    *)
        echo "Usage: $0 [docker|dev]"
        echo ""
        echo "Options:"
        echo "  docker   - Start with Docker Compose (default)"
        echo "  dev      - Start in local development mode"
        exit 1
        ;;
esac

log_info "Setup complete! Happy coding! 🚀"
