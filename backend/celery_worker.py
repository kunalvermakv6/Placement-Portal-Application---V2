# celery_worker.py
from app import celery_app

celery_app.config_from_object('celery_config')