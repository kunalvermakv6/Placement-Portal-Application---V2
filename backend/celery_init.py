# controllers/celery_init.py
from celery import Celery

def make_celery(app):
    celery = Celery(
        app.import_name,
        broker='redis://localhost:6379/0',
        backend='redis://localhost:6379/0'
    )
    
    celery.conf.update(
        timezone='Asia/Kolkata',
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        task_ignore_result=False
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery
