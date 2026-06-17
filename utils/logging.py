import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from django.conf import settings


def get_logger(name):
    """Get a configured logger instance."""
    logger = logging.getLogger(name)
    return logger


def setup_logging():
    """Setup logging configuration."""
    logs_dir = Path(settings.BASE_DIR) / 'logs'
    logs_dir.mkdir(exist_ok=True)
    
    return logs_dir


class TaskLogger:
    """Logger utility for Celery tasks."""
    
    def __init__(self, task_name):
        self.logger = get_logger(task_name)
        self.task_name = task_name
    
    def info(self, message):
        """Log info message."""
        self.logger.info(f"[{self.task_name}] {message}")
    
    def error(self, message):
        """Log error message."""
        self.logger.error(f"[{self.task_name}] {message}")
    
    def warning(self, message):
        """Log warning message."""
        self.logger.warning(f"[{self.task_name}] {message}")
    
    def debug(self, message):
        """Log debug message."""
        self.logger.debug(f"[{self.task_name}] {message}")
