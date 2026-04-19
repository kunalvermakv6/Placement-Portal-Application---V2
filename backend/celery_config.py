# backend/celery_config.py
from celery.schedules import crontab

# 1. Connection Settings (Using Redis)
broker_url = 'redis://localhost:6379/0'
result_backend = 'redis://localhost:6379/0'
timezone = 'Asia/Kolkata'  # Set to your local timezone

# 2. Scheduled Jobs (Celery Beat)
beat_schedule = {
    'close-expired-drives': {
        'task': 'tasks.close_expired_drives',
        'schedule': crontab(minute=0),  # Every hour at minute 0
    },
    # Task A: Daily reminders for students about deadlines
    'daily-deadline-reminders': {
        'task': 'tasks.send_daily_reminders',
        'schedule': crontab(hour=8, minute=0),  # Every day at 8:00 AM
    },
    # Task B: Monthly placement activity report for Admin
    'monthly-admin-placement-report': {
        'task': 'tasks.generate_monthly_report',
        'schedule': crontab(day_of_month=1, hour=0, minute=0),  # 1st of every month
    },
}

# 3. Task Execution Settings
task_serializer = 'json'
result_serializer = 'json'
accept_content = ['json']
task_ignore_result = False  # Set to True if you don't need to track task success
